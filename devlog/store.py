import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict


STORE_PATH = Path.home() / ".devlog" / "entries.json"


class Entry(TypedDict):
    id: str
    timestamp: str
    message: str
    tags: list[str]


def _load() -> list[Entry]:
    if not STORE_PATH.exists():
        return []
    return json.loads(STORE_PATH.read_text())


def _save(entries: list[Entry]) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STORE_PATH.write_text(json.dumps(entries, indent=2))


def add_entry(message: str, tags: list[str]) -> Entry:
    entries = _load()
    entry: Entry = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": message,
        "tags": tags,
    }
    entries.append(entry)
    _save(entries)
    return entry


def list_entries(limit: int = 20) -> list[Entry]:
    return _load()[-limit:]


def entries_this_week() -> list[Entry]:
    now = datetime.now(timezone.utc)
    week_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = week_start.replace(day=now.day - now.weekday())
    return [
        e for e in _load()
        if datetime.fromisoformat(e["timestamp"]) >= week_start
    ]
