from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def get_database_schema(session: AsyncSession) -> dict:
    """Query information_schema to get tables and columns."""
    try:
        # Get all tables in public schema
        tables_result = await session.execute(
            text(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name"
            )
        )
        tables = [row[0] for row in tables_result]

        schema = {}
        for table in tables:
            # Get columns for each table
            cols_result = await session.execute(
                text(
                    f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table}' ORDER BY ordinal_position"
                )
            )
            columns = {row[0]: row[1] for row in cols_result}
            schema[table] = {"columns": list(columns.keys()), "types": columns}

        return schema

    except Exception:
        return {}


def format_schema_for_prompt(schema: dict) -> str:
    """Convert schema dict to readable prompt snippet."""
    if not schema:
        return "No schema available"

    lines = []
    for table, info in sorted(schema.items()):
        columns = info.get("columns", [])
        col_str = ", ".join(columns[:10])  # Limit to 10 for readability
        if len(columns) > 10:
            col_str += f", ... ({len(columns)} total)"
        lines.append(f"- {table}: {col_str}")

    return "\n".join(lines)
