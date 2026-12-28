import uuid

from common.schemas import UploadJobResponse
from fastapi import APIRouter, Depends

from app.jobs.service import JobService

router = APIRouter(prefix="/api/v1", tags=["Jobs"])


@router.get("/jobs/{job_id}", response_model=UploadJobResponse)
async def get_job(
    job_id: uuid.UUID,
    service: JobService = Depends(JobService),
) -> UploadJobResponse:
    return await service.get_job(job_id)
