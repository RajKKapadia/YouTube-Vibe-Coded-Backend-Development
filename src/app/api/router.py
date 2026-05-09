from fastapi import APIRouter

from app.api.routes import health, jobs, stt

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(stt.router)
api_router.include_router(jobs.router)
