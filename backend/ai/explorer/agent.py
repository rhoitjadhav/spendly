from sqlalchemy.ext.asyncio import AsyncSession

from ai.base_agent import BaseAgent
from ai.explorer.constants import MAX_QUERIES_PER_EXECUTION
from ai.explorer.schemas import ExplorerResponse
from ai.planner.schemas import ExecutionPlan
from ai.tools.run_sql import run_sql


class Explorer(BaseAgent):
    """Dumb sequential executor of planned queries."""

    name = "explorer"
    system_prompt = ""

    def __init__(self):
        pass

    async def explore(self, plan: ExecutionPlan, session: AsyncSession) -> ExplorerResponse:
        """Execute plan queries sequentially, collect results.

        Args:
            plan: ExecutionPlan with queries to execute
            session: AsyncSession for database access

        Returns:
            ExplorerResponse with results, warnings, step count
        """
        raw_results = []
        warnings = []
        steps_taken = 0

        # Limit queries to prevent abuse
        queries = plan.queries[: MAX_QUERIES_PER_EXECUTION]

        for step in queries:
            steps_taken += 1

            try:
                result = await run_sql(step, session)

                if result.get("error"):
                    warnings.append(f"Step {steps_taken}: {result['error']}")
                else:
                    raw_results.append(result.get("rows", []))

            except Exception as e:
                warnings.append(f"Step {steps_taken}: Execution failed: {str(e)}")

        return ExplorerResponse(
            raw_results=raw_results,
            warnings=warnings,
            steps_taken=steps_taken,
        )
