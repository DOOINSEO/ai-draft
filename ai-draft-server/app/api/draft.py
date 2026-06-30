from fastapi import APIRouter

from app.schemas.request import DraftRequest
from app.schemas.response import DraftResponse
from app.services.draft_service import create_draft_response


router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/draft", response_model=DraftResponse)
async def create_draft(request: DraftRequest) -> DraftResponse:
    return create_draft_response(request)
