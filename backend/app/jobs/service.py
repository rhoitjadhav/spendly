import uuid

from common.exceptions import JobNotFoundError
from common.schemas import UploadJobResponse
from database import get_session
from fastapi import Depends
from repositories.upload_jobs.models import UploadJob
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class JobService:
    """Business logic for upload jobs."""

    def __init__(self, session: AsyncSession = Depends(get_session)):
        self._session = session

    async def get_job(self, job_id: uuid.UUID) -> UploadJobResponse:
        result = await self._session.execute(
            select(UploadJob).where(UploadJob.id == job_id)
        )
        job = result.scalar_one_or_none()
        if not job:
            raise JobNotFoundError()
        return UploadJobResponse.model_validate(job)
