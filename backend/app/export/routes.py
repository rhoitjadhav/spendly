from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from app.export.constants import CSV_FILENAME
from app.export.service import ExportService

router = APIRouter(prefix="/api/v1/export", tags=["Export"])


@router.get("/csv")
async def export_csv(
    category: str | None = Query(None),
    start: date | None = Query(None),
    end: date | None = Query(None),
    search: str | None = Query(None),
    service: ExportService = Depends(ExportService),
) -> StreamingResponse:
    csv_data = await service.export_csv(
        category=category, start=start, end=end, search=search
    )
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={CSV_FILENAME}"},
    )
