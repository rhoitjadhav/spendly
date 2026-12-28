import uuid
from datetime import date

import arq
from common.dependencies import get_redis
from common.schemas import UploadJobResponse
from common.utils import build_filters
from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import StreamingResponse
from repositories.transactions.models import Transaction

from app.documents.constants import CSV_FILENAME
from app.documents.service import DocumentService

router = APIRouter(prefix="/api/v1/documents", tags=["Documents"])


@router.post("", response_model=UploadJobResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    source: str = Form(...),
    service: DocumentService = Depends(DocumentService),
    redis: arq.ArqRedis = Depends(get_redis),
) -> UploadJobResponse:
    file_bytes = await file.read()
    return await service.upload(file.filename, source, file_bytes, redis)


@router.get("/export")
async def export_csv(
    category: str | None = None,
    start: date | None = None,
    end: date | None = None,
    search: str | None = None,
    service: DocumentService = Depends(DocumentService),
) -> StreamingResponse:
    filters = build_filters(Transaction, category, start, end, search)
    csv_data = await service.export_csv(filters)
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={CSV_FILENAME}"},
    )


@router.get("/{job_id}", response_model=UploadJobResponse)
async def get_job(
    job_id: uuid.UUID,
    service: DocumentService = Depends(DocumentService),
) -> UploadJobResponse:
    return await service.get_job(job_id)
