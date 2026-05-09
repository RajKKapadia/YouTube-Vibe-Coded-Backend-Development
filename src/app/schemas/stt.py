from uuid import UUID

from pydantic import BaseModel


class CreateSttJobResponse(BaseModel):
    job_id: UUID
    status: str
