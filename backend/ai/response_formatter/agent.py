"""ResponseFormatter agent: generates narrative markdown with charts and insights."""

import json

from langchain_anthropic import ChatAnthropic

from ai.explorer.schemas import ExplorerResponse
from ai.response_formatter.constants import RESPONSE_SYSTEM_PROMPT
from ai.response_formatter.schemas import FormattedResponse
from ai.response_formatter.utils import _validate_markdown_structure


class ResponseFormatter:
	"""Formats query results into markdown with narrative, tables, and insights."""

	def __init__(self, llm_client: ChatAnthropic):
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
		results_json = json.dumps(explorer_response.raw_results, indent=2)

		user_message = f"""Query Results:
{results_json}

Original Question:
{question}

Generate a concise markdown report with:
1. Direct answer (1-3 sentences with ₹ figures)
2. Data section (tables/charts from results)
3. Insights section (2-4 bullets with 💡/📈/📉/⚠️)"""

		try:
			response = self.llm.invoke(
				[
					{"role": "system", "content": RESPONSE_SYSTEM_PROMPT},
					{"role": "user", "content": user_message},
				]
			)

			answer = str(response.content).strip()

			if not _validate_markdown_structure(answer):
				answer = (
					f"## Results\n\n{question}\n\n"
					f"**Data**\n\n```json\n{results_json}\n```\n\n"
					f"**Insights**\n- 💡 Check results above"
				)

			return FormattedResponse(answer=answer)

		except Exception:
			fallback = (
				f"## Results\n\n{question}\n\n"
				f"**Data**\n\n```json\n{results_json}\n```"
			)
			return FormattedResponse(answer=fallback)
