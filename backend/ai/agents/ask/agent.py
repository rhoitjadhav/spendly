import json
import logging
from datetime import datetime

from ai.agents.ask.constants import (
    FAILED_ANSWER,
    MAX_QUERIES_PER_EXECUTION,
    NO_DATA_ANSWER,
    OUT_OF_SCOPE_ANSWER,
    PLANNER_SYSTEM_PROMPT,
    RESPONSE_SYSTEM_PROMPT,
    RESPONSE_USER_PROMPT,
)
from ai.agents.ask.schemas import (
    IST,
    ExecutionPlan,
    ExplorerResponse,
    FormattedResponse,
)
from ai.agents.ask.utils import (
    apply_intent,
    clean_insights,
    extract_json,
    format_schema_for_prompt,
    get_database_schema,
    json_default,
    parse_charts,
)
from ai.base_agent import BaseAgent
from ai.common.schemas import (
    ChartIntent,
    ChatResponse,
    ModelQueryRequest,
    ToolCall,
)
from ai.core.constants import ModelProvider
from ai.core.llm import LLM
from ai.tools import run_sql
from langchain_core.messages import HumanMessage, SystemMessage
from sqlalchemy.ext.asyncio import AsyncSession


class AskAgent(BaseAgent):
    name = "ask"
    system_prompt = PLANNER_SYSTEM_PROMPT
    model = "deepseek/deepseek-v4-flash"
    provider = ModelProvider.OPENROUTER

    def __init__(self, session: AsyncSession):
        self._logger = logging.getLogger("uvicorn.error")
        self._llm = LLM(self.model, self.provider, temperature=0.0).get_llm_client()
        self._session = session
        self._schema: dict | None = None

    async def _load_schema(self) -> None:
        if self._schema is None:
            self._schema = await get_database_schema(self._session)

    def _build_plan_prompt(self) -> str:
        today = datetime.now(IST).date()
        return PLANNER_SYSTEM_PROMPT.format(
            SCHEMA_CONTEXT=format_schema_for_prompt(self._schema or {}),
            TODAY=today.isoformat(),
            MONTH_START=today.replace(day=1).isoformat(),
        )

    @staticmethod
    def _parse_intent(raw: object) -> ChartIntent:
        try:
            return ChartIntent(str(raw).lower())
        except ValueError:
            return ChartIntent.NONE

    async def _plan(self, question: str) -> ExecutionPlan:
        messages = [
            SystemMessage(content=self._build_plan_prompt()),
            HumanMessage(content=question),
        ]
        try:
            response = await self._llm.ainvoke(messages)
            data = json.loads(extract_json(str(response.content)))
            return ExecutionPlan(
                queries=data.get("queries", []),
                reasoning=data.get("reasoning", ""),
                out_of_scope=data.get("out_of_scope", False),
                intent=self._parse_intent(data.get("intent")),
            )
        except Exception:
            self._logger.exception("_plan() failed")
            return ExecutionPlan(queries=[], reasoning="Failed to generate plan")

    async def _execute(self, plan: ExecutionPlan) -> ExplorerResponse:
        queries = plan.queries[:MAX_QUERIES_PER_EXECUTION]
        raw_results = []
        query_errors = []

        for query in queries:
            result = await run_sql(query, self._session)
            query_errors.append(result["error"])
            if not result["error"]:
                raw_results.append(result["rows"])

        return ExplorerResponse(
            raw_results=raw_results,
            warnings=[e for e in query_errors if e],
            steps_taken=len(queries),
            executed_queries=queries,
            query_errors=query_errors,
        )

    async def _format(
        self, question: str, explorer: ExplorerResponse, intent: ChartIntent
    ) -> FormattedResponse:
        results_json = json.dumps(explorer.raw_results, indent=2, default=json_default)
        response = await self._llm.ainvoke(
            [
                {"role": "system", "content": RESPONSE_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": RESPONSE_USER_PROMPT.format(
                        results_json=results_json, question=question
                    ),
                },
            ]
        )
        raw = str(response.content).strip()

        try:
            data = json.loads(extract_json(raw))
            answer = str(data.get("answer", "")).strip()
            charts = parse_charts(data.get("charts"))
            insights = clean_insights(data.get("insights"))
        except Exception:
            self._logger.warning("_format(): JSON parse failed, falling back to raw text")
            answer, charts, insights = raw, [], []

        if not answer:
            answer, charts, insights = NO_DATA_ANSWER, [], []

        return FormattedResponse(
            answer=answer, charts=apply_intent(charts, intent), insights=insights
        )

    async def run(self, content: ModelQueryRequest) -> ChatResponse:
        question = content.query
        try:
            await self._load_schema()
            plan = await self._plan(question)

            if plan.out_of_scope:
                return ChatResponse(answer=OUT_OF_SCOPE_ANSWER)

            explorer = await self._execute(plan)
            formatted = await self._format(question, explorer, plan.intent)

            tool_calls = [
                ToolCall(name="run_sql", arguments={"query": q}, error=err)
                for q, err in zip(explorer.executed_queries, explorer.query_errors)
            ]
            return ChatResponse(
                answer=formatted.answer,
                tool_calls=tool_calls,
                charts=formatted.charts,
                insights=formatted.insights,
            )
        except Exception as _:
            self._logger.exception("AskAgent.run failed")
            return ChatResponse(answer=FAILED_ANSWER)
