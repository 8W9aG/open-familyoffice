"""The hourly tick: pull the data that strategies need, then let them act in paper trading.

The project's one Modal app (``scripts/modal_app.py``) runs :func:`main` once an hour. Each
tick does this, in order:

1. **Plan.** A prelive or live strategy needs its tickers' sources and its other series.
   An hourly strategy reads them as hourly bars, and any other as daily bars
   (:func:`schedule.bar_horizon`). The store keeps the two apart, so a daily strategy never
   reads hourly bars (#840). A series that several strategies need at the same bars is
   pulled at the finest of their horizons. While any strategy is active, and the registry has
   FRED, the bill rate that idle cash earns (:data:`cash.RISK_FREE`) is pulled daily (#461).
   The short rates of each currency pair that it holds are pulled daily too (#1081). Each
   registered prediction-market series is pulled daily, for paper trading (#1495). So is each
   calendar that has no history (:mod:`calendars.alpha_vantage`, #1406).
2. **Pull.** A series is due once in each period of its horizon (:mod:`schedule`). The tick
   first pulls each due series that a live strategy or an active pool's gate reads
   (:func:`live_first`, #3616). It pulls the other series after step 4, when the live units
   have acted and the tick has kept what they wrote. So a slow source that no live unit reads
   can't stop a live strategy. A source that hangs or fails may take at most
   ``time_limit.LIMIT`` seconds of one tick (#3624). The tick pulls each due series, records
   each value that is new or revised (:class:`store.Store`), and logs the pull. A pull that
   fails is logged, and the tick goes on.
3. **Strategies.** Each live strategy acts on its newest closed bar in a due period. It records a
   backtest's decision at that bar's start and fills at its close (:func:`act_strategy`, #1235,
   #1262). A prediction-market strategy records its orders instead. It records them at the
   replay's newest decision time, with its paper account's new periods
   (:func:`contract_paper.act`, #1755). A betting strategy pulls The Odds API's quotes and
   scores, bets before kick-off and settles from the scores (:mod:`paper_trading.betting`, #3252).
   Once the tick has kept its work, it reads Kalshi's books for the new decisions (#3725).
4. **Portfolios.** A live portfolio acts at the start of the newest closed bar in each period of
   its holdings' finest horizon (:func:`act_portfolio`, #1262). Its strategies are all live
   (:func:`units.load` checks it). It combines each strategy's targets as of that bar by its
   weight, and fills at that bar's close. With no weights, each gets an equal share. A regime
   portfolio keeps its state in its ledger (:mod:`switching.paper`, #3272).
5. **Holes.** The tick lists each series that has failed for :data:`STALE_AFTER` with no
   passing pull (:func:`stale`). The Modal app fails its run while the list isn't empty (#2603).

No real money moves. The ledgers are what the evaluation reads.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from labinacan.progress import Stages, quiet

from open_familyoffice import strategies as code
from open_familyoffice.betting import betting, contract_paper, event_replay
from open_familyoffice.betting.event_contracts import events_of
from open_familyoffice.costs.costs import PAPER_VENUE, VENUES
from open_familyoffice.data import atp, odds_api
from open_familyoffice.data.filings import holdings, insiders
from open_familyoffice.data.macro import wikipedia
from open_familyoffice.data.markets import afl, football, kalshi
from open_familyoffice.data.markets.calendars import alpha_vantage as calendars
from open_familyoffice.data.markets.fetchers import (
    FETCHERS,
    ROOTED,
    Fetcher,
    FetchSkipped,
    clear_xbrl,
)
from open_familyoffice.data.markets.filers import holdings as filer_holdings
from open_familyoffice.data.markets.filers import sizes as filer_sizes
from open_familyoffice.data.markets.web import redact
from open_familyoffice.graph.graphs import HORIZON, Graph, graph
from open_familyoffice.paper_trading import betting as betting_paper
from open_familyoffice.paper_trading import kalshi_books
from open_familyoffice.pooling import paper as pool_paper
from open_familyoffice.portfolios import weights as holding_weights
from open_familyoffice.schedule import DAILY, bar_horizon, due, finest
from open_familyoffice.sizing.book import booked, reads_book
from open_familyoffice.sizing.weights import net_buffer
from open_familyoffice.storage.pull_holes import FAILED as FAILED
from open_familyoffice.storage.pull_holes import PASSED as PASSED
from open_familyoffice.storage.pull_holes import STALE_AFTER as STALE_AFTER
from open_familyoffice.storage.pull_holes import stale
from open_familyoffice.storage.time_limit import SourceLimit
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.switching import paper as regime_paper
from open_familyoffice.tick_reads import (
    data_at,
    decision_time,
    drifted_at,
    fills,
    portfolio_closes,
    portfolio_decision_time,
    targets_at,
)
from open_familyoffice.tick_reads import price as price
from open_familyoffice.units import (
    ACTIVE,
    LIVE,
    PREDICTION,
    WINDOWED_WEIGHTINGS,
    Registry,
    Source,
    Strategy,
    load,
)

Series = tuple[Source, str]  # a series and its bars' horizon, which the store keeps apart


@dataclass
class Report:
    """What one tick did: each pull's status, and each action, by key."""

    pulls: dict[str, str] = field(default_factory=dict)
    actions: dict[str, str] = field(default_factory=dict)
    stale: list[str] = field(default_factory=list)  # the series that :func:`stale` lists


