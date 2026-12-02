"""What the tick reads for a strategy's decision: its time, its data and its prices (#1235).

A backtest acts at each bar's start (``harness.simulate``). The tick runs at minute 7 of each
hour. So for an hourly strategy the tick records the backtest's decision for the newest closed
bar. :func:`decision_time` finds that bar, and :func:`data_at` gives the bars visible at its
start. :func:`hourly_fills` gives each ticker's close of that bar, which is the backtest's fill.
A daily or slower strategy decides at the tick's time, on every bar in the store.
"""

from __future__ import annotations

from datetime import datetime

from open_familyoffice import feed, fetchers, vintages
from open_familyoffice import strategies as code
from open_familyoffice.actions import basis
from open_familyoffice.schedule import DAILY, HOURLY, bar_horizon, due
from open_familyoffice.store import Bar, Store
from open_familyoffice.units import Registry, Source, Strategy

PRICE_FIELDS = ("Close", "value")  # a bar's price: Yahoo's close, or FRED's one value


def price(bars: list[Bar]) -> float | None:
    """The latest price of a series: its last bar's Close or value, or None.

    Args:
        bars: The series' bars, in time order.

    Returns:
        The price, or None when the series has no bar with a price.
    """
    for bar in reversed(bars):
        for name in PRICE_FIELDS:
            if name in bar.values:
                return bar.values[name]
    return None


def newest_bar(registry: Registry, store: Store, s: Strategy) -> datetime | None:
    """The start of the newest closed hourly bar of a strategy's tickers (#1235).

    The store keeps closed hourly bars only (:func:`fetchers.yahoo`), so this is the bar that
    closed last.

    Args:
        registry: The registry.
        store: The store.
        s: The strategy, of the hourly horizon.

    Returns:
        The latest start among its tickers' newest bars, or None when none has a bar.
    """
    starts = [datetime.fromisoformat(bars[-1].time) for t in s.tickers
              if (bars := store.bars(registry.tickers[t].sources[0], HOURLY))]  # fmt: skip
    return max(starts, default=None)


def hourly_fills(registry: Registry, store: Store, s: Strategy, at: datetime) -> dict[str, float]:
    """Each ticker's close of the bar that starts at ``at``: the backtest's fill (#1235).

    A ticker with no bar at ``at`` keeps its last close before it, as ``align.carry`` does.

    Args:
        registry: The registry.
        store: The store.
        s: The strategy, of the hourly horizon.
        at: The start of the bar.

    Returns:
        The prices, by ticker, of the tickers that have one.
    """
    found = {}
    for t in s.tickers:
        bars = store.bars(registry.tickers[t].sources[0], HOURLY)
        found[t] = price([b for b in bars if datetime.fromisoformat(b.time) <= at])
    return {t: p for t, p in found.items() if p is not None}


def decision_time(registry: Registry, store: Store, s: Strategy, now: datetime) -> datetime | str:
    """When a strategy's decision is, or why it has none at this tick.

    An hourly strategy decides at the start of the newest closed bar, as a backtest does
    (#1235). It has no decision when no bar closed since its last one, as out of a session.
    Any other strategy decides at the tick's time, once in each period of its horizon.

    Args:
        registry: The registry.
        store: The store.
        s: The strategy.
        now: The tick's time.

    Returns:
        The time of the decision, or "no new bar" or "not due".
    """
    last = store.last_action("strategies", s.id)
    if bar_horizon(s.horizon) != HOURLY:
        return now if due(last, s.horizon, now) else "not due"
    newest = newest_bar(registry, store, s)
    if newest is None or (last is not None and last >= newest):
        return "no new bar"
    return newest


def data_at(registry: Registry, store: Store, s: Strategy, at: datetime) -> code.Data:
    """What a strategy's rule reads at ``at``: its series, and when each value was public.

    A daily strategy reads every bar in the store, which are all public by the tick's time.
    An hourly one reads the bars visible at ``at``, the start of its bar (#1235).

    Args:
        registry: The registry.
        store: The store.
        s: The strategy.
        at: The time of the decision.

    Returns:
        The data.
    """
    bars = bar_horizon(s.horizon)
    # The delays of the strategy's bars, as the harness reads them (#1229).
    delays = fetchers.backfill(bars)

    def read(src: Source) -> list[Bar]:
        """A series' bars as the rule reads them at ``at``.

        Args:
            src: The series.

        Returns:
            The bars.
        """
        delay, horizon = delays.get(src.dataset), DAILY if src.dataset == code.INSIDERS else bars
        if src.dataset in feed.SCHEDULED:
            return feed.scheduled(store.records(src), at, delay)
        if bars == HOURLY:
            return basis(store.records(src, horizon), at, delay)
        return store.bars(src, horizon)

    def first(src: Source) -> dict[float, float]:
        """When each bar of ``src`` first became visible (#1074).

        Args:
            src: The series.

        Returns:
            The map of :func:`vintages.released`.
        """
        delay, timed = delays.get(src.dataset), src.dataset in feed.SCHEDULED
        records = store.records(src) if timed else store.records(src, bars)  # as series reads
        return vintages.released(records, delay, timed, src.dataset in vintages.ESTIMATED)

    return code.Data(registry, {src: read(src) for src in code.reads(registry, s)}, first)
