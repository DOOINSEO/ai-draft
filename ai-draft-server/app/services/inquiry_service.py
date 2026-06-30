from __future__ import annotations

from app.repositories.inquiry_repository import inquiry_repository
from app.schemas.cache import CacheLookupResponse
from app.schemas.inquiry import InquiryAnswerRequest, InquiryCreateRequest, InquiryItem
from app.schemas.request import DraftRequest
from app.schemas.response import DraftResponse
from app.services.answer_cache_service import answer_cache_service
from app.services.draft_service import create_draft_response


class InquiryService:
    def create(self, request: InquiryCreateRequest) -> InquiryItem:
        return inquiry_repository.create(request)

    def list(self) -> list[InquiryItem]:
        return inquiry_repository.list()

    def get(self, inquiry_id: int) -> InquiryItem | None:
        return inquiry_repository.get(inquiry_id)

    def generate_ai_draft(self, inquiry_id: int) -> InquiryItem | None:
        inquiry = inquiry_repository.get(inquiry_id)
        if inquiry is None:
            return None

        draft_request = DraftRequest(
            inquiryId=inquiry.inquiry_id,
            title=inquiry.title,
            content=inquiry.content,
        )
        draft = create_draft_response(draft_request)
        return self.set_ai_draft(inquiry_id=inquiry_id, draft=draft)

    def set_ai_draft(self, inquiry_id: int, draft: DraftResponse) -> InquiryItem | None:
        return inquiry_repository.save_ai_draft(inquiry_id=inquiry_id, draft=draft)

    def lookup_cached_answer(self, inquiry_id: int) -> CacheLookupResponse | None:
        inquiry = inquiry_repository.get(inquiry_id)
        if inquiry is None:
            return None
        return answer_cache_service.lookup(title=inquiry.title, content=inquiry.content)

    def answer(self, inquiry_id: int, request: InquiryAnswerRequest) -> InquiryItem | None:
        return inquiry_repository.save_answer(inquiry_id=inquiry_id, answer=request.answer)


inquiry_service = InquiryService()
