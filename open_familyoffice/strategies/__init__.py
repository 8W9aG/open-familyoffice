"""What each strategy does, and the check of what it returns.

A strategy says what it does in its YAML's ``rule``, which :mod:`open_familyoffice.rules.spec`
checks and :mod:`open_familyoffice.rules.interpreter` runs (#612). :func:`targets_for` gives the
function. No strategy needs code of its own: when the grammar can't say a rule, add an
operator to the interpreter, with tests.

**The one exception** is a rule that no operator can say, such as a call to a language
model. It needs the maintainer's agreement. Such a strategy ``<id>`` has no ``rule``, and its
code is in ``open_familyoffice/strategies/<id>.py``, with each ``-`` of the id as ``_``.
The module has one function:

    def targets(data: Data, now: datetime) -> dict[str, float]

It returns the share of the strategy's capital to hold in each of its tickers. A share is
negative for a short position. The shares' absolute values sum to at most 1, and the rest is
cash. ``data`` holds the recorded bars of the strategy's tickers and its other series, up to
``now``, and nothing later. The hourly tick calls it when the strategy is due.
"""

from __future__ import annotations

import importlib
import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, cast

from open_familyoffice.costs import currency, fxcarry
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data.filings import earnings as pead
from open_familyoffice.data.filings import spincos, spinoffs
from open_familyoffice.data.filings.spincos import DATASET as SPINCOS
from open_familyoffice.data.filings.spincos import DELISTED
from open_familyoffice.data.macro import gdelt
from open_familyoffice.data.markets import actions
from open_familyoffice.data.markets.fetchers import backfill as backfill
from open_familyoffice.data.markets.paydates import DATASET as PAY_DATASET
from open_familyoffice.evaluation import factors
from open_familyoffice.evaluation.benchmarks import benchmark_tickers
from open_familyoffice.evaluation.betas import MARKET
from open_familyoffice.overnight import split
from open_familyoffice.rules import spec
from open_familyoffice.rules.feed import Lazy
from open_familyoffice.rules.interpreter import interpret
from open_familyoffice.schedule import DAILY, HOURLY, bar_horizon
from open_familyoffice.sizing.passive import Hold
from open_familyoffice.storage import insider_days, suspect_bars
from open_familyoffice.storage.bar_keys import DailyBars as DailyBars
from open_familyoffice.storage.bar_keys import at_bars as at_bars
from open_familyoffice.storage.futures_rolls import adjusted_records, daily_sources
from open_familyoffice.storage.insider_days import InsiderCache
from open_familyoffice.storage.split_basis import SPLIT_FIELDS, Splits, on_basis
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies.own import DAILY_ONLY as DAILY_ONLY
from open_familyoffice.strategies.own import EDGAR as EDGAR
from open_familyoffice.strategies.own import HOURLY_ONLY as HOURLY_ONLY
from open_familyoffice.strategies.own import INDEX as INDEX
from open_familyoffice.strategies.own import INSIDERS as INSIDERS
from open_familyoffice.strategies.own import TEXT as TEXT
from open_familyoffice.strategies.own import XBRL as XBRL
from open_familyoffice.strategies.own import _own as _own
from open_familyoffice.strategies.own import _parts as _parts
from open_familyoffice.strategies.own import _series_of as _series_of
from open_familyoffice.strategies.own import _text_parts as _text_parts
from open_familyoffice.strategies.own import _ticker_delays as _ticker_delays
from open_familyoffice.strategies.own import _xbrl_symbols
from open_familyoffice.strategies.own import filed as filed
from open_familyoffice.units import Registry, Source, Strategy

Targets = Callable[["Data", datetime], dict[str, float]]
# A ticker whose last price is older than this has ended, as a delisted one does (#1393).
# Holidays, halts and gaps in the data are shorter. Yahoo's longest FX gap is 18 days (2008).
ENDED = timedelta(days=31)


EarningsCache = dict[str, tuple[list[Bar], int, list[Bar], int, dict[str, list[Bar]]]]


class StrategyError(ValueError):
    """A strategy returned targets that break the rules: an unknown ticker, or too much."""


