# 闲页 SPACE 免费试读 MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a minimum viable free-preview reading flow powered by the existing DeepSeek recommendation API.

**Architecture:** Extend the existing FastAPI + SQLAlchemy backend with preview fields on `Book` and a read-only preview endpoint. Extend the uni-app member pages with a brand logo, AI recommendation form, free-preview badges, and a preview panel on book detail.

**Tech Stack:** Python, FastAPI, SQLAlchemy, SQLite for current dev database, Vue 3, uni-app, DeepSeek via existing backend AI endpoints.

---

### Task 1: Backend Preview API

**Files:**
- Modify: `app/models.py`
- Modify: `app/seed.py`
- Modify: `app/db_store.py`
- Modify: `app/routers.py`
- Test: `tests/test_reading_preview_api.py`

- [ ] Write failing tests for book detail preview fields and `GET /books/{book_id}/preview`.
- [ ] Add `isFree`, `previewTitle`, and `previewContent` to `Book`.
- [ ] Seed preview content for existing books.
- [ ] Include preview metadata in book dictionaries.
- [ ] Add store and router functions for preview.
- [ ] Run `pytest tests/test_reading_preview_api.py -q`.

### Task 2: Frontend Reading MVP

**Files:**
- Modify: `bookstore_frontend/src/common/api.js`
- Modify: `bookstore_frontend/src/pages/member/books.vue`
- Modify: `bookstore_frontend/src/pages/member/book-detail.vue`
- Add: `bookstore_frontend/src/static/xianye-logo.png`

- [ ] Copy the uploaded logo into the frontend static assets.
- [ ] Add `aiApi.recommendBooks` and `catalogApi.preview`.
- [ ] Add an AI recommendation panel to the member book list.
- [ ] Show free-preview badges on book cards.
- [ ] Add preview loading and display to book detail.
- [ ] Run `pnpm build:h5`.

### Task 3: Verification

**Files:**
- No production files.

- [ ] Run full backend tests with `pytest`.
- [ ] Run Python compile check for `app tests main.py`.
- [ ] Build frontend H5.
- [ ] Open the local app and verify the homepage loads.
