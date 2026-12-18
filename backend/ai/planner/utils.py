from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_database_schema(session: AsyncSession) -> dict:
    """Query information_schema to get tables and columns, plus data range."""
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

        # Fetch actual date range so the LLM uses correct dates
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
    """Convert schema dict to readable prompt snippet."""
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
