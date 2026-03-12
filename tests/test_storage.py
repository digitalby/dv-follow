import tempfile
from datetime import datetime
from pathlib import Path

from dv_follow.models import Case, StatusResult
from dv_follow.storage import Storage


def _make_result(status: str = "Not selected", selected: bool = False) -> StatusResult:
    return StatusResult(
        case=Case(
            confirmation_number="2026000012345",
            last_name="DOE",
            year_of_birth=1990,
            label="Test",
        ),
        status_text=status,
        selected=selected,
        timestamp=datetime.now(),
        screenshot_path=None,
    )


def test_save_and_retrieve():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = str(Path(tmpdir) / "test.db")
        store = Storage(db_path)

        result = _make_result()
        store.save_result(result)

        last = store.get_last_result("2026000012345")
        assert last is not None
        assert last["confirmation_number"] == "2026000012345"
        assert last["status_text"] == "Not selected"
        assert last["selected"] == 0

        store.close()


def test_has_changed_first_check():
    with tempfile.TemporaryDirectory() as tmpdir:
        store = Storage(str(Path(tmpdir) / "test.db"))
        result = _make_result()
        assert store.has_changed(result) is True
        store.close()


def test_has_changed_same_status():
    with tempfile.TemporaryDirectory() as tmpdir:
        store = Storage(str(Path(tmpdir) / "test.db"))
        result = _make_result()
        store.save_result(result)
        assert store.has_changed(result) is False
        store.close()


def test_has_changed_different_status():
    with tempfile.TemporaryDirectory() as tmpdir:
        store = Storage(str(Path(tmpdir) / "test.db"))
        store.save_result(_make_result("Not selected", False))
        new_result = _make_result("Has been selected", True)
        assert store.has_changed(new_result) is True
        store.close()


def test_get_history():
    with tempfile.TemporaryDirectory() as tmpdir:
        store = Storage(str(Path(tmpdir) / "test.db"))
        store.save_result(_make_result("Status A"))
        store.save_result(_make_result("Status B"))

        history = store.get_history("2026000012345")
        assert len(history) == 2
        # Most recent first
        assert history[0]["status_text"] == "Status B"
        store.close()


def test_no_history():
    with tempfile.TemporaryDirectory() as tmpdir:
        store = Storage(str(Path(tmpdir) / "test.db"))
        history = store.get_history("9999999999999")
        assert history == []
        store.close()
