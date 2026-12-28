import csv
import io
from datetime import date

from common.utils import build_filters
from database import get_session
from fastapi import Depends
from repositories.transactions.models import Transaction
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.export.constants import CSV_FIELDNAMES


class ExportService:
    """Business logic for exporting transactions."""

    def __init__(self, session: AsyncSession = Depends(get_session)):
        self._session = session

    async def export_csv(
        self,
        *,
        category: str | None,
        start: date | None,
        end: date | None,
        search: str | None,
    ) -> str:
        filters = build_filters(Transaction, category, start, end, search)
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
