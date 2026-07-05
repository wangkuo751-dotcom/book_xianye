from sqlalchemy import inspect

from app.database import SessionLocal, engine
from app.models import Admin, Book, Category, User
from app.seed import seed_initial_data


def _session():
    return engine, SessionLocal()


def test_database_contains_required_tables_and_columns():
    engine, session = _session()
    try:
        inspector = inspect(engine)

        table_names = set(inspector.get_table_names())
        assert "alembic_version" in table_names
        assert table_names - {"alembic_version"} == {
            "t_user",
            "t_category",
            "t_book",
            "t_cartitem",
            "t_order",
            "t_orderitem",
            "t_book_chapter",
            "t_email_verification_code",
            "t_admin",
            "t_reading_preference",
            "t_reading_favorite",
            "t_reading_history",
            "t_reading_progress",
            "t_reading_bookmark",
            "t_reading_note",
            "t_reading_highlight",
            "t_ai_recommendation_cache",
        }
        assert [column["name"] for column in inspector.get_columns("t_user")] == [
            "uid",
            "loginname",
            "loginpass",
            "email",
            "status",
            "activationCode",
        ]
        assert [column["name"] for column in inspector.get_columns("t_category")] == [
            "cid",
            "cname",
            "pid",
            "desc",
            "orderBy",
        ]
        assert [column["name"] for column in inspector.get_columns("t_book")] == [
            "bid",
            "bname",
            "author",
            "price",
            "currPrice",
            "discount",
            "press",
            "edition",
            "pageNum",
            "wordNum",
            "printtime",
            "booksize",
            "paper",
            "cid",
            "image_w",
            "image_b",
            "isFree",
            "previewTitle",
            "previewContent",
            "orderBy",
            "contentSource",
            "copyrightStatus",
            "licenseName",
            "licenseUrl",
            "sourceUrl",
            "canReadFullText",
        ]
        assert [column["name"] for column in inspector.get_columns("t_book_chapter")] == [
            "chapterId",
            "bid",
            "title",
            "content",
            "wordCount",
            "sourceUrl",
            "orderBy",
        ]
        assert [column["name"] for column in inspector.get_columns("t_cartitem")] == [
            "cartItemId",
            "quantity",
            "bid",
            "uid",
            "orderBy",
        ]
        assert [column["name"] for column in inspector.get_columns("t_order")] == [
            "oid",
            "ordertime",
            "total",
            "status",
            "address",
            "uid",
        ]
        assert [column["name"] for column in inspector.get_columns("t_orderitem")] == [
            "orderItemId",
            "quantity",
            "subtotal",
            "bid",
            "bname",
            "currPrice",
            "image_b",
            "oid",
        ]
        assert [column["name"] for column in inspector.get_columns("t_admin")] == [
            "adminId",
            "adminname",
            "adminpwd",
        ]
        assert [column["name"] for column in inspector.get_columns("t_email_verification_code")] == [
            "codeId",
            "email",
            "codeHash",
            "purpose",
            "expiresAt",
            "used",
            "createdAt",
        ]
        assert [column["name"] for column in inspector.get_columns("t_ai_recommendation_cache")] == [
            "cacheId",
            "uid",
            "cacheKey",
            "profileHash",
            "query",
            "resultJson",
            "createdAt",
        ]
        assert [column["name"] for column in inspector.get_columns("t_reading_preference")] == [
            "uid",
            "topics",
            "moods",
            "goal",
        ]
        assert [column["name"] for column in inspector.get_columns("t_reading_favorite")] == [
            "favoriteId",
            "uid",
            "bid",
            "createdAt",
        ]
        assert [column["name"] for column in inspector.get_columns("t_reading_history")] == [
            "historyId",
            "uid",
            "bid",
            "action",
            "progressPercent",
            "createdAt",
        ]
        assert [column["name"] for column in inspector.get_columns("t_reading_progress")] == [
            "progressId",
            "uid",
            "bid",
            "progressPercent",
            "updatedAt",
            "chapterId",
            "paragraphIndex",
        ]
        assert [column["name"] for column in inspector.get_columns("t_reading_bookmark")] == [
            "bookmarkId",
            "uid",
            "bid",
            "chapterId",
            "paragraphIndex",
            "note",
            "createdAt",
        ]
        assert [column["name"] for column in inspector.get_columns("t_reading_note")] == [
            "noteId",
            "uid",
            "bid",
            "chapterId",
            "paragraphIndex",
            "selectedText",
            "note",
            "createdAt",
            "updatedAt",
        ]
        assert [column["name"] for column in inspector.get_columns("t_reading_highlight")] == [
            "highlightId",
            "uid",
            "bid",
            "chapterId",
            "paragraphIndex",
            "selectedText",
            "color",
            "createdAt",
        ]
    finally:
        session.close()


