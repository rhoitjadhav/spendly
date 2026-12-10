import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from ai.explorer.agent import Explorer
from ai.explorer.schemas import ExplorerResponse
from ai.planner.schemas import ExecutionPlan


class TestExplorer:
    @pytest.mark.asyncio
    async def test_explorer_executes_plan(self, db_session: AsyncSession):
        """Explorer executes plan queries sequentially."""
        explorer = Explorer()
        plan = ExecutionPlan(
            queries=["SELECT 1 as num"],
            reasoning="Simple query",
        )

        result = await explorer.explore(plan, db_session)

        assert isinstance(result, ExplorerResponse)
        assert result.steps_taken == 1
        assert len(result.raw_results) == 1

    @pytest.mark.asyncio
    async def test_explorer_handles_multiple_queries(self, db_session: AsyncSession):
        """Explorer executes multiple queries in order."""
        explorer = Explorer()
        plan = ExecutionPlan(
            queries=["SELECT 1 as num", "SELECT 2 as num"],
            reasoning="Multiple queries",
        )

        result = await explorer.explore(plan, db_session)

        assert result.steps_taken == 2
        assert len(result.raw_results) == 2

    @pytest.mark.asyncio
    async def test_explorer_handles_query_error(self, db_session: AsyncSession):
        """Explorer logs warning on query error but continues."""
        explorer = Explorer()
        plan = ExecutionPlan(
            queries=["SELECT * FROM nonexistent_table", "SELECT 1 as num"],
            reasoning="One bad, one good",
        )

        result = await explorer.explore(plan, db_session)

        assert result.steps_taken == 2
        assert len(result.warnings) > 0
        assert "Step 1" in result.warnings[0]

    @pytest.mark.asyncio
    async def test_explorer_respects_query_limit(self, db_session: AsyncSession):
        """Explorer limits queries to MAX_QUERIES_PER_EXECUTION."""
        explorer = Explorer()
        # Create plan with more queries than limit
        queries = [f"SELECT {i} as num" for i in range(20)]
        plan = ExecutionPlan(
            queries=queries,
            reasoning="Many queries",
        )

        result = await explorer.explore(plan, db_session)

        # Should stop at MAX_QUERIES_PER_EXECUTION (10)
        assert result.steps_taken <= 10

    @pytest.mark.asyncio
    async def test_explorer_returns_expected_structure(self, db_session: AsyncSession):
        """Explorer returns properly structured response."""
        explorer = Explorer()
        plan = ExecutionPlan(
            queries=["SELECT 1 as num"],
            reasoning="Test",
        )

        result = await explorer.explore(plan, db_session)

        assert isinstance(result.raw_results, list)
        assert isinstance(result.warnings, list)
        assert isinstance(result.steps_taken, int)
