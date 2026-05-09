import asyncio
import logging
from pathlib import Path
from uuid import UUID

import anyio

from app.core.config import settings
from app.core.logging import configure_logging
from app.db.session import AsyncSessionLocal
from app.services.job_service import get_job, mark_job_completed, mark_job_failed, mark_job_processing
from app.services.storage_service import get_storage_service
from app.services.transcription_service import FasterWhisperTranscriptionService

logger = logging.getLogger(__name__)


def process_transcription_job(job_id: str) -> None:
    configure_logging()
    asyncio.run(_process_transcription_job(UUID(job_id)))


async def _process_transcription_job(job_id: UUID) -> None:
    Path(settings.worker_temp_dir).mkdir(parents=True, exist_ok=True)

    async with AsyncSessionLocal() as db:
        job = await mark_job_processing(db, job_id)
        if job is None:
            logger.warning("Transcription job not found", extra={"job_id": str(job_id)})
            return

    temp_path = Path(settings.worker_temp_dir) / f"{job_id}{Path(job.minio_object_key).suffix}"
    storage = get_storage_service()
    transcription_service = FasterWhisperTranscriptionService()
    last_error: Exception | None = None

    for attempt in range(1, settings.worker_transcription_attempts + 1):
        try:
            logger.info("Starting transcription attempt %s", attempt, extra={"job_id": str(job_id)})
            await anyio.to_thread.run_sync(storage.download_file, job.minio_object_key, str(temp_path))
            transcript = await anyio.to_thread.run_sync(transcription_service.transcribe, str(temp_path))

            async with AsyncSessionLocal() as db:
                await mark_job_completed(db, job_id, transcript)

            logger.info("Completed transcription", extra={"job_id": str(job_id)})
            return
        except Exception as exc:
            last_error = exc
            logger.exception("Transcription attempt failed", extra={"job_id": str(job_id)})
            if attempt < settings.worker_transcription_attempts:
                await asyncio.sleep(settings.worker_retry_delay_seconds)
        finally:
            temp_path.unlink(missing_ok=True)

    async with AsyncSessionLocal() as db:
        await mark_job_failed(db, job_id, str(last_error or "Unknown transcription error"))
