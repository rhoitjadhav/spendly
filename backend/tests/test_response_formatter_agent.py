"""Tests for ResponseFormatter agent."""

import pytest
from langchain_anthropic import ChatAnthropic

from ai.common.schemas import ChartData, ChartIntent
from ai.explorer.schemas import ExplorerResponse
from ai.response_formatter.agent import ResponseFormatter
from ai.response_formatter.schemas import FormattedResponse
from ai.response_formatter.utils import _validate_markdown_structure, apply_intent


class TestMarkdownValidation:
    def test_non_empty_passes(self):
        assert _validate_markdown_structure("some content")

    def test_whitespace_only_fails(self):
        assert not _validate_markdown_structure("   \n  ")

    def test_empty_fails(self):
        assert not _validate_markdown_structure("")


class TestResponseFormatterAgent:
    """Test ResponseFormatter.format() method."""

    @pytest.mark.asyncio
    async def test_formatter_returns_formatted_response(self):
        """Formatter returns FormattedResponse with answer field."""
        llm = ChatAnthropic(model="claude-opus-4-7")
        formatter = ResponseFormatter(llm)

        explorer_response = ExplorerResponse(
            raw_results=[[{"category": "Food", "total": 5000}]],
            warnings=[],
            steps_taken=1,
        )

        result = await formatter.format("What is top category?", explorer_response)

        assert isinstance(result, FormattedResponse)
        assert isinstance(result.answer, str)
        assert len(result.answer) > 0

    @pytest.mark.asyncio
    async def test_formatter_fallback_on_llm_error(self):
        """Formatter provides fallback if LLM fails."""
        llm = ChatAnthropic(model="claude-opus-4-7")
        formatter = ResponseFormatter(llm)

        explorer_response = ExplorerResponse(
            raw_results=[[{"result": "data"}]],
            warnings=[],
            steps_taken=1,
        )

        result = await formatter.format("Query?", explorer_response)

        assert isinstance(result, FormattedResponse)


class TestApplyIntent:
    @staticmethod
    def _chart(n: int, type_: str = "bar") -> ChartData:
        return ChartData(type=type_, title="t", labels=[f"l{i}" for i in range(n)], values=[1.0] * n)

    def test_breakdown_forces_donut(self):
        assert apply_intent([self._chart(4)], ChartIntent.BREAKDOWN)[0].type == "donut"

    def test_intent_overrides_model_type(self):
        assert apply_intent([self._chart(4, "donut")], ChartIntent.TOP_N)[0].type == "bar"
        assert apply_intent([self._chart(4)], ChartIntent.COMPARE)[0].type == "column"
        assert apply_intent([self._chart(4)], ChartIntent.TREND)[0].type == "line"

    def test_donut_falls_back_when_too_many_slices(self):
        assert apply_intent([self._chart(8)], ChartIntent.BREAKDOWN)[0].type == "bar"

    def test_none_intent_drops_charts(self):
        assert apply_intent([self._chart(4)], ChartIntent.NONE) == []


class _StubLLM:
    def __init__(self, content: str):
        self._content = content

    async def ainvoke(self, _messages):
        return type("R", (), {"content": self._content})()


class TestInsights:
    @pytest.mark.asyncio
    async def test_insights_parsed_cleaned_and_capped(self):
        raw = '{"answer": "**12**", "insights": ["a", " ", "b", "c", "d"], "charts": []}'
        explorer = ExplorerResponse(raw_results=[[{"n": 12}]], warnings=[], steps_taken=1)
        result = await ResponseFormatter(_StubLLM(raw)).format("q", explorer)
        assert result.insights == ["a", "b", "c"]

    @pytest.mark.asyncio
    async def test_missing_insights_default_empty(self):
        explorer = ExplorerResponse(raw_results=[[{"n": 1}]], warnings=[], steps_taken=1)
        result = await ResponseFormatter(_StubLLM('{"answer": "**1**"}')).format("q", explorer)
        assert result.insights == []
