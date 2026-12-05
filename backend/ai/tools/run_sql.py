import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .constants import MAX_ROWS_LIMIT, QUERY_TIMEOUT_SECONDS
from .validators import validate_sql_query


async def run_sql(sql: str, session: AsyncSession) -> dict:
    """Execute read-only SELECT query safely.

    Validates, enforces LIMIT, executes with timeout.
    Returns {"columns", "rows", "row_count", "error"}.
    On error, returns error string so model can self-correct and retry.
    """
    try:
        validate_sql_query(sql)

        if "LIMIT" not in sql.strip().upper():
            sql = f"{sql.rstrip(';')} LIMIT {MAX_ROWS_LIMIT}"

        result = await asyncio.wait_for(
            session.execute(text(sql)),
            timeout=QUERY_TIMEOUT_SECONDS,
        )

        rows = [dict(row._mapping) for row in result.fetchall()]
        return {
            "rows": rows,
            "columns": list(result.keys()),
            "row_count": len(rows),
            "error": None,
        }

    except Exception as e:
        return {
            "error": str(e),
            "rows": [],
            "columns": [],
            "row_count": 0,
        }
