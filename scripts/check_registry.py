"""Check the real registry, then run one tick on it with no network (#105).

The hourly tick on Modal reads ``registry/``. A wrong unit there, or a strategy whose code
fails on the units on ``main``, would break the next tick. This check finds both in CI:

1. **Load.** :func:`units.load` reads every unit and checks each reference. A
   :class:`units.RegistryError` fails the check, with the unit's file.
2. **Dry run.** :func:`tick.run` runs once on the real registry, at a fixed time. Its
   store is in a temporary folder. Each dataset gets a fake fetcher, which returns one
   fixed bar. The Odds API's fake request returns no match (:func:`no_odds`), so the check
   spends no credit. A football season's file has no match either (:func:`no_matches`).
   The order books' fake request gives no open market and only empty books
   (:func:`no_books`). A pull or an action that reports an error fails the check.

``make project-lint`` runs it:

    uv run python scripts/check_registry.py
"""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import tick
from open_familyoffice.data.markets import coinbase, football, polymarket
from open_familyoffice.order_books import binance, snapshots
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import REGISTRY, Registry, RegistryError, load

NOW = datetime(2026, 1, 5, 10, 7, tzinfo=UTC)  # a fixed Monday, so that every unit is due
BAR = Bar("2026-01-05T00:00:00+00:00", {"Close": 100.0, "value": 100.0})  # both price fields


def fetch(symbol: str, horizon: str, last: str | None, root: Path | None = None) -> list[Bar]:
    """A fake fetcher: :data:`BAR` for any series, with no network.

    Args:
        symbol: The series' symbol: unused.
        horizon: The horizon to pull at: unused.
        last: The time of the series' last known value: unused.
        root: The store's root, which the tick passes to a rooted dataset such as
            ``sec-text`` (``fetchers.ROOTED``): unused.

    Returns:
        The one bar.
    """
    del symbol, horizon, last, root  # every series gets the same bar
    return [BAR]


def fake_fetchers(registry: Registry) -> dict:
    """:func:`fetch` for each dataset in the registry.

    Args:
        registry: The registry.

    Returns:
        The fetchers, by dataset id.
    """
    return dict.fromkeys(registry.datasets, fetch)


def no_odds(url: str, query: object) -> list:
    """A fake request of The Odds API: no upcoming match and no score, with no network.

    Args:
        url: The endpoint: unused.
        query: The query: unused.

    Returns:
        No event.
    """
    del url, query  # every league has no match
    return []


def no_matches(division: str, season: str) -> str:
    """A fake season file of football-data: its header and no match, with no network (#2612).

    Args:
        division: The division's code: unused.
        season: The season: unused.

    Returns:
        The file's text.
    """
    del division, season  # every file has no match
    return ",".join(football.NEEDED)


def no_books(url: str) -> Any:
    """A fake request of Coinbase, Kalshi or Polymarket, with no network (#4717).

    Args:
        url: The URL.

    Returns:
        No product for Coinbase's list, and one series for Polymarket's search, which must find
        one. For any other URL, one reply that each venue's reader accepts: a book with no level,
        and no market, event or order book.
    """
    if url == f"{coinbase.API}/products":
        return []
    if url.startswith(f"{polymarket.SERIES_URL}?"):
        return [{"id": "1"}]
    return {"bids": [], "asks": [], "time": None, "markets": [], "events": [], "orderbooks": []}


def no_depth(url: str) -> tuple[bytes, float]:
    """A fake request of one of Binance's daily files, with no network (#4696).

    Args:
        url: The file's URL, which ends in its day.

    Returns:
        A file with one snapshot of that day, and the time that it was published.
    """
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        archive.writestr("day.csv", f"{binance.HEADER}\n{url[-14:-4]} 00:00:01,1,1,1\n")
    return out.getvalue(), NOW.timestamp()


def errors(report: tick.Report) -> list[str]:
    """The pulls and actions of a tick that report an error.

    Args:
        report: What the tick did.

    Returns:
        One line for each, as ``<key>: <status>``.
    """
    statuses = {**report.pulls, **report.actions}
    return [f"{key}: {status}" for key, status in statuses.items() if status.startswith("error")]


def check(root: Path = REGISTRY, implementation=tick.code.implementation) -> list[str]:
    """Load the registry at ``root``, then run one tick on it with fake fetchers.

    Args:
        root: The registry's folder.
        implementation: Finds a strategy's code (:func:`strategies.implementation`).

    Returns:
        The problems found, one line each. None means the check passed.
    """
    try:
        registry = load(root)
    except RegistryError as error:
        return [str(error)]
    problems: list[str] = []
    if root == REGISTRY:
        missing = tick.missing_fetchers(tick._active_needs(registry), tick.FETCHERS)
        if missing:
            problems.append(f"no fetcher for dataset(s): {', '.join(missing)}")
    with (
        tempfile.TemporaryDirectory() as folder,
        contextlib.redirect_stdout(io.StringIO()),
        contextlib.redirect_stderr(io.StringIO()),
    ):
        report = tick.run(registry, Store(Path(folder)), NOW, fake_fetchers(registry),
                          implementation, no_odds, books=no_books, files=no_matches,
                          depth=dict.fromkeys(snapshots.READS, no_books),
                          daily_depth=no_depth)  # fmt: skip
    return problems + errors(report)


def main(root: Path = REGISTRY) -> int:
    """Run the check, and print each problem.

    Args:
        root: The registry's folder.

    Returns:
        0 when the check passed, 1 otherwise.
    """
    problems = check(root)
    for line in problems:
        print(line, file=sys.stderr)
    if problems:
        return 1
    print(f"registry ok: {root}, and one tick ran on it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
