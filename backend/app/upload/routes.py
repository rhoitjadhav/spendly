import arq
from common.schemas import UploadJobResponse
from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.upload.service import UploadService, get_redis

router = APIRouter(prefix="/api/v1", tags=["Upload"])


@router.post("/upload", response_model=UploadJobResponse, status_code=201)
async def upload_pdf(
    file: UploadFile = File(...),
    source: str = Form(...),
    service: UploadService = Depends(UploadService),
    redis: arq.ArqRedis = Depends(get_redis),
) -> UploadJobResponse:
    file_bytes = await file.read()
    return await service.upload_pdf(file.filename, source, file_bytes, redis)
