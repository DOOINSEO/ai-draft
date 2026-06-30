from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.cache import CacheLookupResponse
from app.schemas.inquiry import InquiryAnswerRequest, InquiryItem
from app.services.inquiry_service import inquiry_service


router = APIRouter(prefix="/admin/inquiries", tags=["Admin Inquiries"])


@router.get("", response_model=list[InquiryItem])
async def list_admin_inquiries() -> list[InquiryItem]:
    return inquiry_service.list()


@router.get("/{inquiry_id}", response_model=InquiryItem)
async def get_admin_inquiry(inquiry_id: int) -> InquiryItem:
    inquiry = inquiry_service.get(inquiry_id)
    if inquiry is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return inquiry


@router.post("/{inquiry_id}/ai-draft", response_model=InquiryItem)
async def generate_admin_inquiry_ai_draft(inquiry_id: int) -> InquiryItem:
    try:
        inquiry = inquiry_service.generate_ai_draft(inquiry_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    if inquiry is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return inquiry


@router.post("/{inquiry_id}/cache-answer", response_model=CacheLookupResponse)
async def lookup_admin_inquiry_cached_answer(inquiry_id: int) -> CacheLookupResponse:
    cache_result = inquiry_service.lookup_cached_answer(inquiry_id)
    if cache_result is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return cache_result


@router.post("/{inquiry_id}/answer", response_model=InquiryItem)
async def answer_admin_inquiry(inquiry_id: int, request: InquiryAnswerRequest) -> InquiryItem:
    inquiry = inquiry_service.answer(inquiry_id, request)
    if inquiry is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return inquiry
