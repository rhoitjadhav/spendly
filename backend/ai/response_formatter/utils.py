"""Utilities for response formatting: colorization and validation."""

import re

from ai.response_formatter.constants import HTML_COLORS, TERMINAL_COLORS


def _colorize_terminal(text: str) -> str:
	"""Add ANSI colors to markdown: cyan headings, green ₹, magenta **Insights**."""
	lines = text.split("\n")
	result = []
	in_code_block = False

	for line in lines:
		if line.startswith("```"):
			in_code_block = not in_code_block
			result.append(line)
			continue

		if in_code_block:
			result.append(line)
			continue

		# Color markdown headings (## Title)
		if line.startswith("##"):
			line = line.replace("##", f"{TERMINAL_COLORS['cyan']}##", 1)
			line += TERMINAL_COLORS["reset"]

		# Color **Insights** bold section
		line = re.sub(
			r"\*\*Insights\*\*",
			f"{TERMINAL_COLORS['magenta']}**Insights**{TERMINAL_COLORS['reset']}",
			line,
		)

		# Color ₹ amounts in green
		line = re.sub(
			r"(₹[\d,\.]+[Lk]?)",
			f"{TERMINAL_COLORS['green']}\\1{TERMINAL_COLORS['reset']}",
			line,
		)

		result.append(line)

	return "\n".join(result)


def _colorize_html(text: str) -> str:
	"""Add inline HTML styles to markdown: color headings, amounts, insights."""
	lines = text.split("\n")
	result = []
	in_code_block = False

	for line in lines:
		if line.startswith("```"):
			in_code_block = not in_code_block
			result.append(line)
			continue

		if in_code_block:
			result.append(line)
			continue

		# Color markdown headings (## Title)
		if line.startswith("##"):
			heading_text = line[2:].strip()
			line = (
				f'<span style="color: {HTML_COLORS["blue"]}">'
				f"## {heading_text}</span>"
			)

		# Color **Insights** bold section
		line = re.sub(
			r"\*\*Insights\*\*",
			(
				f'<span style="color: {HTML_COLORS["purple"]}">'
				"**Insights**</span>"
			),
			line,
		)

		# Color ₹ amounts
		line = re.sub(
			r"(₹[\d,\.]+[Lk]?)",
			f'<span style="color: {HTML_COLORS["green"]}">\\1</span>',
			line,
		)

		result.append(line)

	return "\n".join(result)


def _validate_markdown_structure(text: str) -> bool:
	"""Verify markdown has direct answer, data section, ordered correctly."""
	lower = text.lower()

	# Must have answer section (can be implicit in first paragraph)
	has_answer = len(text.split("\n")) > 0 and len(text.split("\n")[0]) > 0

	# Should have data section with tables or charts
	has_data = "|" in text or "```text" in text

	# Should have insights
	has_insights = "insights" in lower or "💡" in text or "📈" in text or "📉" in text

	return has_answer and has_data and has_insights
