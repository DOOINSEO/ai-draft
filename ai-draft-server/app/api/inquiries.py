from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.inquiry import InquiryAnswerRequest, InquiryCreateRequest, InquiryItem
from app.services.inquiry_service import inquiry_service


router = APIRouter(prefix="/inquiries", tags=["Inquiries"])


@router.post("", response_model=InquiryItem, status_code=201)
async def create_inquiry(request: InquiryCreateRequest) -> InquiryItem:
    return inquiry_service.create(request)


@router.get("", response_model=list[InquiryItem])
async def list_inquiries() -> list[InquiryItem]:
    return inquiry_service.list()


@router.get("/{inquiry_id}", response_model=InquiryItem)
async def get_inquiry(inquiry_id: int) -> InquiryItem:
    inquiry = inquiry_service.get(inquiry_id)
    if inquiry is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return inquiry


@router.post("/{inquiry_id}/ai-draft", response_model=InquiryItem)
async def generate_inquiry_ai_draft(inquiry_id: int) -> InquiryItem:
    inquiry = inquiry_service.generate_ai_draft(inquiry_id)
    if inquiry is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return inquiry


@router.post("/{inquiry_id}/answer", response_model=InquiryItem)
async def answer_inquiry(inquiry_id: int, request: InquiryAnswerRequest) -> InquiryItem:
    inquiry = inquiry_service.answer(inquiry_id, request)
    if inquiry is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return inquiry
