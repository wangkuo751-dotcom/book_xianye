from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


PASSWORD_PREFIX = "pbkdf2_sha256"
TOKEN_TYPE = "bearer"
TOKEN_EXPIRES_SECONDS = 60 * 60 * 24
_bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = _password_digest(password, salt)
    return f"{PASSWORD_PREFIX}${salt}${digest}"


def verify_password(password: str, stored_password: str) -> bool:
    parts = stored_password.split("$")
    if len(parts) != 3 or parts[0] != PASSWORD_PREFIX:
        return hmac.compare_digest(password, stored_password)
    _, salt, digest = parts
    return hmac.compare_digest(_password_digest(password, salt), digest)


def password_needs_rehash(stored_password: str) -> bool:
    return not stored_password.startswith(f"{PASSWORD_PREFIX}$")


def create_access_token(uid: str, loginname: str) -> str:
    now = int(time.time())
    payload = {"sub": uid, "loginname": loginname, "iat": now, "exp": now + TOKEN_EXPIRES_SECONDS}
    header = {"alg": "HS256", "typ": "JWT"}
    signing_input = f"{_b64_json(header)}.{_b64_json(payload)}"
    signature = _b64_bytes(_sign(signing_input))
    return f"{signing_input}.{signature}"


def decode_access_token(token: str) -> dict[str, Any]:
    parts = token.split(".")
    if len(parts) != 3:
        raise _credentials_error()
    signing_input = f"{parts[0]}.{parts[1]}"
    expected_signature = _b64_bytes(_sign(signing_input))
    if not hmac.compare_digest(expected_signature, parts[2]):
        raise _credentials_error()
    try:
        payload = json.loads(_b64_decode(parts[1]).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise _credentials_error() from None
    if int(payload.get("exp", 0)) < int(time.time()):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="token expired")
    if not payload.get("sub"):
        raise _credentials_error()
    return payload


def get_current_user_payload(credentials: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> dict[str, Any]:
    if credentials is None or credentials.scheme.lower() != TOKEN_TYPE:
        raise _credentials_error()
    return decode_access_token(credentials.credentials)


def require_same_user(uid: str, current_user: dict[str, Any]) -> str:
    token_uid = current_user["sub"]
    if token_uid != uid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="cannot access another user's data")
    return token_uid


def _password_digest(password: str, salt: str) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def _secret_key() -> bytes:
    return os.getenv("JWT_SECRET_KEY", "xianye-space-dev-secret").encode("utf-8")


def _sign(value: str) -> bytes:
    return hmac.new(_secret_key(), value.encode("ascii"), hashlib.sha256).digest()


def _b64_json(value: dict[str, Any]) -> str:
    return _b64_bytes(json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def _b64_bytes(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _b64_decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def _credentials_error() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
