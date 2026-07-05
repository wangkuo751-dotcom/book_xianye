from fastapi.testclient import TestClient

from main import app


def test_ai_recommendations_return_model_result(monkeypatch):
    def fake_recommend_books(payload):
        return {
            "query": payload.query,
            "recommendations": [
                {
                    "title": "Python Crash Course",
                    "author": "Eric Matthes",
                    "reason": "It matches a beginner-friendly Python learning goal.",
                    "summary": "A hands-on introduction to Python programming.",
                    "readingPlan": "Read one project chapter each week.",
                    "keywords": ["Python", "beginner", "projects"],
                }
            ],
            "advice": "Start with practical exercises and keep notes.",
        }

    monkeypatch.setattr("app.routers.recommend_books_with_ai", fake_recommend_books)
    client = TestClient(app)

    response = client.post(
        "/ai/book-recommendations",
        json={
            "query": "I want an easy Python book with practical projects.",
            "preferredTopics": ["Python", "practice"],
            "readingGoal": "learn programming basics",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "I want an easy Python book with practical projects."
    assert data["recommendations"][0]["title"] == "Python Crash Course"
    assert data["recommendations"][0]["keywords"] == ["Python", "beginner", "projects"]
    assert data["advice"] == "Start with practical exercises and keep notes."


def test_ai_book_detail_returns_model_result(monkeypatch):
    def fake_describe_book(payload):
        return {
            "title": payload.title,
            "author": payload.author,
            "summary": "A concise explanation of FastAPI and web development.",
            "suitableFor": "Python developers building APIs.",
            "highlights": ["API design", "async Python"],
            "limitations": ["Requires basic Python knowledge"],
            "similarBooks": ["Fluent Python"],
        }

    monkeypatch.setattr("app.routers.describe_book_with_ai", fake_describe_book)
    client = TestClient(app)

    response = client.post(
        "/ai/book-detail",
        json={
            "title": "FastAPI Web Development",
            "author": "Bill Lubanovic",
            "question": "Is it good for building bookstore APIs?",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "FastAPI Web Development"
    assert data["suitableFor"] == "Python developers building APIs."
    assert "API design" in data["highlights"]


def test_ai_endpoint_requires_configured_api_key(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    client = TestClient(app)

    response = client.post(
        "/ai/book-recommendations",
        json={"query": "Recommend a book about databases."},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "DeepSeek API key is not configured"
