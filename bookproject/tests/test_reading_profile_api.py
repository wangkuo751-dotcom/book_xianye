from fastapi.testclient import TestClient

from main import app


def _create_user(client: TestClient) -> tuple[str, dict[str, str]]:
    user = client.post(
        "/users/register",
        json={"loginname": "reader", "loginpass": "pass", "email": "reader@example.com"},
    ).json()
    client.post("/users/activate", json={"activationCode": user["activationCode"]})
    login = client.post("/users/login", json={"loginname": "reader", "loginpass": "pass"}).json()
    return login["uid"], {"Authorization": f"Bearer {login['accessToken']}"}


def test_reader_can_save_preferences_favorite_history_and_progress():
    client = TestClient(app)
    uid, headers = _create_user(client)
    book = client.get("/books").json()["items"][0]

    preferences_response = client.put(
        "/reading/preferences",
        json={
            "uid": uid,
            "topics": ["Python", "Web"],
            "moods": ["安静", "成长"],
            "goal": "睡前读一点技术书",
        },
        headers=headers,
    )
    assert preferences_response.status_code == 200
    assert preferences_response.json()["topics"] == ["Python", "Web"]

    favorite_response = client.post("/reading/favorites", json={"uid": uid, "bid": book["bid"]}, headers=headers)
    assert favorite_response.status_code == 201
    favorites = client.get("/reading/favorites", params={"uid": uid}, headers=headers).json()
    assert favorites["items"][0]["book"]["bid"] == book["bid"]

    history_response = client.post(
        "/reading/history",
        json={"uid": uid, "bid": book["bid"], "action": "preview", "progressPercent": 25},
        headers=headers,
    )
    assert history_response.status_code == 201

    progress_response = client.put(
        "/reading/progress",
        json={"uid": uid, "bid": book["bid"], "progressPercent": 25},
        headers=headers,
    )
    assert progress_response.status_code == 200
    progress = client.get("/reading/progress", params={"uid": uid}, headers=headers).json()
    assert progress["items"][0]["progressPercent"] == 25

    history = client.get("/reading/history", params={"uid": uid}, headers=headers).json()
    assert history["items"][0]["book"]["bname"] == book["bname"]
    assert history["items"][0]["action"] == "preview"


