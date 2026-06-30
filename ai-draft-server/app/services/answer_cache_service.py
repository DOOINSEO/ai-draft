from __future__ import annotations

from app.core.config import CACHE_CHROMA_COLLECTION_NAME, CACHE_HIT_THRESHOLD
from app.repositories.chroma_repository import chroma_repository
from app.schemas.cache import CacheLookupResponse
from app.services.embedding_service import embedding_service
from app.services.preprocess_service import preprocess_inquiry


class AnswerCacheService:
    def lookup(self, title: str, content: str) -> CacheLookupResponse:
        normalized_question = preprocess_inquiry(title=title, content=content)

        if not chroma_repository.is_seeded(collection_name=CACHE_CHROMA_COLLECTION_NAME):
            return CacheLookupResponse(hit=False, score=0.0, threshold=CACHE_HIT_THRESHOLD)

        query_embedding = embedding_service.embed_query(normalized_question)
        search_results = chroma_repository.query_similar(
            query_embedding=query_embedding,
            top_k=1,
            collection_name=CACHE_CHROMA_COLLECTION_NAME,
        )
        if not search_results:
            return CacheLookupResponse(hit=False, score=0.0, threshold=CACHE_HIT_THRESHOLD)

        best_match = search_results[0]
        score = best_match["score"]
        metadata = best_match["metadata"]
        is_hit = score >= CACHE_HIT_THRESHOLD

        return CacheLookupResponse(
            hit=is_hit,
            score=score,
            threshold=CACHE_HIT_THRESHOLD,
            question=metadata.get("question") or best_match.get("document"),
            answer=metadata.get("answer") if is_hit else None,
            sourceId=str(metadata.get("source_id") or best_match["id"]),
            title=metadata.get("title"),
        )


answer_cache_service = AnswerCacheService()
