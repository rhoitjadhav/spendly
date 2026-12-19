from ai.agents.ask.agent import AskAgent
from ai.agents.categorizer.agent import CategorizerAgent
from ai.agents.categorizer.schemas import CategorizeBatchInput, CategorizeBatchOutput
from ai.common.schemas import ModelQueryRequest
from app.db.session import AsyncSession, get_session
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/api/v1", tags=["AI"])


@router.post("/chat")
async def chat(
    payload: ModelQueryRequest,
    session: AsyncSession = Depends(get_session),  # noqa: B008
):
    return await AskAgent(session).run(payload)


@router.post("/categorize", response_model=CategorizeBatchOutput)
async def categorize(payload: CategorizeBatchInput) -> CategorizeBatchOutput:
    tuples = [(t.description, t.note) for t in payload.transactions]
    categories = await CategorizerAgent().categorize_batch(tuples)
    return CategorizeBatchOutput(categories=categories)
