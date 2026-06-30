from __future__ import annotations

import os

from app.repositories.chroma_repository import chroma_repository
from app.repositories.mysql_repository import mysql_repository
from app.services.embedding_service import embedding_service
from app.services.reference_mapper_service import map_seed_data_to_chroma_documents


UPSERT_BATCH_SIZE = int(os.getenv("CHROMA_UPSERT_BATCH_SIZE", "100"))


def seed_chroma_from_source(force: bool = False) -> int:
    if force:
        chroma_repository.reset_collection()
    elif chroma_repository.is_seeded():
        return 0

    seed_data = mysql_repository.load_reference_data()
    documents = map_seed_data_to_chroma_documents(
        faqs=seed_data["faqs"],
        notices=seed_data["notices"],
    )
    print(f"Mapped source rows into {len(documents)} Chroma documents/chunks.")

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
        print(f"Seeded {min(start_index + len(batch), total_count)}/{total_count} documents.")

    return len(documents)
