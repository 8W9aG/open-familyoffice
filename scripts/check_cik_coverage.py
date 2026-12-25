"""Check that each S&P 100 member's CIKs file XBRL for the whole time it was a member (#2531).

A new holding company can take over a company. The new company then files under its own CIK.
A ticker that names only the new CIK has no filings before the takeover, as XOM had none
before July 2026. A ticker that names only the old CIK has none after it. This script takes
each ticker with an S&P 100 membership in the store. It compares the period ends of its
``sec-xbrl`` assets, over all its CIKs (``symbol_windows.symbols``), with its membership:

- **Starts late:** the first period end is more than :data:`SLACK` after the later of the
  first membership and :data:`XBRL_START`.
- **Ends early:** the last period end is more than :data:`SLACK` before the end of the last
  membership, or before today for a member now.

The store must hold the series, so run it on a backtest's store that reads every member's
filings, such as ``accruals-sp100``'s::

    uv run python scripts/check_cik_coverage.py ~/.cache/open-familyoffice/backtests/accruals-sp100

It prints one line for each ticker that fails, and exits 1 when one does.
"""

from __future__ import annotations

import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from open_familyoffice import units
from open_familyoffice.storage.symbol_windows import joined, symbols
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry, Source

INDEX = "sp100"  # the index whose members are checked
FIELD = "assets"  # an annual balance that nearly every filer tags (registry/datasets/sec-xbrl)
# The SEC required XBRL from the largest filers for periods after 2009-06-15.
XBRL_START = date(2009, 6, 30)
# A year between annual period ends, and the months to the 10-K that files the next one.
SLACK = timedelta(days=500)


def _membership(store: Store, symbol: str) -> tuple[date, date | None] | None:
    """The first day a ticker joined the index, and the last day it left, if it has left.

    Args:
        store: The store, which holds ``index-history/<INDEX>.<symbol>``.
        symbol: The ticker's ``index-history`` symbol.

    Returns:
        The first join and the last leave (None for a member now), or None when the store
        has no membership for it.
    """
    bars = store.bars(Source("index-history", f"{INDEX}.{symbol}"))
    joins = [b for b in bars if b.values.get("member") == 1.0]
    if not joins:
        return None
    last = bars[-1]
    left = None if last.values.get("member") == 1.0 else date.fromisoformat(last.time[:10])
    return date.fromisoformat(joins[0].time[:10]), left


def problems(registry: Registry, store: Store, today: date) -> list[str]:
    """The tickers whose CIKs don't file XBRL for the whole time they were members.

    Args:
        registry: The registry.
        store: The store, which holds the memberships and the ``sec-xbrl`` series.
        today: The day of the check, the end of a membership that goes on.

    Returns:
        One line for each ticker that fails, in ticker order.
    """
    found = []
    for ticker in sorted(registry.tickers.values(), key=lambda t: t.id):
        index = symbols(ticker, "index-history")
        ciks = symbols(ticker, "sec-xbrl")
        member = _membership(store, index[0]) if index and ciks else None
        if member is None:
            continue
        joined_at, left = member
        bars = joined([store.bars(Source("sec-xbrl", f"{cik}.{FIELD}")) for cik in ciks])
        if not bars:
            found.append(f"{ticker.id}: no {FIELD} under {', '.join(ciks)} in the store")
            continue
        first, last = date.fromisoformat(bars[0].time[:10]), date.fromisoformat(bars[-1].time[:10])
        if first > max(joined_at, XBRL_START) + SLACK:
            found.append(f"{ticker.id}: starts late: first {FIELD} {first}, a member from "
                         f"{joined_at}, under {', '.join(ciks)}")  # fmt: skip
        if last < (left or today) - SLACK:
            found.append(f"{ticker.id}: ends early: last {FIELD} {last}, a member to "
                         f"{left or 'now'}, under {', '.join(ciks)}")  # fmt: skip
    return found


def main(argv: list[str]) -> int:  # pragma: no cover (the local store)
    """Check the store named on the command line.

    Args:
        argv: The store's root.

    Returns:
        1 when a ticker fails, else 0.
    """
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    found = problems(units.load(), Store(Path(argv[0])), datetime.now(UTC).date())
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
