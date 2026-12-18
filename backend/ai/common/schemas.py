from enum import StrEnum

from pydantic import BaseModel


class ChartIntent(StrEnum):
    """What the question asks for; selects the chart type in code."""

    BREAKDOWN = "breakdown"  # share / composition of a total
    TOP_N = "top_n"  # ranking
    COMPARE = "compare"  # a few periods or groups side by side
    TREND = "trend"  # change over many periods
    NONE = "none"  # no chart suits the question


class ModelQueryRequest(BaseModel):
    query: str


class ToolCall(BaseModel):
    name: str
    arguments: dict
    error: str | None = None


class ChartData(BaseModel):
    type: str  # "bar" | "column" | "line" | "area" | "donut"
    title: str
    labels: list[str]
    values: list[float]
    unit: str = "₹"


class ChatResponse(BaseModel):
    answer: str
    tool_calls: list[ToolCall] = []
    charts: list[ChartData] = []
    insights: list[str] = []
