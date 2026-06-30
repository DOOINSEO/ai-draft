from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} environment variable is required.")
    return value


MYSQL_HOST = _required_env("MYSQL_HOST")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = _required_env("MYSQL_USER")
MYSQL_PASSWORD = _required_env("MYSQL_PASSWORD")
MYSQL_DATABASE = _required_env("MYSQL_DATABASE")
MYSQL_CHARSET = os.getenv("MYSQL_CHARSET", "utf8mb4")
MYSQL_SOURCE_DOCUMENT_TABLE = os.getenv("MYSQL_SOURCE_DOCUMENT_TABLE", "SOURCE_DOCUMENT")
MYSQL_SOURCE_POSTED_DATE_FROM = os.getenv("MYSQL_SOURCE_POSTED_DATE_FROM", "2026-01-01")

CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "reference_documents_mysql_bge_chunked")
CACHE_CHROMA_COLLECTION_NAME = os.getenv("CACHE_CHROMA_COLLECTION_NAME", "frequent_inquiry_answer_cache")
CACHE_HIT_THRESHOLD = float(os.getenv("CACHE_HIT_THRESHOLD", "0.60"))

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "900"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))
