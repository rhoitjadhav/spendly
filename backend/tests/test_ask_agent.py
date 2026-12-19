"""Tests for AskAgent (plan -> execute -> format) and its helpers."""

import json
from datetime import date, datetime
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from ai.agents.ask.agent import AskAgent
from ai.agents.ask.constants import (
    FAILED_ANSWER,
    INSIGHTS_MAX,
    MAX_QUERIES_PER_EXECUTION,
    NO_DATA_ANSWER,
    OUT_OF_SCOPE_ANSWER,
)
from ai.agents.ask.schemas import ExecutionPlan, ExplorerResponse
from ai.agents.ask.utils import (
    apply_intent,
    clean_insights,
    extract_json,
    format_schema_for_prompt,
    get_database_schema,
    json_default,
    parse_charts,
)
from ai.common.schemas import ChartData, ChartIntent, ModelQueryRequest


class FakeLLM:
    """Returns scripted replies in order, one per ainvoke call."""

    def __init__(self, *replies: str):
        self._replies = list(replies)
        self.calls = 0

    async def ainvoke(self, _messages):
        self.calls += 1
        return SimpleNamespace(content=self._replies.pop(0))


def make_agent(monkeypatch, *replies: str, session=None) -> tuple[AskAgent, FakeLLM]:
    llm = FakeLLM(*replies)
    monkeypatch.setattr(
        "ai.agents.ask.agent.LLM",
        lambda *a, **k: SimpleNamespace(get_llm_client=lambda: llm),
    )

    async def no_schema(_session):
        return {}

    monkeypatch.setattr("ai.agents.ask.agent.get_database_schema", no_schema)
    return AskAgent(session if session is not None else object()), llm


def patch_run_sql(monkeypatch, results: list[dict]) -> list[str]:
    """Replace run_sql with scripted results; returns the list of queries it received."""
    seen: list[str] = []
    queue = list(results)

    async def fake(query, _session):
        seen.append(query)
        return queue.pop(0)

    monkeypatch.setattr("ai.agents.ask.agent.run_sql", fake)
    return seen


def ok(rows: list[dict]) -> dict:
    return {"rows": rows, "columns": [], "row_count": len(rows), "error": None}


def fail(msg: str) -> dict:
    return {"rows": [], "columns": [], "row_count": 0, "error": msg}


def chart(n: int, type_: str = "bar") -> ChartData:
    return ChartData(type=type_, title="t", labels=[f"l{i}" for i in range(n)], values=[1.0] * n)


# ── Helpers ───────────────────────────────────────────────────


class TestExtractJson:
    def test_plain_json(self):
        assert extract_json(' {"a": 1} ') == '{"a": 1}'

    def test_json_fence(self):
        assert extract_json('text ```json\n{"a": 1}\n``` more') == '{"a": 1}'

    def test_bare_fence(self):
        assert extract_json('```\n{"a": 1}\n```') == '{"a": 1}'


class TestJsonDefault:
    def test_supported_types(self):
        uid = UUID("12345678-1234-5678-1234-567812345678")
        assert json_default(Decimal("1.5")) == 1.5
        assert json_default(date(2026, 3, 1)) == "2026-03-01"
        assert json_default(datetime(2026, 3, 1, 10, 0)) == "2026-03-01T10:00:00"
        assert json_default(uid) == str(uid)

    def test_unsupported_type_raises(self):
        with pytest.raises(TypeError):
            json_default(object())


class TestParseCharts:
    def test_skips_malformed_charts(self):
        raw = [{"type": "bar", "title": "t", "labels": ["a"], "values": [1]}, {"bad": 1}, "x"]
        assert len(parse_charts(raw)) == 1

    def test_non_list_gives_empty(self):
        assert parse_charts(None) == []


class TestCleanInsights:
    def test_drops_blanks_and_caps(self):
        raw = ["a", " ", "b", "c", "d"]
        assert clean_insights(raw) == ["a", "b", "c"][:INSIGHTS_MAX]

    def test_non_list_gives_empty(self):
        assert clean_insights(None) == []


