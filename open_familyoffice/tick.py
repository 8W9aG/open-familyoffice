"""The hourly tick: pull the data that strategies need, then let them act in paper trading.

The project's one Modal app (``scripts/modal_app.py``) runs :func:`main` once an hour. Each
tick does this, in order:

1. **Plan.** A prelive or live strategy needs its tickers' sources and its other series.
   An hourly strategy reads them as hourly bars, and any other as daily bars
   (:func:`schedule.bar_horizon`). The store keeps the two apart, so a daily strategy never
   reads hourly bars (#840). A series that several strategies need at the same bars is
   pulled at the finest of their horizons. While any strategy is active, and the registry has
   FRED, the bill rate that idle cash earns (:data:`cash.RISK_FREE`) is pulled daily (#461).
   The short rates of each currency pair that it holds are pulled daily too (#1081).
2. **Pull.** A series is due once in each period of its horizon (:mod:`schedule`). The tick
   pulls each due series, records each value that is new or revised (:class:`store.Store`),
   and logs the pull. A pull that fails is logged, and the tick goes on.
3. **Strategies.** Each live strategy that is due, and has code, returns its
   target shares. The tick records them, with the latest prices, in its ledger.
4. **Portfolios.** A live portfolio acts when it is due at the finest of its strategies'
   horizons. Its strategies are all live (:func:`units.load` checks it). It records its
   combined targets: each strategy's latest targets times its weight. With no weights,
   each strategy gets an equal share.

No real money moves. The ledgers are what the evaluation reads.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from labinacan.progress import Stages, quiet

from open_familyoffice import feed, fetchers, holdings, insiders, vintages, wikipedia
from open_familyoffice import strategies as code
from open_familyoffice.actions import basis
from open_familyoffice.fetchers import FETCHERS, Fetcher, FetchSkipped, clear_xbrl
from open_familyoffice.graphs import HORIZON, Graph, graph
from open_familyoffice.portfolios import close_values
from open_familyoffice.portfolios import weights as holding_weights
from open_familyoffice.schedule import BAR_HORIZONS, DAILY, HOURLY, bar_horizon, due, finest
from open_familyoffice.store import Bar, Store, series_key
from open_familyoffice.units import (
    LIVE,
    PRELIVE,
    WINDOWED_WEIGHTINGS,
    Registry,
    Source,
    Strategy,
    load,
)
from open_familyoffice.web import redact

ACTIVE = (PRELIVE, LIVE)  # the statuses whose data is pulled; only LIVE units act
PRICE_FIELDS = ("Close", "value")  # a bar's price: Yahoo's close, or FRED's one value
Series = tuple[Source, str]  # a series and its bars' horizon, which the store keeps apart


@dataclass
class Report:
    """What one tick did: each pull's status, and each action, by key."""

    pulls: dict[str, str] = field(default_factory=dict)
    actions: dict[str, str] = field(default_factory=dict)


def _active_needs(registry: Registry) -> dict[Series, list[str]]:
    """Each series that an active strategy needs, with every strategy horizon requesting it.

    Args:
        registry: The registry.

    Returns:
        Requested horizons keyed by ``(source, bars_horizon)``.
    """
    wanted: dict[Series, list[str]] = {}
    for s in registry.strategies.values():
        if s.status not in ACTIVE:
            continue
        sources = [registry.tickers[t].sources for t in s.tickers]
        # A ticker's sec-xbrl source is its CIK, and its index-history source its index
        # symbol. Their series are pulled, not the bare symbols (#828, #865).
        tickers = [
            x for group in sources for x in group if x.dataset not in (code.XBRL, code.INDEX)
        ]
        for source in [*tickers, *s.datasets, *code.filed(registry, s)]:
            if source.dataset == code.INSIDERS:  # daily Form 4 sums, pulled once a day (#908)
                wanted.setdefault((source, DAILY), []).append(DAILY)
            else:
                wanted.setdefault((source, bar_horizon(s.horizon)), []).append(s.horizon)
        for rate in code.harness_series(registry, s):  # its cash's rates (#461, #1081)
            if rate.dataset in registry.datasets:
                wanted.setdefault((rate, DAILY), []).append(DAILY)
    return wanted


