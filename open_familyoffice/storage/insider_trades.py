"""Each Form 4 trade counted once, when more than one filing reports it (#3904).

A Form 4 has room for ten reporting owners. A larger group splits one trade over two filings,
and each filing repeats it. An amendment (4/A) also restates trades that the public knows.
:func:`counted` gives the trades of each filing that no earlier filing reported:

- A trade is a repeat when an earlier filing has an equal one. The trade date, code, shares,
  price and shares owned afterwards must agree. Two equal rows in one filing are two trades.
- Two people can also make equal trades. Directors who buy through one plan do so. So two
  filings with no owner in common need one more sign of a shared trade. One of them must hold
  the shares indirectly, or name a holder of more than 10%.
- A 4/A corrects a field. So its trade is also a repeat when one of its owners reported a trade
  of that date and code before. The shares or the price must agree.
- The earlier filing must come on or after the trade date, and at most :data:`REACH` before the
  repeat. So a pull that starts late knows how far back to read (:func:`earliest`).

The first report stays as it was, because the public knew it first. A sale on the day that a
takeover closes, or up to :data:`AFTER_CLOSING` later, is left out. Its holder is cashed out, and
doesn't choose to sell. The limit keeps the sales of an issuer that trades on.
"""

from __future__ import annotations

import json
import zlib
from collections import Counter
from collections.abc import Collection, Hashable, Iterable, Sequence
from datetime import date, timedelta
from typing import NamedTuple

REACH = timedelta(days=366)  # how long before a filing an earlier report of its trade counts
AFTER_CLOSING = timedelta(days=7)  # how long after a takeover closes a sale is its cash-out
AMENDMENT = "4/A"
SALE = "S"


class Trade(NamedTuple):
    """One open-market purchase or sale of a filing."""

    code: str  # P or S
    day: str  # the trade date, YYYY-MM-DD, or "" when the filing gives none
    shares: float
    price: float  # 0 when the filing gives none
    after: float | None  # the shares owned after the trade, or None when not given
    direct: bool  # whether the owner holds the shares directly
    title: str = ""  # the security's title, such as "Common Stock"


class Filing(NamedTuple):
    """One Form 4 or 4/A of an issuer."""

    accession: str
    filed: str  # the filing date, YYYY-MM-DD
    known: float  # when it became public, in POSIX seconds
    form: str
    owners: tuple[int, ...]  # the reporting owners' CIKs
    large: bool  # whether an owner holds more than 10%
    fields: dict[str, float]  # the counts of the filing, without its trades
    trades: tuple[Trade, ...]
    roles: tuple[tuple[str, ...], ...] = ()  # each owner's roles, in the order of ``owners``


def pack(filings: Sequence[Filing]) -> bytes:
    """One issuer's filings as compressed JSON: a pull keeps every quarter's in memory.

    Args:
        filings: The filings.

    Returns:
        The bytes.
    """
    return zlib.compress(json.dumps(filings).encode())


def unpack(data: bytes) -> list[Filing]:
    """The filings that :func:`pack` packed.

    Args:
        data: The bytes.

    Returns:
        The filings.
    """
    rows = json.loads(zlib.decompress(data))
    return [
        Filing(accession, filed, known, form, tuple(owners), large, fields,
               tuple(Trade(*t) for t in trades), tuple(tuple(r) for r in roles))
        for accession, filed, known, form, owners, large, fields, trades, roles in rows
    ]  # fmt: skip


def _back(filed: str) -> str:
    """The first day whose filings can hold an earlier report of a filing's trade.

    Args:
        filed: The filing's date.

    Returns:
        The day, :data:`REACH` before.
    """
    return (date.fromisoformat(filed) - REACH).isoformat()


def earliest(filings: Iterable[Filing]) -> str | None:
    """The first day whose filings can repeat a trade of these filings.

    Args:
        filings: The filings.

    Returns:
        The day, or None when no filing has a trade.
    """
    return min((max(t.day, _back(f.filed)) for f in filings for t in f.trades), default=None)


def _same_holding(filing: Filing, trade: Trade, old: Filing) -> bool:
    """Whether an equal trade of an earlier filing can be the same one, by who holds the shares.

    Args:
        filing: The later filing.
        trade: Its trade.
        old: The earlier filing.

    Returns:
        True when they have an owner in common, or either is a fund's or a group's report.
    """
    if set(filing.owners) & set(old.owners) or filing.large or old.large:
        return True
    return not trade.direct or any(not t.direct for t in old.trades if _exact(t) == _exact(trade))


def _exact(trade: Trade) -> Hashable:
    """What an unchanged report of a trade repeats.

    Args:
        trade: The trade.

    Returns:
        Its date, code, shares, price and shares owned afterwards.
    """
    return trade[:5]


def _shares(trade: Trade) -> Hashable:
    """What a 4/A repeats when it corrects the price or the shares owned afterwards.

    Args:
        trade: The trade.

    Returns:
        Its date, code and shares.
    """
    return ("shares", trade.day, trade.code, trade.shares)


def _price(trade: Trade) -> Hashable:
    """What a 4/A repeats when it corrects the shares.

    Args:
        trade: The trade.

    Returns:
        Its date, code and price.
    """
    return ("price", trade.day, trade.code, trade.price)


KEYS = (_exact, _shares, _price)


def _is_repeat(filing: Filing, trade: Trade, nth: Counter[Hashable],
               reports: dict[Hashable, list[tuple[Filing, int]]]) -> bool:  # fmt: skip
    """Whether an earlier filing reported a trade.

    Args:
        filing: The filing.
        trade: Its trade.
        nth: How many rows of the filing have each key, up to and with this trade.
        reports: The earlier filings with each key, and how many of their rows have it.

    Returns:
        True when one earlier filing has at least as many rows with one of the trade's keys.
    """
    first = max(trade.day, _back(filing.filed))
    for key in (k(trade) for k in (KEYS if filing.form == AMENDMENT else (_exact,))):
        exact = key == _exact(trade)
        for old, rows in reports.get(key, ()):
            if old.filed < first or rows < nth[key]:
                continue
            if _same_holding(filing, trade, old) if exact else set(filing.owners) & set(old.owners):
                return True
    return False


def _cashed_out(trade: Trade, closings: Collection[str]) -> bool:
    """Whether a trade is a sale to the buyer of the company, on a takeover's closing.

    Args:
        trade: The trade.
        closings: The days that takeovers of the issuer closed.

    Returns:
        True for a sale from a closing to :data:`AFTER_CLOSING` later.
    """
    return trade.code == SALE and any(
        c <= trade.day <= (date.fromisoformat(c) + AFTER_CLOSING).isoformat() for c in closings
    )


def counted(filings: Sequence[Filing],
            closings: Collection[str] = ()) -> list[tuple[Filing, list[Trade]]]:  # fmt: skip
    """Each filing of one issuer with the trades that it is the first to report.

    Args:
        filings: The issuer's filings, in any order.
        closings: The days that takeovers of the issuer closed.

    Returns:
        Each filing, by filing date, with its trades. A day's amendments come last.
    """
    out = []
    reports: dict[Hashable, list[tuple[Filing, int]]] = {}
    for filing in sorted(filings, key=lambda f: (f.filed, f.form == AMENDMENT, f.accession)):
        nth: Counter[Hashable] = Counter()
        kept = []
        for trade in filing.trades:
            nth.update(k(trade) for k in KEYS)
            if not (_is_repeat(filing, trade, nth, reports) or _cashed_out(trade, closings)):
                kept.append(trade)
        for key, rows in nth.items():
            reports.setdefault(key, []).append((filing, rows))
        out.append((filing, kept))
    return out
