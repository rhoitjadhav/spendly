"""Tests for CategorizerAgent."""

import asyncio
from types import SimpleNamespace

from ai.agents.categorizer.agent import CategorizerAgent
from ai.agents.categorizer.constants import (
    CATEGORIES,
    CATEGORIZE_CONCURRENCY,
    SYSTEM_PROMPT,
)
from ai.agents.categorizer.schemas import (
    CategorizeBatchInput,
    CategoryResult,
    TransactionItem,
)
from ai.base_agent import BaseAgent


class FakeLLM:
    """Stands in for the structured-output chain; maps the human message to a category."""

    def __init__(self, pick):
        self._pick = pick
        self.messages: list[list] = []
        self.in_flight = 0
        self.max_in_flight = 0

    async def ainvoke(self, messages):
        self.messages.append(messages)
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        await asyncio.sleep(0.01)
        self.in_flight -= 1
        return CategoryResult(category=self._pick(messages[1].content))


def make_agent(monkeypatch, pick) -> tuple[CategorizerAgent, FakeLLM]:
    llm = FakeLLM(pick)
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
        agent, _ = make_agent(monkeypatch, lambda _: "Food & Dining")
        assert isinstance(agent, BaseAgent)
        assert agent.name == "categorizer"
        assert agent.system_prompt == SYSTEM_PROMPT

    async def test_empty_input_skips_llm(self, monkeypatch):
        agent, llm = make_agent(monkeypatch, lambda _: "Food & Dining")
        result = await agent.run(batch())
        assert result.categories == []
        assert llm.messages == []

    async def test_one_call_per_transaction_in_input_order(self, monkeypatch):
        def pick(text: str) -> str:
            return "Transport" if "Ola" in text else "Food & Dining"

        agent, llm = make_agent(monkeypatch, pick)
        result = await agent.run(batch(("Paid to Swiggy", None), ("Paid to Ola", None), ("Paid to Zomato", None)))
        assert result.categories == ["Food & Dining", "Transport", "Food & Dining"]
        assert len(llm.messages) == 3

    async def test_unknown_category_becomes_uncategorized(self, monkeypatch):
        agent, _ = make_agent(monkeypatch, lambda _: "Made Up")
        result = await agent.run(batch(("XYZ", None)))
        assert result.categories == ["Uncategorized"]

    async def test_concurrency_is_bounded(self, monkeypatch):
        agent, llm = make_agent(monkeypatch, lambda _: "Food & Dining")
        await agent.run(batch(*[(f"Shop {i}", None) for i in range(CATEGORIZE_CONCURRENCY * 3)]))
        assert 1 < llm.max_in_flight <= CATEGORIZE_CONCURRENCY

    async def test_prompt_puts_note_first_and_strips_payee_prefix(self, monkeypatch):
        agent, llm = make_agent(monkeypatch, lambda _: "Food & Dining")
        await agent.run(batch(("Paid to Jaydev Parimal Bal", "Veg Kadhai"), ("paid to Ola", None)))
        system, human = llm.messages[0]
        assert system.content == SYSTEM_PROMPT
        assert human.content == "Note: Veg Kadhai\nPayee: Jaydev Parimal Bal"
        assert llm.messages[1][1].content == "Payee: Ola"


class TestCategoryResultSchema:
    def test_schema_enumerates_valid_categories(self):
        schema = CategoryResult.model_json_schema()
        assert schema["properties"]["category"]["enum"] == CATEGORIES

    def test_uncategorized_is_a_valid_category(self):
        assert "Uncategorized" in CATEGORIES
