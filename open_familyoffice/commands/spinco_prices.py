"""The ``spinco-prices`` CLI command (#889)."""

from pathlib import Path

import click


@click.command("spinco-prices")
@click.option("--store", "root", required=True, type=click.Path(file_okay=False, path_type=Path),
              help="The store's root: the Volume's mount, or a local folder.")  # fmt: skip
def command(root: Path) -> None:
    """Keep Yahoo's daily bars for each spun-off company, keyed by its CIK (#889).

    A spinco that Yahoo drops takes Alpha Vantage's bars when ALPHA_VANTAGE_API_KEY is set (#970).

    Args:
        root: The store's root, which holds ``sec-edgar/spin-offs``.
    """
    from datetime import UTC, datetime

    from open_familyoffice.data.filings import spincos, spinoffs
    from open_familyoffice.data.markets import fetchers
    from open_familyoffice.store.store import Bar, Store
    from open_familyoffice.units import Source

    store, now = Store(root), datetime.now(UTC)
    events = Source("sec-edgar", spinoffs.SYMBOL)
    if not store.bars(events):
        new, _ = store.record(events, fetchers.sec_edgar(spinoffs.SYMBOL, "daily", None), now)
        click.echo(f"spin-offs: {new} new filings")
    get = spinoffs.paced(fetchers._sec)

    def delisted(symbol: str) -> list[Bar]:
        """A symbol's Alpha Vantage bars, or none when it has no key or no series (#970).

        Args:
            symbol: The ticker.

        Returns:
            The bars.
        """
        try:
            return fetchers.alpha_vantage_prices(symbol, "daily", None)
        except fetchers.FetchSkipped:
            return []

    outcomes = spincos.pull(store, get, lambda t: fetchers.yahoo(t, "daily", None), now,
                            delisted)  # fmt: skip
    for outcome, count in sorted(outcomes.items()):
        click.echo(f"{outcome}: {count}")
