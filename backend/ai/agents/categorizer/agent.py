import asyncio
import logging
import re

from ai.agents.categorizer.constants import (
    CATEGORIES,
    CATEGORIZE_CONCURRENCY,
    PAYEE_PREFIX_RE,
    SYSTEM_PROMPT,
)
from ai.agents.categorizer.schemas import (
    CategorizeBatchInput,
    CategorizeBatchOutput,
    CategoryResult,
    TransactionItem,
)
from ai.base_agent import BaseAgent
from ai.core.constants import ModelProvider
from ai.core.llm import LLM
from langchain_core.messages import HumanMessage, SystemMessage


class CategorizerAgent(BaseAgent):
    name = "categorizer"
    system_prompt = SYSTEM_PROMPT
    model = "llama3.2:3b"
    provider = ModelProvider.OLLAMA

    def __init__(self) -> None:
        self._logger = logging.getLogger("uvicorn.error")
        self._llm = LLM(
            self.model, self.provider, temperature=0.0
        ).with_structured_output(CategoryResult)

    @staticmethod
    def _describe(t: TransactionItem) -> str:
        payee = re.sub(PAYEE_PREFIX_RE, "", t.description, flags=re.IGNORECASE)
        return f"Note: {t.note}\nPayee: {payee}" if t.note else f"Payee: {payee}"

    async def run(self, content: CategorizeBatchInput) -> CategorizeBatchOutput:
        semaphore = asyncio.Semaphore(CATEGORIZE_CONCURRENCY)

        async def categorize(t: TransactionItem) -> str:
            async with semaphore:
                result: CategoryResult = await self._llm.ainvoke(
                    [
                        SystemMessage(content=self.system_prompt),
                        HumanMessage(content=self._describe(t)),
                    ]
                )
            return result.category if result.category in CATEGORIES else "Uncategorized"

        categories = await asyncio.gather(
            *(categorize(t) for t in content.transactions)
        )
        return CategorizeBatchOutput(categories=list(categories))
