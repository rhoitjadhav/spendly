import uuid
from datetime import date

from common.ai_client import AIClient
from common.exceptions import TransactionNotFoundError
from common.utils import build_filters, extract_merchant
from config import AI_SERVICE_TIMEOUT, AI_SERVICE_URL
from database import get_session
from fastapi import Depends
from repositories.transactions.models import Transaction
from sqlalchemy import delete as sql_delete
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.transactions.constants import DEFAULT_CATEGORY, MANUAL_SOURCE
from app.transactions.schemas import (
    BulkDeleteRequest,
    TransactionCreate,
    TransactionListResponse,
    TransactionResponse,
    TransactionUpdate,
)


class TransactionService:
    """Business logic for transactions."""

    def __init__(self, session: AsyncSession = Depends(get_session)):
        self._session = session
        self._ai_client = AIClient(AI_SERVICE_URL, AI_SERVICE_TIMEOUT)

    async def list_transactions(
        self,
        *,
        category: str | None,
        start: date | None,
        end: date | None,
        search: str | None,
        limit: int,
        offset: int,
    ) -> TransactionListResponse:
        filters = build_filters(Transaction, category, start, end, search)

        agg_result = await self._session.execute(
            select(func.count(Transaction.id), func.sum(Transaction.amount)).where(*filters)
        )
        total, total_amount = agg_result.one()

        result = await self._session.execute(
            select(Transaction)
            .where(*filters)
            .order_by(Transaction.date.desc())
            .limit(limit)
            .offset(offset)
        )
        items = result.scalars().all()

        return TransactionListResponse(
            items=[TransactionResponse.model_validate(t) for t in items],
            total=total,
            total_amount=float(total_amount or 0),
        )

    async def create_transaction(self, payload: TransactionCreate) -> TransactionResponse:
        category = payload.category
        if not category:
            results = await self._ai_client.categorize_batch(
                [(payload.description, payload.note)]
            )
            category = results[0]

        txn = Transaction(
            source=MANUAL_SOURCE,
            date=payload.date,
            description=payload.description,
            merchant=extract_merchant(payload.description),
            amount=abs(payload.amount),
            category=category,
            account=payload.account,
            note=payload.note,
        )
        self._session.add(txn)
        await self._session.commit()
        await self._session.refresh(txn)
        return TransactionResponse.model_validate(txn)

    async def update_transaction(
        self, txn_id: uuid.UUID, payload: TransactionUpdate
    ) -> TransactionResponse:
        result = await self._session.execute(
            select(Transaction).where(Transaction.id == txn_id)
        )
        txn = result.scalar_one_or_none()
        if not txn:
            raise TransactionNotFoundError()
        if payload.category is not None:
            txn.category = payload.category
        if payload.note is not None:
            txn.note = payload.note
        await self._session.commit()
        await self._session.refresh(txn)
        return TransactionResponse.model_validate(txn)

    async def delete_transaction(self, txn_id: uuid.UUID) -> None:
        result = await self._session.execute(
            select(Transaction).where(Transaction.id == txn_id)
        )
        txn = result.scalar_one_or_none()
        if not txn:
            raise TransactionNotFoundError()
        await self._session.delete(txn)
        await self._session.commit()

    async def bulk_delete_transactions(self, payload: BulkDeleteRequest) -> dict:
        result = await self._session.execute(
            sql_delete(Transaction).where(Transaction.id.in_(payload.ids))
        )
        await self._session.commit()
        return {"deleted": result.rowcount}

    async def recategorize_transactions(self, only_uncategorized: bool) -> dict:
        query = select(Transaction.id, Transaction.description, Transaction.note)
        if only_uncategorized:
            query = query.where(
                (Transaction.category.is_(None))
                | (Transaction.category == DEFAULT_CATEGORY)
            )
        result = await self._session.execute(query)
        rows = result.all()

        categories = await self._ai_client.categorize_batch(
            [(r.description, r.note) for r in rows]
        )
        for row, cat in zip(rows, categories):
            await self._session.execute(
                update(Transaction).where(Transaction.id == row.id).values(category=cat)
            )
        await self._session.commit()

        return {"updated": len(rows)}
