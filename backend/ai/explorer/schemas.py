from pydantic import BaseModel, Field


class ExplorerResponse(BaseModel):
    """Results from executing plan queries."""

    raw_results: list[list[dict]] = Field(description="Results from each query in plan")
    warnings: list[str] = Field(default_factory=list, description="Errors recovered from")
    steps_taken: int = Field(description="Number of queries executed")
    executed_queries: list[str] = Field(default_factory=list, description="SQL queries that were run, in order")
    query_errors: list[str | None] = Field(default_factory=list, description="Error per query, None if successful")
