# Alembic Strict Migrations Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the backend from SQLAlchemy `create_all/drop_all` table management to a strict Alembic migration workflow.

**Architecture:** Alembic owns schema creation and teardown through versioned migrations. `initialize_database()` and `reset_database()` call Alembic upgrade/downgrade, then seed data, while `Base.metadata` remains only as model metadata for Alembic autogenerate.

**Tech Stack:** Python, FastAPI, SQLAlchemy, Alembic, SQLite for local/test database.

---

### Task 1: Regression Tests

**Files:**
- Create: `tests/test_alembic_migrations.py`
- Modify: `tests/test_database_models.py`

- [ ] Add tests that import `run_migrations` / `run_migrations_downgrade`, assert `alembic_version` exists after reset, and assert database tests no longer call `Base.metadata.create_all`.
- [ ] Run `python -m pytest tests/test_alembic_migrations.py -q` and confirm it fails because the Alembic helpers do not exist yet.

### Task 2: Alembic Runtime

**Files:**
- Modify: `requirements.txt`
- Create: `alembic.ini`
- Create: `alembic/env.py`
- Create: `alembic/versions/0001_initial_schema.py`
- Modify: `app/database.py`

- [ ] Add Alembic dependency and local runtime files.
- [ ] Add `run_migrations()` and `run_migrations_downgrade()` in `app/database.py`.
- [ ] Remove `create_tables()`, `drop_tables()`, and `ensure_book_preview_columns()` from the runtime path.
- [ ] Make `reset_database()` call Alembic downgrade base, upgrade head, then seed.
- [ ] Make `initialize_database()` call Alembic upgrade head, then seed.

### Task 3: Verification

**Files:**
- Modify tests as needed to use the migration-backed reset path.

- [ ] Run `python -m pytest`.
- [ ] Run `python -m compileall -q app tests main.py`.
- [ ] Run `pnpm build:h5`.
- [ ] Restart local backend and smoke test `/users/login` plus a protected endpoint.