def test_reader_can_track_chapter_position_bookmarks_notes_and_highlights():
    client = TestClient(app)
    uid, headers = _create_user(client)
    books = client.get("/books", params={"size": 100}).json()["items"]
    book = next(item for item in books if item["canReadFullText"])
    chapter = client.get(f"/books/{book['bid']}/chapters").json()["items"][0]

    progress_response = client.put(
        "/reading/progress",
        json={
            "uid": uid,
            "bid": book["bid"],
            "chapterId": chapter["chapterId"],
            "paragraphIndex": 3,
            "progressPercent": 42,
        },
        headers=headers,
    )

    assert progress_response.status_code == 200
    assert progress_response.json()["chapterId"] == chapter["chapterId"]
    assert progress_response.json()["paragraphIndex"] == 3
    progress = client.get("/reading/progress", params={"uid": uid}, headers=headers).json()
    assert progress["items"][0]["chapter"]["title"] == chapter["title"]

    bookmark_response = client.post(
        "/reading/bookmarks",
        json={
            "uid": uid,
            "bid": book["bid"],
            "chapterId": chapter["chapterId"],
            "paragraphIndex": 3,
            "note": "return here",
        },
        headers=headers,
    )
    assert bookmark_response.status_code == 201
    bookmark = bookmark_response.json()
    assert bookmark["note"] == "return here"
    bookmarks = client.get(
        "/reading/bookmarks",
        params={"uid": uid, "bid": book["bid"]},
        headers=headers,
    ).json()
    assert bookmarks["items"][0]["chapter"]["chapterId"] == chapter["chapterId"]

    note_response = client.post(
        "/reading/notes",
        json={
            "uid": uid,
            "bid": book["bid"],
            "chapterId": chapter["chapterId"],
            "paragraphIndex": 4,
            "selectedText": "warm sentence",
            "note": "first thought",
        },
        headers=headers,
    )
    assert note_response.status_code == 201
    note = note_response.json()
    patch_response = client.patch(
        f"/reading/notes/{note['noteId']}",
        json={"uid": uid, "note": "updated thought"},
        headers=headers,
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["note"] == "updated thought"

    highlight_response = client.post(
        "/reading/highlights",
        json={
            "uid": uid,
            "bid": book["bid"],
            "chapterId": chapter["chapterId"],
            "paragraphIndex": 5,
            "selectedText": "heart engine",
            "color": "warm",
        },
        headers=headers,
    )
    assert highlight_response.status_code == 201
    highlight = highlight_response.json()
    assert highlight["color"] == "warm"
    highlights = client.get(
        "/reading/highlights",
        params={"uid": uid, "bid": book["bid"]},
        headers=headers,
    ).json()
    assert highlights["items"][0]["selectedText"] == "heart engine"

    assert client.delete(f"/reading/bookmarks/{bookmark['bookmarkId']}", params={"uid": uid}, headers=headers).status_code == 204
    assert client.delete(f"/reading/notes/{note['noteId']}", params={"uid": uid}, headers=headers).status_code == 204
    assert client.delete(f"/reading/highlights/{highlight['highlightId']}", params={"uid": uid}, headers=headers).status_code == 204
    assert client.get("/reading/bookmarks", params={"uid": uid, "bid": book["bid"]}, headers=headers).json()["items"] == []
    assert client.get("/reading/notes", params={"uid": uid, "bid": book["bid"]}, headers=headers).json()["items"] == []
    assert client.get("/reading/highlights", params={"uid": uid, "bid": book["bid"]}, headers=headers).json()["items"] == []


def test_reader_can_remove_favorite():
    client = TestClient(app)
    uid, headers = _create_user(client)
    book = client.get("/books").json()["items"][0]

    client.post("/reading/favorites", json={"uid": uid, "bid": book["bid"]}, headers=headers)
    response = client.delete(f"/reading/favorites/{book['bid']}", params={"uid": uid}, headers=headers)

    assert response.status_code == 204
    assert client.get("/reading/favorites", params={"uid": uid}, headers=headers).json()["items"] == []


def test_personalized_recommendations_use_reader_profile(monkeypatch):
    captured = {}

    def fake_personalized_recommendations(profile):
        captured.update(profile)
        return {
            "query": "personalized",
            "recommendations": [
                {
                    "title": "Fluent Python",
                    "author": "Luciano Ramalho",
                    "reason": "Matches Python preference and reading history.",
                    "summary": "Deep Python guide.",
                    "readingPlan": "Read one chapter at night.",
                    "keywords": ["Python", "进阶"],
                }
            ],
            "advice": "继续从已试读的技术书开始。",
        }

    monkeypatch.setattr("app.routers.recommend_personalized_books_with_ai", fake_personalized_recommendations)
    client = TestClient(app)
    uid, headers = _create_user(client)
    book = client.get("/books").json()["items"][0]
    client.put("/reading/preferences", json={"uid": uid, "topics": ["Python"], "moods": ["安静"], "goal": "提升技术"}, headers=headers)
    client.post("/reading/favorites", json={"uid": uid, "bid": book["bid"]}, headers=headers)
    client.put("/reading/progress", json={"uid": uid, "bid": book["bid"], "progressPercent": 35}, headers=headers)

    response = client.post("/ai/personalized-recommendations", json={"uid": uid, "query": "今晚读什么"}, headers=headers)

    assert response.status_code == 200
    assert response.json()["recommendations"][0]["title"] == "Fluent Python"
    assert captured["preferences"]["topics"] == ["Python"]
    assert captured["favorites"][0]["book"]["bid"] == book["bid"]
    assert captured["progress"][0]["progressPercent"] == 35


def test_personalized_recommendations_use_cache_after_first_call(monkeypatch):
    calls = {"count": 0}

    def fake_chat_json(messages):
        calls["count"] += 1
        content = messages[-1]["content"]
        assert "Candidate books" in content
        assert "Reader profile" in content
        return {
            "query": "今晚读什么",
            "recommendations": [
                {
                    "title": "心跳引擎",
                    "author": "闲页 SPACE",
                    "reason": "契合温暖恋爱和睡前放松。",
                    "summary": "一个带着微光的恋爱故事。",
                    "readingPlan": "今晚读一章。",
                    "keywords": ["恋爱", "温暖"],
                }
            ],
            "advice": "从轻松温暖的章节开始。",
        }

    monkeypatch.setattr("app.llm._chat_json", fake_chat_json)
    client = TestClient(app)
    uid, headers = _create_user(client)
    book = client.get("/books").json()["items"][0]
    client.put(
        "/reading/preferences",
        json={"uid": uid, "topics": ["恋爱"], "moods": ["温暖"], "goal": "睡前放松"},
        headers=headers,
    )
    client.post("/reading/favorites", json={"uid": uid, "bid": book["bid"]}, headers=headers)

    first = client.post("/ai/personalized-recommendations", json={"uid": uid, "query": "今晚读什么"}, headers=headers)
    second = client.post("/ai/personalized-recommendations", json={"uid": uid, "query": "今晚读什么"}, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert calls["count"] == 1
    assert first.json()["recommendations"] == second.json()["recommendations"]
    assert first.json()["cache"]["hit"] is False
    assert second.json()["cache"]["hit"] is True
