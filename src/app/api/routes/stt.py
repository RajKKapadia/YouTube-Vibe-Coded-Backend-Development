import os
from pathlib import Path
from typing import BinaryIO
from uuid import uuid4

import anyio
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.rate_limit import auth_and_rate_limit
from app.db.session import get_db
from app.models.api_key import ApiKey
from app.schemas.stt import CreateSttJobResponse
from app.services.job_service import create_transcription_job, mark_job_failed
from app.services.queue_service import enqueue_transcription_job, get_job_queue
from app.services.storage_service import MinioStorageService, get_storage_service

router = APIRouter(tags=["stt"])


def _get_file_size(file_obj: BinaryIO) -> int:
    current_position = file_obj.tell()
    file_obj.seek(0, os.SEEK_END)
    size = file_obj.tell()
    file_obj.seek(current_position)
    return size


async def validate_audio_upload(file: UploadFile, settings: Settings) -> int:
    filename = file.filename or ""
    extension = Path(filename).suffix.lower()
    if extension not in settings.allowed_audio_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported audio extension: {extension or 'missing'}",
        )

    content_type = file.content_type or ""
    if content_type not in settings.allowed_audio_content_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported content type: {content_type or 'missing'}",
        )

    file_size = file.size if file.size is not None else _get_file_size(file.file)
    if file_size <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")
    if file_size > settings.max_upload_bytes:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail="Uploaded file is too large")
    return file_size


@router.post("/stt", response_model=CreateSttJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_stt_job(
    file: UploadFile = File(...),
    api_key: ApiKey = Depends(auth_and_rate_limit),
    db: AsyncSession = Depends(get_db),
    storage: MinioStorageService = Depends(get_storage_service),
    queue=Depends(get_job_queue),
    settings: Settings = Depends(get_settings),
) -> CreateSttJobResponse:
    file_size = await validate_audio_upload(file, settings)

    job_id = uuid4()
    original_filename = Path(file.filename or "audio").name
    object_key = f"audio/{api_key.id}/{job_id}{Path(original_filename).suffix.lower()}"

    await file.seek(0)
    await anyio.to_thread.run_sync(
        storage.upload_file,
        object_key,
        file.file,
        file_size,
        file.content_type or "application/octet-stream",
    )

    job = await create_transcription_job(
        db=db,
        job_id=job_id,
        api_key_id=api_key.id,
        original_filename=original_filename,
        file_size=file_size,
        content_type=file.content_type or "application/octet-stream",
        bucket=settings.minio_bucket,
        object_key=object_key,
    )

    try:
        await anyio.to_thread.run_sync(enqueue_transcription_job, queue, job.id)
    except Exception as exc:
        await mark_job_failed(db=db, job_id=job.id, error_message=f"Failed to enqueue transcription job: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Failed to enqueue transcription job",
        ) from exc

    return CreateSttJobResponse(job_id=job.id, status=job.status)
