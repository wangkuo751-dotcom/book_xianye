# Bookstore Admin API Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add administrator API endpoints for category, book, and order management.

**Architecture:** Extend the existing FastAPI router and in-memory store. Keep admin routes under `/admin/...` so frontend admin pages can call a separate backend surface.

**Tech Stack:** Python, FastAPI, Pydantic, pytest, httpx.

---

### Task 1: Admin API

**Files:**
- Modify: `app/schemas.py`
- Modify: `app/store.py`
- Modify: `app/routers.py`
- Create: `tests/test_admin_flow.py`

- [ ] Write failing tests for admin login/logout, category CRUD, book CRUD, order list/detail, order shipment, and order cancellation.
- [ ] Run tests and verify they fail because admin endpoints do not exist.
- [ ] Add admin request schemas.
- [ ] Add admin store methods using the shared in-memory data.
- [ ] Add `/admin/...` routes.
- [ ] Run all tests and verify they pass.
- [ ] Run Python compile check.