@dataclass(frozen=True)
class Data:
    """The bars that a strategy may read: its tickers' series and its other series."""

    registry: Registry
    series: Mapping[Source, list[Bar]]
    # Each source's first visibility of each bar (vintages.released), or None when not known.
    releases: Callable[[Source], Mapping[float, float]] | None = field(
        default=None, repr=False, compare=False
    )
    _earnings: EarningsCache = field(default_factory=dict, repr=False, compare=False)
    # The time the rule reads at. A ticker whose prices have ended by then has no bars (#1393).
    now: datetime | None = None
    # The splits that a price series' bars carry now (storage.split_basis, #2311), or None.
    splits: Callable[[Source], Splits] | None = field(default=None, repr=False, compare=False)
    # The insider sums so far, kept across one run's reads like _earnings (#3494).
    _insider: InsiderCache = field(default_factory=dict, repr=False, compare=False)
    _spinoffs: dict[int, list[tuple[str, float]]] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )

    def ticker(self, ticker: str) -> list[Bar]:
        """The bars of a ticker's price series (``Ticker.price_in``), while its prices go on.

        A ticker whose last bar is more than :data:`ENDED` before :attr:`now` has ended, as a
        delisted stock does. Its old bars would keep its last values, and a rule would keep
        choosing a ticker that can't trade (#1393). So it has none, and every rule reads it as
        absent.

        Args:
            ticker: The ticker's id.

        Returns:
            The bars, in time order, or none once the ticker has ended.
        """
        bars = self.series[self.registry.tickers[ticker].price_in(self.series)]
        if self.now is None or not bars:
            return bars
        return [] if datetime.fromisoformat(bars[-1].time) < self.now - ENDED else bars

    def filed(self, ticker: str, field: str) -> list[Bar]:
        """The bars of one field of a ticker's filings in ``sec-xbrl`` (#828).

        A per-share value or a share count is on the share basis of the ticker's closes. So a
        price over it reads no later split (:func:`storage.split_basis.on_basis`, #2311).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``xbrl.NAMES``.

        Returns:
            The bars, in time order, or none when the ticker has no such source. A ticker
            with a CIK for each of two dated windows reads both, joined (#2531).
        """
        bars = _series_of(self.series, XBRL, _xbrl_symbols(self.registry, ticker, field))
        if not bars or self.splits is None or field not in SPLIT_FIELDS:
            return bars
        return on_basis(
            bars, field, self.splits(self.registry.tickers[ticker].price_in(self.series))
        )

    def text(self, ticker: str, field: str) -> list[Bar]:
        """One measure of a ticker's own 10-K and 10-Q text, at each filing (#1255).

        The ticker's ``sec-text`` series holds a bar at each filing's acceptance time, with
        every measure (``filings.FIELDS``). Its CIK is its ``sec-text`` source's, else its
        ``sec-xbrl`` source's.

        Args:
            ticker: The ticker's id.
            field: The measure, such as ``jaccard_full``.

        Returns:
            The bars that hold it, each with its value as ``value``, in time order. None when
            the ticker has no CIK.
        """
        found = _series_of(self.series, TEXT, _text_parts(self.registry, ticker))
        return [Bar(b.time, {"value": b.values[field]}) for b in found if field in b.values]

    def emotion(self, ticker: str, name: str) -> list[Bar]:
        """The jumps in one emotion in the news about a ticker (``emotions.jumps``, #1986).

        Args:
            ticker: The ticker's id.
            name: The emotion, one of ``emotions.EMOTIONS``.

        Returns:
            The jumps, each with ``value`` and its ``store.KNOWN``, in time order. None when
            the ticker has no ``gdelt`` series.
        """
        from open_familyoffice.data.macro import (
            emotions,  # emotions draws charts, which a rule never needs
        )

        found = self.series.get(Source(gdelt.DATASET, ticker), [])
        return emotions.jumps(emotions.daily(found), name)

    def insider(self, ticker: str, field: str) -> list[Bar]:
        """One ``sec-insiders`` field of a ticker, summed onto each trading day (#908).

        Bars start at the first known Form 4 filing and line up with closes. A windowed
        ``sum`` over ``buys`` minus ``sells`` then spans trading days, not filings.

        Args:
            ticker: The ticker's id.
            field: The field, one of ``insiders.FIELDS``.

        Returns:
            The bars, each with ``value``, in time order, or none when the ticker has no
            ``sec-insiders`` source or no filings yet. A later read in the same run can add
            bars to the end of the list, so a caller must not change it.
        """
        symbols = _parts(self.registry, ticker, INSIDERS)
        parts = [bars for s in symbols if (bars := self.series.get(Source(INSIDERS, s)))]
        if not parts:  # a ticker with no filings needs no prices
            return []
        return insider_days.summed(self._insider, ticker, field, parts, self.ticker(ticker))

    def article(self, ticker: str) -> str | None:
        """The title of a ticker's English Wikipedia article, whose views ``views`` reads (#1334).

        Args:
            ticker: The ticker's id.

        Returns:
            The title, from the ticker's ``wikipedia`` field, or None when it has none.
        """
        return self.registry.tickers[ticker].wikipedia

    def earnings(self, ticker: str, field: str) -> list[Bar]:
        """Seasonal EPS change or SUE at each Item 2.02 earnings release (#915).

        Each one is as known at its own time, so a later restatement doesn't change it (#5189).

        Args:
            ticker: The ticker's id.
            field: One of ``earnings.FIELDS`` (``change`` or ``sue``).

        Returns:
            The release bars, each with ``value``, in time order, or none.
        """
        releases = _series_of(self.series, EDGAR, _parts(self.registry, ticker, EDGAR))
        symbols = _xbrl_symbols(self.registry, ticker, pead.EPS_FIELD)
        eps = _series_of(self.series, XBRL, symbols)
        if not releases or not eps:
            return []
        # Basis.at reuses one list across days and rebuilds it on revisions, so check identity+len.
        cached = self._earnings.get(ticker)
        if (cached is None or cached[0] is not releases or cached[1] != len(releases)
                or cached[2] is not eps or cached[3] != len(eps)):  # fmt: skip
            # A map of plain lists, as a study builds, has one vintage of each quarter.
            vintages = (
                [b for s in symbols for b in self.series.vintages(Source(XBRL, s))]
                if isinstance(self.series, Lazy)
                else eps
            )
            bars = pead.release_bars(releases, vintages)
            by_field = {
                name: [Bar(b.time, {"value": b.values[name]}) for b in bars if name in b.values]
                for name in pead.FIELDS
            }
            self._earnings[ticker] = (releases, len(releases), eps, len(eps), by_field)
        else:
            by_field = cached[4]
        return by_field[field]

    def member(self, ticker: str, index: str) -> list[Bar]:
        """The bars of a ticker's membership of an index (#865).

        Args:
            ticker: The ticker's id.
            index: The index, such as ``sp100``.

        Returns:
            The bars, in time order, or none when the ticker has no ``index-history`` source.
        """
        symbol = _own(self.registry, ticker, INDEX)  # None reads no series
        return self.series.get(Source(INDEX, f"{index}.{symbol}"), [])

    def since(self, ticker: str, event: str) -> list[Bar]:
        """Calendar days from a ticker's latest event to each of its price bars (#829, #2354).

        ``distribution`` is a spinco's distribution date, as filed by each bar's time.
        ``earnings`` is the latest release that :meth:`earnings` gives a seasonal EPS change.

        Args:
            ticker: The ticker's id.
            event: The event, one of ``spec.EVENTS``.

        Returns:
            The bars, each with ``days``, in time order. None before the ticker's first event.
        """
        if event == spec.EARNINGS:
            releases = pead.stamped(self.earnings(ticker, "change"))
            return spincos.days_since(self.ticker(ticker), releases)
        if event == spec.SPLIT:
            bars = self.ticker(ticker)
            splits = [
                (b.time, datetime.fromisoformat(b.time).timestamp())
                for b in bars
                if actions.SPLIT in b.values and float(b.values[actions.SPLIT]) > 1.0
            ]
            return spincos.days_since(bars, splits)
        cik = _own(self.registry, ticker, SPINCOS) or _own(self.registry, ticker, DELISTED)
        if cik is None:
            return []
        if not self._spinoffs:
            events = self.series.get(Source("sec-edgar", spinoffs.SYMBOL), [])
            self._spinoffs.update(spincos.dated(events))
        return spincos.days_since(self.ticker(ticker), self._spinoffs.get(int(cik), []))

    def released(self, dataset: str, symbol: str) -> Mapping[float, float]:
        """When each bar of a series first became visible, from its vintages (#1074).

        Args:
            dataset: The series' dataset.
            symbol: Its symbol there.

        Returns:
            Each bar's time and its first visibility, in seconds since 1970. The map is empty
            when the data was built without ``releases`` or doesn't hold the series.

        Examples:
            >>> from open_familyoffice.units import Registry
            >>> Data(Registry({}, {}, {}, {}), {}).released("fred", "CPIAUCSL")
            {}
        """
        src = Source(dataset, symbol)
        if self.releases is None or src not in self.series:
            return {}
        return self.releases(src)


