from pathlib import Path

from app.store.session_store import SessionStore


def test_session_store_put_and_clear_keeps_records_in_memory(tmp_path: Path) -> None:
    store = SessionStore()
    before = {path.relative_to(tmp_path) for path in tmp_path.rglob("*")}

    store.put("session-1", {"opaque": True})
    assert store.get("session-1") == {"opaque": True}

    store.clear("session-1")
    assert store.get("session-1") is None

    after = {path.relative_to(tmp_path) for path in tmp_path.rglob("*")}
    assert after == before


def test_session_store_does_not_write_process_data_to_disk(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    store = SessionStore()

    store.put("session-2", {"cache": {}, "decisions": []})
    store.clear("session-2")

    written = [path for path in tmp_path.rglob("*") if path.is_file()]
    assert written == []
