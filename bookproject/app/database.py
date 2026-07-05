from __future__ import annotations

import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, sessionmaker


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./bookstore.db")
BASE_DIR = Path(__file__).resolve().parent.parent

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def run_migrations(revision: str = "head") -> None:
    command.upgrade(_alembic_config(), revision)


def run_migrations_downgrade(revision: str = "base") -> None:
    command.downgrade(_alembic_config(), revision)
    if revision == "base":
        with engine.begin() as connection:
            connection.execute(text("DROP TABLE IF EXISTS alembic_version"))


def reset_database(seed: bool = True) -> None:
    from app.seed import seed_initial_data

    engine.dispose()
    if _has_alembic_revision():
        run_migrations_downgrade("base")
    else:
        engine.dispose()
        _remove_sqlite_database_file()
    run_migrations("head")
    if seed:
        db = SessionLocal()
        try:
            seed_initial_data(db)
        finally:
            db.close()


def initialize_database() -> None:
    from app.seed import seed_initial_data

    run_migrations("head")
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _alembic_config() -> Config:
    config = Config(str(BASE_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BASE_DIR / "alembic"))
    config.set_main_option("sqlalchemy.url", DATABASE_URL)
    return config


def _has_alembic_revision() -> bool:
    if "alembic_version" not in inspect(engine).get_table_names():
        return False
    with engine.connect() as connection:
        version = connection.execute(text("SELECT version_num FROM alembic_version LIMIT 1")).scalar()
    return bool(version)


def _remove_sqlite_database_file() -> None:
    url = make_url(DATABASE_URL)
    if url.drivername.split("+", 1)[0] != "sqlite" or not url.database or url.database == ":memory:":
        return
    database_path = Path(url.database)
    if not database_path.is_absolute():
        database_path = BASE_DIR / database_path
    if database_path.exists():
        database_path.unlink()