def _active_needs(registry: Registry,
                  statuses: Collection[str] = ACTIVE) -> dict[Series, list[str]]:  # fmt: skip
    """Each series that an active strategy, pool or regime needs, with every horizon asking.

    Args:
        registry: The registry.
        statuses: The statuses of the strategies, and of the portfolios whose regimes, to read.
            Every active pool's gate series is in the result with any statuses.

    Returns:
        Requested horizons keyed by ``(source, bars_horizon)``.
    """
    wanted: dict[Series, list[str]] = {}
    for s in [*registry.strategies.values(), *regime_paper.conditions(registry)]:
        if s.status not in statuses:
            continue
        # An hourly strategy reads a ticker's hourly source too, when it has one (#1360).
        sources = [(*registry.tickers[t].sources, registry.tickers[t].price(bar_horizon(s.horizon)))
                   for t in s.tickers]  # fmt: skip
        # A prediction-market series has daily bars at any horizon (#1495). It is pulled at
        # the strategy's horizon, so an hourly decision sees the trades up to its hour (#1812).
        pairs = zip(s.tickers, sources, strict=True)  # pragma: no mutate, equivalent: one length
        contracts = {x for t, group in pairs if registry.tickers[t].market == PREDICTION
                     for x in group}  # fmt: skip
        # Skip non-bar ticker sources: sec-xbrl CIKs, index-history symbols, and the match
        # tables of football-data and AFL Tables (#828, #865, #742, #3508).
        tickers = [x for group in sources for x in group if x.dataset not in
                   (code.XBRL, code.INDEX, *betting.MATCH_DATASETS)]  # fmt: skip
        # Read-only tickers pull only their price series at the strategy's bars (#1411).
        read_prices = [registry.tickers[t].price(bar_horizon(s.horizon)) for t in s.reads]
        for source in [*tickers, *read_prices, *s.datasets, *code.filed(registry, s)]:
            if source.dataset in (*code.HOURLY_ONLY, *betting.MATCH_DATASETS):
                continue  # pull-gdelt pulls all news at once, and betting_paper pulls match tables
            # Form 4 sums and page views have daily bars only, pulled once a day (#908, #1334).
            if source.dataset in code.DAILY_ONLY:
                wanted.setdefault((source, DAILY), []).append(DAILY)
            elif source in contracts:  # daily bars, pulled at the horizon (#1495, #1812)
                wanted.setdefault((source, DAILY), []).append(s.horizon)
            else:
                wanted.setdefault((source, bar_horizon(s.horizon)), []).append(s.horizon)
        # Its cash's rates (#461, #1081), and a contract's event dates (#2852), as daily bars.
        rates = [r for r in code.harness_series(registry, s) if r.dataset in registry.datasets]
        for daily in [*events_of(registry, [s]).values(), *rates]:
            wanted.setdefault((daily, DAILY), []).append(DAILY)
    for source in pool_paper.gate_series(registry):
        wanted.setdefault((source, DAILY), []).append(DAILY)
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
        they name them, then the graphs' members, then each prediction-market series and
        calendar, then each ticker's Wikipedia article. A series that hourly and daily
        strategies both read is two entries, one for each bars' horizon (#840).
    """
    wanted = _active_needs(registry)
    for g in [graph(registry)] if graphs is None else graphs:
        for member in g.members:
            wanted.setdefault((member.source, DAILY), []).append(HORIZON)
    for t in registry.tickers.values():  # each prediction market (#1495) and calendar (#1406)
        for source in t.sources:
            if t.market == PREDICTION or source.dataset == calendars.DATASET:
                wanted.setdefault((source, DAILY), []).append(DAILY)
    for t in registry.tickers.values():  # each named article's page views, once a day (#964)
        if t.wikipedia is not None:
            wanted.setdefault((Source(wikipedia.DATASET, t.wikipedia), DAILY), []).append(DAILY)
    return {series: finest(horizons) for series, horizons in wanted.items()}


def live_first(
    registry: Registry, needed: Mapping[Series, str]
) -> tuple[dict[Series, str], dict[Series, str]]:
    """Split the planned series into those that the live units read, and the rest (#3616).

    The tick pulls the first part, lets the live units act, and only then pulls the rest. So
    a slow source that no live unit reads can't stop a live strategy.

    Args:
        registry: The registry.
        needed: Each series' horizon, with its bars' (:func:`needs`).

    Returns:
        The two parts, each in the order of ``needed`` and with its horizons. The first part
        has the series of each live strategy and the gate series of each active pool.
    """
    live = _active_needs(registry, (LIVE,))
    first = {series: h for series, h in needed.items() if series in live}
    return first, {series: h for series, h in needed.items() if series not in live}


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
        Each series' status, by ``<dataset>/<symbol>``, with ``@hourly`` for hourly bars: "ok",
        "not due", "no bars" (first pull returned nothing), or why it failed.
    """
    clear_xbrl()
    insiders.clear()
    filer_holdings.clear()
    filer_sizes.clear()
    holdings.clear()
    statuses = {}
    with store.batch():  # one write of the state, not one for each series (#2229)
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
        "ok", or why it failed or stopped part way. Only "ok" makes the series not due.
    """
    fetch = fetchers.get(source.dataset)
    if fetch is None:
        status = f"no fetcher for {source.dataset}"
        store.log_pull(source, now, status, horizon=bars)
        return status
    known, status = store.bars(source, bars), "ok"
    try:
        rooted = {"root": store.root} if source.dataset in ROOTED else {}
        try:
            fetched = fetch(source.symbol, bars, known[-1].time if known else None, **rooted)
        except FetchSkipped as skipped:  # it can hold what it read before it stopped (#3846)
            fetched, status = skipped.bars, redact(str(skipped))
        if not fetched and not known and status == "ok":
            # Leave last_pull unset so the next tick or cached rerun retries (#1096).
            store.log_pull(source, now, "no bars", horizon=bars)
            return "no bars"
        new, revised = store.record(source, fetched, now, bars)
    except Exception as error:  # noqa: BLE001 (one failed pull mustn't stop the tick)
        status = redact(f"error: {type(error).__name__}: {error}")[:300]
        store.log_pull(source, now, status, horizon=bars)
        return status
    store.log_pull(source, now, status, new, revised, bars)
    if status == "ok":
        store.pulled(source, now, bars)
    return status


def act_strategy(registry: Registry, store: Store, s: Strategy, now: datetime,
                 implementation: Callable[[str], code.Targets | None]) -> str:  # fmt: skip
    """Let one live strategy act, if it has a new closed bar in a due period and has code.

    Every strategy records a backtest's decision at the start of the newest closed bar, not a
    decision at the tick's time (#1235, #1262). It reads the bars visible at that bar's start,
    with its bar horizon's delays (``fetchers.backfill``). Its ledger takes that bar's start as
    the time. The price is each ticker's close of that bar, which is the backtest's fill
    (``harness.simulate``). When no bar closed since the last action, as out of a session or on
    a weekend, the tick records nothing.

    Args:
        registry: The registry.
        store: The store.
        s: The strategy.
        now: The tick's time.
        implementation: Finds a strategy's code (:func:`strategies.implementation`).

    Returns:
        What happened: "acted", "not due", "no new bar", "no code", or the error.
    """
    at = decision_time(registry, store, s, now)
    if isinstance(at, str):
        return at
    targets_of = code.targets_for(s, implementation)
    if targets_of is None:
        return "no code"
    prices = fills(registry, store, s.tickers, at, bar_horizon(s.horizon), now=now)
    try:
        targets = code.checked(s, targets_of(data_at(registry, store, s, at), at))
        if reads_book(s):  # a buffer or a passive one: on its drifted weights, as the backtest
            drifted = drifted_at(store.ledger("strategies", s.id), at, prices)
            targets = code.checked(s, booked(s, targets, drifted))
    except Exception as error:  # noqa: BLE001 (one strategy mustn't stop the tick)
        return f"error: {type(error).__name__}: {error}"[:300]
    store.act("strategies", s.id, at, targets, prices)
    store.acted("strategies", s.id, at)
    return "acted"


def act_portfolio(registry: Registry, store: Store, portfolio_id: str, now: datetime) -> str:
    """Record a live portfolio's combined targets for the newest closed bar, if due (#1262).

    Args:
        registry: The registry.
        store: The store.
        portfolio_id: The portfolio's id.
        now: The tick's time.

    Returns:
        What happened: "acted", "not due", "no new bar", or why it can't act yet.
    """
    p = registry.portfolios[portfolio_id]
    if p.pool is not None:  # its record combines its members' (#3485)
        return pool_paper.act(registry, store, p, p.pool, now, VENUES[PAPER_VENUE])
    for h in p.holdings:  # its ledger has orders, not targets (#1755)
        if event_replay.is_contracts(registry, registry.strategies[h.strategy]):
            return f"{h.strategy} trades contracts, which a paper portfolio can't hold yet"
    at = portfolio_decision_time(registry, store, p, now)
    if isinstance(at, str):
        return at
    bars = bar_horizon(finest([registry.strategies[h.strategy].horizon for h in p.holdings]))
    prices = fills(registry, store, p.tickers, at, bars, now=now, fallback=True)
    # Each strategy's latest targets at or before ``at``, drifted to ``at`` by the fill prices.
    # The backtest drifts a member's book between its decisions by the same rule (#2068).
    # Every holding must have acted by then.
    shares = {}
    for h in p.holdings:
        ledger = store.ledger("strategies", h.strategy)
        if targets_at(ledger, at) is None:
            return f"{h.strategy} has not acted yet"
        shares[h.strategy] = drifted_at(ledger, at, prices)
    # Only windowed weightings read closes, strictly as visible at ``at`` (before its close).
    closes = {}  # pragma: no mutate, equivalent: no other weighting reads it
    if p.weighting in WINDOWED_WEIGHTINGS:
        closes = portfolio_closes(registry, store, p.tickers, at, bars)
    regime = regime_paper.decide(registry, store, p, at)  # None for another weighting (#3272)
    if isinstance(regime, str):
        return regime
    combined: dict[str, float] = {}
    by_strategy = regime.weights if regime else holding_weights(p, shares, closes)
    for sid, weight in by_strategy.items():
        for ticker, share in shares[sid].items():
            combined[ticker] = combined.get(ticker, 0.0) + weight * share
    if p.buffer is not None:  # as the backtest does, on the weights drifted to now (#1640)
        drifted = drifted_at(store.ledger("portfolios", p.id), at, prices)
        combined = net_buffer(combined, drifted, p.buffer)
    store.act("portfolios", p.id, at, combined, prices, regime.line if regime else None)
    store.acted("portfolios", p.id, at)
    return "acted"


def run(
    registry: Registry,
    store: Store,
    now: datetime,
    fetchers: Mapping[str, Fetcher] = FETCHERS,
    implementation: Callable[[str], code.Targets | None] = code.implementation,
    odds: odds_api.Get = odds_api.request,
    checkpoint: Callable[[], None] = lambda: None,
    books: kalshi.Get = kalshi.get,
) -> Report:
    """Run one tick: plan, pull the live units' series, let them act, then pull the rest.

    The live units act before the tick pulls the series that no live unit reads (#3616). The
    tick then writes the state and calls ``checkpoint``. So a slow or hanging source that no
    live unit reads can't stop or lose an action.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time.
        fetchers: The fetcher of each dataset.
        implementation: Finds a strategy's code.
        odds: Makes a request of The Odds API for a betting strategy (:mod:`paper_trading.betting`).
        checkpoint: Keeps what the tick wrote so far, after the units act and before the
            other pulls, such as a commit of the Modal Volume.
        books: Reads Kalshi's order books of the matches just decided (:mod:`kalshi_books`).

    Returns:
        What the tick did.

    Raises:
        ValueError: An active strategy reads a dataset that has no fetcher in ``fetchers``.
    """
    if missing := missing_fetchers(_active_needs(registry), fetchers):
        raise ValueError(f"no fetcher for dataset(s): {', '.join(missing)}")
    limit = SourceLimit()  # a source that hangs can't stop the live units (#3624)
    fetchers = {dataset: limit.guard(dataset, fetch) for dataset, fetch in fetchers.items()}
    odds, books = limit.guard(odds_api.DATASET, odds), limit.guard(kalshi.DATASET, books)
    seasons = limit.guard(atp.DATASET, atp.fetch)  # for a bet at a match's start (#3982)
    pages = limit.guard(afl.DATASET, afl.season_rows)  # for the AFL's history (#3977)
    files = limit.guard(betting.DATASET, football.fetch)  # for a football one (#4334)
    first, rest = live_first(registry, needs(registry))
    with store.batch():  # one write of the state, not one for each series (#2229)
        report = Report(pulls=pull(store, fetchers, first, now))
        report.pulls.update(betting_paper.pull(registry, store, now, odds, seasons, pages, files))
        settling = {s.id for s in betting_paper.active(registry, store)}  # with open bets (#3942)
        for s in registry.strategies.values():
            if s.status != LIVE and s.id not in settling:
                continue
            if event_replay.is_contracts(registry, s):  # a list of orders, not targets (#1755)
                report.actions[f"strategies/{s.id}"] = contract_paper.act(registry, store, s, now)
            elif betting.is_betting(registry, s):  # bets on matches, not targets (#3252)
                report.actions[f"strategies/{s.id}"] = betting_paper.act(registry, store, s, now)
            else:
                report.actions[f"strategies/{s.id}"] = act_strategy(registry, store, s, now,
                                                                    implementation)  # fmt: skip
        for p in registry.portfolios.values():
            if p.status == LIVE:
                report.actions[f"portfolios/{p.id}"] = act_portfolio(registry, store, p.id, now)
    checkpoint()  # after the batch, so the state has the actions (#3616)
    report.pulls.update(kalshi_books.pull(registry, store, now, books))  # #3725
    report.pulls.update(pull(store, fetchers, rest, now))
    return report


def main(root: Path, now: datetime | None = None,
         checkpoint: Callable[[], None] = lambda: None) -> Report:  # fmt: skip
    """Run one tick on the store at ``root``, and print what it did as JSON.

    Args:
        root: The store's folder: the Modal Volume's mount.
        now: The tick's time, or None for the clock's.
        checkpoint: Keeps what the tick wrote once the live units act (:func:`run`).

    Returns:
        What the tick did.
    """
    now = now or datetime.now(UTC)
    store = Store(root)
    report = run(load(), store, now, checkpoint=checkpoint)
    report.stale = stale(store.pulls(), now, report.pulls)
    print(json.dumps({"pulls": report.pulls, "actions": report.actions,
                      "stale": report.stale}, sort_keys=True))  # fmt: skip
    return report
