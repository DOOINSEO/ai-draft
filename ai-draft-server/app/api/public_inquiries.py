from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.inquiry import InquiryCreateRequest, InquiryItem
from app.services.inquiry_service import inquiry_service


router = APIRouter(prefix="/public/inquiries", tags=["Public Inquiries"])


@router.post("", response_model=InquiryItem, status_code=201)
async def create_public_inquiry(request: InquiryCreateRequest) -> InquiryItem:
    return inquiry_service.create(request)


@router.get("/{inquiry_id}", response_model=InquiryItem)
async def get_public_inquiry(inquiry_id: int) -> InquiryItem:
    inquiry = inquiry_service.get(inquiry_id)
    if inquiry is None:
        raise HTTPException(status_code=404, detail="Inquiry not found.")
    return inquiry
