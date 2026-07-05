# Bookstore Frontend API Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the member-facing bookstore API with users, categories, books, cart, and orders.

**Architecture:** FastAPI routes call a single in-memory store. Pydantic schemas keep request and response shapes explicit. Tests exercise the public HTTP API with seeded data.

**Tech Stack:** Python, FastAPI, Pydantic, pytest, httpx.

---

### Task 1: Frontend Flow API

**Files:**
- Create: `app/__init__.py`
- Create: `app/schemas.py`
- Create: `app/store.py`
- Create: `app/routers.py`
- Modify: `main.py`
- Create: `tests/test_frontend_flow.py`

- [ ] Write failing API tests for registration, activation, login, category listing, book listing/detail, cart operations, order creation, payment, cancellation, and receipt confirmation.
- [ ] Run tests and verify they fail because endpoints do not exist yet.
- [ ] Implement schemas, in-memory store, routers, and app assembly.
- [ ] Run tests and verify they pass.
- [ ] Run compile check.
