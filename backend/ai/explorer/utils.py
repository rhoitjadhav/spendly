"""Utilities for query execution."""


def step_to_sql(step: str) -> str:
    """Convert logical step to SQL or use as-is if already SQL.

    If step starts with SELECT or WITH, treat as SQL.
    Otherwise, it's a logical description (not converted).
    """
    step_upper = step.strip().upper()
    if step_upper.startswith(("SELECT", "WITH")):
        return step
    # Logical step - return as-is, let caller handle conversion
    return step
