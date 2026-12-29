import logging
import re
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from ai.agents.ask.constants import (
    DONUT_FALLBACK_TYPE,
    DONUT_MAX_SLICES,
    DONUT_MIN_SLICES,
    INSIGHTS_MAX,
    INTENT_CHART_TYPE,
)
from ai.common.schemas import ChartData, ChartIntent
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_database_schema(session: AsyncSession) -> dict:
    try:
        tables_result = await session.execute(
            text(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name"
            )
        )
        tables = [row[0] for row in tables_result]

        schema: dict = {}
        for table in tables:
            cols_result = await session.execute(
                text(
                    f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table}' ORDER BY ordinal_position"
                )
            )
            columns = {row[0]: row[1] for row in cols_result}
            schema[table] = {"columns": list(columns.keys()), "types": columns}

        if "transactions" in schema:
            range_result = await session.execute(
                text("SELECT MIN(date), MAX(date), COUNT(*) FROM transactions")
            )
            row = range_result.fetchone()
            if row and row[2]:
                schema["_meta"] = {
                    "transactions_date_range": f"{row[0]} to {row[1]}",
                    "transactions_count": row[2],
                }

        return schema
    except Exception:
        return {}


def format_schema_for_prompt(schema: dict) -> str:
    if not schema:
        return "No schema available"

    lines = []
    meta = schema.get("_meta", {})
    if meta:
        lines.append(f"Data range: {meta.get('transactions_date_range', 'unknown')}")
        lines.append(f"Total transactions: {meta.get('transactions_count', 'unknown')}")
        lines.append("")

    lines.append(
        "IMPORTANT: amounts in `transactions` are ALWAYS positive (expenses only, credits excluded)."
    )
    lines.append("Use SUM(amount) directly — do NOT filter by sign.")
    lines.append("")

    for table, info in sorted(schema.items()):
        if table.startswith("_"):
            continue
        columns = info.get("columns", [])
        col_str = ", ".join(columns[:10])
        if len(columns) > 10:
            col_str += f", ... ({len(columns)} total)"
        lines.append(f"- {table}: {col_str}")

    return "\n".join(lines)


def apply_intent(charts: list[ChartData], intent: ChartIntent) -> list[ChartData]:
    chart_type = INTENT_CHART_TYPE.get(intent)
    if chart_type is None:
        return charts if intent is not ChartIntent.NONE else []
    result = []
    for c in charts:
        t = chart_type
        if t == "donut" and not DONUT_MIN_SLICES <= len(c.labels) <= DONUT_MAX_SLICES:
            t = DONUT_FALLBACK_TYPE
        result.append(c.model_copy(update={"type": t}))
    return result


log = logging.getLogger(__name__)

_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL)


def extract_json(text: str) -> str:
    """Return the JSON payload of an LLM reply, unwrapping a markdown fence if present."""
    match = _FENCE_RE.search(text)
    return (match.group(1) if match else text).strip()


def json_default(o: object) -> object:
    """json.dumps `default` hook for the types SQL rows contain."""
    if isinstance(o, Decimal):
        return float(o)
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    if isinstance(o, UUID):
        return str(o)
    raise TypeError(f"Object of type {type(o).__name__} is not JSON serializable")


def parse_charts(raw: object) -> list[ChartData]:
    """Build charts from model output, skipping any that are malformed."""
    charts = []
    for c in raw if isinstance(raw, list) else []:
        try:
            charts.append(ChartData(**c))
        except Exception:
            log.warning("Dropping malformed chart: %r", c)
    return charts


def clean_insights(raw: object) -> list[str]:
    """Drop blank insights and keep at most INSIGHTS_MAX."""
    items = raw if isinstance(raw, list) else []
    return [s for s in (str(i).strip() for i in items) if s][:INSIGHTS_MAX]
