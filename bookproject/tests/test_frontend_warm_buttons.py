from pathlib import Path


SRC = Path(__file__).resolve().parents[2] / "bookstore_frontend" / "src"


def test_global_buttons_use_compact_rectangular_style():
    source = (SRC / "App.vue").read_text(encoding="utf-8")

    assert "--button-bg" in source
    assert "--button-border" in source
    assert "border-radius: 6px !important" in source
    assert "background: #2563eb" in source
    assert "box-shadow: none" in source
    assert ".text-btn" in source


def test_auth_buttons_use_normal_button_height():
    login_source = (SRC / "pages" / "member" / "login.vue").read_text(encoding="utf-8")
    register_source = (SRC / "pages" / "member" / "register.vue").read_text(encoding="utf-8")

    for source in (login_source, register_source):
        assert "height: 48px" in source
        assert "border-radius: 6px" in source
        assert "background: #2563eb" in source
