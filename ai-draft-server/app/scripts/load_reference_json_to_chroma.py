from __future__ import annotations

import json
import os
from pathlib import Path

from app.repositories.chroma_repository import chroma_repository
from app.services.embedding_service import embedding_service
from app.services.reference_mapper_service import map_seed_data_to_chroma_documents


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_REFERENCE_FILE = BASE_DIR / "data" / "reference_documents.json"
UPSERT_BATCH_SIZE = int(os.getenv("CHROMA_UPSERT_BATCH_SIZE", "100"))


def load_reference_json(file_path: Path = DEFAULT_REFERENCE_FILE, force: bool = True) -> int:
    if not file_path.exists():
        raise FileNotFoundError(f"{file_path} does not exist.")

    seed_data = json.loads(file_path.read_text(encoding="utf-8"))
    faqs = seed_data.get("faqs", [])
    notices = seed_data.get("notices", [])
    documents = map_seed_data_to_chroma_documents(faqs=faqs, notices=notices)

    if force:
        chroma_repository.reset_collection()
    elif chroma_repository.is_seeded():
        return 0

    total_count = len(documents)
    for start_index in range(0, total_count, UPSERT_BATCH_SIZE):
        batch = documents[start_index:start_index + UPSERT_BATCH_SIZE]
        ids = [item["id"] for item in batch]
        contents = [item["document"] for item in batch]
        metadatas = [item["metadata"] for item in batch]
        embeddings = embedding_service.embed_documents(contents)

        chroma_repository.upsert_documents(
            ids=ids,
            documents=contents,
            metadatas=metadatas,
            embeddings=embeddings,
        )
        print(f"Seeded {min(start_index + len(batch), total_count)}/{total_count} reference documents.")

    return total_count


def main() -> None:
    inserted_count = load_reference_json(force=True)
    print(f"Seeded {inserted_count} reference documents into the Chroma collection file.")


if __name__ == "__main__":
    main()
