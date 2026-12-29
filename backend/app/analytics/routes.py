from datetime import date

from common.utils import build_filters
from fastapi import APIRouter, Depends, Query
from repositories.transactions.models import Transaction

from app.analytics.schemas import AnalyticsSummary
from app.analytics.service import AnalyticsService

router = APIRouter(prefix="/api/v1/analytics", tags=["Analytics"])


def _common_filters(
    category: str | None = Query(None),
    start: date | None = Query(None),
    end: date | None = Query(None),
    search: str | None = Query(None),
) -> list:
    return build_filters(Transaction, category, start, end, search)


@router.get("/summary", response_model=AnalyticsSummary)
async def summary(
    filters: list = Depends(_common_filters),
    limit: int = Query(10, ge=1, le=50),
    service: AnalyticsService = Depends(AnalyticsService),
) -> AnalyticsSummary:
    return await service.overview(filters, limit)