def missing_fetchers(needed: Mapping[Series, object], fetchers: Mapping[str, Fetcher]) -> list[str]:
    """Dataset ids in ``needed`` that have no entry in ``fetchers``, in order without duplicates.

    Args:
        needed: Planned series keyed by ``(source, bars_horizon)``.
        fetchers: The fetcher of each dataset.

    Returns:
        Missing dataset ids.
    """
    return list(dict.fromkeys(s.dataset for s, _ in needed if s.dataset not in fetchers))


def needs(registry: Registry, graphs: Iterable[Graph] | None = None) -> dict[Series, str]:
    """Each series that an active strategy or a graph needs, at its bars, with the finest horizon.

    Args:
        registry: The registry.
        graphs: The dependency graphs, each of whose members is pulled at :data:`HORIZON`.
            None means the one graph over every ticker (:func:`graphs.graph`, #572).

    Returns:
        The horizon to pull each series and bars at: the strategies' series in the order
        they name them, then the graphs' members, then each ticker's Wikipedia article. A
        series that hourly and daily strategies both read is two entries, one for each bars'
        horizon (#840).
    """
    wanted = _active_needs(registry)
    for g in [graph(registry)] if graphs is None else graphs:
        for member in g.members:
            wanted.setdefault((member.source, DAILY), []).append(HORIZON)
    for t in registry.tickers.values():  # each named article's page views, once a day (#964)
        if t.wikipedia is not None:
            wanted.setdefault((Source(wikipedia.DATASET, t.wikipedia), DAILY), []).append(DAILY)
    return {series: finest(horizons) for series, horizons in wanted.items()}


def pull(
    store: Store, fetchers: Mapping[str, Fetcher], needed: dict[Series, str], now: datetime
) -> dict[str, str]:
    """Pull each due series, record what is new or revised, and log each pull.

    It says on stderr when each due series starts, as ``[i/N] pulling <series>``, and how
    it ended, with the seconds it took (#1120). So a slow pull is never silent.

    Args:
        store: The store.
        fetchers: The fetcher of each dataset (:data:`fetchers.FETCHERS`).
        needed: Each series' horizon, with its bars' (:func:`needs`).
        now: The tick's time.

    Returns:
        Each series' status, by ``<dataset>/<symbol>``, with ``@hourly`` for hourly bars:
        "ok", "not due", "no bars" (first pull returned nothing), or why it failed.
    """
    clear_xbrl()
    insiders.clear()
    holdings.clear()
    statuses = {}
    wanted = {(s, b) for (s, b), h in needed.items() if due(store.last_pull(s, b), h, now)}
    stages = Stages(len(wanted))
    for (source, bars), _horizon in needed.items():
        key = series_key(source, bars)
        if (source, bars) not in wanted:
            statuses[key] = "not due"
            continue
        stages.next(f"pulling {key}")
        started = _clock()
        statuses[key] = _pull_one(store, fetchers, source, bars, now)
        _say(f"{key}: {statuses[key]} in {_clock() - started:.0f}s")
    return statuses


_clock = time.monotonic  # the seconds a pull's line reports; a test replaces it


def _say(text: str) -> None:
    """Print one progress line on stderr, unless the project's quiet option is set.

    Args:
        text: The line.
    """
    if not quiet():
        # Flushing changes when the line shows, not what it says, so no test can tell.
        print(text, file=sys.stderr, flush=True)  # pragma: no mutate, equivalent