def implementation(strategy: str) -> Targets | None:
    """The ``targets`` function of a strategy, or None when it has no code yet.

    Args:
        strategy: The strategy's id.

    Returns:
        The function, or None.
    """
    name = f"{__name__}.{strategy.replace('-', '_')}"
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError as error:
        if error.name == name:  # its own module is missing, not one that it imports
            return None
        raise
    return cast(Targets, module.targets)  # pragma: no mutate, equivalent: cast only types


def targets_for(
    strategy: Strategy, find: Callable[[str], Targets | None] | None = None
) -> Targets | None:
    """A strategy's ``targets`` function: its rule's, or else its module's.

    Args:
        strategy: The strategy.
        find: Finds a strategy's module by its id. The default is :func:`implementation`.

    Returns:
        The function, or None when the strategy has neither a rule nor code. A passive
        strategy's is its :class:`sizing.passive.Hold`.
    """
    if strategy.passive is not None:
        return Hold(strategy.passive)
    if strategy.rule is not None:
        return cast(Targets, interpret(strategy.rule, strategy.tickers, strategy.parameters))
    return (find or implementation)(strategy.id)


def point_targets(strategy: Strategy) -> Targets | None:
    """The ``targets`` of one point of a strategy's search, with its parameters set (#435).

    A rule binds its parameters itself. A strategy's code binds them only through a
    ``with_parameters(parameters)`` function in its module.

    Args:
        strategy: The strategy at one point of its grid.

    Returns:
        The function, or None when the strategy's code has no ``with_parameters``.
    """
    if strategy.rule is not None:
        return targets_for(strategy)
    name = f"{__name__}.{strategy.id.replace('-', '_')}"
    bind = getattr(importlib.import_module(name), "with_parameters", None)
    return cast(Targets, bind(strategy.parameters)) if bind else None


