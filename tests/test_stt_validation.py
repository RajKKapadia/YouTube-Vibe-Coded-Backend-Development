from io import BytesIO
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api.routes.stt import validate_audio_upload
from app.core.config import Settings


@pytest.mark.asyncio
async def test_validate_audio_upload_accepts_supported_audio() -> None:
    settings = Settings(max_upload_bytes=10)
    file = SimpleNamespace(filename="sample.wav", content_type="audio/wav", size=None, file=BytesIO(b"abc"))

    file_size = await validate_audio_upload(file, settings)

    assert file_size == 3


@pytest.mark.asyncio
async def test_validate_audio_upload_rejects_bad_extension() -> None:
    settings = Settings(max_upload_bytes=10)
    file = SimpleNamespace(filename="sample.txt", content_type="audio/wav", size=None, file=BytesIO(b"abc"))

    with pytest.raises(HTTPException) as exc_info:
        await validate_audio_upload(file, settings)

    assert exc_info.value.status_code == 400


@pytest.mark.asyncio
async def test_validate_audio_upload_rejects_large_file() -> None:
    settings = Settings(max_upload_bytes=2)
    file = SimpleNamespace(filename="sample.wav", content_type="audio/wav", size=3, file=BytesIO(b"abc"))

    with pytest.raises(HTTPException) as exc_info:
        await validate_audio_upload(file, settings)

    assert exc_info.value.status_code == 413
