import json
import pytest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from devlog import store


@pytest.fixture(autouse=True)
def tmp_store(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "STORE_PATH", tmp_path / "entries.json")


def test_add_entry_creates_file():
    entry = store.add_entry("did a thing", ["work"])
    assert store.STORE_PATH.exists()
    assert entry["message"] == "did a thing"
    assert entry["tags"] == ["work"]
    assert entry["project"] is None


def test_add_entry_with_project():
    entry = store.add_entry("ship it", ["work"], project="devlog")
    assert entry["project"] == "devlog"
    persisted = store.list_entries()[0]
    assert persisted["project"] == "devlog"


def test_existing_entries_without_project_field():
    """Entries written before the project field was added should not crash format."""
    store.add_entry("old entry", ["work"])
    entries = store.list_entries()
    entries[0].pop("project", None)
    store.STORE_PATH.write_text(json.dumps(entries))
    loaded = store.list_entries()
    assert loaded[0].get("project") is None


def test_list_entries_empty():
    assert store.list_entries() == []


def test_list_entries_limit():
    for i in range(5):
        store.add_entry(f"entry {i}", [])
    assert len(store.list_entries(limit=3)) == 3


def test_add_entry_persists():
    store.add_entry("first", [])
    store.add_entry("second", ["tag"])
    entries = store.list_entries()
    assert len(entries) == 2
    assert entries[1]["message"] == "second"


def test_filter_by_tag_matches():
    store.add_entry("bug fix", ["work"])
    store.add_entry("read docs", ["learning"])
    store.add_entry("standup", ["work", "meeting"])
    entries = store.list_entries(tags=["work"])
    messages = [e["message"] for e in entries]
    assert "bug fix" in messages
    assert "standup" in messages
    assert "read docs" not in messages


def test_filter_by_tag_or_semantics():
    store.add_entry("bug fix", ["work"])
    store.add_entry("read docs", ["learning"])
    entries = store.list_entries(tags=["work", "learning"])
    assert len(entries) == 2


def test_filter_by_tag_no_match():
    store.add_entry("bug fix", ["work"])
    assert store.list_entries(tags=["nonexistent"]) == []


def test_filter_by_since_includes_recent():
    store.add_entry("recent", ["work"])
    since = datetime.now(timezone.utc) - timedelta(hours=1)
    entries = store.list_entries(since=since)
    assert len(entries) == 1
    assert entries[0]["message"] == "recent"


def test_filter_by_since_excludes_old(monkeypatch):
    # Backdate an entry by writing directly to the store file
    store.add_entry("old entry", [])
    entries = store.list_entries()
    old_ts = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat()
    entries[0]["timestamp"] = old_ts
    store.STORE_PATH.write_text(json.dumps(entries))

    since = datetime.now(timezone.utc) - timedelta(days=1)
    assert store.list_entries(since=since) == []


def test_filter_by_since_and_tag_combined():
    store.add_entry("bug fix", ["work"])
    store.add_entry("read docs", ["learning"])
    since = datetime.now(timezone.utc) - timedelta(hours=1)
    entries = store.list_entries(tags=["work"], since=since)
    assert len(entries) == 1
    assert entries[0]["message"] == "bug fix"


def test_delete_entry_removes_correct_entry():
    a = store.add_entry("keep me", ["work"])
    b = store.add_entry("delete me", ["work"])
    result = store.delete_entry(b["id"])
    assert result is True
    entries = store.list_entries()
    assert len(entries) == 1
    assert entries[0]["id"] == a["id"]


def test_delete_entry_returns_false_for_unknown_id():
    store.add_entry("only entry", [])
    result = store.delete_entry("00000000-0000-0000-0000-000000000000")
    assert result is False
    assert len(store.list_entries()) == 1


def test_delete_entry_persists():
    entry = store.add_entry("to be deleted", [])
    store.delete_entry(entry["id"])
    assert store.list_entries() == []
