from ai.agents.categorizer.constants import CATEGORIES
from pydantic import BaseModel, Field


class TransactionItem(BaseModel):
    description: str
    note: str | None = None


class CategorizeBatchInput(BaseModel):
    transactions: list[TransactionItem]


class CategorizeBatchOutput(BaseModel):
    categories: list[str]


class CategoryResult(BaseModel):
    """One transaction's category; the enum constrains the model's output."""

    category: str = Field(json_schema_extra={"enum": CATEGORIES})
