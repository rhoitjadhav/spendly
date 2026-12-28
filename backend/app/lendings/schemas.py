import uuid
from datetime import date as Date
from datetime import datetime
from decimal import Decimal

from common.schemas import BaseSchema
from pydantic import BaseModel, model_validator


class LendingCreate(BaseModel):
    person_name: str
    amount: Decimal
    date: Date
    note: str | None = None
    linked_transaction_id: uuid.UUID | None = None


class LendingUpdate(BaseModel):
    person_name: str | None = None
    amount: Decimal | None = None
    amount_repaid: Decimal | None = None
    date: Date | None = None
    status: str | None = None
    note: str | None = None


class LendingResponse(BaseSchema):
    id: uuid.UUID
    person_name: str
    amount: Decimal
    amount_repaid: Decimal
    amount_outstanding: Decimal = Decimal(0)
    date: Date
    note: str | None
    status: str
    linked_transaction_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="after")
    def compute_outstanding(self) -> "LendingResponse":
        self.amount_outstanding = self.amount - self.amount_repaid
        return self
