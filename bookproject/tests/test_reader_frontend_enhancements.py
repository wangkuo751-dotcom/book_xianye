from pathlib import Path


READER_FILE = Path(__file__).resolve().parents[2] / "bookstore_frontend" / "src" / "pages" / "member" / "reader.vue"


def test_reader_page_exposes_reading_experience_controls():
    source = READER_FILE.read_text(encoding="utf-8")

    assert "阅读设置" in source
    assert "字号" in source
    assert "背景" in source
    assert "夜间模式" in source
    assert "progress-bar" in source
    assert "scheduleAutoSave" in source
    assert "READER_SETTINGS_KEY" in source


def test_reader_page_supports_note_editing_and_colored_highlight_jumps():
    source = READER_FILE.read_text(encoding="utf-8")

    assert "editingNoteId" in source
    assert "startEditNote" in source
    assert "saveEditedNote" in source
    assert "cancelEditNote" in source
    assert "highlightColorClass" in source
    assert "jump-focus" in source
