from __future__ import annotations

import json
import os
from typing import Any

import httpx
from fastapi import HTTPException

from app.schemas import AIBookDetailRequest, AIRecommendationRequest
from app.recommendation_graph import run_personalized_recommendation_graph


DEEPSEEK_CHAT_URL = "https://api.deepseek.com/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"


RECOMMENDATION_SCHEMA = {
    "query": "user original query",
    "recommendations": [
        {
            "title": "book title",
            "author": "book author if known",
            "reason": "why this book matches the user",
            "summary": "short content summary",
            "readingPlan": "how the user can read it",
            "keywords": ["keyword1", "keyword2"],
        }
    ],
    "advice": "overall reading advice",
}


DETAIL_SCHEMA = {
    "title": "book title",
    "author": "book author if known",
    "summary": "detailed introduction",
    "suitableFor": "target readers",
    "highlights": ["highlight1", "highlight2"],
    "limitations": ["limitation1"],
    "similarBooks": ["similar book title"],
}


def recommend_books_with_ai(payload: AIRecommendationRequest) -> dict[str, Any]:
    messages = [
        _system_message(),
        {
            "role": "user",
            "content": (
                "Recommend books for this user. Return only JSON matching this schema:\n"
                f"{json.dumps(RECOMMENDATION_SCHEMA, ensure_ascii=False)}\n\n"
                f"User query: {payload.query}\n"
                f"Liked books: {', '.join(payload.likedBooks) or 'not provided'}\n"
                f"Preferred topics: {', '.join(payload.preferredTopics) or 'not provided'}\n"
                f"Reading goal: {payload.readingGoal or 'not provided'}"
            ),
        },
    ]
    result = _chat_json(messages)
    result.setdefault("query", payload.query)
    result.setdefault("recommendations", [])
    result.setdefault("advice", "")
    return result


def describe_book_with_ai(payload: AIBookDetailRequest) -> dict[str, Any]:
    messages = [
        _system_message(),
        {
            "role": "user",
            "content": (
                "Explain this book for an online bookstore user. Return only JSON matching this schema:\n"
                f"{json.dumps(DETAIL_SCHEMA, ensure_ascii=False)}\n\n"
                f"Title: {payload.title}\n"
                f"Author: {payload.author or 'not provided'}\n"
                f"User question: {payload.question or 'not provided'}"
            ),
        },
    ]
    result = _chat_json(messages)
    result.setdefault("title", payload.title)
    result.setdefault("author", payload.author)
    result.setdefault("summary", "")
    result.setdefault("suitableFor", "")
    result.setdefault("highlights", [])
    result.setdefault("limitations", [])
    result.setdefault("similarBooks", [])
    return result


def recommend_personalized_books_with_ai(profile: dict[str, Any]) -> dict[str, Any]:
    return run_personalized_recommendation_graph(profile, _chat_json, _system_message, RECOMMENDATION_SCHEMA)


def _compact_book_item(item: dict[str, Any]) -> dict[str, Any]:
    book = item.get("book", {})
    return {
        "title": book.get("bname"),
        "author": book.get("author"),
        "previewTitle": book.get("previewTitle"),
        "canReadFullText": book.get("canReadFullText"),
        "copyrightStatus": book.get("copyrightStatus"),
    }


def _system_message() -> dict[str, str]:
    return {
        "role": "system",
        "content": (
            "You are a professional book recommendation assistant for an online bookstore. "
            "Answer in Chinese by default unless the user's request is clearly in another language. "
            "Return valid JSON only, without markdown fences or extra commentary."
        ),
    }


def _chat_json(messages: list[dict[str, str]]) -> dict[str, Any]:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="DeepSeek API key is not configured")

    try:
        response = httpx.post(
            DEEPSEEK_CHAT_URL,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": DEEPSEEK_MODEL,
                "messages": messages,
                "temperature": 0.7,
                "response_format": {"type": "json_object"},
            },
            timeout=30.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="DeepSeek request failed") from exc

    try:
        content = response.json()["choices"][0]["message"]["content"]
        result = json.loads(content)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=502, detail="DeepSeek returned an invalid response") from exc

    if not isinstance(result, dict):
        raise HTTPException(status_code=502, detail="DeepSeek returned an invalid response")
    return result
