from fastapi.testclient import TestClient

from main import app


def test_seed_includes_warm_and_love_reading_books():
    client = TestClient(app)

    categories = client.get("/categories").json()
    category_names = {category["cname"] for category in categories}
    assert "温暖治愈" in category_names
    assert "恋爱" in category_names

    books = client.get("/books", params={"size": 100}).json()["items"]
    books_by_name = {book["bname"]: book for book in books}

    for title in ["面朝大海，春暖花开", "心跳引擎", "小王子", "傲慢与偏见", "解忧杂货店"]:
        assert title in books_by_name
        assert books_by_name[title]["isFree"] is True
        assert books_by_name[title]["previewTitle"]


def test_warm_books_have_reading_preview_content():
    client = TestClient(app)
    books = client.get("/books", params={"name": "春暖花开"}).json()["items"]
    assert books

    preview = client.get(f"/books/{books[0]['bid']}/preview").json()

    assert preview["bname"] == "面朝大海，春暖花开"
    assert "温暖" in preview["previewContent"]
