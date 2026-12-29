"""Helpers shared across modules and workers."""

from datetime import date
from decimal import Decimal

import arq
import arq.connections
from config import REDIS_URL
from repositories.lendings.constants import LendingStatus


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


async def get_redis() -> arq.ArqRedis:
    return await arq.create_pool(
        arq.connections.RedisSettings.from_dsn(REDIS_URL)
    )


def compute_lending_status(amount: Decimal, amount_repaid: Decimal) -> LendingStatus:
    if amount_repaid <= 0:
        return LendingStatus.OUTSTANDING
    if amount_repaid >= amount:
        return LendingStatus.SETTLED
    return LendingStatus.PARTIAL