def checked(strategy: Strategy, targets: dict[str, float]) -> dict[str, float]:
    """``targets``, after a check that they keep the rules.

    Args:
        strategy: The strategy that returned them.
        targets: The share of its capital in each ticker.

    Returns:
        The targets.

    Raises:
        StrategyError: A ticker isn't the strategy's, a share isn't finite, or the shares'
            absolute values sum to more than the strategy's gross cap.
    """
    for ticker, share in targets.items():
        if ticker not in strategy.tickers:
            raise StrategyError(f"{strategy.id}: {ticker!r} is not one of its tickers")
        if not math.isfinite(share):
            raise StrategyError(f"{strategy.id}: the share of {ticker} is not finite")
    if sum(abs(s) for s in targets.values()) > strategy.leverage + 1e-9:
        raise StrategyError(f"{strategy.id}: the shares sum to more than {strategy.leverage:g}")
    return targets


def reads(registry: Registry, strategy: Strategy) -> list[Source]:
    """Every series a strategy reads: its tickers' first sources, its datasets and its filings.

    A ticker's Alpha Vantage dividends come too, where it has them: their pay dates credit
    each dividend on the day its cash comes (#432).

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series, in that order, then the dividends.
    """
    traded = [*strategy.tickers, *benchmark_tickers(registry, strategy)]
    bars = bar_horizon(strategy.horizon)  # an hourly strategy reads a ticker's hourly source
    priced = list(dict.fromkeys([*strategy.tickers, *strategy.reads, *traded]))
    firsts = [registry.tickers[t].price(bars) for t in priced]
    pays = [s for t in traded for s in registry.tickers[t].sources[1:]
            if s.dataset == PAY_DATASET]  # fmt: skip
    return [*firsts, *strategy.datasets, *filed(registry, strategy), *pays]


