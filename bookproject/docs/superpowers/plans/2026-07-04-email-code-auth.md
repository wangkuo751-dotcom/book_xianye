# Email Code Auth Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add email verification-code registration and login while preserving password login.

**Architecture:** A new `t_email_verification_code` table stores hashed 6-digit codes by email and purpose. Backend exposes send-code, register-with-code, and login-with-code endpoints; frontend register/login pages use these endpoints in dev mode where the code is returned as `devCode`.

**Tech Stack:** FastAPI, SQLAlchemy, Alembic, pytest, Vue 3/uni-app.

---

### Task 1: Backend Tests

**Files:**
- Create: `tests/test_email_code_auth.py`

- [ ] Add tests for sending a register code, completing registration, password login by email, sending login code, login by code, used-code rejection, and invalid-code rejection.
- [ ] Run `python -m pytest tests/test_email_code_auth.py -q` and confirm failures because endpoints and model do not exist.

### Task 2: Backend Implementation

**Files:**
- Modify: `app/models.py`
- Create: `alembic/versions/0003_email_verification_codes.py`
- Modify: `app/schemas.py`
- Modify: `app/db_store.py`
- Modify: `app/routers.py`
- Modify: `tests/test_database_models.py`

- [ ] Add `EmailVerificationCode` model and migration.
- [ ] Add Pydantic request schemas.
- [ ] Implement code generation, hashing, verification, register-with-code, and login-with-code.
- [ ] Make `/users/login` accept login name or email in the existing `loginname` field.

### Task 3: Frontend Implementation

**Files:**
- Modify: `bookstore_frontend/src/common/api.js`
- Modify: `bookstore_frontend/src/pages/member/register.vue`
- Modify: `bookstore_frontend/src/pages/member/login.vue`

- [ ] Add API methods.
- [ ] Change register page to email-code first, then password setup.
- [ ] Change login page to support password mode and email-code mode.

### Task 4: Verification

- [ ] Run `python -m pytest`.
- [ ] Run `python -m compileall -q app tests main.py`.
- [ ] Run `python -m alembic current`.
- [ ] Run `pnpm build:h5`.
- [ ] Restart backend and smoke-test send-code/register/login.
