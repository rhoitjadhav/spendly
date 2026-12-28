from datetime import date

from common.utils import build_filters
from fastapi import APIRouter, Depends, Query
from repositories.transactions.models import Transaction

from app.stats.schemas import (
    CategoryStat,
    DayStat,
    MerchantStat,
    MonthSnapshot,
    MonthStat,
    SummaryStats,
)
from app.stats.service import StatsService

router = APIRouter(prefix="/api/v1/stats", tags=["Stats"])


def _common_filters(
    category: str | None = Query(None),
    start: date | None = Query(None),
    end: date | None = Query(None),
    search: str | None = Query(None),
) -> list:
    return build_filters(Transaction, category, start, end, search)


@router.get("/summary", response_model=SummaryStats)
async def summary(
    filters: list = Depends(_common_filters),
    service: StatsService = Depends(StatsService),
) -> SummaryStats:
    return await service.summary(filters)


@router.get("/by-category", response_model=list[CategoryStat])
async def by_category(
    filters: list = Depends(_common_filters),
    service: StatsService = Depends(StatsService),
) -> list[CategoryStat]:
    return await service.by_category(filters)


@router.get("/by-month", response_model=list[MonthStat])
async def by_month(
    filters: list = Depends(_common_filters),
    service: StatsService = Depends(StatsService),
) -> list[MonthStat]:
    return await service.by_month(filters)


@router.get("/by-day", response_model=list[DayStat])
async def by_day(
    filters: list = Depends(_common_filters),
    service: StatsService = Depends(StatsService),
) -> list[DayStat]:
    return await service.by_day(filters)


@router.get("/month-snapshot", response_model=MonthSnapshot)
async def month_snapshot(
    service: StatsService = Depends(StatsService),
) -> MonthSnapshot:
    return await service.month_snapshot()


@router.get("/top-merchants", response_model=list[MerchantStat])
async def top_merchants(
    limit: int = Query(10, ge=1, le=50),
    filters: list = Depends(_common_filters),
    service: StatsService = Depends(StatsService),
) -> list[MerchantStat]:
    return await service.top_merchants(filters, limit)
