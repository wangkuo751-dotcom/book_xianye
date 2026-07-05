from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.models import EmailVerificationCode, User
from main import app


def test_register_with_email_code_and_password_login_by_email():
    client = TestClient(app)

    sent = client.post(
        "/users/email-code/send",
        json={"email": "code-user@example.com", "purpose": "register"},
    )
    assert sent.status_code == 200
    code = sent.json()["devCode"]
    assert len(code) == 6

    registered = client.post(
        "/users/register-with-email-code",
        json={
            "email": "code-user@example.com",
            "code": code,
            "loginname": "code-user",
            "loginpass": "pass123",
        },
    )
    assert registered.status_code == 201
    user = registered.json()
    assert user["email"] == "code-user@example.com"
    assert user["status"] is True
    assert "accessToken" in user

    db = SessionLocal()
    try:
        stored = db.query(User).filter_by(email="code-user@example.com").one()
        assert stored.loginpass != "pass123"
        assert db.query(EmailVerificationCode).filter_by(email="code-user@example.com", purpose="register").one().used is True
    finally:
        db.close()

    login = client.post("/users/login", json={"loginname": "code-user@example.com", "loginpass": "pass123"})
    assert login.status_code == 200
    assert login.json()["uid"] == user["uid"]


def test_email_code_login_uses_one_time_code():
    client = TestClient(app)
    register_code = client.post(
        "/users/email-code/send",
        json={"email": "login-code@example.com", "purpose": "register"},
    ).json()["devCode"]
    client.post(
        "/users/register-with-email-code",
        json={
            "email": "login-code@example.com",
            "code": register_code,
            "loginname": "login-code-user",
            "loginpass": "pass123",
        },
    )

    sent = client.post(
        "/users/email-code/send",
        json={"email": "login-code@example.com", "purpose": "login"},
    )
    assert sent.status_code == 200
    code = sent.json()["devCode"]

    login = client.post("/users/login/email-code", json={"email": "login-code@example.com", "code": code})
    assert login.status_code == 200
    assert login.json()["tokenType"] == "bearer"

    reused = client.post("/users/login/email-code", json={"email": "login-code@example.com", "code": code})
    assert reused.status_code == 401


def test_invalid_email_code_is_rejected():
    client = TestClient(app)

    client.post(
        "/users/email-code/send",
        json={"email": "bad-code@example.com", "purpose": "register"},
    )
    response = client.post(
        "/users/register-with-email-code",
        json={
            "email": "bad-code@example.com",
            "code": "000000",
            "loginname": "bad-code",
            "loginpass": "pass123",
        },
    )

    assert response.status_code == 401


def test_email_code_send_uses_configured_qq_smtp(monkeypatch):
    sent_messages = []

    class FakeSMTP:
        def __init__(self, host, port, timeout):
            self.host = host
            self.port = port
            self.timeout = timeout

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def login(self, username, password):
            self.username = username
            self.password = password

        def starttls(self):
            self.started_tls = True

        def send_message(self, message):
            sent_messages.append(
                {
                    "host": self.host,
                    "port": self.port,
                    "started_tls": self.started_tls,
                    "username": self.username,
                    "password": self.password,
                    "to": message["To"],
                    "subject": message["Subject"],
                    "body": message.get_content(),
                }
            )

    monkeypatch.setenv("MAIL_USERNAME", "3166314236@qq.com")
    monkeypatch.setenv("MAIL_PASSWORD", "qq-mail-auth-code")
    monkeypatch.setenv("MAIL_DISABLE_SEND", "false")
    monkeypatch.setattr("smtplib.SMTP", FakeSMTP)

    client = TestClient(app)
    sent = client.post(
        "/users/email-code/send",
        json={"email": "3166314236@qq.com", "purpose": "login"},
    )

    assert sent.status_code == 200
    assert "devCode" not in sent.json()
    assert sent_messages[0]["host"] == "smtp.qq.com"
    assert sent_messages[0]["port"] == 587
    assert sent_messages[0]["started_tls"] is True
    assert sent_messages[0]["username"] == "3166314236@qq.com"
    assert sent_messages[0]["password"] == "qq-mail-auth-code"
    assert sent_messages[0]["to"] == "3166314236@qq.com"
    assert "闲页 SPACE 验证码" in sent_messages[0]["subject"]
