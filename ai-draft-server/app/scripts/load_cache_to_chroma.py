from __future__ import annotations

import json
from pathlib import Path

from app.core.config import CACHE_CHROMA_COLLECTION_NAME
from app.repositories.chroma_repository import chroma_repository
from app.services.embedding_service import embedding_service


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CACHE_FILE = BASE_DIR / "data" / "cache_answers.json"


def load_cache_answers(file_path: Path = DEFAULT_CACHE_FILE, force: bool = True) -> int:
    if not file_path.exists():
        raise FileNotFoundError(
            f"{file_path} does not exist. Copy app/data/cache_answers.example.json "
            "to app/data/cache_answers.json and fill it with frequent inquiries."
        )

    items = json.loads(file_path.read_text(encoding="utf-8"))
    if force:
        chroma_repository.reset_collection(collection_name=CACHE_CHROMA_COLLECTION_NAME)

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict] = []

    for index, item in enumerate(items, start=1):
        item_id = str(item.get("id") or f"cache-{index:03d}")
        question = str(item["question"]).strip()
        title = str(item.get("title") or question[:80]).strip()
        answer = str(item["answer"]).strip()
        document = f"Title: {title}\nQuestion: {question}\nAnswer: {answer}"

        ids.append(item_id)
        documents.append(document)
        metadatas.append(
            {
                "source_type": "CACHE",
                "source_id": item_id,
                "title": title,
                "question": question,
                "answer": answer,
            }
        )

    embeddings = embedding_service.embed_documents(documents)
    chroma_repository.upsert_documents(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
        collection_name=CACHE_CHROMA_COLLECTION_NAME,
    )
    return len(items)


def main() -> None:
    inserted_count = load_cache_answers()
    print(f"Seeded {inserted_count} frequent inquiry answers into {CACHE_CHROMA_COLLECTION_NAME}.")


if __name__ == "__main__":
    main()
