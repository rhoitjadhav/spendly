"""Helpers shared across modules and workers."""

from datetime import date


def build_filters(
    model: type,
    category: str | None,
    start: date | None,
    end: date | None,
    search: str | None,
) -> list:
    conditions: list = []
    if category:
        conditions.append(model.category == category)
    if start:
        conditions.append(model.date >= start)
    if end:
        conditions.append(model.date <= end)
    if search:
        conditions.append(
            model.description.ilike(f"%{search}%") | model.note.ilike(f"%{search}%")
        )
    return conditions


def extract_merchant(description: str) -> str:
    prefixes = ["payment to ", "paid to ", "transfer to ", "upi payment to "]
    lowered = description.lower()
    for prefix in prefixes:
        if lowered.startswith(prefix):
            description = description[len(prefix):]
            break
    words = description.split()
    return " ".join(words[:3]) if words else description
