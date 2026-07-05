from pathlib import Path


APP_FILE = Path(__file__).resolve().parents[2] / "bookstore_frontend" / "src" / "App.vue"


def test_frontend_uses_warm_sunlit_global_theme():
    source = APP_FILE.read_text(encoding="utf-8")

    assert "--page-bg" in source
    assert "--panel-bg" in source
    assert "linear-gradient(135deg, #fff8ec" in source
    assert "#f6ead7" in source
    assert "box-shadow" in source
