from __future__ import annotations

import json
from typing import Any, Callable, TypedDict

from langgraph.graph import END, START, StateGraph

from app.recommendation_engine import (
    build_reader_profile_text,
    recommendation_cache_key,
    recommendation_profile_hash,
    retrieve_candidate_books,
)


ChatJson = Callable[[list[dict[str, str]]], dict[str, Any]]
SystemMessage = Callable[[], dict[str, str]]


class RecommendationState(TypedDict, total=False):
    profile: dict[str, Any]
    profile_text: str
    query: str
    candidates: list[dict[str, Any]]
    profile_hash: str
    cache_key: str
    cached_result: dict[str, Any] | None
    result: dict[str, Any]


def create_recommendation_graph(
    chat_json: ChatJson | None = None,
    system_message: SystemMessage | None = None,
    schema: dict[str, Any] | None = None,
):
    graph = StateGraph(RecommendationState)
    graph.add_node("build_profile", _build_profile)
    graph.add_node("retrieve_candidates", _retrieve_candidates)
    graph.add_node("check_cache", _check_cache)
    graph.add_node("call_model", _call_model(chat_json, system_message, schema))
    graph.add_node("save_cache", _save_cache)

    graph.add_edge(START, "build_profile")
    graph.add_edge("build_profile", "retrieve_candidates")
    graph.add_edge("retrieve_candidates", "check_cache")
    graph.add_conditional_edges("check_cache", _route_after_cache, {"hit": END, "miss": "call_model"})
    graph.add_edge("call_model", "save_cache")
    graph.add_edge("save_cache", END)
    return graph.compile()


def run_personalized_recommendation_graph(
    profile: dict[str, Any],
    chat_json: ChatJson,
    system_message: SystemMessage,
    schema: dict[str, Any],
) -> dict[str, Any]:
    result = create_recommendation_graph(chat_json, system_message, schema).invoke({"profile": profile})
    return result["result"]


def _build_profile(state: RecommendationState) -> RecommendationState:
    profile = state["profile"]
    return {
        "profile_text": build_reader_profile_text(profile),
        "query": profile.get("query") or "personalized",
    }


def _retrieve_candidates(state: RecommendationState) -> RecommendationState:
    profile = state["profile"]
    profile_text = state["profile_text"]
    query = state["query"]
    candidates = retrieve_candidate_books(profile_text, profile.get("availableBooks", []), limit=8)
    profile_hash = recommendation_profile_hash(profile_text, candidates, query)
    return {
        "candidates": candidates,
        "profile_hash": profile_hash,
        "cache_key": recommendation_cache_key(profile["uid"], profile_hash),
    }


def _check_cache(state: RecommendationState) -> RecommendationState:
    from app.db_store import store

    profile = state["profile"]
    cached = store.get_ai_recommendation_cache(profile["uid"], state["cache_key"])
    if cached is None:
        return {"cached_result": None}
    return {"cached_result": cached, "result": cached}


def _route_after_cache(state: RecommendationState) -> str:
    return "hit" if state.get("cached_result") is not None else "miss"


def _call_model(
    chat_json: ChatJson | None,
    system_message: SystemMessage | None,
    schema: dict[str, Any] | None,
):
    def call_model(state: RecommendationState) -> RecommendationState:
        if chat_json is None or system_message is None or schema is None:
            raise RuntimeError("recommendation graph model node is not configured")
        profile = state["profile"]
        query = state["query"]
        candidates = state["candidates"]
        compact_profile = {
            "query": query,
            "preferences": profile.get("preferences", {}),
            "favorites": [_compact_book_item(item) for item in profile.get("favorites", [])],
            "history": [_compact_book_item(item) for item in profile.get("history", [])],
            "progress": [
                {**_compact_book_item(item), "progressPercent": item.get("progressPercent", 0)}
                for item in profile.get("progress", [])
            ],
            "candidateBooks": [_candidate_book_item(book) for book in candidates],
        }
        messages = [
            system_message(),
            {
                "role": "user",
                "content": (
                    "Recommend books for this reader using their preferences, favorites, reading history, progress, "
                    "and the platform's candidate books retrieved from a vector index. Prefer books that are available on the platform when possible. "
                    "Prefer full-text readable test_only books when they match the reader's mood and topic. "
                    "Return only JSON matching this schema:\n"
                    f"{json.dumps(schema, ensure_ascii=False)}\n\n"
                    f"Reader profile: {json.dumps(compact_profile, ensure_ascii=False)}\n\n"
                    f"Candidate books: {json.dumps(compact_profile['candidateBooks'], ensure_ascii=False)}"
                ),
            },
        ]
        result = chat_json(messages)
        result.setdefault("query", query)
        result.setdefault("recommendations", [])
        result.setdefault("advice", "")
        result["cache"] = {"hit": False, "profileHash": state["profile_hash"]}
        return {"result": result}

    return call_model


def _save_cache(state: RecommendationState) -> RecommendationState:
    from app.db_store import store

    profile = state["profile"]
    store.save_ai_recommendation_cache(
        profile["uid"],
        state["cache_key"],
        state["profile_hash"],
        state["query"],
        state["result"],
    )
    return {}


def _compact_book_item(item: dict[str, Any]) -> dict[str, Any]:
    book = item.get("book", {})
    return {
        "title": book.get("bname"),
        "author": book.get("author"),
        "previewTitle": book.get("previewTitle"),
        "canReadFullText": book.get("canReadFullText"),
        "copyrightStatus": book.get("copyrightStatus"),
    }


def _candidate_book_item(book: dict[str, Any]) -> dict[str, Any]:
    return {
        "bid": book.get("bid"),
        "title": book.get("bname"),
        "author": book.get("author"),
        "previewTitle": book.get("previewTitle"),
        "isFree": book.get("isFree"),
        "canReadFullText": book.get("canReadFullText"),
        "copyrightStatus": book.get("copyrightStatus"),
        "contentSource": book.get("contentSource"),
        "vectorScore": book.get("vectorScore"),
    }
