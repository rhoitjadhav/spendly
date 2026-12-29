import uuid
from datetime import date

from fastapi import APIRouter, Depends, Query

from app.transactions.schemas import (
    BulkDeleteRequest,
    TransactionCreate,
    TransactionListResponse,
    TransactionResponse,
    TransactionUpdate,
)
from app.transactions.service import TransactionService

router = APIRouter(prefix="/api/v1", tags=["Transactions"])


@router.get("/transactions", response_model=TransactionListResponse)
async def list_transactions(
    category: str | None = Query(None),
    start: date | None = Query(None),
    end: date | None = Query(None),
    search: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    service: TransactionService = Depends(TransactionService),
) -> TransactionListResponse:
    return await service.list_transactions(
        category=category, start=start, end=end, search=search, limit=limit, offset=offset
    )


@router.post("/transactions", response_model=TransactionResponse, status_code=201)
async def create_transaction(
    payload: TransactionCreate,
    service: TransactionService = Depends(TransactionService),
) -> TransactionResponse:
    return await service.create_transaction(payload)


@router.patch("/transactions/{txn_id}", response_model=TransactionResponse)
async def update_transaction(
    txn_id: uuid.UUID,
    payload: TransactionUpdate,
    service: TransactionService = Depends(TransactionService),
) -> TransactionResponse:
    return await service.update_transaction(txn_id, payload)


@router.delete("/transactions/{txn_id}", status_code=204)
async def delete_transaction(
    txn_id: uuid.UUID,
    service: TransactionService = Depends(TransactionService),
) -> None:
    await service.delete_transaction(txn_id)


@router.post("/transactions/bulk-delete")
async def bulk_delete_transactions(
    payload: BulkDeleteRequest,
    service: TransactionService = Depends(TransactionService),
) -> dict:
    return await service.bulk_delete_transactions(payload)


@router.post("/transactions/recategorize")
async def recategorize_transactions(
    only_uncategorized: bool = False,
    service: TransactionService = Depends(TransactionService),
) -> dict:
    return await service.recategorize_transactions(only_uncategorized)
