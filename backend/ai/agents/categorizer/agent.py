import logging

from ai.agents.categorizer.constants import CATEGORIES, SYSTEM_PROMPT
from ai.agents.categorizer.schemas import CategorizeBatchInput, CategorizeBatchOutput
from ai.base_agent import BaseAgent
from ai.core.constants import ModelProvider
from ai.core.llm import LLM
from langchain_core.messages import HumanMessage, SystemMessage


class CategorizerAgent(BaseAgent):
    name = "categorizer"
    system_prompt = SYSTEM_PROMPT
    model = "mistral:7b"
    provider = ModelProvider.OLLAMA

    def __init__(self) -> None:
        self._logger = logging.getLogger("uvicorn.error")
        self._llm = LLM(
            self.model, self.provider, temperature=0.0
        ).with_structured_output(CategorizeBatchOutput)

    async def run(self, content: CategorizeBatchInput) -> CategorizeBatchOutput:
        transactions = content.transactions
        if not transactions:
            return CategorizeBatchOutput(categories=[])

        lines = []
        for i, t in enumerate(transactions):
            line = f"{i + 1}. {t.description}"
            if t.note:
                line += f" | {t.note}"
            lines.append(line)

        result: CategorizeBatchOutput = await self._llm.ainvoke(
            [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content="\n".join(lines)),
            ]
        )

        if len(result.categories) != len(transactions):
            self._logger.warning(
                "CategorizerAgent: expected %d categories, got %d; returning Uncategorized for all",
                len(transactions),
                len(result.categories),
            )
            return CategorizeBatchOutput(
                categories=["Uncategorized"] * len(transactions)
            )

        return CategorizeBatchOutput(
            categories=[
                c if c in CATEGORIES else "Uncategorized" for c in result.categories
            ]
        )
