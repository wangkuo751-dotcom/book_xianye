from pathlib import Path

from app.database import SessionLocal
from app.models import Book, Category


FRONTEND_STATIC = Path(__file__).resolve().parents[2] / "bookstore_frontend" / "src" / "static"


def test_seeded_catalog_has_requested_covers_and_mystery_books():
    db = SessionLocal()
    try:
        mystery = db.get(Category, "catmystery000000000000000000001")
        assert mystery is not None
        assert mystery.cname == "悬疑"

        expected = {
            "bookwarmseapage0000000000001": ("面朝大海，春暖花开", "海子", "/static/covers/warm-sea.jpg"),
            "bookheartengine00000000000001": ("心跳引擎", "隔胳呜呜", "/static/covers/heart-engine.jpg"),
            "booklittleprince000000000001": ("小王子", "安托万·德·圣-埃克苏佩里", "/static/covers/little-prince.png"),
            "bookprideprejudice000000001": ("傲慢与偏见", "简·奥斯汀", "/static/covers/pride-prejudice.png"),
            "bookmiraclegrocery0000000001": ("解忧杂货店", "东野圭吾", "/static/covers/miracle-grocery.png"),
            "booktendaysfinale000000000001": ("十日终焉", "杀虫队队员", "/static/covers/ten-days-finale.jpg"),
            "bookhigashinowhitenight0000001": ("白夜行", "东野圭吾", "/static/covers/white-night.png"),
            "bookhigashinosuspectx000001": ("嫌疑人X的献身", "东野圭吾", "/static/covers/suspect-x.png"),
            "bookhigashinomalice000000001": ("恶意", "东野圭吾", "/static/covers/malice.png"),
        }

        for bid, (title, author, cover_path) in expected.items():
            book = db.get(Book, bid)
            assert book is not None
            assert book.bname == title
            assert book.author == author
            assert book.image_w == cover_path
            assert book.image_b == cover_path
            assert (FRONTEND_STATIC / cover_path.removeprefix("/static/")).is_file()

        higashino_titles = {
            book.bname
            for book in db.query(Book).filter(Book.author == "东野圭吾", Book.cid == mystery.cid).all()
        }
        assert {"白夜行", "嫌疑人X的献身", "恶意"}.issubset(higashino_titles)
    finally:
        db.close()
