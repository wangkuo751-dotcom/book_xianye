from __future__ import annotations

import hashlib
import math
import os
from typing import Any


EMBEDDING_DIMENSIONS = 64


def build_reader_profile_text(profile: dict[str, Any]) -> str:
    preferences = profile.get("preferences", {})
    parts = [
        f"query: {profile.get('query', '')}",
        f"topics: {' '.join(preferences.get('topics', []))}",
        f"moods: {' '.join(preferences.get('moods', []))}",
        f"goal: {preferences.get('goal', '')}",
    ]
    parts.extend(_book_signal_text("favorite", item) for item in profile.get("favorites", []))
    parts.extend(_book_signal_text("history", item) for item in profile.get("history", []))
    parts.extend(
        f"progress: {_book_name(item)} {_book_author(item)} {item.get('progressPercent', 0)}"
        for item in profile.get("progress", [])
    )
    return "\n".join(part for part in parts if part.strip())


def retrieve_candidate_books(profile_text: str, books: list[dict[str, Any]], limit: int = 8) -> list[dict[str, Any]]:
    if not books:
        return []
    vector_store = ChromaBookVectorStore()
    return vector_store.query(profile_text, books, limit)


def build_book_vector_text(book: dict[str, Any]) -> str:
    return " ".join(
        str(value or "")
        for value in (
            book.get("bname"),
            book.get("author"),
            book.get("previewTitle"),
            book.get("contentSource"),
            book.get("copyrightStatus"),
            "free" if book.get("isFree") else "",
            "full text" if book.get("canReadFullText") else "",
        )
    ).strip()


def deterministic_embedding(text: str, dimensions: int = EMBEDDING_DIMENSIONS) -> list[float]:
    vector = [0.0] * dimensions
    tokens = [token for token in _tokenize(text) if token]
    if not tokens:
        return vector
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        return vector
    return [value / norm for value in vector]


def recommendation_profile_hash(profile_text: str, candidates: list[dict[str, Any]], query: str) -> str:
    candidate_ids = ",".join(str(book.get("bid", "")) for book in candidates)
    raw = f"{query}\n{profile_text}\n{candidate_ids}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def recommendation_cache_key(uid: str, profile_hash: str) -> str:
    return hashlib.sha256(f"{uid}:{profile_hash}".encode("utf-8")).hexdigest()


class ChromaBookVectorStore:
    def __init__(self) -> None:
        self._collection = None
        try:
            import chromadb
        except ImportError:
            chromadb = None
        if chromadb is not None:
            path = os.getenv("CHROMA_PATH", "./chroma_db")
            client = chromadb.PersistentClient(path=path)
            self._collection = client.get_or_create_collection("xianye_space_books")

    def query(self, profile_text: str, books: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
        if self._collection is not None:
            return self._query_chroma(profile_text, books, limit)
        return self._query_local(profile_text, books, limit)

    def _query_chroma(self, profile_text: str, books: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
        ids = [str(book.get("bid")) for book in books]
        documents = [build_book_vector_text(book) for book in books]
        embeddings = [deterministic_embedding(document) for document in documents]
        metadatas = [{"bid": str(book.get("bid"))} for book in books]
        self._collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)
        result = self._collection.query(
            query_embeddings=[deterministic_embedding(profile_text)],
            n_results=min(limit, len(books)),
            include=["metadatas", "distances"],
        )
        ranked_ids = [metadata["bid"] for metadata in result.get("metadatas", [[]])[0]]
        distances = result.get("distances", [[]])[0]
        by_id = {str(book.get("bid")): book for book in books}
        candidates = []
        for index, bid in enumerate(ranked_ids):
            if bid in by_id:
                item = dict(by_id[bid])
                distance = distances[index] if index < len(distances) else 0.0
                item["vectorScore"] = round(1 / (1 + distance), 6)
                candidates.append(item)
        return candidates

    @staticmethod
    def _query_local(profile_text: str, books: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
        profile_vector = deterministic_embedding(profile_text)
        scored = []
        for book in books:
            score = _cosine_similarity(profile_vector, deterministic_embedding(build_book_vector_text(book)))
            item = dict(book)
            item["vectorScore"] = round(score, 6)
            scored.append(item)
        scored.sort(key=lambda item: (item["vectorScore"], bool(item.get("canReadFullText"))), reverse=True)
        return scored[:limit]


def _book_signal_text(prefix: str, item: dict[str, Any]) -> str:
    return f"{prefix}: {_book_name(item)} {_book_author(item)} {_book_preview(item)}"


def _book_name(item: dict[str, Any]) -> str:
    return str(item.get("book", {}).get("bname") or "")


def _book_author(item: dict[str, Any]) -> str:
    return str(item.get("book", {}).get("author") or "")


def _book_preview(item: dict[str, Any]) -> str:
    return str(item.get("book", {}).get("previewTitle") or "")


def _tokenize(text: str) -> list[str]:
    normalized = text.lower().replace("\n", " ")
    ascii_tokens = normalized.split()
    cjk_tokens = [char for char in normalized if "\u4e00" <= char <= "\u9fff"]
    return ascii_tokens + cjk_tokens


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right))
