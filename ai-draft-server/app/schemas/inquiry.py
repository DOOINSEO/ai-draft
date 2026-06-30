from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.response import DraftResponse


InquiryStatus = Literal["WAITING", "DRAFTED", "ANSWERED"]


class InquiryCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1, max_length=5000)
    author: Optional[str] = Field(default=None, max_length=100)


class InquiryAnswerRequest(BaseModel):
    answer: str = Field(..., min_length=1, max_length=5000)


class InquiryItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    inquiry_id: int = Field(..., alias="inquiryId")
    title: str
    content: str
    author: Optional[str] = None
    status: InquiryStatus
    ai_draft: Optional[DraftResponse] = Field(default=None, alias="aiDraft")
    final_answer: Optional[str] = Field(default=None, alias="finalAnswer")
    created_at: datetime = Field(..., alias="createdAt")
    updated_at: datetime = Field(..., alias="updatedAt")
