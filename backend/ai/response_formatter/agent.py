"""ResponseFormatter agent: generates narrative markdown with structured chart data."""

import json
import logging
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from ai.common.schemas import ChartData, ChartIntent
from ai.explorer.schemas import ExplorerResponse
from ai.response_formatter.constants import (
    INSIGHTS_MAX,
    RESPONSE_SYSTEM_PROMPT,
    RESPONSE_USER_PROMPT,
)
from ai.response_formatter.schemas import FormattedResponse
from ai.response_formatter.utils import _validate_markdown_structure, apply_intent
from langchain_core.language_models import BaseChatModel

log = logging.getLogger(__name__)


class ResponseFormatter:
    """Formats query results into markdown with narrative, tables, and charts."""

    def __init__(self, llm_client: BaseChatModel):
        self.llm = llm_client

    async def format(
        self,
        question: str,
        explorer_response: ExplorerResponse,
        intent: ChartIntent = ChartIntent.NONE,
    ) -> FormattedResponse:
        """Generate formatted markdown response with optional chart data."""

        def _default(o):
            if isinstance(o, Decimal):
                return float(o)
            if isinstance(o, (date, datetime)):
                return o.isoformat()
            if isinstance(o, UUID):
                return str(o)
            raise TypeError(
                f"Object of type {type(o).__name__} is not JSON serializable"
            )

        results_json = json.dumps(
            explorer_response.raw_results, indent=2, default=_default
        )

        user_message = RESPONSE_USER_PROMPT.format(
            results_json=results_json, question=question
        )

        response = await self.llm.ainvoke(
            [
                {"role": "system", "content": RESPONSE_SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ]
        )

        raw = str(response.content).strip()

        # Strip markdown fences if the model wrapped it anyway
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1]
            raw = raw.rsplit("```", 1)[0].strip()

        try:
            data = json.loads(raw)
            answer = str(data.get("answer", "")).strip()
            insights = [
                str(i).strip() for i in data.get("insights", []) if str(i).strip()
            ][:INSIGHTS_MAX]
            charts_raw = data.get("charts", [])
            charts = []
            for c in charts_raw:
                try:
                    charts.append(ChartData(**c))
                except Exception as _:
                    pass

        except Exception as _:
            log.warning(
                "ResponseFormatter: failed to parse JSON, falling back to raw text"
            )
            answer = raw
            insights = []
            charts = []

        if not _validate_markdown_structure(answer):
            answer = "I couldn't find any matching data for that period or category."
            charts = []
            insights = []

        return FormattedResponse(
            answer=answer, insights=insights, charts=apply_intent(charts, intent)
        )
