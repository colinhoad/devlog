from datetime import datetime, timezone
from .store import Entry


def _relative_time(iso: str) -> str:
    ts = datetime.fromisoformat(iso)
    delta = datetime.now(timezone.utc) - ts
    seconds = int(delta.total_seconds())
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return f"{seconds // 60}m ago"
    if seconds < 86400:
        return f"{seconds // 3600}h ago"
    return f"{seconds // 86400}d ago"


def format_entry(entry: Entry) -> str:
    project = (f" ({entry['project']})" if entry.get("project") else "")
    tags = (" " + " ".join(f"[{t}]" for t in entry["tags"])) if entry["tags"] else ""
    return f"{_relative_time(entry['timestamp'])}  {entry['message']}{project}{tags}"


def format_entry_full(entry: Entry) -> str:
    return f"{entry['id']}  {format_entry(entry)}"


def format_summary(entries: list[Entry]) -> str:
    if not entries:
        return "No entries this week."
    by_tag: dict[str, list[str]] = {}
    untagged: list[str] = []
    for e in entries:
        if e["tags"]:
            for tag in e["tags"]:
                by_tag.setdefault(tag, []).append(e["message"])
        else:
            untagged.append(e["message"])
    lines = [f"This week — {len(entries)} entr{'y' if len(entries) == 1 else 'ies'}"]
    for tag, messages in sorted(by_tag.items()):
        lines.append(f"\n  {tag}:")
        lines.extend(f"    • {m}" for m in messages)
    if untagged:
        lines.append("\n  (untagged):")
        lines.extend(f"    • {m}" for m in untagged)
    return "\n".join(lines)
