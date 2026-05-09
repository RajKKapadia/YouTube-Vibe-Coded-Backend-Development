from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class JobStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    job_id: UUID = Field(validation_alias="id")
    status: str
    transcript: str | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime
