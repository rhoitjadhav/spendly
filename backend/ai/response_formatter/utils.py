"""Utilities for response formatting."""

from ai.common.schemas import ChartData, ChartIntent
from ai.response_formatter.constants import (
    DONUT_FALLBACK_TYPE,
    DONUT_MAX_SLICES,
    DONUT_MIN_SLICES,
    INTENT_CHART_TYPE,
)


def _validate_markdown_structure(text: str) -> bool:
    """Verify the response has usable content."""
    return bool(text.strip())


def apply_intent(charts: list[ChartData], intent: ChartIntent) -> list[ChartData]:
    """Set each chart's type from the question intent, overriding the model's choice."""
    chart_type = INTENT_CHART_TYPE.get(intent)
    if chart_type is None:
        return charts if intent is not ChartIntent.NONE else []
    result = []
    for c in charts:
        t = chart_type
        if t == "donut" and not DONUT_MIN_SLICES <= len(c.labels) <= DONUT_MAX_SLICES:
            t = DONUT_FALLBACK_TYPE
        result.append(c.model_copy(update={"type": t}))
    return result
