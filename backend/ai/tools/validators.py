import re

from .constants import FORBIDDEN_KEYWORDS


def validate_sql_query(sql: str) -> bool:
    if not sql or not isinstance(sql, str):
        raise ValueError("Query must be non-empty string")

    sql_upper = sql.strip().upper()

    if not sql_upper.startswith(("SELECT", "WITH")):
        raise ValueError("Query must start with SELECT or WITH")

    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", sql_upper):
            raise ValueError(f"Forbidden keyword '{keyword}' in query")

    if ";" in sql.rstrip(";"):
        raise ValueError("Multiple statements not allowed")

    return True
