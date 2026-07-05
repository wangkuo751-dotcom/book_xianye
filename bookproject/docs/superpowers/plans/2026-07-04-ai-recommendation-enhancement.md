# AI Recommendation Enhancement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a lightweight RAG-style personalized recommendation backend with book embeddings, reader profile embeddings, candidate retrieval, and recommendation caching.

**Architecture:** Keep the public AI endpoint unchanged. Build a new recommendation engine that converts the reader profile and books into deterministic embeddings, uses Chroma when available with an in-process fallback for tests and local development, checks a SQL cache before calling DeepSeek, and stores successful recommendation results. LangGraph is intentionally left as the next orchestration step.

**Tech Stack:** Python, FastAPI, SQLAlchemy, Alembic, DeepSeek, optional Chroma, pytest.

---

### Task 1: Tests First

**Files:**
- Create: `bookproject/tests/test_ai_recommendation_engine.py`
- Modify: `bookproject/tests/test_reading_profile_api.py`

- [ ] **Step 1: Add failing tests**

Add tests proving profile text is built from preferences and reading signals, candidate books are retrieved before model ranking, and repeated personalized recommendations use the SQL cache.

- [ ] **Step 2: Run focused tests**

Run: `python -m pytest tests/test_ai_recommendation_engine.py tests/test_reading_profile_api.py::test_personalized_recommendations_use_cache_after_first_call -q`

Expected: FAIL because the engine and cache table do not exist.

### Task 2: Cache Schema

**Files:**
- Modify: `bookproject/app/models.py`
- Create: `bookproject/alembic/versions/0005_ai_recommendation_cache.py`
- Modify: `bookproject/tests/test_database_models.py`

- [ ] **Step 1: Add `AIRecommendationCache` model**

Fields: `cacheId`, `uid`, `cacheKey`, `profileHash`, `query`, `resultJson`, `createdAt`.

- [ ] **Step 2: Add migration**

Create `t_ai_recommendation_cache` with a unique cache key.

- [ ] **Step 3: Run model tests**

Run: `python -m pytest tests/test_database_models.py tests/test_alembic_migrations.py -q`

Expected: PASS.

### Task 3: Recommendation Engine

**Files:**
- Create: `bookproject/app/recommendation_engine.py`
- Modify: `bookproject/app/db_store.py`
- Modify: `bookproject/app/llm.py`
- Modify: `bookproject/app/routers.py`
- Modify: `bookproject/requirements.txt`

- [ ] **Step 1: Add deterministic embedding and Chroma-ready vector retrieval**

Implement profile/book text builders, deterministic embeddings, cosine similarity fallback, and optional Chroma client usage.

- [ ] **Step 2: Add cache store methods**

Implement `get_ai_recommendation_cache` and `save_ai_recommendation_cache`.

- [ ] **Step 3: Route personalized recommendations through the enhanced engine**

Check cache, retrieve candidate books, call DeepSeek with candidate context, save result.

- [ ] **Step 4: Run focused tests**

Run: `python -m pytest tests/test_ai_recommendation_engine.py tests/test_reading_profile_api.py -q`

Expected: PASS.

### Task 4: Verification

**Files:**
- No new files.

- [ ] **Step 1: Run backend tests**

Run: `python -m pytest -q`

Expected: PASS.

- [ ] **Step 2: Compile backend**

Run: `python -m compileall app`

Expected: PASS.
