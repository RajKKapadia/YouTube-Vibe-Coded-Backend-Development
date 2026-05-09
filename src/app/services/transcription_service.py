from functools import lru_cache

from app.core.config import Settings, settings


class TranscriptionService:
    def transcribe(self, file_path: str) -> str:
        raise NotImplementedError


@lru_cache
def _load_whisper_model(model_ref: str, device: str, compute_type: str):
    from faster_whisper import WhisperModel

    return WhisperModel(model_ref, device=device, compute_type=compute_type)


class FasterWhisperTranscriptionService(TranscriptionService):
    def __init__(self, app_settings: Settings = settings) -> None:
        self.settings = app_settings

    def transcribe(self, file_path: str) -> str:
        model_ref = self.settings.whisper_model_path or self.settings.whisper_model_size
        model = _load_whisper_model(model_ref, self.settings.whisper_device, self.settings.whisper_compute_type)
        segments, _info = model.transcribe(file_path)
        return " ".join(segment.text.strip() for segment in segments if segment.text.strip())
