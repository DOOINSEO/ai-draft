from __future__ import annotations

from pathlib import Path
from typing import Any

from app.core.config import CHROMA_COLLECTION_NAME


BASE_DIR = Path(__file__).resolve().parents[1]
CHROMA_PATH = BASE_DIR / "data" / "chroma_db"


class ChromaRepository:
    """
    ChromaDB-backed repository using local persistent storage.
    A single persistent client can manage separate collections for reference
    documents and frequent inquiry answer cache entries.
    """

    def __init__(self) -> None:
        self._client: Any | None = None
        self._collections: dict[str, Any] = {}

    def upsert_documents(
        self,
        ids: list[str],
        documents: list[str],
        metadatas: list[dict],
        embeddings: list[list[float]] | None = None,
        collection_name: str | None = None,
    ) -> None:
        collection = self._get_collection(collection_name)
        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )

    def query_similar(
        self,
        query_embedding: list[float],
        top_k: int = 3,
        where: dict | None = None,
        collection_name: str | None = None,
    ) -> list[dict]:
        collection = self._get_collection(collection_name)
        result = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        ids = result.get("ids", [[]])[0]
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        items: list[dict] = []
        for item_id, document, metadata, distance in zip(ids, documents, metadatas, distances):
            score = self._distance_to_score(distance)
            items.append(
                {
                    "id": item_id,
                    "document": document,
                    "metadata": metadata,
                    "score": score,
                }
            )

        items.sort(key=lambda item: item["score"], reverse=True)
        return items

    def is_seeded(self, collection_name: str | None = None) -> bool:
        collection = self._get_collection(collection_name)
        return collection.count() > 0

    def reset_collection(self, collection_name: str | None = None) -> None:
        target_collection = self._resolve_collection_name(collection_name)
        client = self._get_client()
        try:
            client.delete_collection(target_collection)
        except Exception:
            pass
        self._collections.pop(target_collection, None)
        self._get_collection(target_collection)

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client

        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError(
                "chromadb is not installed. Install it with: pip install -U chromadb"
            ) from exc

        CHROMA_PATH.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        return self._client

    def _get_collection(self, collection_name: str | None = None) -> Any:
        target_collection = self._resolve_collection_name(collection_name)
        if target_collection in self._collections:
            return self._collections[target_collection]

        client = self._get_client()
        self._collections[target_collection] = client.get_or_create_collection(name=target_collection)
        return self._collections[target_collection]

    @staticmethod
    def _resolve_collection_name(collection_name: str | None = None) -> str:
        return collection_name or CHROMA_COLLECTION_NAME

    @staticmethod
    def _distance_to_score(distance: float | None) -> float:
        if distance is None:
            return 0.0

        score = 1.0 / (1.0 + float(distance))
        return round(max(0.0, min(score, 0.99)), 2)


chroma_repository = ChromaRepository()
