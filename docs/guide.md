# devlog — User Guide

A terminal-based developer journal. Log what you worked on, tag it, and review it later.

## Installation

```bash
pip install -e .
```

After installing, the `devlog` command is available in your shell.

---

## Commands

### `add` — Log an entry

```
devlog add "<message>" [--tag <tag>] [--project <project>]
```

Log what you just did. Tags and project are optional and repeatable.

**Examples**

```bash
# Plain entry
devlog add "Fixed the null pointer in the auth middleware"

# With a tag
devlog add "Reviewed Alice's PR on the payments service" --tag review

# Multiple tags
devlog add "Wrote unit tests for the order processor" --tag testing --tag backend

# With a project
devlog add "Bumped lodash to fix CVE-2024-1234" --project acme-api --tag security

# Short flag forms
devlog add "Deployed hotfix" -t ops -p acme-api
```

**Output**

```
Added: just now  Fixed the null pointer in the auth middleware
Added: just now  Reviewed Alice's PR on the payments service [review]
Added: just now  Bumped lodash to fix CVE-2024-1234 (acme-api) [security]
```

---

### `list` — View recent entries

```
devlog list [--limit <n>] [--tag <tag>] [--since <time>] [--full]
```

Shows your most recent entries, newest last. Defaults to the last 20.

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `--limit` / `-n` | 20 | Max number of entries to show |
| `--tag` / `-t` | — | Filter to entries with any of these tags (repeatable) |
| `--since` | — | Only show entries after this point (see formats below) |
| `--full` | — | Show entry UUIDs as the first column (useful with `delete`) |

**`--since` formats**

- `1h` — last 1 hour
- `4h` — last 4 hours
- `2d` — last 2 days
- `1w` — last 1 week
- `2026-06-01` — on or after a specific date (ISO 8601)

**Examples**

```bash
# Last 20 entries (default)
devlog list

# Last 5 entries
devlog list -n 5

# Only entries tagged "review"
devlog list --tag review

# Multiple tag filters (shows entries matching any tag)
devlog list --tag backend --tag ops

# Entries from the last 24 hours
devlog list --since 1d

# Entries from the last week tagged "security"
devlog list --since 1w --tag security

# Entries since a specific date
devlog list --since 2026-06-01

# Show UUIDs (for use with delete)
devlog list --full
```

**Output**

```
3d ago   Wrote unit tests for the order processor [testing] [backend]
1d ago   Reviewed Alice's PR on the payments service [review]
2h ago   Bumped lodash to fix CVE-2024-1234 (acme-api) [security]
just now Fixed the null pointer in the auth middleware
```

**Output with `--full`**

```
a3f1c2d4-e5b6-7890-abcd-ef1234567890  3d ago   Wrote unit tests [testing] [backend]
b7e9f012-3456-7890-abcd-ef1234567890  1d ago   Reviewed Alice's PR [review]
c1d2e3f4-5678-90ab-cdef-123456789012  just now Fixed the null pointer [backend]
```

---

### `delete` — Remove an entry

```
devlog delete <UUID>
```

Permanently removes the entry with the given UUID. Use `devlog list --full` to find a UUID.

**Example**

```bash
devlog list --full
# a3f1c2d4-...  2h ago  Fixed the null pointer [backend]

devlog delete a3f1c2d4-e5b6-7890-abcd-ef1234567890
# Deleted entry a3f1c2d4-e5b6-7890-abcd-ef1234567890.
```

---

### `summary` — This week's work at a glance

```
devlog summary
```

Shows all entries from the current week (since Monday 00:00 UTC), grouped by tag.

**Example**

```bash
devlog summary
```

**Output**

```
This week — 5 entries

  backend:
    • Refactored the database connection pool
    • Fixed the null pointer in the auth middleware

  review:
    • Reviewed Alice's PR on the payments service

  security:
    • Bumped lodash to fix CVE-2024-1234

  (untagged):
    • Attended sprint planning
```

---

## Data storage

Entries are stored as JSON at `~/.devlog/entries.json`. The directory is created automatically on first use.

Each entry has the following shape:

```json
{
  "id": "a3f1c2d4-...",
  "timestamp": "2026-06-20T14:32:00+00:00",
  "message": "Fixed the null pointer in the auth middleware",
  "tags": ["backend"],
  "project": "acme-api"
}
```

Because it's plain JSON, you can inspect, back up, or pipe it into other tools freely:

```bash
# Pretty-print the raw store
cat ~/.devlog/entries.json | jq .

# Count all entries
cat ~/.devlog/entries.json | jq length

# Find entries mentioning a keyword
cat ~/.devlog/entries.json | jq '.[] | select(.message | test("auth"; "i"))'
```

---

## Workflows

### Daily standup prep

Pull up everything since yesterday morning:

```bash
devlog list --since 1d
```

### End-of-week review

Get a structured view grouped by tag:

```bash
devlog summary
```

### Project-scoped log

Use `--project` consistently to scope entries to a client or repo, then filter with `jq`:

```bash
devlog add "Deployed v2.1.0" --project acme-api --tag ops
cat ~/.devlog/entries.json | jq '[.[] | select(.project == "acme-api")]'
```

### Tag taxonomy suggestions

Tags are freeform, but a consistent set keeps summaries readable. For example:

| Tag | Use for |
|-----|---------|
| `backend` | Server-side code changes |
| `frontend` | UI work |
| `review` | Code reviews and PR feedback |
| `ops` | Deploys, infra, configuration |
| `testing` | Writing or fixing tests |
| `meeting` | Standups, planning, retros |
| `security` | CVEs, audits, auth work |
| `docs` | Documentation |
