from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import auth_and_rate_limit
from app.db.session import get_db
from app.models.api_key import ApiKey
from app.schemas.jobs import JobStatusResponse
from app.services.job_service import get_job_for_api_key

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("/{job_id}/status", response_model=JobStatusResponse)
async def get_job_status(
    job_id: UUID,
    api_key: ApiKey = Depends(auth_and_rate_limit),
    db: AsyncSession = Depends(get_db),
) -> JobStatusResponse:
    job = await get_job_for_api_key(db=db, job_id=job_id, api_key_id=api_key.id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return JobStatusResponse.model_validate(job)
