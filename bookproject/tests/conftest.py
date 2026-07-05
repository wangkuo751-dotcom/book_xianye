import pytest

from app.database import reset_database


@pytest.fixture(autouse=True)
def clean_database(monkeypatch):
    monkeypatch.setenv("MAIL_DISABLE_SEND", "true")
    reset_database()
