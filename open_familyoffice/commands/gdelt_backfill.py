"""The ``gdelt-backfill`` CLI command (#966)."""

from datetime import datetime
from pathlib import Path

import click


@click.command("gdelt-backfill")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: a local folder, to upload to the Volume after.")  # fmt: skip
@click.option("--start", required=True, type=click.DateTime(["%Y-%m-%d", "%Y-%m-%dT%H:%M"]),
              help="The first batch's time, UTC.")  # fmt: skip
@click.option("--end", required=True, type=click.DateTime(["%Y-%m-%d", "%Y-%m-%dT%H:%M"]),
              help="The time after the last batch, UTC: the tick's first.")  # fmt: skip
@click.option("--workers", default=2, show_default=True, type=click.IntRange(1, 4),
              help="The downloads at once, each with GDELT's pause.")  # fmt: skip
@click.option("--ticker", "tickers", multiple=True,
              help="Record only this ticker's bars, not _all. Give it again for more.")  # fmt: skip
def command(root: Path, start: datetime, end: datetime, workers: int,
            tickers: tuple[str, ...]) -> None:  # fmt: skip
    """Read GDELT's archived batches from START to END into the store, and say how far (#966).

    A run that stopped starts again where it stopped. A run with ``--ticker`` reads every
    batch again, for tickers that the names didn't match before (#2007).

    Args:
        root: The store's root.
        start: The first batch's time, UTC.
        end: The time after the last batch, UTC.
        workers: The downloads at once.
        tickers: The tickers to record, or none for every ticker.

    Raises:
        click.BadParameter: A ticker isn't an equity that the names cover.
    """
    from datetime import UTC

    from open_familyoffice import units
    from open_familyoffice.data.macro import gdelt
    from open_familyoffice.store.store import Store

    registry = units.load()
    unknown = sorted(set(tickers) - set(gdelt.names(registry).values()))
    if unknown:
        raise click.BadParameter(f"no GDELT names for {', '.join(unknown)}", param_hint="--ticker")
    found = gdelt.backfill(Store(root), registry, gdelt.fetch, start.replace(tzinfo=UTC),
                           end.replace(tzinfo=UTC), datetime.now(UTC), workers,
                           frozenset(tickers))  # fmt: skip
    for outcome, count in sorted(found.items()):
        click.echo(f"{outcome}: {count}")
