from pathlib import Path


FRONTEND = Path(__file__).resolve().parents[2] / "bookstore_frontend" / "src" / "pages"


def test_member_book_pages_render_seeded_cover_images():
    books_page = (FRONTEND / "member" / "books.vue").read_text(encoding="utf-8")
    detail_page = (FRONTEND / "member" / "book-detail.vue").read_text(encoding="utf-8")

    assert "coverOf(book)" in books_page
    assert "book-cover-image" in books_page
    assert "compact-cover-image" in books_page
    assert ":src=\"coverOf(book)\"" in books_page

    assert "coverOf(book)" in detail_page
    assert "book-cover-image" in detail_page
    assert ":src=\"coverOf(book)\"" in detail_page


def test_admin_books_page_shows_and_edits_cover_paths():
    admin_page = (FRONTEND / "admin" / "books.vue").read_text(encoding="utf-8")

    assert "form.image_w" in admin_page
    assert "form.image_b" in admin_page
    assert "admin-cover-image" in admin_page
    assert ":src=\"coverOf(book)\"" in admin_page


def test_admin_book_form_labels_cover_fields_clearly():
    admin_page = (FRONTEND / "admin" / "books.vue").read_text(encoding="utf-8")

    assert "大封面路径" in admin_page
    assert "小封面路径" in admin_page
    assert "当前封面预览" in admin_page
    assert "未选择分类" in admin_page
