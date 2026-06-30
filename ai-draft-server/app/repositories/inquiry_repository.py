from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal
from typing import Any

from app.core.config import (
    MYSQL_CHARSET,
    MYSQL_DATABASE,
    MYSQL_HOST,
    MYSQL_PASSWORD,
    MYSQL_PORT,
    MYSQL_USER,
)
from app.schemas.inquiry import InquiryCreateRequest, InquiryItem
from app.schemas.response import DraftResponse, ReferenceItem


class InquiryRepository:
    def _connect(self) -> Any:
        try:
            import pymysql
        except ImportError as exc:
            raise RuntimeError("pymysql is not installed. Install it with: pip install pymysql") from exc

        return pymysql.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE,
            charset=MYSQL_CHARSET,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False,
        )

    def create(self, request: InquiryCreateRequest) -> InquiryItem:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO inquiries (title, content, author, status)
                    VALUES (%s, %s, %s, 'WAITING')
                    """,
                    (request.title, request.content, request.author),
                )
                inquiry_id = cursor.lastrowid
            connection.commit()

        inquiry = self.get(inquiry_id)
        if inquiry is None:
            raise RuntimeError("Created inquiry could not be loaded.")
        return inquiry

    def list(self) -> list[InquiryItem]:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                      i.inquiry_id,
                      i.title,
                      i.content,
                      i.author,
                      i.status,
                      i.final_answer,
                      i.created_at,
                      i.updated_at,
                      d.normalized_question,
                      d.predicted_category,
                      d.category_score,
                      d.references_json,
                      d.draft_answer,
                      d.status AS draft_status
                    FROM inquiries i
                    LEFT JOIN inquiry_ai_drafts d
                      ON d.draft_id = (
                        SELECT latest.draft_id
                        FROM inquiry_ai_drafts latest
                        WHERE latest.inquiry_id = i.inquiry_id
                        ORDER BY latest.created_at DESC, latest.draft_id DESC
                        LIMIT 1
                      )
                    ORDER BY i.created_at DESC, i.inquiry_id DESC
                    """
                )
                return [self._to_inquiry_item(row) for row in cursor.fetchall()]

    def get(self, inquiry_id: int) -> InquiryItem | None:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                      i.inquiry_id,
                      i.title,
                      i.content,
                      i.author,
                      i.status,
                      i.final_answer,
                      i.created_at,
                      i.updated_at,
                      d.normalized_question,
                      d.predicted_category,
                      d.category_score,
                      d.references_json,
                      d.draft_answer,
                      d.status AS draft_status
                    FROM inquiries i
                    LEFT JOIN inquiry_ai_drafts d
                      ON d.draft_id = (
                        SELECT latest.draft_id
                        FROM inquiry_ai_drafts latest
                        WHERE latest.inquiry_id = i.inquiry_id
                        ORDER BY latest.created_at DESC, latest.draft_id DESC
                        LIMIT 1
                      )
                    WHERE i.inquiry_id = %s
                    """,
                    (inquiry_id,),
                )
                row = cursor.fetchone()

        return self._to_inquiry_item(row) if row else None

    def save_ai_draft(self, inquiry_id: int, draft: DraftResponse) -> InquiryItem | None:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT inquiry_id FROM inquiries WHERE inquiry_id = %s", (inquiry_id,))
                if cursor.fetchone() is None:
                    return None

                cursor.execute(
                    """
                    INSERT INTO inquiry_ai_drafts (
                      inquiry_id,
                      normalized_question,
                      predicted_category,
                      category_score,
                      references_json,
                      draft_answer,
                      status
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        inquiry_id,
                        draft.normalized_question,
                        draft.predicted_category,
                        draft.category_score,
                        json.dumps(
                            [reference.model_dump(by_alias=True) for reference in draft.references],
                            ensure_ascii=False,
                        ),
                        draft.draft_answer,
                        draft.status,
                    ),
                )
                cursor.execute(
                    """
                    UPDATE inquiries
                    SET status = 'DRAFTED', updated_at = CURRENT_TIMESTAMP
                    WHERE inquiry_id = %s
                    """,
                    (inquiry_id,),
                )
            connection.commit()

        return self.get(inquiry_id)

    def save_answer(self, inquiry_id: int, answer: str) -> InquiryItem | None:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT inquiry_id FROM inquiries WHERE inquiry_id = %s", (inquiry_id,))
                if cursor.fetchone() is None:
                    return None

                cursor.execute(
                    """
                    UPDATE inquiries
                    SET
                      final_answer = %s,
                      status = 'ANSWERED',
                      answered_at = CURRENT_TIMESTAMP,
                      updated_at = CURRENT_TIMESTAMP
                    WHERE inquiry_id = %s
                    """,
                    (answer, inquiry_id),
                )
            connection.commit()

        return self.get(inquiry_id)

    def _to_inquiry_item(self, row: dict) -> InquiryItem:
        return InquiryItem(
            inquiryId=int(row["inquiry_id"]),
            title=row["title"],
            content=row["content"],
            author=row.get("author"),
            status=row["status"],
            aiDraft=self._to_draft(row),
            finalAnswer=row.get("final_answer"),
            createdAt=self._to_datetime(row["created_at"]),
            updatedAt=self._to_datetime(row["updated_at"]),
        )

    def _to_draft(self, row: dict) -> DraftResponse | None:
        if not row.get("normalized_question"):
            return None

        references = [ReferenceItem(**reference) for reference in self._load_references(row.get("references_json"))]

        return DraftResponse(
            inquiryId=int(row["inquiry_id"]),
            normalizedQuestion=row["normalized_question"],
            predictedCategory=row["predicted_category"],
            categoryScore=self._to_float(row["category_score"]),
            references=references,
            draftAnswer=row.get("draft_answer"),
            status=row["draft_status"],
        )

    @staticmethod
    def _to_float(value: Any) -> float:
        if isinstance(value, Decimal):
            return float(value)
        return float(value or 0)

    @staticmethod
    def _to_datetime(value: Any) -> datetime:
        if isinstance(value, datetime):
            return value
        return datetime.fromisoformat(str(value))

    @staticmethod
    def _load_references(value: Any) -> list[dict]:
        if value is None:
            return []
        if isinstance(value, list):
            return value
        if isinstance(value, (bytes, bytearray)):
            value = value.decode("utf-8")
        return json.loads(value or "[]")


inquiry_repository = InquiryRepository()
