import csv
import io
import uuid

import arq
import arq.connections
from common.exceptions import (
    InvalidFileTypeError,
    InvalidSourceError,
    JobNotFoundError,
)
from common.schemas import UploadJobResponse
from config import REDIS_URL
from database import get_session
from fastapi import Depends
from repositories.transactions.models import Transaction
from repositories.upload_jobs.constants import JobStatus
from repositories.upload_jobs.models import UploadJob
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.documents.constants import CSV_FIELDNAMES, VALID_SOURCES


async def get_redis() -> arq.ArqRedis:
    return await arq.create_pool(
        arq.connections.RedisSettings.from_dsn(REDIS_URL)
    )


class DocumentService:
    """Business logic for document management: upload, processing status, export."""

    def __init__(self, session: AsyncSession = Depends(get_session)):
        self._session = session

    async def upload(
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

    async def get_job(self, job_id: uuid.UUID) -> UploadJobResponse:
        result = await self._session.execute(
            select(UploadJob).where(UploadJob.id == job_id)
        )
        job = result.scalar_one_or_none()
        if not job:
            raise JobNotFoundError()
        return UploadJobResponse.model_validate(job)

    async def export_csv(self, filters: list) -> str:
        result = await self._session.execute(
            select(Transaction).where(*filters).order_by(Transaction.date.desc())
        )
        transactions = result.scalars().all()

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for txn in transactions:
            writer.writerow(
                {
                    "Date": txn.date.isoformat(),
                    "Description": txn.description,
                    "Merchant": txn.merchant,
                    "Amount": str(txn.amount),
                    "Category": txn.category,
                    "Account": txn.account,
                    "Note": txn.note or "",
                    "Source": txn.source,
                }
            )
        return output.getvalue()
