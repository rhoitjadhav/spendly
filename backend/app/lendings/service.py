import uuid
from decimal import Decimal

from common.exceptions import LendingNotFoundError
from database import get_session
from fastapi import Depends
from repositories.lendings.constants import LendingStatus
from repositories.lendings.models import Lending
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.lendings.schemas import LendingCreate, LendingResponse, LendingUpdate


def _compute_status(amount: Decimal, amount_repaid: Decimal) -> LendingStatus:
    if amount_repaid <= 0:
        return LendingStatus.OUTSTANDING
    if amount_repaid >= amount:
        return LendingStatus.SETTLED
    return LendingStatus.PARTIAL


class LendingService:
    """Business logic for lendings."""

    def __init__(self, session: AsyncSession = Depends(get_session)):
        self._session = session

    async def list_lendings(self, status: str | None) -> list[LendingResponse]:
        q = select(Lending).order_by(Lending.date.desc())
        if status:
            q = q.where(Lending.status == status)
        result = await self._session.execute(q)
        return [LendingResponse.model_validate(r) for r in result.scalars().all()]

    async def create_lending(self, payload: LendingCreate) -> LendingResponse:
        lending = Lending(
            person_name=payload.person_name,
            amount=payload.amount,
            amount_repaid=Decimal(0),
            date=payload.date,
            note=payload.note,
            status=LendingStatus.OUTSTANDING,
            linked_transaction_id=payload.linked_transaction_id,
        )
        self._session.add(lending)
        await self._session.commit()
        await self._session.refresh(lending)
        return LendingResponse.model_validate(lending)

    async def update_lending(
        self, lending_id: uuid.UUID, payload: LendingUpdate
    ) -> LendingResponse:
        result = await self._session.execute(
            select(Lending).where(Lending.id == lending_id)
        )
        lending = result.scalar_one_or_none()
        if not lending:
            raise LendingNotFoundError()
        if payload.person_name is not None:
            lending.person_name = payload.person_name
        if payload.amount is not None:
            lending.amount = payload.amount
        if payload.date is not None:
            lending.date = payload.date
        if payload.note is not None:
            lending.note = payload.note
        if payload.amount_repaid is not None:
            lending.amount_repaid = min(payload.amount_repaid, lending.amount)
        if payload.status is not None:
            lending.status = payload.status
        else:
            lending.status = _compute_status(lending.amount, lending.amount_repaid)
        await self._session.commit()
        await self._session.refresh(lending)
        return LendingResponse.model_validate(lending)

    async def delete_lending(self, lending_id: uuid.UUID) -> None:
        result = await self._session.execute(
            select(Lending).where(Lending.id == lending_id)
        )
        lending = result.scalar_one_or_none()
        if not lending:
            raise LendingNotFoundError()
        await self._session.delete(lending)
        await self._session.commit()
