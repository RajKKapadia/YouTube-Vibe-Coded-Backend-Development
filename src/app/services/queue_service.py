from functools import lru_cache
from uuid import UUID

from redis import Redis
from rq import Queue

from app.core.config import settings

WORKER_FUNCTION_PATH = "app.workers.transcription_worker.process_transcription_job"


@lru_cache
def get_sync_redis() -> Redis:
    return Redis.from_url(settings.redis_url)


@lru_cache
def get_job_queue() -> Queue:
    return Queue(settings.queue_name, connection=get_sync_redis())


def enqueue_transcription_job(queue: Queue, job_id: UUID) -> None:
    queue.enqueue(
        WORKER_FUNCTION_PATH,
        str(job_id),
        job_timeout=settings.worker_job_timeout_seconds,
    )
