"""Tests for CategorizerAgent."""

from types import SimpleNamespace

from ai.agents.categorizer.agent import CategorizerAgent
from ai.agents.categorizer.constants import CATEGORIES, SYSTEM_PROMPT
from ai.agents.categorizer.schemas import (
    CategorizeBatchInput,
    CategorizeBatchOutput,
    TransactionItem,
)
from ai.base_agent import BaseAgent


class FakeLLM:
    """Stands in for the structured-output chain; returns a scripted result."""

    def __init__(self, categories: list[str]):
        self._categories = categories
        self.messages: list = []

    async def ainvoke(self, messages):
        self.messages = messages
        return CategorizeBatchOutput(categories=self._categories)


def make_agent(monkeypatch, categories: list[str]) -> tuple[CategorizerAgent, FakeLLM]:
    llm = FakeLLM(categories)
    monkeypatch.setattr(
        "ai.agents.categorizer.agent.LLM",
        lambda *a, **k: SimpleNamespace(with_structured_output=lambda _model: llm),
    )
    return CategorizerAgent(), llm


def batch(*items: tuple[str, str | None]) -> CategorizeBatchInput:
    return CategorizeBatchInput(
        transactions=[TransactionItem(description=d, note=n) for d, n in items]
    )


class TestCategorizerAgent:
    def test_is_a_base_agent(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, [])
        assert isinstance(agent, BaseAgent)
        assert agent.name == "categorizer"
        assert agent.system_prompt == SYSTEM_PROMPT

    async def test_empty_input_skips_llm(self, monkeypatch):
        agent, llm = make_agent(monkeypatch, ["Food & Dining"])
        result = await agent.run(batch())
        assert result.categories == []
        assert llm.messages == []

    async def test_returns_categories_in_order(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, ["Food & Dining", "Transport"])
        result = await agent.run(batch(("Swiggy", None), ("Ola", None)))
        assert result.categories == ["Food & Dining", "Transport"]

    async def test_unknown_category_becomes_uncategorized(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, ["Food & Dining", "Made Up"])
        result = await agent.run(batch(("Swiggy", None), ("XYZ", None)))
        assert result.categories == ["Food & Dining", "Uncategorized"]

    async def test_wrong_length_reply_gives_all_uncategorized(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, ["Food & Dining"])
        result = await agent.run(batch(("Swiggy", None), ("Ola", None)))
        assert result.categories == ["Uncategorized", "Uncategorized"]

    async def test_prompt_numbers_transactions_and_includes_notes(self, monkeypatch):
        agent, llm = make_agent(monkeypatch, ["Food & Dining", "Transport"])
        await agent.run(batch(("Swiggy", "dinner"), ("Ola", None)))
        system, human = llm.messages
        assert system.content == SYSTEM_PROMPT
        assert human.content == "1. Swiggy | dinner\n2. Ola"


def test_uncategorized_is_a_valid_category():
    assert "Uncategorized" in CATEGORIES
