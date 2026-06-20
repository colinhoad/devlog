import re
import click
from datetime import datetime, timedelta, timezone
from . import store, format as fmt


@click.group()
def cli() -> None:
    """Developer journal — log work from the terminal."""


@cli.command()
@click.argument("message")
@click.option("--tag", "-t", multiple=True, help="Tag this entry (repeatable).")
@click.option("--project", "-p", default=None, help="Project this entry belongs to.")
def add(message: str, tag: tuple[str, ...], project: str | None) -> None:
    """Add a journal entry."""
    entry = store.add_entry(message, list(tag), project=project)
    click.echo(f"Added: {fmt.format_entry(entry)}")


def _parse_since(value: str) -> datetime:
    m = re.fullmatch(r"(\d+)(h|d|w)", value)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        delta = timedelta(hours=n) if unit == "h" else timedelta(days=n) if unit == "d" else timedelta(weeks=n)
        return datetime.now(timezone.utc) - delta
    try:
        return datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    except ValueError:
        raise click.BadParameter(f"'{value}' is not a valid value. Use 1h, 2d, 1w or YYYY-MM-DD.")


@cli.command("list")
@click.option("--limit", "-n", default=20, show_default=True, help="Max entries to show.")
@click.option("--tag", "-t", multiple=True, help="Filter to entries with any of these tags (repeatable).")
@click.option("--since", default=None, help="Only entries after this point: 1h, 2d, 1w or YYYY-MM-DD.")
@click.option("--full", is_flag=True, default=False, help="Show entry UUIDs as the first column.")
def list_cmd(limit: int, tag: tuple[str, ...], since: str | None, full: bool) -> None:
    """List recent entries."""
    since_dt = _parse_since(since) if since else None
    entries = store.list_entries(limit, tags=list(tag) or None, since=since_dt)
    if not entries:
        click.echo("No entries yet. Try: devlog add \"did something\"")
        return
    formatter = fmt.format_entry_full if full else fmt.format_entry
    for entry in reversed(entries):
        click.echo(formatter(entry))


@cli.command()
@click.argument("entry_id")
def delete(entry_id: str) -> None:
    """Remove a log entry by UUID."""
    deleted = store.delete_entry(entry_id)
    if deleted:
        click.echo(f"Deleted entry {entry_id}.")
    else:
        click.echo(f"No entry found with id {entry_id}.", err=True)
        raise SystemExit(1)


@cli.command()
def summary() -> None:
    """Summarise this week's entries."""
    entries = store.entries_this_week()
    click.echo(fmt.format_summary(entries))
