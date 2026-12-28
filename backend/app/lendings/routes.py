import uuid

from fastapi import APIRouter, Depends, Query

from app.lendings.schemas import LendingCreate, LendingResponse, LendingUpdate
from app.lendings.service import LendingService

router = APIRouter(prefix="/api/v1/lendings", tags=["Lendings"])


@router.get("", response_model=list[LendingResponse])
async def list_lendings(
    status: str | None = Query(None),
    service: LendingService = Depends(LendingService),
) -> list[LendingResponse]:
    return await service.list_lendings(status)


@router.post("", response_model=LendingResponse, status_code=201)
async def create_lending(
    payload: LendingCreate,
    service: LendingService = Depends(LendingService),
) -> LendingResponse:
    return await service.create_lending(payload)


@router.patch("/{lending_id}", response_model=LendingResponse)
async def update_lending(
    lending_id: uuid.UUID,
    payload: LendingUpdate,
    service: LendingService = Depends(LendingService),
) -> LendingResponse:
    return await service.update_lending(lending_id, payload)


@router.delete("/{lending_id}", status_code=204)
async def delete_lending(
    lending_id: uuid.UUID,
    service: LendingService = Depends(LendingService),
) -> None:
    await service.delete_lending(lending_id)
