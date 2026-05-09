# Production-Style FastAPI Speech-to-Text Backend

This project implements a small speech-to-text API with production-style backend boundaries:

- FastAPI handles request validation and job creation.
- Postgres stores API keys, job status, transcripts, and errors.
- Redis + RQ queues transcription work.
- MinIO stores uploaded audio files.
- A separate worker runs `faster-whisper`.

## Run Locally

Copy environment defaults:

```bash
cp .env.example .env
```

Start infrastructure and app containers:

```bash
docker compose up --build
```

Run migrations:

```bash
docker compose exec api alembic upgrade head
```

Create a development API key:

```bash
docker compose exec api python -m app.cli --name local-dev --requests-per-minute 10
```

Keep the printed `API key` value. The raw key is only shown once.

## API

Health check:

```bash
curl http://localhost:8000/health
```

Create a transcription job:

```bash
curl -X POST http://localhost:8000/stt \
  -H "X-API-Key: YOUR_API_KEY" \
  -F "file=@sample.wav;type=audio/wav"
```

Check job status:

```bash
curl http://localhost:8000/jobs/YOUR_JOB_ID/status \
  -H "X-API-Key: YOUR_API_KEY"
```

## Local Development Without Docker

Use `PYTHONPATH=src` so the `app` package resolves:

```bash
PYTHONPATH=src uv run uvicorn app.main:app --reload
```

Run tests:

```bash
PYTHONPATH=src uv run pytest
```

## Whisper Model Configuration

The worker uses `faster-whisper`. By default it loads the `base` model on CPU:

```env
WHISPER_MODEL_SIZE=base
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

For production, mount a model directory and point the worker to it:

```env
WHISPER_MODEL_PATH=/models/whisper-large-v3
```

## Main Files

- `src/app/api/routes/stt.py` validates uploads, stores audio, creates jobs, and enqueues work.
- `src/app/api/routes/jobs.py` returns job status and transcript/error data.
- `src/app/workers/transcription_worker.py` downloads audio and runs local Whisper.
- `migrations/versions/20260509_0001_create_core_tables.py` creates the API key and transcription job tables.