class TestApplyIntent:
    def test_breakdown_forces_donut(self):
        assert apply_intent([chart(4)], ChartIntent.BREAKDOWN)[0].type == "donut"

    def test_intent_overrides_model_type(self):
        assert apply_intent([chart(4, "donut")], ChartIntent.TOP_N)[0].type == "bar"
        assert apply_intent([chart(4)], ChartIntent.COMPARE)[0].type == "column"
        assert apply_intent([chart(4)], ChartIntent.TREND)[0].type == "line"

    def test_donut_falls_back_when_too_many_slices(self):
        assert apply_intent([chart(8)], ChartIntent.BREAKDOWN)[0].type == "bar"

    def test_none_intent_drops_charts(self):
        assert apply_intent([chart(4)], ChartIntent.NONE) == []


class TestSchemaPrompt:
    def test_empty_schema(self):
        assert "No schema" in format_schema_for_prompt({})

    def test_with_tables(self):
        schema = {
            "transactions": {"columns": ["id", "date", "amount"], "types": {}},
            "lendings": {"columns": ["id", "name"], "types": {}},
        }
        result = format_schema_for_prompt(schema)
        assert "transactions" in result and "lendings" in result

    async def test_get_database_schema(self, db_session: AsyncSession):
        assert isinstance(await get_database_schema(db_session), dict)


# ── Agent ─────────────────────────────────────────────────────


class TestAskAgentInit:
    def test_initializes(self, monkeypatch):
        session = object()
        agent, _ = make_agent(monkeypatch, session=session)
        assert agent.name == "ask"
        assert agent._session is session

    def test_parse_intent(self):
        assert AskAgent._parse_intent("TOP_N") is ChartIntent.TOP_N
        assert AskAgent._parse_intent(None) is ChartIntent.NONE
        assert AskAgent._parse_intent("nonsense") is ChartIntent.NONE

    async def test_schema_loaded_once(self, monkeypatch):
        agent, _ = make_agent(monkeypatch)
        calls = []

        async def schema(_session):
            calls.append(1)
            return {"t": {}}

        monkeypatch.setattr("ai.agents.ask.agent.get_database_schema", schema)
        await agent._load_schema()
        await agent._load_schema()
        assert len(calls) == 1


class TestPlan:
    async def test_parses_fenced_json(self, monkeypatch):
        reply = '```json\n{"queries": ["SELECT 1"], "reasoning": "r", "intent": "top_n"}\n```'
        agent, _ = make_agent(monkeypatch, reply)
        plan = await agent._plan("q")
        assert plan.queries == ["SELECT 1"]
        assert plan.intent is ChartIntent.TOP_N
        assert not plan.out_of_scope

    async def test_bad_json_gives_empty_plan(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, "not json")
        plan = await agent._plan("q")
        assert plan.queries == []


class TestExecute:
    async def test_collects_rows_and_errors(self, monkeypatch):
        agent, _ = make_agent(monkeypatch)
        patch_run_sql(monkeypatch, [ok([{"n": 1}]), fail("boom")])
        result = await agent._execute(ExecutionPlan(queries=["SELECT 1", "SELECT bad"], reasoning=""))
        assert result.raw_results == [[{"n": 1}]]
        assert result.query_errors == [None, "boom"]
        assert result.warnings == ["boom"]
        assert result.steps_taken == 2
        assert result.executed_queries == ["SELECT 1", "SELECT bad"]

    async def test_respects_query_limit(self, monkeypatch):
        agent, _ = make_agent(monkeypatch)
        n = MAX_QUERIES_PER_EXECUTION + 5
        seen = patch_run_sql(monkeypatch, [ok([]) for _ in range(n)])
        result = await agent._execute(ExecutionPlan(queries=[f"SELECT {i}" for i in range(n)], reasoning=""))
        assert result.steps_taken == MAX_QUERIES_PER_EXECUTION
        assert len(seen) == MAX_QUERIES_PER_EXECUTION

    async def test_runs_real_queries(self, db_session: AsyncSession):
        agent = AskAgent(db_session)
        plan = ExecutionPlan(queries=["SELECT 1 AS num", "SELECT * FROM nonexistent_table"], reasoning="")
        result = await agent._execute(plan)
        assert result.raw_results == [[{"num": 1}]]
        assert result.query_errors[0] is None
        assert result.query_errors[1]