def _pull_one(store: Store, fetchers: Mapping[str, Fetcher], source: Source, bars: str,
              now: datetime) -> str:  # fmt: skip
    """Pull one due series, record what is new or revised, and log the pull.

    Args:
        store: The store.
        fetchers: The fetcher of each dataset.
        source: The series.
        bars: Its bars' horizon.
        now: The tick's time.

    Returns:
        "ok", or why it failed.
    """
    fetch = fetchers.get(source.dataset)
    if fetch is None:
        status = f"no fetcher for {source.dataset}"
        store.log_pull(source, now, status, horizon=bars)
        return status
    known = store.bars(source, bars)
    try:
        fetched = fetch(source.symbol, bars, known[-1].time if known else None)
        if not fetched and not known:
            # Leave last_pull unset so the next tick or cached rerun retries (#1096).
            store.log_pull(source, now, "no bars", horizon=bars)
            return "no bars"
        new, revised = store.record(source, fetched, now, bars)
    except FetchSkipped as skipped:
        status = redact(str(skipped))
        store.log_pull(source, now, status, horizon=bars)
        return status
    except Exception as error:  # noqa: BLE001 (one failed pull mustn't stop the tick)
        status = redact(f"error: {type(error).__name__}: {error}")[:300]
        store.log_pull(source, now, status, horizon=bars)
        return status
    store.log_pull(source, now, "ok", new, revised, bars)
    store.pulled(source, now, bars)
    return "ok"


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


def _prices(registry: Registry, store: Store, tickers: Iterable[str],
            bars: str = DAILY) -> dict[str, float]:  # fmt: skip
    """The latest price of each ticker that has one, from its first source.

    Args:
        registry: The registry.
        store: The store.
        tickers: The tickers' ids.
        bars: The bars' horizon to read the prices from first, then the other.

    Returns:
        The prices, by ticker.
    """
    found = {}
    for t in tickers:
        source = registry.tickers[t].sources[0]
        # A ticker that only an hourly strategy reads has no daily bars, and the other way.
        for horizon in (bars, *(h for h in BAR_HORIZONS if h != bars)):
            found[t] = price(store.bars(source, horizon))
            if found[t] is not None:
                break
    return {t: p for t, p in found.items() if p is not None}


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


def _fills(registry: Registry, store: Store, s: Strategy, at: datetime) -> dict[str, float]:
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