def test_database_foreign_keys_match_bookstore_relationships():
    engine, session = _session()
    try:
        inspector = inspect(engine)

        assert _foreign_keys(inspector, "t_category") == {"pid": ("t_category", "cid")}
        assert _foreign_keys(inspector, "t_book") == {"cid": ("t_category", "cid")}
        assert _foreign_keys(inspector, "t_book_chapter") == {"bid": ("t_book", "bid")}
        assert _foreign_keys(inspector, "t_cartitem") == {
            "bid": ("t_book", "bid"),
            "uid": ("t_user", "uid"),
        }
        assert _foreign_keys(inspector, "t_order") == {"uid": ("t_user", "uid")}
        assert _foreign_keys(inspector, "t_orderitem") == {
            "bid": ("t_book", "bid"),
            "oid": ("t_order", "oid"),
        }
        assert _foreign_keys(inspector, "t_reading_preference") == {"uid": ("t_user", "uid")}
        assert _foreign_keys(inspector, "t_reading_favorite") == {
            "uid": ("t_user", "uid"),
            "bid": ("t_book", "bid"),
        }
        assert _foreign_keys(inspector, "t_reading_history") == {
            "uid": ("t_user", "uid"),
            "bid": ("t_book", "bid"),
        }
        assert _foreign_keys(inspector, "t_reading_progress") == {
            "uid": ("t_user", "uid"),
            "bid": ("t_book", "bid"),
            "chapterId": ("t_book_chapter", "chapterId"),
        }
        assert _foreign_keys(inspector, "t_reading_bookmark") == {
            "uid": ("t_user", "uid"),
            "bid": ("t_book", "bid"),
            "chapterId": ("t_book_chapter", "chapterId"),
        }
        assert _foreign_keys(inspector, "t_reading_note") == {
            "uid": ("t_user", "uid"),
            "bid": ("t_book", "bid"),
            "chapterId": ("t_book_chapter", "chapterId"),
        }
        assert _foreign_keys(inspector, "t_reading_highlight") == {
            "uid": ("t_user", "uid"),
            "bid": ("t_book", "bid"),
            "chapterId": ("t_book_chapter", "chapterId"),
        }
        assert _foreign_keys(inspector, "t_ai_recommendation_cache") == {"uid": ("t_user", "uid")}
    finally:
        session.close()


def test_seed_initial_data_creates_admin_categories_and_books():
    _, session = _session()
    try:
        seed_initial_data(session)

        assert session.query(Admin).filter_by(adminname="admin").one().adminpwd == "admin123"
        qq_user = session.query(User).filter_by(email="3166314236@qq.com").one()
        assert qq_user.loginname == "qq_user"
        assert qq_user.status is True
        assert qq_user.loginpass != "qq123456"
        assert session.query(User).filter_by(loginname="test_reader").one().status is True
        assert session.query(User).filter_by(loginname="test_guest").one().status is True
        assert session.query(Category).count() >= 2
        assert session.query(Book).count() >= 3
        assert session.query(User).count() >= 3
    finally:
        session.close()


def _foreign_keys(inspector, table_name):
    result = {}
    for foreign_key in inspector.get_foreign_keys(table_name):
        result[foreign_key["constrained_columns"][0]] = (
            foreign_key["referred_table"],
            foreign_key["referred_columns"][0],
        )
    return result
