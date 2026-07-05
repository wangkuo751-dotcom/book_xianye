from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.database import SessionLocal, engine
from app.models import Book, BookChapter
from main import app


def test_books_have_content_source_metadata_and_seeded_test_only_chapters():
    client = TestClient(app)

    books = client.get("/books", params={"name": "心跳引擎"}).json()["items"]
    assert books
    book = books[0]

    assert book["contentSource"] == "manual"
    assert book["copyrightStatus"] == "test_only"
    assert book["canReadFullText"] is True

    db = SessionLocal()
    try:
        stored = db.get(Book, book["bid"])
        assert stored.contentSource == "manual"
        assert stored.copyrightStatus == "test_only"
        assert db.query(BookChapter).filter_by(bid=book["bid"]).count() >= 2
    finally:
        db.close()


def test_chapter_table_is_created_by_alembic():
    inspector = inspect(engine)
    book_columns = {column["name"] for column in inspector.get_columns("t_book")}

    assert {
        "contentSource",
        "copyrightStatus",
        "licenseName",
        "licenseUrl",
        "sourceUrl",
        "canReadFullText",
    }.issubset(book_columns)
    assert [column["name"] for column in inspector.get_columns("t_book_chapter")] == [
        "chapterId",
        "bid",
        "title",
        "content",
        "wordCount",
        "sourceUrl",
        "orderBy",
    ]


def test_reader_can_list_and_read_test_only_book_chapters():
    client = TestClient(app)
    book = client.get("/books", params={"name": "心跳引擎"}).json()["items"][0]

    chapters_response = client.get(f"/books/{book['bid']}/chapters")
    assert chapters_response.status_code == 200
    chapters = chapters_response.json()["items"]
    assert len(chapters) >= 2
    assert "content" not in chapters[0]

    chapter_response = client.get(f"/books/{book['bid']}/chapters/{chapters[0]['chapterId']}")
    assert chapter_response.status_code == 200
    chapter = chapter_response.json()
    assert chapter["title"] == chapters[0]["title"]
    assert "个人测试" in chapter["content"]
    assert chapter["copyrightStatus"] == "test_only"


def test_restricted_books_do_not_return_full_chapter_content():
    db = SessionLocal()
    try:
        book = db.query(Book).filter_by(bname="Fluent Python").one()
        book.canReadFullText = False
        book.copyrightStatus = "restricted"
        chapter = BookChapter(
            chapterId="restrictedchapter000000000001",
            bid=book.bid,
            title="Restricted chapter",
            content="This content should not be exposed.",
            wordCount=6,
            sourceUrl="",
            orderBy=1,
        )
        db.add(chapter)
        db.commit()
        book_id = book.bid
        chapter_id = chapter.chapterId
    finally:
        db.close()

    client = TestClient(app)
    response = client.get(f"/books/{book_id}/chapters/{chapter_id}")

    assert response.status_code == 403
