"""Schemas shared across modules."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UploadJobResponse(BaseSchema):
    """Upload-job response, shared by the upload and jobs modules."""

    id: uuid.UUID
    filename: str
    source: str
    status: str
    error: str | None
    total_parsed: int | None
    total_saved: int | None
    total_skipped: int | None
    created_at: datetime