class TestFormat:
    explorer = ExplorerResponse(raw_results=[[{"n": 12}]], warnings=[], steps_taken=1)

    async def test_parses_answer_insights_and_charts(self, monkeypatch):
        reply = json.dumps(
            {
                "answer": "**12**",
                "insights": ["a", " ", "b", "c", "d"],
                "charts": [
                    {"type": "bar", "title": "t", "labels": ["x", "y"], "values": [1, 2]},
                    {"bad": 1},
                ],
            }
        )
        agent, _ = make_agent(monkeypatch, reply)
        result = await agent._format("q", self.explorer, ChartIntent.BREAKDOWN)
        assert result.answer == "**12**"
        assert result.insights == ["a", "b", "c"]
        assert [c.type for c in result.charts] == ["donut"]

    async def test_missing_insights_default_empty(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, '{"answer": "**1**"}')
        result = await agent._format("q", self.explorer, ChartIntent.NONE)
        assert result.insights == []

    async def test_invalid_json_falls_back_to_raw_text(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, "just some text")
        result = await agent._format("q", self.explorer, ChartIntent.TOP_N)
        assert result.answer == "just some text"
        assert result.charts == [] and result.insights == []

    async def test_empty_answer_gives_no_data_message(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, '{"answer": "  ", "insights": ["x"]}')
        result = await agent._format("q", self.explorer, ChartIntent.NONE)
        assert result.answer == NO_DATA_ANSWER
        assert result.insights == []


class TestRun:
    async def test_out_of_scope_skips_sql_and_formatting(self, monkeypatch):
        plan = '{"queries": [], "reasoning": "", "out_of_scope": true}'
        agent, llm = make_agent(monkeypatch, plan)
        seen = patch_run_sql(monkeypatch, [])
        response = await agent.run(ModelQueryRequest(query="recipe for pasta"))
        assert response.answer == OUT_OF_SCOPE_ANSWER
        assert seen == [] and llm.calls == 1

    async def test_full_pipeline(self, monkeypatch):
        plan = json.dumps({"queries": ["SELECT 1", "SELECT bad"], "reasoning": "r", "intent": "top_n"})
        formatted = json.dumps(
            {
                "answer": "**₹5.00**",
                "insights": ["one insight"],
                "charts": [{"type": "donut", "title": "t", "labels": ["a", "b"], "values": [3, 2]}],
            }
        )
        agent, _ = make_agent(monkeypatch, plan, formatted)
        patch_run_sql(monkeypatch, [ok([{"n": 1}]), fail("boom")])
        response = await agent.run(ModelQueryRequest(query="top merchants"))

        assert response.answer == "**₹5.00**"
        assert response.insights == ["one insight"]
        assert [c.type for c in response.charts] == ["bar"]  # intent overrides the model
        assert [(t.name, t.arguments["query"], t.error) for t in response.tool_calls] == [
            ("run_sql", "SELECT 1", None),
            ("run_sql", "SELECT bad", "boom"),
        ]

    async def test_unexpected_error_returns_failure_message(self, monkeypatch):
        agent, llm = make_agent(monkeypatch)

        async def boom(_messages):
            raise RuntimeError("llm down")

        monkeypatch.setattr(llm, "ainvoke", boom)
        # _plan swallows LLM errors and returns an empty plan; _format then raises -> run() catches it.
        response = await agent.run(ModelQueryRequest(query="anything"))
        assert response.answer == FAILED_ANSWER
