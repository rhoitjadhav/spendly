from ai.common.schemas import ModelQueryRequest
from ai.planner.agent import PlannerAgent
from app.db.session import AsyncSession, get_session
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/api/v1", tags=["Gatekeeper"])


@router.post("/chat")
async def chat(
    payload: ModelQueryRequest,
    session: AsyncSession = Depends(get_session),  # noqa: B008
):
    return await PlannerAgent(session).run(payload)
