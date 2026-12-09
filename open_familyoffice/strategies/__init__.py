"""What each strategy does, and the check of what it returns.

A strategy says what it does in its YAML's ``rule``, which :mod:`open_familyoffice.spec`
checks and :mod:`open_familyoffice.interpreter` runs (#612). :func:`targets_for` gives the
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

import bisect
import importlib
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any, cast

from open_familyoffice import earnings as pead
from open_familyoffice import factors, fxcarry, gdelt, spec, spincos, spinoffs, xbrl
from open_familyoffice.benchmarks import benchmark_tickers
from open_familyoffice.betas import MARKET
from open_familyoffice.cash import RISK_FREE
from open_familyoffice.fetchers import backfill
from open_familyoffice.interpreter import interpret
from open_familyoffice.paydates import DATASET as PAY_DATASET
from open_familyoffice.schedule import DAILY, HOURLY, bar_horizon
from open_familyoffice.spincos import DATASET as SPINCOS
from open_familyoffice.spincos import DELISTED
from open_familyoffice.store import KNOWN, Bar, Store
from open_familyoffice.strategies.own import DAILY_ONLY as DAILY_ONLY
from open_familyoffice.strategies.own import EDGAR as EDGAR
from open_familyoffice.strategies.own import HOURLY_ONLY as HOURLY_ONLY
from open_familyoffice.strategies.own import INDEX as INDEX
from open_familyoffice.strategies.own import INSIDERS as INSIDERS
from open_familyoffice.strategies.own import TEXT as TEXT
from open_familyoffice.strategies.own import XBRL as XBRL
from open_familyoffice.strategies.own import _own as _own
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
    # The splits that a price series' bars carry now (actions.Carried, #2311), or None.
    splits: Callable[[Source], Sequence[tuple[datetime, float]]] | None = field(
        default=None, repr=False, compare=False
    )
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

        A per-share value or a share count (``xbrl.PER_SHARE``, ``xbrl.SHARE_COUNTS``) is put
        on the share basis of the ticker's closes (#2311). Each split that the closes carry
        (:attr:`splits`) and that went ex after the value's filing divides a per-share value
        and multiplies a share count. Then a price over a filed EPS reads no later split.

        Args:
            ticker: The ticker's id.
            field: The field, one of ``xbrl.NAMES``.

        Returns:
            The bars, in time order, or none when the ticker has no such source.
        """
        cik = _own(self.registry, ticker, XBRL)  # None reads no series
        bars = self.series.get(Source(XBRL, f"{cik}.{field}"), [])
        per_share = field in xbrl.PER_SHARE
        if not bars or self.splits is None or not (per_share or field in xbrl.SHARE_COUNTS):
            return bars
        splits = self.splits(self.registry.tickers[ticker].price_in(self.series))
        if not splits:
            return bars
        return [_on_basis(bar, splits, per_share) for bar in bars]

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
        cik = _own(self.registry, ticker, TEXT) or _own(self.registry, ticker, XBRL)
        found = self.series.get(Source(TEXT, cik), []) if cik else []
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
        from open_familyoffice import emotions  # emotions draws charts, which a rule never needs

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
            ``sec-insiders`` source or no filings yet.
        """
        cik = _own(self.registry, ticker, INSIDERS)
        if cik is None:
            return []
        filings = self.series.get(Source(INSIDERS, cik))
        if not filings:
            return []
        closes = [b for b in self.ticker(ticker) if "Close" in b.values]
        if not closes:
            return []
        # Skip filings older than the ticker's first close so pre-history trades never pile up.
        day0, n = closes[0].time[:10], len(filings)
        pos = bisect.bisect_left(filings, day0, key=lambda b: b.time[:10])
        if pos == n:
            return []
        first, bars = filings[pos].time[:10], []
        for bar in closes:
            day = bar.time[:10]
            if day < first:
                continue
            total = 0.0
            while pos < n and filings[pos].time[:10] <= day:
                total += filings[pos].values.get(field, 0.0)
                pos += 1
            bars.append(Bar(bar.time, {"value": total}))
        return bars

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

        Args:
            ticker: The ticker's id.
            field: One of ``earnings.FIELDS`` (``change`` or ``sue``).

        Returns:
            The release bars, each with ``value``, in time order, or none.
        """
        edgar_cik = _own(self.registry, ticker, EDGAR)
        xbrl_cik = _own(self.registry, ticker, XBRL)
        if edgar_cik is None or xbrl_cik is None:
            return []
        releases = self.series.get(Source(EDGAR, edgar_cik))
        eps = self.series.get(Source(XBRL, f"{xbrl_cik}.{pead.EPS_FIELD}"))
        if not releases or not eps:
            return []
        # Basis.at reuses one list across days and rebuilds it on revisions, so check identity+len.
        cached = self._earnings.get(ticker)
        if (cached is None or cached[0] is not releases or cached[1] != len(releases)
                or cached[2] is not eps or cached[3] != len(eps)):  # fmt: skip
            bars = pead.release_bars(releases, eps)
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
        The function, or None when the strategy has neither a rule nor code.
    """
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
    each currency pair that it or its benchmark holds (:mod:`fxcarry`, #1081). Last are the
    French library's factors, for the market beta and the factor fits (:mod:`betas`,
    :mod:`factors`, #1842). Each is optional: a run without a rate earns nothing from it and
    warns, and a run without a factor has no fit on it. A strategy sees one only when it
    names it.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The bill rate, the pairs' rates, then the factors.
    """
    tickers = [*strategy.tickers, *benchmark_tickers(registry, strategy)]
    return list(dict.fromkeys([RISK_FREE, *fxcarry.sources(registry, tickers), MARKET,
                               *factors.SOURCES]))  # fmt: skip