def act_strategy(registry: Registry, store: Store, s: Strategy, now: datetime,
                 implementation: Callable[[str], code.Targets | None]) -> str:  # fmt: skip
    """Let one live strategy act, if it is due and has code.

    An hourly strategy records the decision that a backtest makes at the start of the newest
    closed bar, not a decision at the tick's time (#1235). It reads the bars visible at that
    bar's start, with the hourly delays (``fetchers.backfill``). Its ledger takes that bar's
    start as the time and each ticker's close of that bar as the price, which is the
    backtest's fill (``harness.simulate``). So the ledger is the backtest's decisions and
    fills, one bar late. When no bar closed since the last action, as out of a session, the
    tick records nothing. Any other strategy acts at the tick's time, on the bars in the
    store, with the newest prices.

    Args:
        registry: The registry.
        store: The store.
        s: The strategy.
        now: The tick's time.
        implementation: Finds a strategy's code (:func:`strategies.implementation`).

    Returns:
        What happened: "acted", "not due", "no new bar", "no code", or the error.
    """
    sources, bars = code.reads(registry, s), bar_horizon(s.horizon)
    last = store.last_action("strategies", s.id)
    if bars == HOURLY:
        newest = newest_bar(registry, store, s)
        if newest is None or (last is not None and last >= newest):
            return "no new bar"
        at = newest
    elif not due(last, s.horizon, now):
        return "not due"
    else:
        at = now
    targets_of = code.targets_for(s, implementation)
    if targets_of is None:
        return "no code"
    # The delays of the strategy's bars, as the harness reads them (#1229).
    delays = fetchers.backfill(bars)

    def read(src: Source) -> list[Bar]:
        """A series' bars as the rule reads them at ``at``.

        Args:
            src: The series.

        Returns:
            The bars. A daily strategy reads every bar in the store, which are all public by
            the tick's time. An hourly one reads the bars visible at the start of its bar.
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

    data = code.Data(registry, {src: read(src) for src in sources}, first)
    try:
        targets = code.checked(s, targets_of(data, at))
    except Exception as error:  # noqa: BLE001 (one strategy mustn't stop the tick)
        return f"error: {type(error).__name__}: {error}"[:300]
    prices = _fills(registry, store, s, at) if bars == HOURLY else _prices(
        registry, store, s.tickers, bars)  # fmt: skip
    store.act("strategies", s.id, at, targets, prices)
    store.acted("strategies", s.id, at)
    return "acted"


def act_portfolio(registry: Registry, store: Store, portfolio_id: str, now: datetime) -> str:
    """Record a live portfolio's combined targets, if it is due.

    Args:
        registry: The registry.
        store: The store.
        portfolio_id: The portfolio's id.
        now: The tick's time.

    Returns:
        What happened: "acted", "not due", or why it can't act yet.
    """
    p = registry.portfolios[portfolio_id]
    held = [registry.strategies[h.strategy] for h in p.holdings]
    if not due(store.last_action("portfolios", p.id), finest([s.horizon for s in held]), now):
        return "not due"
    # Each strategy's latest targets. The portfolio can't act until every one has acted.
    shares = {}
    for h in p.holdings:
        ledger = store.ledger("strategies", h.strategy)
        if not ledger:
            return f"{h.strategy} has not acted yet"
        shares[h.strategy] = ledger[-1]["targets"]
    # Only windowed weightings read prices, so equal and fixed rules skip reading the store.
    closes = {}
    if p.weighting in WINDOWED_WEIGHTINGS:
        closes = {t: close_values(store.bars(registry.tickers[t].sources[0])) for t in p.tickers}
    combined: dict[str, float] = {}
    for sid, weight in holding_weights(p, shares, closes).items():
        for ticker, share in shares[sid].items():
            combined[ticker] = combined.get(ticker, 0.0) + weight * share
    store.act("portfolios", p.id, now, combined, _prices(registry, store, p.tickers))
    store.acted("portfolios", p.id, now)
    return "acted"


def run(
    registry: Registry,
    store: Store,
    now: datetime,
    fetchers: Mapping[str, Fetcher] = FETCHERS,
    implementation: Callable[[str], code.Targets | None] = code.implementation,
) -> Report:
    """Run one tick: plan, pull, then let the strategies and the portfolios act.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time.
        fetchers: The fetcher of each dataset.
        implementation: Finds a strategy's code.

    Returns:
        What the tick did.

    Raises:
        ValueError: An active strategy reads a dataset that has no fetcher in ``fetchers``.
    """
    missing = missing_fetchers(_active_needs(registry), fetchers)
    if missing:
        raise ValueError(f"no fetcher for dataset(s): {', '.join(missing)}")
    report = Report(pulls=pull(store, fetchers, needs(registry), now))
    for s in registry.strategies.values():
        if s.status == LIVE:
            report.actions[f"strategies/{s.id}"] = act_strategy(registry, store, s, now,
                                                                implementation)  # fmt: skip
    for p in registry.portfolios.values():
        if p.status == LIVE:
            report.actions[f"portfolios/{p.id}"] = act_portfolio(registry, store, p.id, now)
    return report


def main(root: Path, now: datetime | None = None) -> Report:
    """Run one tick on the store at ``root``, and print what it did as JSON.

    Args:
        root: The store's folder: the Modal Volume's mount.
        now: The tick's time, or None for the clock's.

    Returns:
        What the tick did.
    """
    report = run(load(), Store(root), now or datetime.now(UTC))
    print(json.dumps({"pulls": report.pulls, "actions": report.actions}, sort_keys=True))
    return report
