import click
from . import store, format as fmt


@click.group()
def cli() -> None:
    """Developer journal — log work from the terminal."""


@cli.command()
@click.argument("message")
@click.option("--tag", "-t", multiple=True, help="Tag this entry (repeatable).")
def add(message: str, tag: tuple[str, ...]) -> None:
    """Add a journal entry."""
    entry = store.add_entry(message, list(tag))
    click.echo(f"Added: {fmt.format_entry(entry)}")


@cli.command("list")
@click.option("--limit", "-n", default=20, show_default=True, help="Max entries to show.")
def list_cmd(limit: int) -> None:
    """List recent entries."""
    entries = store.list_entries(limit)
    if not entries:
        click.echo("No entries yet. Try: devlog add \"did something\"")
        return
    for entry in reversed(entries):
        click.echo(fmt.format_entry(entry))


@cli.command()
def summary() -> None:
    """Summarise this week's entries."""
    entries = store.entries_this_week()
    click.echo(fmt.format_summary(entries))
