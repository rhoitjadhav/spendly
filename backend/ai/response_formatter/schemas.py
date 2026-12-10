from pydantic import BaseModel, Field


class FormattedResponse(BaseModel):
    """Final formatted markdown response."""

    answer: str = Field(description="Formatted markdown with narrative, tables, charts, insights")
