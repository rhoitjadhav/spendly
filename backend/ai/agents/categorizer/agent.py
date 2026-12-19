import json
import logging

from ai.agents.categorizer.constants import CATEGORIES, SYSTEM_PROMPT
from ai.core.constants import ModelProvider
from ai.core.llm import LLM
from langchain_core.messages import HumanMessage, SystemMessage

log = logging.getLogger(__name__)


class CategorizerAgent:
    name = "categorizer"
    model = "mistral"
    provider = ModelProvider.OLLAMA

    def __init__(self) -> None:
        self._llm = LLM(self.model, self.provider, temperature=0.0).get_llm_client()

    async def categorize_batch(
        self, transactions: list[tuple[str, str | None]]
    ) -> list[str]:
        if not transactions:
            return []

        lines = []
        for i, (description, note) in enumerate(transactions):
            line = f"{i + 1}. {description}"
            if note:
                line += f" | {note}"
            lines.append(line)

        user_prompt = "\n".join(lines)

        response = await self._llm.ainvoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=user_prompt),
            ]
        )

        try:
            cats = json.loads(str(response.content).strip())
            if isinstance(cats, list) and len(cats) == len(transactions):
                return [c if c in CATEGORIES else "Uncategorized" for c in cats]
        except Exception:
            pass

        log.warning(
            "CategorizerAgent: failed to parse response, returning Uncategorized for all"
        )
        return ["Uncategorized"] * len(transactions)
