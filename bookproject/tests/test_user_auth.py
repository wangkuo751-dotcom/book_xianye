from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.models import User
from main import app


def _register_activate_login(client: TestClient, loginname: str = "auth-user") -> tuple[str, str]:
    registered = client.post(
        "/users/register",
        json={"loginname": loginname, "loginpass": "old-pass", "email": f"{loginname}@example.com"},
    ).json()
    client.post("/users/activate", json={"activationCode": registered["activationCode"]})
    logged_in = client.post("/users/login", json={"loginname": loginname, "loginpass": "old-pass"}).json()
    return logged_in["uid"], logged_in["accessToken"]


def test_register_hashes_password_and_login_returns_bearer_token():
    client = TestClient(app)

    uid, token = _register_activate_login(client)

    assert token
    login_payload = client.post("/users/login", json={"loginname": "auth-user", "loginpass": "old-pass"}).json()
    assert login_payload["tokenType"] == "bearer"
    assert login_payload["accessToken"] != "old-pass"
    assert login_payload["uid"] == uid

    db = SessionLocal()
    try:
        stored = db.get(User, uid)
        assert stored.loginpass != "old-pass"
        assert stored.loginpass.startswith("pbkdf2_sha256$")
    finally:
        db.close()


def test_private_reading_endpoint_requires_token_and_matches_uid():
    client = TestClient(app)
    uid, token = _register_activate_login(client, "reader-one")
    other_uid, _ = _register_activate_login(client, "reader-two")

    missing_token = client.get("/reading/preferences", params={"uid": uid})
    assert missing_token.status_code == 401

    own_response = client.get("/reading/preferences", params={"uid": uid}, headers={"Authorization": f"Bearer {token}"})
    assert own_response.status_code == 200
    assert own_response.json()["uid"] == uid

    cross_user = client.get("/reading/preferences", params={"uid": other_uid}, headers={"Authorization": f"Bearer {token}"})
    assert cross_user.status_code == 403


def test_change_password_requires_token_and_rehashes_new_password():
    client = TestClient(app)
    uid, token = _register_activate_login(client, "password-user")

    no_token = client.post(
        "/users/change-password",
        json={"uid": uid, "oldPassword": "old-pass", "newPassword": "new-pass"},
    )
    assert no_token.status_code == 401

    changed = client.post(
        "/users/change-password",
        json={"uid": uid, "oldPassword": "old-pass", "newPassword": "new-pass"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert changed.status_code == 200

    old_login = client.post("/users/login", json={"loginname": "password-user", "loginpass": "old-pass"})
    assert old_login.status_code == 401

    new_login = client.post("/users/login", json={"loginname": "password-user", "loginpass": "new-pass"})
    assert new_login.status_code == 200
    assert new_login.json()["accessToken"]
