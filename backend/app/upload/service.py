import uuid

import arq
import arq.connections
from common.exceptions import InvalidFileTypeError, InvalidSourceError
from common.schemas import UploadJobResponse
from config import REDIS_URL
from database import get_session
from fastapi import Depends
from repositories.upload_jobs.constants import JobStatus
from repositories.upload_jobs.models import UploadJob
from sqlalchemy.ext.asyncio import AsyncSession

from app.upload.constants import VALID_SOURCES


async def get_redis() -> arq.ArqRedis:
    return await arq.create_pool(
        arq.connections.RedisSettings.from_dsn(REDIS_URL)
    )


class UploadService:
    """Business logic for statement uploads."""

    def __init__(self, session: AsyncSession = Depends(get_session)):
        self._session = session

    async def upload_pdf(
        self, file_name: str | None, source: str, file_bytes: bytes, redis: arq.ArqRedis
    ) -> UploadJobResponse:
        if source not in VALID_SOURCES:
            raise InvalidSourceError(VALID_SOURCES)
        if not file_name or not file_name.lower().endswith(".pdf"):
            raise InvalidFileTypeError()

        job = UploadJob(
            id=uuid.uuid4(),
            filename=file_name,
            source=source,
            status=JobStatus.PENDING,
        )
        self._session.add(job)
        await self._session.commit()
        await self._session.refresh(job)

        await redis.enqueue_job("process_pdf", str(job.id), file_bytes)

        return UploadJobResponse.model_validate(job)
