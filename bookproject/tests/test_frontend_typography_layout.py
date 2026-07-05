from pathlib import Path


SRC = Path(__file__).resolve().parents[2] / "bookstore_frontend" / "src"


def test_global_typography_has_clear_scale_and_spacing():
    source = (SRC / "App.vue").read_text(encoding="utf-8")

    assert "--font-body" in source
    assert "--font-title" in source
    assert "--font-small" in source
    assert "--page-max" in source
    assert "line-height: 1.65" in source
    assert "letter-spacing: 0" in source


def test_admin_books_layout_exposes_readable_book_meta():
    source = (SRC / "pages" / "admin" / "books.vue").read_text(encoding="utf-8")

    assert "book-main" in source
    assert "book-price" in source
    assert "book-actions" in source
    assert "form-actions" in source
