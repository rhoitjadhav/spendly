"""ResponseFormatter agent: generates narrative markdown with charts and insights."""

import json
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from langchain_core.language_models import BaseChatModel

from ai.explorer.schemas import ExplorerResponse
from ai.response_formatter.constants import RESPONSE_SYSTEM_PROMPT
from ai.response_formatter.schemas import FormattedResponse
from ai.response_formatter.utils import _validate_markdown_structure


class ResponseFormatter:
	"""Formats query results into markdown with narrative, tables, and insights."""

	def __init__(self, llm_client: BaseChatModel):
		self.llm = llm_client

	async def format(
		self, question: str, explorer_response: ExplorerResponse
	) -> FormattedResponse:
		"""Generate formatted markdown response from explorer results.

		Args:
			question: Original user question
			explorer_response: Results from Explorer agent

		Returns:
			FormattedResponse with markdown answer field
		"""
		def _default(o):
			if isinstance(o, Decimal):
				return float(o)
			if isinstance(o, (date, datetime)):
				return o.isoformat()
			if isinstance(o, UUID):
				return str(o)
			raise TypeError(f"Object of type {type(o).__name__} is not JSON serializable")

		results_json = json.dumps(explorer_response.raw_results, indent=2, default=_default)

		user_message = f"""Query Results:
{results_json}

Original Question:
{question}

Write a concise answer following the format rules exactly. Start with the key figure in **bold** on its own line."""

		response = await self.llm.ainvoke(
			[
				{"role": "system", "content": RESPONSE_SYSTEM_PROMPT},
				{"role": "user", "content": user_message},
			]
		)

		answer = str(response.content).strip()

		if not _validate_markdown_structure(answer):
			answer = "I couldn't find any matching data for that period or category."

		return FormattedResponse(answer=answer)