def records(registry: Registry, store: Store,
            held: list[Strategy]) -> dict[Source, list[dict[str, Any]]]:  # fmt: skip
    """The stored lines of every series that the strategies read, each at their bars (#840).

    An hourly strategy reads hourly bars, and any other daily bars
    (:func:`schedule.bar_horizon`). The series of :func:`harness_series` are daily for every
    strategy.

    Args:
        registry: The registry.
        store: The store.
        held: The strategies, such as a portfolio's holdings.

    Returns:
        Each series' lines, those of :func:`harness_series` included.

    Raises:
        ValueError: Two of the strategies read one series at different bars, or one ticker
            that has an hourly source (``Ticker.hourly``) at different bars. The harness keeps
            one series of lines for each source, and one price series for each ticker, so it
            can't run them together yet.
    """
    bars = {source: DAILY for s in held for source in harness_series(registry, s)}
    priced: dict[str, str] = {}  # each ticker with an hourly source, by the bars read (#1360)
    for s in held:
        for t in (*s.tickers, *s.reads):
            if registry.tickers[t].hourly is not None and priced.setdefault(
                t, bar_horizon(s.horizon)
            ) != bar_horizon(s.horizon):
                raise ValueError(f"{t} is read as hourly and as daily bars, from two sources,"
                                 " which one run can't mix yet (#840, #1360)")  # fmt: skip
    for s in held:
        for source in reads(registry, s):
            horizon = bars_of(source, s.horizon)
            if bars.setdefault(source, horizon) != horizon:
                raise ValueError(f"{source.dataset}/{source.symbol} is read as hourly and as"
                                 " daily bars, which one run can't mix yet (#840)")  # fmt: skip
    return {source: store.records(source, b) for source, b in bars.items()}


def _ticker_delays(registry: Registry,
                  held: Sequence[Strategy]) -> dict[str, timedelta | None]:  # fmt: skip
    """Each held ticker's back-fill delay, at the bars that its strategy reads it (#1229).

    An hourly strategy reads hourly bars (``schedule.bar_horizon``), and an hourly Yahoo bar
    is public at its close (``fetchers.backfill``). The other strategies read daily bars.

    Args:
        registry: The registry.
        held: The strategies.

    Returns:
        The delay of each ticker's first source, by ticker. None where its dataset has none.
    """
    out = {}
    for s in held:
        delays = backfill(bar_horizon(s.horizon))
        for t in s.tickers:
            out[t] = delays.get(registry.tickers[t].price(bar_horizon(s.horizon)).dataset)
    return out


def _on_basis(bar: Bar, splits: Sequence[tuple[datetime, float]], per_share: bool) -> Bar:
    """A filed bar on the share basis of the closes that carry ``splits`` (#2311).

    The value was filed the day before its :data:`store.KNOWN` (``fetchers.sec_xbrl``). A
    split that went ex on a later day is not in it. A bar with no :data:`store.KNOWN` counts
    as filed at its own time.

    Args:
        bar: The filed bar, with ``value`` and :data:`store.KNOWN`.
        splits: The splits that the closes carry, each with its ex-date.
        per_share: True for a per-share value, which the factor divides. False for a share
            count, which it multiplies.

    Returns:
        The bar, with ``value`` on the closes' basis.
    """
    known = bar.values.get(KNOWN)
    filed = (datetime.fromisoformat(bar.time) if known is None
             else datetime.fromtimestamp(known, UTC) - timedelta(days=1)).date()  # fmt: skip
    factor = math.prod(r for ex, r in splits if ex.date() > filed)
    if factor == 1.0:
        return bar
    value = bar.values["value"] / factor if per_share else bar.values["value"] * factor
    return Bar(bar.time, {**bar.values, "value": value})