def bars_of(source: Source, horizon: str) -> str:
    """The bars at which a strategy of ``horizon`` reads ``source`` (#840, #908, #1334, #1986).

    Args:
        source: The series.
        horizon: The strategy's horizon.

    Returns:
        :data:`schedule.DAILY` for a series of :data:`DAILY_ONLY`, and :data:`schedule.HOURLY`
        for one of :data:`HOURLY_ONLY`, at any horizon. Else the strategy's bars
        (:func:`schedule.bar_horizon`).

    Examples:
        >>> bars_of(Source("wikipedia-pageviews", "Apple_Inc."), "hourly")
        'daily'
        >>> bars_of(Source("gdelt", "AAPL"), "daily")
        'hourly'
        >>> bars_of(Source("yahoo-finance", "SPY"), "hourly")
        'hourly'
    """
    if source.dataset in HOURLY_ONLY:
        return HOURLY
    return DAILY if source.dataset in DAILY_ONLY else bar_horizon(horizon)


def harness_series(registry: Registry, strategy: Strategy) -> list[Source]:
    """The series that the harness reads for a strategy's cash, beside what :func:`reads` lists.

    They are the bill rate that idle cash earns (#461). They are also the two short rates of
    each currency pair that it or its benchmark holds (:mod:`fxcarry`, #1081). Next is the rate
    of each currency that its prices are converted from (:mod:`currency`, #1547). Last are the
    French library's factors, for the market beta and the factor fits (:mod:`betas`,
    :mod:`factors`, #1842). A daily strategy also gets SPY's daily bars, for the alphas of its
    overnight and intraday parts (:mod:`overnight.split`, #648). Each is optional: a run
    without a rate earns nothing from it and warns, and a run without a factor has no fit on
    it. A strategy sees one only when it names it.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The bill rate, the pairs' rates, the factors, then SPY's bars for a daily strategy.
    """
    tickers = [*strategy.tickers, *benchmark_tickers(registry, strategy)]
    horizon = bar_horizon(strategy.horizon)
    spy = [registry.tickers[split.SPY].price(DAILY)] if (
        horizon == DAILY and split.SPY in registry.tickers) else []  # fmt: skip
    futures_daily = daily_sources(registry, [*tickers, *strategy.reads]) if (
        horizon == HOURLY) else []  # fmt: skip
    peers = suspect_bars.peer_sources(registry, tickers)
    return list(dict.fromkeys([RISK_FREE, *fxcarry.sources(registry, tickers),
                               *currency.sources(registry, tickers), *peers,
                               *futures_daily, MARKET, *factors.SOURCES, *spy]))  # fmt: skip


def records(registry: Registry, store: Store,
            held: list[Strategy]) -> dict[Source, list[dict[str, Any]]]:  # fmt: skip
    """The stored lines of every series that the strategies read, each at their bars (#840).

    An hourly strategy reads hourly bars, and any other daily bars
    (:func:`schedule.bar_horizon`). The series of :func:`harness_series` are daily for every
    strategy. Some strategies can read a series as hourly bars, and others as daily bars. Then
    its hourly bars are under its source, and its daily bars under :class:`DailyBars` (#2614).
    :func:`at_bars` gives each strategy the bars that it reads.

    Args:
        registry: The registry.
        store: The store.
        held: The strategies, such as a portfolio's holdings.

    Returns:
        Each series' lines, those of :func:`harness_series` included. A future's provider
        series is back-adjusted at each roll (``futures_rolls.adjusted_records``, #2836).
    """
    bars: dict[Source, set[str]] = {s: {DAILY} for h in held for s in harness_series(registry, h)}
    for s in held:
        for source in reads(registry, s):
            bars.setdefault(source, set()).add(bars_of(source, s.horizon))
    finest_bars = {s: HOURLY if HOURLY in b else DAILY for s, b in bars.items()}
    daily = [s for s, b in bars.items() if len(b) > 1]  # read at both bars
    # A provider's continuous future, back-adjusted at each roll of its rule (#2836, #4350).
    hourly_daily = {s: store.records(s) for s, b in finest_bars.items() if b == HOURLY}
    out = adjusted_records(registry, {s: store.records(s, b) for s, b in finest_bars.items()},
                           daily=hourly_daily)  # fmt: skip
    coarse = adjusted_records(registry, {s: store.records(s, DAILY) for s in daily})
    return {**out, **{DailyBars(s.dataset, s.symbol): lines for s, lines in coarse.items()}}
