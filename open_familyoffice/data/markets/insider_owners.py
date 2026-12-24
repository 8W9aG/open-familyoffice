"""Each insider's own Form 4 trades in an issuer, for tests of copying insiders (#3385).

The ``sec-insiders`` dataset (:mod:`insiders`) sums an issuer's Form 4 filings by day, so it
loses who traded. This dataset reads the same filings (:func:`insiders.read`) and keeps the
reporting owner. A rule can then rank each insider on the trades that the insider made public
before.

A bar is one reporting owner's Form 4 and 4/A filings of one day in one issuer. The filings
must hold an open-market purchase (code P) or sale (code S). Its fields:

- :data:`OWNER`: the owner's central index key (CIK), as a float. A float64 holds a CIK of ten
  digits exactly.
- ``buys``, ``sells``, ``buy_value`` and ``sell_value``: as in :mod:`insiders`, over the owner's
  filings of the day. A trade that an earlier filing of the same owner reported, and the
  cash-out of a takeover, are not counted (:mod:`storage.insider_trades`, #3920). A price in the
  wrong unit is corrected (:mod:`storage.trade_prices`, #4145).
- ``officer``, ``director`` and ``ten_percent``: 1 when the owner has that role in a filing.

A filing can name more than one reporting owner, such as a fund and its general partner. Each
owner then gets the filing's trades in full. A bar sits at 00:00 UTC on the filing date. Two
bars of one day are a microsecond apart, in the order of their owners' CIKs. A day whose trades
all count elsewhere keeps its bar, with no shares, so that no other bar of the day moves. A
reader leaves such a bar out (:func:`traded`). A bar from a quarterly zip is known from 00:00
UTC on the next day, and one from an XML filing at its acceptance.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path

from open_familyoffice.data.filings import insiders
from open_familyoffice.storage import edgar_pages
from open_familyoffice.storage.insider_trades import Filing, counted
from open_familyoffice.store.store import KNOWN, Bar

DATASET = "sec-insider-owners"  # the dataset's registry id
OWNER = "owner"  # the field of the reporting owner's CIK
ROLE_FIELDS = (insiders.OFFICER, insiders.DIRECTOR, insiders.TEN_PERCENT)
FIELDS = (OWNER, insiders.BUYS, insiders.SELLS, insiders.BUY_VALUE, insiders.SELL_VALUE,
          *ROLE_FIELDS)  # fmt: skip
TICK = timedelta(microseconds=1)  # the gap between two bars of one day


def traded(values: Mapping[str, float]) -> bool:
    """Whether a bar holds a purchase or sale that no earlier bar of its owner holds.

    Args:
        values: The bar's fields.

    Returns:
        True when shares were bought or sold.
    """
    return values[insiders.BUYS] > 0 or values[insiders.SELLS] > 0


def _owner_days(owner: int, found: Sequence[Filing], older: Sequence[Filing],
                closings: Collection[str]) -> dict[str, dict[str, float]]:  # fmt: skip
    """One owner's days with a trade.

    Args:
        owner: The owner's CIK.
        found: The owner's filings with a trade, to give days for.
        older: The owner's earlier filings, which only show what is a repeat.
        closings: The days that takeovers of the issuer closed.

    Returns:
        The fields of each filing date.
    """
    kept = {f.accession: trades for f, trades in counted([*older, *found], closings)}
    days: dict[str, dict[str, float]] = {}
    for filing in found:
        day = days.setdefault(filing.filed, dict.fromkeys(FIELDS, 0.0) | {OWNER: float(owner)})
        # Each filing's own sums are added, so that a sum's last digit stays as it was stored.
        sums = insiders.summed(dict.fromkeys(FIELDS[1:5], 0.0), kept[filing.accession])
        for name, amount in sums.items():
            day[name] += amount
        # pragma: no mutate, equivalent: the parsers give each owner its roles
        for cik, roles in zip(filing.owners, filing.roles, strict=True):  # pragma: no mutate
            if cik == owner:
                day |= dict.fromkeys(roles, 1.0)
        day[KNOWN] = max(day.get(KNOWN, filing.known), filing.known)
    return days


def bars(found: Sequence[Filing], older: Sequence[Filing] = (),
         closings: Collection[str] = ()) -> list[Bar]:  # fmt: skip
    """The bars of one issuer's owners, a microsecond apart within a day.

    Args:
        found: The filings to give bars for.
        older: Earlier filings, which only show what is a repeat.
        closings: The days that takeovers of the issuer closed.

    Returns:
        The bars, in time order: by day, then by owner.
    """
    wanted = {f.accession: f for f in found if any(t.shares > 0 for t in f.trades)}
    past = [f for f in older if f.accession not in wanted]
    mine: dict[int, tuple[list[Filing], list[Filing]]] = {}
    for into, filings in enumerate((wanted.values(), past)):
        for filing in filings:
            for owner in set(filing.owners):
                mine.setdefault(owner, ([], []))[into].append(filing)
    days: dict[str, list[dict[str, float]]] = {}
    for owner in sorted(mine):
        for filed, fields in _owner_days(owner, *mine[owner], closings).items():
            days.setdefault(filed, []).append(fields)
    return [Bar((datetime.fromisoformat(filed).replace(tzinfo=UTC) + n * TICK).isoformat(), fields)
            for filed, rows in sorted(days.items()) for n, fields in enumerate(rows)]  # fmt: skip


def fetch(symbol: str, horizon: str, last: str | None, get: edgar_pages.Get,
          root: Path | None = None) -> list[Bar]:  # fmt: skip
    """Pull one issuer's insiders' trades: a bar for each owner's day with a trade.

    Args:
        symbol: The issuer's CIK, such as "320193".
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last bar, or None for every quarter from 2006.
        get: Reads one URL of the SEC's, with its contact.
        root: The store's root, which the tick passes (``fetchers.ROOTED``), or None.

    Returns:
        The bars, in time order, from the quarter of a week before ``last``.
    """
    del horizon  # a filing has no horizon
    return bars(*insiders.read(symbol, last, get, root))
