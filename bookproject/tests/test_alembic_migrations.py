from pathlib import Path

from sqlalchemy import inspect

from app.database import engine, reset_database, run_migrations, run_migrations_downgrade
from app.models import Admin, Book, Category
from app.database import SessionLocal


def test_reset_database_rebuilds_schema_through_alembic_and_seeds_data():
    reset_database()

    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    assert "alembic_version" in tables
    assert {
        "t_user",
        "t_category",
        "t_book",
        "t_cartitem",
        "t_order",
        "t_orderitem",
        "t_admin",
        "t_reading_preference",
        "t_reading_favorite",
        "t_reading_history",
        "t_reading_progress",
        "t_ai_recommendation_cache",
    }.issubset(tables)

    db = SessionLocal()
    try:
        assert db.query(Admin).filter_by(adminname="admin").count() == 1
        assert db.query(Category).count() >= 4
        assert db.query(Book).count() >= 8
    finally:
        db.close()


def test_alembic_can_downgrade_to_empty_schema_and_upgrade_back_to_head():
    run_migrations_downgrade("base")
    assert inspect(engine).get_table_names() == []

    run_migrations("head")
    tables = set(inspect(engine).get_table_names())
    assert "alembic_version" in tables
    assert "t_book" in tables


def test_runtime_database_module_no_longer_uses_metadata_create_or_drop_all():
    source = Path("app/database.py").read_text(encoding="utf-8")

    assert ".create_all(" not in source
    assert ".drop_all(" not in source
