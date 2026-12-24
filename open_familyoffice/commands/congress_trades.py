"""The ``congress-trades`` CLI command (#814)."""

from pathlib import Path

import click


@click.command("congress-trades")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
@click.option("--since", type=int, required=True, help="The first year of filings, such as 2025.")
@click.option("--gap", type=click.FloatRange(min=0.0), default=None,
              help="Seconds to pause between requests (default: congress.GAP).")  # fmt: skip
def command(root: Path, since: int, gap: float | None = None) -> None:
    """Keep the trades that members of Congress disclose, and record each ticker's (#814).

    Args:
        root: The store's root.
        since: The first year of filings.
        gap: Optional pause in seconds between requests.
    """
    from datetime import UTC, datetime
    from functools import partial

    from open_familyoffice.data.filings import congress
    from open_familyoffice.store.store import Store

    get = congress.fetch if gap is None else partial(congress.fetch, gap=gap)
    session = congress.Session() if gap is None else congress.Session(gap=gap)
    found = congress.pull(Store(root), since, get, session, datetime.now(UTC))
    for outcome, count in sorted(found.items()):
        click.echo(f"{outcome}: {count}")
