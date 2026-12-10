import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from ai.planner.agent import PlannerAgent
from ai.planner.schemas import ExecutionPlan
from ai.planner.utils import format_schema_for_prompt, get_database_schema


class TestSchemaLoading:
    @pytest.mark.asyncio
    async def test_get_database_schema(self, db_session: AsyncSession):
        """get_database_schema returns dict with tables."""
        schema = await get_database_schema(db_session)
        assert isinstance(schema, dict)

    def test_format_schema_for_prompt_empty(self):
        """format_schema_for_prompt handles empty schema."""
        result = format_schema_for_prompt({})
        assert isinstance(result, str)
        assert "No schema" in result or result == ""

    def test_format_schema_for_prompt_with_tables(self):
        """format_schema_for_prompt formats schema nicely."""
        schema = {
            "transactions": {
                "columns": ["id", "date", "amount"],
                "types": {"id": "uuid", "date": "date", "amount": "numeric"},
            },
            "categories": {
                "columns": ["id", "name"],
                "types": {"id": "int", "name": "text"},
            },
        }
        result = format_schema_for_prompt(schema)
        assert "transactions" in result
        assert "id" in result
        assert "categories" in result


class TestPlannerAgent:
    @pytest.mark.asyncio
    async def test_planner_initializes(self, db_session: AsyncSession):
        """PlannerAgent initializes with session."""
        planner = PlannerAgent(db_session)
        assert planner.name == "planner"
        assert planner._session is db_session

    @pytest.mark.asyncio
    async def test_planner_generates_plan(self, db_session: AsyncSession):
        """Planner generates ExecutionPlan from question."""
        planner = PlannerAgent(db_session)
        plan = await planner.plan("How much did I spend on food?")

        assert isinstance(plan, ExecutionPlan)
        assert isinstance(plan.queries, list)
        assert isinstance(plan.reasoning, str)

    @pytest.mark.asyncio
    async def test_planner_caches_schema(self, db_session: AsyncSession):
        """Planner caches schema after first load."""
        planner = PlannerAgent(db_session)
        schema1 = await planner._load_schema()
        schema2 = await planner._load_schema()

        assert schema1 is schema2

    @pytest.mark.asyncio
    async def test_planner_handles_multiple_questions(self, db_session: AsyncSession):
        """Planner handles multiple questions sequentially."""
        planner = PlannerAgent(db_session)

        plan1 = await planner.plan("Top 5 categories?")
        plan2 = await planner.plan("Total spending this month?")

        assert isinstance(plan1, ExecutionPlan)
        assert isinstance(plan2, ExecutionPlan)
