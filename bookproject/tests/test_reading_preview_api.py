from fastapi.testclient import TestClient

from main import app


def test_book_detail_exposes_free_preview_metadata():
    client = TestClient(app)

    book = client.get("/books").json()["items"][0]
    response = client.get(f"/books/{book['bid']}")

    assert response.status_code == 200
    data = response.json()
    assert data["isFree"] is True
    assert data["previewTitle"]


def test_member_can_read_free_book_preview():
    client = TestClient(app)

    book = client.get("/books").json()["items"][0]
    response = client.get(f"/books/{book['bid']}/preview")

    assert response.status_code == 200
    data = response.json()
    assert data["bid"] == book["bid"]
    assert data["bname"] == book["bname"]
    assert data["isFree"] is True
    assert data["previewTitle"]
    assert "previewContent" in data
    assert len(data["previewContent"]) > 30
