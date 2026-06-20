# devlog

A CLI developer journal tool built with Python.

## What this project does
`devlog` lets developers log work entries from the terminal, tag them, and
generate weekly summaries. Entries are stored as JSON in ~/.devlog/entries.json.

## Tech stack
- Python 3.10+
- Click for CLI argument parsing
- No build step — runs directly with `python -m devlog`

## Project structure
- `devlog/__init__.py` — package entry point
- `devlog/cli.py` — CLI command definitions (Click)
- `devlog/store.py` — read/write logic for the JSON store
- `devlog/format.py` — output formatting helpers
- `tests/` — pytest tests

## Commands to know
- `python -m devlog add "message" --tag work` — add an entry
- `python -m devlog list` — list recent entries
- `python -m devlog summary` — summarise this week's entries
- `pip install -e .` — install in editable mode
- `pytest` — run tests

## Conventions
- Python 3.10+ with type hints throughout
- Entries have: id (uuid), timestamp (ISO 8601), message (str), tags (list[str])
- Keep functions small and single-purpose
- Always handle missing ~/.devlog directory gracefully
- Use pathlib for all file path operations, not os.path
