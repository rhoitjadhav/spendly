from dataclasses import dataclass
from datetime import date, timedelta, timezone
from enum import StrEnum

from pydantic import BaseModel, Field

from ai.common.schemas import ChartData, ChartIntent

IST = timezone(timedelta(hours=5, minutes=30), name="IST")


class ExecutionPlan(BaseModel):
    queries: list[str] = Field(description="SQL queries to execute, ordered")
    reasoning: str = Field(description="Why this plan answers the question")
    out_of_scope: bool = Field(default=False)
    intent: ChartIntent = Field(default=ChartIntent.NONE)


class ExplorerResponse(BaseModel):
    raw_results: list[list[dict]] = Field(description="Results from each query")
    warnings: list[str] = Field(default_factory=list)
    steps_taken: int
    executed_queries: list[str] = Field(default_factory=list)
    query_errors: list[str | None] = Field(default_factory=list)


class FormattedResponse(BaseModel):
    answer: str
    insights: list[str] = Field(default_factory=list)
    charts: list[ChartData] = Field(default_factory=list)


@dataclass(frozen=True, slots=True)
class DateContext:
    today: date
    month_start: date
    prev_month_start: date
    prev_month_end: date


class ActionEnum(StrEnum):
    ACCEPT = "ACCEPT"
    REJECT = "REJECT"
    CLARIFY = "CLARIFY"


class CategoryEnum(StrEnum):
    SPENDING = "spending"
    CATEGORY = "category"
    MERCHANT = "merchant"
    APP = "app"
    PATTERN = "pattern"
    COMPARISON = "comparison"
    SECURITY = "security"
    OUT_OF_SCOPE = "out-of-scope"
    AMBIGUOUS = "ambiguous"
