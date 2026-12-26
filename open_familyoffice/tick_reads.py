"""What the tick reads for a unit's decision: its time, its data and its prices (#1235, #1262).

A backtest acts at each bar's start (``harness.simulate``). The tick runs at minute 7 of each
hour. So for every horizon the tick records the backtest's decision for the newest closed bar,
once in each period of the unit's horizon. :func:`decision_time` and
:func:`portfolio_decision_time` find that bar. :func:`data_at` and :func:`portfolio_closes`
give the bars visible at its start. :func:`fills` gives each ticker's close of that bar,
which is the backtest's fill.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from datetime import UTC, date, datetime, timedelta
from typing import Any

from open_familyoffice import strategies as code
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.actions import basis
from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.portfolios import close_values
from open_familyoffice.rules import feed
from open_familyoffice.schedule import DAILY, HOURLY, bar_horizon, due, finest
from open_familyoffice.sizing.weights import drift
from open_familyoffice.storage import false_bars, settled_bars
from open_familyoffice.storage.futures_rolls import adjusted_records
from open_familyoffice.storage.split_basis import carried
from open_familyoffice.store import vintages
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Portfolio, Registry, Source, Strategy, Ticker

PRICE_FIELDS = ("Close", "value")  # a bar's price: Yahoo's close, or FRED's one value
ONE_DAY = timedelta(days=1)  # daily back-fill delay threshold for trading-date close checks


def _bar_price(bar: Bar) -> float | None:
    """One bar's Close or value, or None when it has neither.

    Args:
        bar: The bar.

    Returns:
        The price, or None.
    """
    for name in PRICE_FIELDS:
        if name in bar.values:
            return bar.values[name]
    return None


def price(bars: list[Bar]) -> float | None:
    """The latest price of a series: its last bar's Close or value, or None.

    Args:
        bars: The series' bars, in time order.

    Returns:
        The price, or None when the series has no bar with a price.
    """
    for bar in reversed(bars):
        found = _bar_price(bar)
        if found is not None:
            return found
    return None


def _is_closed(bar_time: datetime, dataset: str, bars: str, now: datetime) -> bool:
    """Whether a bar starting at ``bar_time`` has closed by ``now``.

    Args:
        bar_time: The bar's start time, with a time zone.
        dataset: The series' dataset id.
        bars: The series' bar horizon.
        now: The tick's time.

    Returns:
        True when the bar is closed at ``now``.
    """
    delay = fetchers.backfill(bars).get(dataset)
    if delay is None:
        return bar_time <= now
    if bars == DAILY and delay >= ONE_DAY:
        return trading_date(bar_time) < now.astimezone(UTC).date()
    return bar_time + delay <= now


def _series_bars(
    store: Store, ticker: Ticker, preferred: str, *, fallback: bool
) -> tuple[list[Bar], str, Source]:
    """A ticker's bars at ``preferred``, or the other horizon when ``fallback`` is true.

    Each horizon's bars come from the ticker's source for them (``Ticker.price``, #1360).

    Args:
        store: The store.
        ticker: The ticker.
        preferred: The bar horizon to read first.
        fallback: Whether to try the other bar horizon when ``preferred`` has no bars.

    Returns:
        The bars, the horizon they came from, and their series.
    """
    source = ticker.price(preferred)
    series = store.bars(source, preferred)
    if series or not fallback:
        return series, preferred, source
    other = HOURLY if preferred == DAILY else DAILY
    return store.bars(ticker.price(other), other), other, ticker.price(other)


def _pending(store: Store, source: Source, bars: str) -> date | None:
    """The trading date of a continuous future's newest daily bar, which isn't settled (#3741).

    Args:
        store: The store.
        source: The series.
        bars: The series' bar horizon.

    Returns:
        The date, or None for hourly bars and for any other series.
    """
    if bars != DAILY:
        return None
    return settled_bars.pending(source, false_bars.without(source, store.raw_records(source)))


def _newest(
    registry: Registry,
    store: Store,
    tickers: Iterable[str],
    preferred: str,
    now: datetime | None = None,
    *,
    fallback: bool = False,
) -> datetime | None:
    """The start of the newest closed bar among ``tickers``.

    A continuous future's newest daily bar isn't settled (:mod:`storage.settled_bars`, #3741). So
    no ticker's daily bar counts from that bar's date on. A unit of futures and stocks then
    waits for its futures' fills. A coin's weekend bars wait for Monday's bar too. The tick
    acts only on the newest bar, so such a unit has no decision at the bars before it.

    Args:
        registry: The registry.
        store: The store.
        tickers: The tickers' ids.
        preferred: The bar horizon to read first.
        now: The tick's time, or None to read every stored bar.
        fallback: Whether to try the other bar horizon when ``preferred`` has no bars.

    Returns:
        The latest closed bar's start, or None when no ticker has one.
    """
    found = [_series_bars(store, registry.tickers[t], preferred, fallback=fallback)
             for t in tickers]  # fmt: skip
    waits = [day for _, bars, source in found if (day := _pending(store, source, bars))]
    until = min(waits, default=date.max)
    latest: datetime | None = None
    for series, bars, source in found:
        for bar in reversed(series):
            bar_time = datetime.fromisoformat(bar.time)
            if trading_date(bar_time) >= until:
                continue
            if now is None or _is_closed(bar_time, source.dataset, bars, now):
                # An equal time is the same time.
                if latest is None or bar_time > latest:  # pragma: no mutate, equivalent
                    latest = bar_time
                break
    return latest


def newest_bar(
    registry: Registry, store: Store, s: Strategy, now: datetime | None = None
) -> datetime | None:
    """The start of the newest closed bar of a strategy's tickers (#1235, #1262).

    Args:
        registry: The registry.
        store: The store.
        s: The strategy.
        now: The tick's time, or None to read every stored bar.

    Returns:
        The latest start among its tickers' newest closed bars, or None when none has one.
    """
    return _newest(registry, store, s.tickers, bar_horizon(s.horizon), now)


def fills(
    registry: Registry,
    store: Store,
    tickers: Iterable[str],
    at: datetime,
    bars: str = DAILY,
    *,
    now: datetime | None = None,
    fallback: bool = False,
) -> dict[str, float]:
    """Each ticker's close of the bar at or before ``at``: the backtest's fill (#1235, #1262).

    A ticker with no bar at ``at`` keeps its last close before it, as ``align.carry`` does.

    Args:
        registry: The registry.
        store: The store.
        tickers: The tickers' ids.
        at: The start of the bar.
        bars: The bar horizon to read first.
        now: The tick's time, or None to ignore whether a bar has closed.
        fallback: Whether to try the other bar horizon when ``bars`` has no bars.

    Returns:
        The prices, by ticker, of the tickers that have one.
    """
    found: dict[str, float] = {}
    for ticker in tickers:
        series, used, source = _series_bars(store, registry.tickers[ticker], bars,
                                            fallback=fallback)  # fmt: skip
        for bar in reversed(series):
            bar_time = datetime.fromisoformat(bar.time)
            if bar_time <= at and (now is None or _is_closed(bar_time, source.dataset, used, now)):
                value = _bar_price(bar)
                if value is not None:
                    found[ticker] = value
                    break
    return found


def _due_time(last: datetime | None, horizon: str, newest: datetime | None) -> datetime | str:
    """Whether ``newest`` starts a due decision after ``last``.

    Args:
        last: When the unit last acted, or None.
        horizon: The unit's horizon.
        newest: The start of the newest closed bar, or None.

    Returns:
        ``newest``, or "no new bar" or "not due".
    """
    if newest is None or (last is not None and last >= newest):
        return "no new bar"
    if not due(last, horizon, newest):
        return "not due"
    return newest


def decision_time(registry: Registry, store: Store, s: Strategy, now: datetime) -> datetime | str:
    """When a strategy's decision is, or why it has none at this tick (#1235, #1262).

    Every strategy decides at the start of the newest closed bar, once in each period of its
    horizon, as a backtest does. It has no decision when no bar closed since its last one.

    Args:
        registry: The registry.
        store: The store.
        s: The strategy.
        now: The tick's time.

    Returns:
        The time of the decision, or "no new bar" or "not due".
    """
    return _due_time(
        store.last_action("strategies", s.id), s.horizon, newest_bar(registry, store, s, now)
    )


def portfolio_decision_time(
    registry: Registry, store: Store, p: Portfolio, now: datetime
) -> datetime | str:
    """When a portfolio's decision is, or why it has none at this tick (#1262).

    A portfolio acts at the start of its tickers' newest closed bar. It acts once in each period
    of its holdings' finest horizon, as a backtest does.

    Args:
        registry: The registry.
        store: The store.
        p: The portfolio.
        now: The tick's time.

    Returns:
        The time of the decision, or "no new bar" or "not due".
    """
    horizon = finest([registry.strategies[h.strategy].horizon for h in p.holdings])
    newest = _newest(registry, store, p.tickers, bar_horizon(horizon), now, fallback=True)
    return _due_time(store.last_action("portfolios", p.id), horizon, newest)


def targets_at(ledger: Sequence[dict[str, Any]], at: datetime) -> dict[str, float] | None:
    """The latest targets in ``ledger`` recorded at or before ``at``, or None (#1262).

    Args:
        ledger: A strategy's ledger entries, oldest first.
        at: The portfolio decision's bar start.

    Returns:
        The target weights, or None when the strategy has no action by ``at``.
    """
    for line in reversed(ledger):
        if datetime.fromisoformat(line["at"]) <= at:
            return dict(line["targets"])
    return None


def drifted_at(ledger: Sequence[dict[str, Any]], at: datetime,
               prices: dict[str, float]) -> dict[str, float]:  # fmt: skip
    """The unit's last targets, drifted by its prices to ``prices`` (#1640).

    This is what ``harness.simulate`` passes to a policy as ``drifted``. A ticker with no
    price at either end keeps its weight, and so does every ticker when the book's value is 0.

    Args:
        ledger: The unit's ledger entries, oldest first.
        at: The decision's bar start.
        prices: Each ticker's price now.

    Returns:
        The drifted weights, or no weights when the unit has no action by ``at``.

    Examples:
        >>> drifted_at([{"at": "2026-01-02T00:00:00+00:00", "targets": {"A": 0.5, "B": 0.5},
        ...              "prices": {"A": 10.0, "B": 10.0}}],
        ...            datetime(2026, 1, 3, tzinfo=UTC), {"A": 12.0, "B": 10.0})
        {'A': 0.5454545454545454, 'B': 0.45454545454545453}
    """
    entry = next((e for e in reversed(ledger) if datetime.fromisoformat(e["at"]) <= at), None)
    if entry is None:
        return {}
    return drift(entry["targets"], entry.get("prices", {}), prices)


def portfolio_closes(
    registry: Registry, store: Store, tickers: Iterable[str], at: datetime, preferred: str
) -> dict[str, list[float]]:
    """Each ticker's closes visible at ``at``, for windowed portfolio weights (#1262).

    Args:
        registry: The registry.
        store: The store.
        tickers: The portfolio's tickers.
        at: The portfolio decision's bar start.
        preferred: The bar horizon to read first.

    Returns:
        The closes visible at ``at``, by ticker, excluding the bar starting at ``at``.
    """
    other = HOURLY if preferred == DAILY else DAILY
    out: dict[str, list[float]] = {}
    for ticker in tickers:
        source, bars = registry.tickers[ticker].price(preferred), preferred
        records = store.records(source, preferred)
        if not records:
            source, bars = registry.tickers[ticker].price(other), other
            records = store.records(source, other)
        delay = fetchers.backfill(bars).get(source.dataset)
        daily_map = (
            {source: store.records(source)} if bars == HOURLY else None
        )  # pragma: no mutate, equivalent: daily bars match their own range and rolls
        records = adjusted_records(registry, {source: records}, daily=daily_map)[source]  # (#2836)
        out[ticker] = close_values(basis(records, at, delay))
    return out


def _adjusted_reads(registry: Registry, store: Store, s: Strategy) -> dict[Source, Any]:
    """Each series ``s`` reads, back-adjusted at futures rolls (#2836, #4350).

    Args:
        registry: The registry.
        store: The store.
        s: The strategy.

    Returns:
        Each series' adjusted stored lines, keyed by source.
    """
    raw = {src: (b := code.bars_of(src, s.horizon), store.records(src, b))
           for src in code.reads(registry, s)}  # fmt: skip
    daily_map = {src: store.records(src) for src, (b, _) in raw.items() if b == HOURLY}
    return adjusted_records(registry, {src: ls for src, (_, ls) in raw.items()}, daily=daily_map)


def data_at(registry: Registry, store: Store, s: Strategy, at: datetime) -> code.Data:
    """What a strategy's rule reads at ``at``: its series, and when each value was public.

    Every strategy reads the bars visible at ``at``, the start of its bar (#1235, #1262),
    excluding the bar that the decision fills at.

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
    stored = _adjusted_reads(registry, store, s)

    def read(src: Source) -> list[Bar]:
        """A series' bars as the rule reads them at ``at``.

        Args:
            src: The series.

        Returns:
            The bars.
        """
        delay = delays.get(src.dataset)
        if src.dataset in feed.SCHEDULED:
            return feed.scheduled(store.records(src), at, delay)
        return basis(stored[src], at, delay)

    def first(src: Source) -> dict[float, float]:
        """When each bar of ``src`` first became visible (#1074).

        Args:
            src: The series.

        Returns:
            The map of :func:`vintages.released`.
        """
        delay, timed = delays.get(src.dataset), src.dataset in feed.SCHEDULED
        # The same lines as read() gives the rule, so each value's release matches its bar.
        records = store.records(src) if timed else store.records(src, code.bars_of(src, s.horizon))
        return vintages.released(records, delay, timed, src.dataset in vintages.ESTIMATED)

    return code.Data(registry, {src: read(src) for src in code.reads(registry, s)}, first,
                     now=at, splits=carried(stored, delays)(at))  # fmt: skip
