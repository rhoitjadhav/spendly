import json
import logging
from datetime import datetime

log = logging.getLogger(__name__)

from ai.base_agent import BaseAgent
from ai.common.schemas import ChartIntent, ChatResponse, ModelQueryRequest, ToolCall
from ai.core.constants import ModelProvider
from ai.core.llm import LLM
from ai.explorer.agent import Explorer
from ai.planner.constants import PLANNER_SYSTEM_PROMPT
from ai.planner.schemas import IST, ExecutionPlan
from ai.planner.utils import format_schema_for_prompt, get_database_schema
from ai.response_formatter.agent import ResponseFormatter
from langchain_core.messages import HumanMessage, SystemMessage
from sqlalchemy.ext.asyncio import AsyncSession


class PlannerAgent(BaseAgent):
    name = "planner"
    system_prompt = PLANNER_SYSTEM_PROMPT
    model = "openai/gpt-oss-120b"
    provider = ModelProvider.GROQ

    def __init__(self, session: AsyncSession):
        self._llm_client = LLM(
            self.model, self.provider, temperature=0.0
        ).get_llm_client()
        self._session = session
        self._schema: dict | None = None

    async def _load_schema(self) -> dict:
        """Load schema once, cache it."""
        if self._schema is not None:
            return self._schema
        self._schema = await get_database_schema(self._session)
        return self._schema

    def _format_prompt(self) -> str:
        """Format system prompt with schema and date context."""
        today = datetime.now(IST).date()
        month_start = today.replace(day=1)

        schema = self._schema or {}
        schema_text = format_schema_for_prompt(schema)

        return self.system_prompt.format(
            SCHEMA_CONTEXT=schema_text,
            TODAY=today.isoformat(),
            MONTH_START=month_start.isoformat(),
        )

    @staticmethod
    def _parse_intent(raw: object) -> ChartIntent:
        """Map the model's intent string to the enum; unknown values mean no chart."""
        try:
            return ChartIntent(str(raw).lower())
        except ValueError:
            return ChartIntent.NONE

    async def plan(self, question: str) -> ExecutionPlan:
        """Generate execution plan from user question."""
        await self._load_schema()

        system_msg = self._format_prompt()
        messages = [
            SystemMessage(content=system_msg),
            HumanMessage(content=question),
        ]

        try:
            response = await self._llm_client.ainvoke(messages)
            content = str(response.content)

            # Parse JSON response
            # Try to extract JSON from markdown code blocks first
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()
            elif "```" in content:
                json_start = content.find("```") + 3
                json_end = content.find("```", json_start)
                content = content[json_start:json_end].strip()

            data = json.loads(content)
            return ExecutionPlan(
                queries=data.get("queries", []),
                reasoning=data.get("reasoning", ""),
                out_of_scope=data.get("out_of_scope", False),
                intent=self._parse_intent(data.get("intent")),
            )

        except Exception as exc:
            log.exception("plan() failed: %s", exc)
            return ExecutionPlan(queries=[], reasoning="Failed to generate plan")

    async def run(self, payload: ModelQueryRequest) -> ChatResponse:
        """Execute full 3-agent pipeline: plan → explore → format."""
        question = payload.query

        try:
            # Step 1: Planner - generate execution plan
            plan = await self.plan(question)

            if plan.out_of_scope:
                return ChatResponse(
                    answer="I can only help with your transactions, spending and lendings. Try asking something like 'How much did I spend on food last month?'",
                    tool_calls=[],
                )

            # Step 2: Explorer - execute queries
            explorer = Explorer()
            explorer_response = await explorer.explore(plan, self._session)

            # Step 3: ResponseFormatter - generate narrative
            formatter = ResponseFormatter(self._llm_client)
            formatted = await formatter.format(question, explorer_response, plan.intent)

            tool_calls = [
                ToolCall(
                    name="run_sql",
                    arguments={"query": q},
                    error=err,
                )
                for q, err in zip(
                    explorer_response.executed_queries,
                    explorer_response.query_errors,
                )
            ]

            return ChatResponse(
                answer=formatted.answer,
                tool_calls=tool_calls,
                charts=formatted.charts,
                insights=formatted.insights,
            )

        except Exception as exc:
            log.exception("PlannerAgent.run failed: %s", exc)
            return ChatResponse(answer="Failed to process query", tool_calls=[])
