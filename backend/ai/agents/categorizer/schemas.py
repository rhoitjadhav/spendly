from pydantic import BaseModel


class TransactionItem(BaseModel):
    description: str
    note: str | None = None


class CategorizeBatchInput(BaseModel):
    transactions: list[TransactionItem]


class CategorizeBatchOutput(BaseModel):
    categories: list[str]
