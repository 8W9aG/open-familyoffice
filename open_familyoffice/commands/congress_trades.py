"""The ``congress-trades`` CLI command (#814)."""

from pathlib import Path

import click


@click.command("congress-trades")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--since", type=int, required=True, help="The first year of filings, such as 2025.")
def command(root: Path, since: int) -> None:
    """Keep the trades that members of Congress disclose, and record each ticker's (#814).

    Args:
        root: The store's root.
        since: The first year of filings.
    """
    from datetime import UTC, datetime

    from open_familyoffice import congress
    from open_familyoffice.store import Store

    found = congress.pull(Store(root), since, congress.fetch, congress.Session(),
                          datetime.now(UTC))  # fmt: skip
    for outcome, count in sorted(found.items()):
        click.echo(f"{outcome}: {count}")
