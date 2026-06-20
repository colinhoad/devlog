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
    project: str | None


def _load() -> list[Entry]:
    if not STORE_PATH.exists():
        return []
    return json.loads(STORE_PATH.read_text())


def _save(entries: list[Entry]) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STORE_PATH.write_text(json.dumps(entries, indent=2))


def add_entry(message: str, tags: list[str], project: str | None = None) -> Entry:
    entries = _load()
    entry: Entry = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": message,
        "tags": tags,
        "project": project,
    }
    entries.append(entry)
    _save(entries)
    return entry


def list_entries(
    limit: int = 20,
    tags: list[str] | None = None,
    since: datetime | None = None,
) -> list[Entry]:
    entries = _load()
    if since is not None:
        entries = [e for e in entries if datetime.fromisoformat(e["timestamp"]) >= since]
    if tags:
        tag_set = set(tags)
        entries = [e for e in entries if tag_set & set(e["tags"])]
    return entries[-limit:]


def delete_entry(entry_id: str) -> bool:
    entries = _load()
    filtered = [e for e in entries if e["id"] != entry_id]
    if len(filtered) == len(entries):
        return False
    _save(filtered)
    return True


def entries_this_week() -> list[Entry]:
    now = datetime.now(timezone.utc)
    week_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = week_start.replace(day=now.day - now.weekday())
    return [
        e for e in _load()
        if datetime.fromisoformat(e["timestamp"]) >= week_start
    ]
