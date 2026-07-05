# Reader Model Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a complete backend reader model for chapter-level progress, bookmarks, notes, and highlights.

**Architecture:** Keep existing `t_book_chapter` as the chapter and content source. Extend `t_reading_progress` with chapter and paragraph position, then add focused reader annotation tables owned by user/book/chapter. Expose JWT-protected endpoints under `/reading/*` and keep existing progress behavior backward compatible.

**Tech Stack:** Python, FastAPI, SQLAlchemy, Alembic, pytest.

---

### Task 1: Reader API Tests

**Files:**
- Modify: `bookproject/tests/test_reading_profile_api.py`

- [ ] **Step 1: Add failing tests for chapter position and reader marks**

Add tests that save reading progress with `chapterId` and `paragraphIndex`, create/list/delete bookmarks, create/update/delete notes, and create/delete highlights.

- [ ] **Step 2: Run focused tests**

Run: `pytest tests/test_reading_profile_api.py -q`

Expected: FAIL because the new schemas and endpoints do not exist yet.

### Task 2: Database Model And Migration

**Files:**
- Modify: `bookproject/app/models.py`
- Create: `bookproject/alembic/versions/0004_reader_model.py`
- Modify: `bookproject/tests/test_database_models.py`

- [ ] **Step 1: Extend models**

Add nullable `chapterId` and integer `paragraphIndex` to `ReadingProgress`. Add `ReadingBookmark`, `ReadingNote`, and `ReadingHighlight` SQLAlchemy models.

- [ ] **Step 2: Add Alembic migration**

Add migration `0004_reader_model` to alter `t_reading_progress` and create reader mark tables with user, book, and chapter foreign keys.

- [ ] **Step 3: Run model tests**

Run: `pytest tests/test_database_models.py tests/test_alembic_migrations.py -q`

Expected: PASS after migration/model alignment.

### Task 3: Schemas, Store, And Routes

**Files:**
- Modify: `bookproject/app/schemas.py`
- Modify: `bookproject/app/db_store.py`
- Modify: `bookproject/app/routers.py`

- [ ] **Step 1: Add request schemas**

Add schemas for progress position, bookmarks, notes, note update, and highlights.

- [ ] **Step 2: Add store methods**

Implement create/list/delete for bookmarks and highlights, create/list/update/delete for notes, and enhanced progress save/list serialization.

- [ ] **Step 3: Add protected routes**

Add JWT-protected endpoints under `/reading/bookmarks`, `/reading/notes`, and `/reading/highlights`. Update `/reading/progress` to accept chapter and paragraph fields.

- [ ] **Step 4: Run focused API tests**

Run: `pytest tests/test_reading_profile_api.py -q`

Expected: PASS.

### Task 4: Verification

**Files:**
- No new files.

- [ ] **Step 1: Run backend test suite**

Run: `pytest -q`

Expected: PASS.

- [ ] **Step 2: Compile backend**

Run: `python -m compileall app`

Expected: PASS.
