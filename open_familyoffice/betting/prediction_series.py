"""A prediction market's series: the markets in it, as known at each time (#1495).

A market is one short-lived contract, such as "Fed holds in December 2026". A strategy needs
a series of them, such as every Fed meeting's markets since the series began. So a series is
a symbol of its own, and its pull does two things:

- It records each market's bars (trades, rules and payout) in the market's own series in the
  store, ``observations/<dataset>/<market>.jsonl``. A pull of the market alone does the same. A
  market whose payout is in the store already is not read again. So a pull after the first
  reads only the markets that are open or new. A pull that stops part of the way keeps the
  markets that it recorded, and the next pull goes on from there.
- It returns the series' membership bars. There is one bar at each time when a market opened.
  Each field of the bar is a market id, and its value is the market's close, in seconds since
  1970. Markets that open at one time share one bar. So a market joins the series at its
  open, not at the time that the API first listed it.

:func:`members` reads the membership back at a time, with each market's settlement from its
own series.
"""

from __future__ import annotations

import time
import urllib.error
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple

from labinacan.progress import Progress

from open_familyoffice.schedule import DAILY
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

PAYOUT = "payout"  # the field of a market's result bar, in both venues' series
TOO_MANY = 429  # the HTTP status of a venue that asks a client to slow down
WAITS = (1, 2, 4, 8, 16, 32, 64)  # seconds to wait before each new try after a 429

Get = Callable[[str], Any]  # reads one URL as JSON
ReadMarket = Callable[[str, str | None], list[Bar]]  # a market's bars from a time, or all


class Listed(NamedTuple):
    """One market of a series, as the venue lists it."""

    market: str  # the market's id: Kalshi's ticker or Polymarket's condition id
    opened: datetime  # when it opened for trading
    closes: datetime  # when it closes, or closed


class Member(NamedTuple):
    """One market of a series at a time: :class:`Listed`, with its settlement if known."""

    market: str
    opened: datetime
    closes: datetime
    settled: datetime | None  # the time of its payout bar, or None if not settled by then


def patient(read: Get, waits: Iterable[float] = WAITS,
            sleep: Callable[[float], None] | None = None) -> Get:  # fmt: skip
    """``read``, tried again after each wait when the venue answers 429.

    Args:
        read: Reads one URL as JSON.
        waits: The seconds to wait before each new try.
        sleep: Pauses, for the tests. None means ``time.sleep``, looked up at each pause.

    Returns:
        The reader. Any other error, or a 429 after the last wait, is raised.
    """
    pauses = tuple(waits)  # read once, so each read waits the same

    def tried(url: str) -> Any:
        """Read the URL, and wait and try again while the venue answers 429.

        Args:
            url: The URL.

        Returns:
            The parsed JSON.

        Raises:
            urllib.error.HTTPError: Another error, or a 429 after the last wait.
        """
        for pause in pauses:  # each try but the last, which raises what it meets
            try:
                return read(url)
            except urllib.error.HTTPError as error:
                if error.code != TOO_MANY:
                    raise
            (sleep or time.sleep)(pause)
        return read(url)

    return tried


def membership(listed: Iterable[Listed]) -> list[Bar]:
    """A series' membership bars: one at each open time, with a field for each market.

    Args:
        listed: The series' markets.

    Returns:
        The bars, in time order. Each field is a market id, and its value is the market's
        close in seconds since 1970.
    """
    opened: dict[datetime, dict[str, float]] = {}
    for m in listed:
        opened.setdefault(m.opened, {})[m.market] = m.closes.timestamp()
    return [Bar(when.isoformat(), values) for when, values in sorted(opened.items())]


def settled(bars: list[Bar]) -> datetime | None:
    """The time of a market's payout bar, or None while it has none.

    Args:
        bars: The market's bars.

    Returns:
        The time.
    """
    return next((datetime.fromisoformat(b.time) for b in bars if PAYOUT in b.values), None)


def pull(root: Path | None, dataset: str, listed: list[Listed], read: ReadMarket,
         horizon: str = DAILY, now: datetime | None = None) -> list[Bar]:  # fmt: skip
    """Record each market of a series that isn't settled in the store, and give the membership.

    Args:
        root: The store's root, which the tick passes (``fetchers.ROOTED``).
        dataset: The venue's dataset id, such as "kalshi".
        listed: The series' markets.
        read: Reads one market's bars, from its last bar's time or from its first.
        horizon: The bars' horizon, which picks the markets' files.
        now: The time to record the bars as seen, or None for the clock's.

    Returns:
        The series' membership bars (:func:`membership`).

    Raises:
        ValueError: No root was given, so the markets' bars have nowhere to go.
    """
    if root is None:
        raise ValueError(f"no store root: a {dataset} series keeps each market's bars in the store")
    store, seen = Store(root), now or datetime.now(UTC)
    progress = Progress(f"{dataset} markets", len(listed))
    for m in listed:
        progress.step()
        source = Source(dataset, m.market)
        known = store.bars(source, horizon)
        if settled(known) is None:
            store.record(source, read(m.market, known[-1].time if known else None), seen, horizon)
    return membership(listed)


def members(store: Store, source: Source, at: datetime, horizon: str = DAILY) -> list[Member]:
    """The markets of a series that had opened by ``at``, each with its settlement by then.

    Args:
        store: The store.
        source: The series, such as ``Source("kalshi", "KXFED")``.
        at: The time of the reading, with a time zone.
        horizon: The bars' horizon.

    Returns:
        The markets, in the order they opened. A market's close is the latest that the venue
        listed. Its settlement is the time of its payout bar, or None if that is after ``at``.
    """
    found = []
    for bar in store.bars(source, horizon):
        opened = datetime.fromisoformat(bar.time)
        if opened > at:
            break
        for market, closes in bar.values.items():
            done = settled(store.bars(Source(source.dataset, market), horizon))
            found.append(Member(market, opened, datetime.fromtimestamp(closes, UTC),
                                done if done is not None and done <= at else None))  # fmt: skip
    return found
