# devlog

A CLI developer journal. Log what you worked on from the terminal, tag entries by project or type, and generate weekly summaries.

## Install

```bash
pip install -e .
```

After installing, the `devlog` command is available in your shell.

## Usage

```bash
# Log an entry
devlog add "Fixed the auth middleware bug" --tag backend --project my-app

# List recent entries
devlog list

# Filter by tag or project
devlog list --tag backend --project my-app

# Summarise this week's work
devlog summary

# Delete an entry by ID
devlog delete <id>
```

Entries are stored as JSON in `~/.devlog/entries.json`.

For full details on all commands and options, see [docs/guide.md](docs/guide.md).
