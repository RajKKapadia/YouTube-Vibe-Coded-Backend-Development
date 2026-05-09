import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


def _get_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    return int(value)


def _get_csv(name: str, default: str) -> set[str]:
    value = os.getenv(name, default)
    return {item.strip() for item in value.split(",") if item.strip()}


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Speech-to-Text API")
    app_version: str = os.getenv("APP_VERSION", "0.1.0")
    environment: str = os.getenv("ENVIRONMENT", "local")

    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/stt",
    )
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    queue_name: str = os.getenv("RQ_QUEUE_NAME", "transcription")

    minio_endpoint: str = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    minio_access_key: str = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
    minio_secret_key: str = os.getenv("MINIO_SECRET_KEY", "minioadmin")
    minio_bucket: str = os.getenv("MINIO_BUCKET", "audio-uploads")
    minio_secure: bool = _get_bool("MINIO_SECURE", False)

    max_upload_bytes: int = _get_int("MAX_UPLOAD_BYTES", 25 * 1024 * 1024)
    allowed_audio_content_types: set[str] = None  # type: ignore[assignment]
    allowed_audio_extensions: set[str] = None  # type: ignore[assignment]

    default_requests_per_minute: int = _get_int("DEFAULT_REQUESTS_PER_MINUTE", 10)

    whisper_model_size: str = os.getenv("WHISPER_MODEL_SIZE", "base")
    whisper_model_path: str | None = os.getenv("WHISPER_MODEL_PATH")
    whisper_device: str = os.getenv("WHISPER_DEVICE", "cpu")
    whisper_compute_type: str = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
    worker_temp_dir: str = os.getenv("WORKER_TEMP_DIR", "/tmp/stt-worker")
    worker_transcription_attempts: int = _get_int("WORKER_TRANSCRIPTION_ATTEMPTS", 3)
    worker_retry_delay_seconds: int = _get_int("WORKER_RETRY_DELAY_SECONDS", 5)
    worker_job_timeout_seconds: int = _get_int("WORKER_JOB_TIMEOUT_SECONDS", 3600)

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "allowed_audio_content_types",
            _get_csv(
                "ALLOWED_AUDIO_CONTENT_TYPES",
                "audio/mpeg,audio/mp3,audio/wav,audio/x-wav,audio/mp4,audio/x-m4a,audio/webm,audio/ogg, audio/wave",
            ),
        )
        object.__setattr__(
            self,
            "allowed_audio_extensions",
            _get_csv("ALLOWED_AUDIO_EXTENSIONS", ".mp3,.wav,.m4a,.mp4,.webm,.ogg"),
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
