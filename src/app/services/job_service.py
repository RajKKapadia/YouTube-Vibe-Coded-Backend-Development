from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transcription_job import JobStatus, TranscriptionJob


async def create_transcription_job(
    db: AsyncSession,
    job_id: UUID,
    api_key_id: UUID,
    original_filename: str,
    file_size: int,
    content_type: str,
    bucket: str,
    object_key: str,
) -> TranscriptionJob:
    job = TranscriptionJob(
        id=job_id,
        api_key_id=api_key_id,
        status=JobStatus.QUEUED.value,
        original_filename=original_filename,
        file_size=file_size,
        content_type=content_type,
        minio_bucket=bucket,
        minio_object_key=object_key,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


async def get_job_for_api_key(db: AsyncSession, job_id: UUID, api_key_id: UUID) -> TranscriptionJob | None:
    result = await db.execute(
        select(TranscriptionJob).where(
            TranscriptionJob.id == job_id,
            TranscriptionJob.api_key_id == api_key_id,
        )
    )
    return result.scalar_one_or_none()


async def get_job(db: AsyncSession, job_id: UUID) -> TranscriptionJob | None:
    return await db.get(TranscriptionJob, job_id)


async def mark_job_processing(db: AsyncSession, job_id: UUID) -> TranscriptionJob | None:
    job = await get_job(db, job_id)
    if job is None:
        return None
    job.status = JobStatus.PROCESSING.value
    job.error_message = None
    await db.commit()
    await db.refresh(job)
    return job


async def mark_job_completed(db: AsyncSession, job_id: UUID, transcript: str) -> TranscriptionJob | None:
    job = await get_job(db, job_id)
    if job is None:
        return None
    job.status = JobStatus.COMPLETED.value
    job.transcript = transcript
    job.error_message = None
    await db.commit()
    await db.refresh(job)
    return job


async def mark_job_failed(db: AsyncSession, job_id: UUID, error_message: str) -> TranscriptionJob | None:
    job = await get_job(db, job_id)
    if job is None:
        return None
    job.status = JobStatus.FAILED.value
    job.error_message = error_message
    await db.commit()
    await db.refresh(job)
    return job
