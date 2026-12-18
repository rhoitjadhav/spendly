from pydantic import BaseModel, Field

from ai.common.schemas import ChartData


class FormattedResponse(BaseModel):
    """Final formatted markdown response with optional charts."""

    answer: str = Field(description="Formatted markdown with narrative and tables")
    charts: list[ChartData] = Field(
        default=[],
        description="Structured chart data for frontend rendering. Use 'bar' for rankings/comparisons (horizontal), 'column' for time series (vertical), 'line' or 'area' for trends, 'donut' for composition/breakdown.",
    )
