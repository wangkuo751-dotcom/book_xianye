# Test Only Reading Content Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add backend support for full-text test-only reading content with source/status metadata and chapter APIs.

**Architecture:** Books keep content source and copyright/test-use metadata; chapters live in `t_book_chapter` and are returned only for books marked full-text readable. Alembic migration `0002` owns schema changes, seed data owns small original/test chapters, and store/router expose chapter list/detail endpoints.

**Tech Stack:** Python, FastAPI, SQLAlchemy, Alembic, pytest.

---

### Task 1: Failing Tests

**Files:**
- Create: `tests/test_full_text_reading_api.py`
- Modify: `tests/test_database_models.py`

- [ ] Add tests for `t_book_chapter`, book metadata columns, seeded `test_only` books, chapter list/detail endpoints, and restricted full-text behavior.
- [ ] Run `python -m pytest tests/test_full_text_reading_api.py tests/test_database_models.py -q` and confirm failures because models/routes/migration do not exist yet.

### Task 2: Schema and Migration

**Files:**
- Modify: `app/models.py`
- Create: `alembic/versions/0002_reading_content.py`
- Modify: `tests/test_database_models.py`

- [ ] Add book metadata columns: `contentSource`, `copyrightStatus`, `licenseName`, `licenseUrl`, `sourceUrl`, `canReadFullText`.
- [ ] Add `BookChapter` model and migration table.
- [ ] Make database model tests pass through Alembic.

### Task 3: Store, Routes, and Seed

**Files:**
- Modify: `app/db_store.py`
- Modify: `app/routers.py`
- Modify: `app/seed.py`

- [ ] Include metadata in book dictionaries and personalized recommendation profiles.
- [ ] Add `list_book_chapters()` and `get_book_chapter()` store methods.
- [ ] Add `GET /books/{book_id}/chapters` and `GET /books/{book_id}/chapters/{chapter_id}`.
- [ ] Seed small original `test_only` chapters for warm reading books.

### Task 4: Verification

**Files:**
- No new files.

- [ ] Run `python -m pytest`.
- [ ] Run `python -m compileall -q app tests main.py`.
- [ ] Run `python -m alembic current`.
- [ ] Run `pnpm build:h5`.
- [ ] Restart backend and smoke test one chapter endpoint.
