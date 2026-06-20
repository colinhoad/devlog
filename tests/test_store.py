import json
import pytest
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
