from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class CacheLookupResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    hit: bool
    score: float = Field(..., ge=0.0, le=1.0)
    threshold: float = Field(..., ge=0.0, le=1.0)
    question: Optional[str] = None
    answer: Optional[str] = None
    source_id: Optional[str] = Field(default=None, alias="sourceId")
    title: Optional[str] = None
