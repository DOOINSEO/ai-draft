from typing import List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field


class ReferenceItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    source_type: str = Field(..., alias="sourceType", description="Reference source type")
    source_id: Union[int, str] = Field(..., alias="sourceId", description="Reference source ID")
    title: str = Field(..., description="Reference title")
    score: float = Field(..., ge=0.0, le=1.0, description="Reference relevance score")
    content: Optional[str] = Field(default=None, exclude=True, description="Reference content for answer generation")


class DraftResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "inquiryId": 1001,
                "normalizedQuestion": "재학증명서 제출 문의 재학증명서 제출 기한과 제출 방법이 궁금합니다",
                "predictedCategory": "증명/서류 문의",
                "categoryScore": 0.95,
                "references": [
                    {
                        "sourceType": "NOTICE",
                        "sourceId": 1,
                        "title": "2026-2학기 재학증명서 제출 안내",
                        "score": 0.92,
                    }
                ],
                "draftAnswer": "재학증명서 제출 기한과 방법에 대한 답변 초안입니다.",
                "status": "SUCCESS",
            }
        },
    )

    inquiry_id: int = Field(..., alias="inquiryId", description="Inquiry ID")
    normalized_question: str = Field(..., alias="normalizedQuestion", description="Normalized inquiry text")
    predicted_category: str = Field(..., alias="predictedCategory", description="Predicted category")
    category_score: float = Field(..., alias="categoryScore", ge=0.0, le=1.0, description="Category confidence score")
    references: List[ReferenceItem] = Field(default_factory=list, description="Reference document list")
    draft_answer: Optional[str] = Field(default=None, alias="draftAnswer", description="Generated draft answer")
    status: Literal["SUCCESS", "PARTIAL_SUCCESS", "FAIL"] = Field(..., description="Processing status")
