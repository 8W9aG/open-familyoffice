"""The evaluation harness: put a strategy through a backtest and get its verdict (#87).

:func:`evaluate` reads a strategy's series from the store and runs it with :func:`simulate`.
At each time of its tickers' shared closes, the strategy sees only the bars known then, on
that moment's share basis (:func:`actions.basis`). It holds its target weights to the next
time. The venue's cost model charges each rebalance, with the spread estimated from daily
prices (:mod:`open_familyoffice.spreads`).

The same loop runs the benchmarks (#261) on exactly the strategy's times. They are buy-and-hold of
its universe in equal shares, and 1/N rebalanced each period when it holds two or more tickers.
Capital not held in any ticker earns the bill rate (:mod:`cash`, #461). A currency pair earns its
two short rates' gap, and takes no capital (:mod:`fxcarry`, #1081). A future also takes no capital
(:mod:`futures`, #1129). A planted look-ahead oracle runs through the loop too. The verdict
(:mod:`verdict`, #12) then judges the run, with the tax of each year under a named regime
(:mod:`tax`).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from functools import cached_property
from itertools import pairwise
from typing import Any

from labinacan.progress import Stages

from open_familyoffice import (
    betas,
    cash,
    edges,
    factors,
    fills,
    futures,
    fxcarry,
    out_of_sample,
    paydates,
    pointintime,
    quality,
    survivorship,
)
from open_familyoffice.actions import CLOSE, DIVIDEND, basis
from open_familyoffice.align import by_day, carry
from open_familyoffice.benchmarks import CASH, Policy, named_runs, side_reports
from open_familyoffice.benchmarks import _period as _period
from open_familyoffice.benchmarks import buy_and_hold as buy_and_hold
from open_familyoffice.benchmarks import inverse_volatility as inverse_volatility
from open_familyoffice.benchmarks import one_over_n as one_over_n
from open_familyoffice.benchmarks import reset as reset
from open_familyoffice.costs import CostModel
from open_familyoffice.dividend_tax import Dividend
from open_familyoffice.evaluation import Evaluation
from open_familyoffice.feed import Feed, Lazy, carried, incremental, incremental_scheduled
from open_familyoffice.fetchers import backfill
from open_familyoffice.fragility import for_strategy as _fragility
from open_familyoffice.harness_checks import _excess as _excess
from open_familyoffice.harness_checks import with_checks as _report
from open_familyoffice.market_setup import prepared
from open_familyoffice.matching import Trade, reinvested
from open_familyoffice.one_over_n import BenchmarkRuns, pair_runs
from open_familyoffice.oracle import Oracle
from open_familyoffice.overnight import opens
from open_familyoffice.pointintime import Feature
from open_familyoffice.quotes import Spread, quoted
from open_familyoffice.ready import visible_records
from open_familyoffice.runs import Run as Run
from open_familyoffice.schedule import bar_horizon, due
from open_familyoffice.searched import searched
from open_familyoffice.sizing.weights import apply_buffer, buffer_of
from open_familyoffice.spreads import lagged, monthly
from open_familyoffice.storage import bad_prints
from open_familyoffice.strategies import (
    Data,
    EarningsCache,
    Targets,
    _ticker_delays,
    checked,
)
from open_familyoffice.stress import report
from open_familyoffice.units import Registry, Source, Strategy
from open_familyoffice.verdict import Case, judge, mean_gross
from open_familyoffice.vintages import releases

Records = Mapping[Source, Sequence[dict[str, Any]]]  # each series' stored lines
# The steps of an evaluation, each said as it starts (#1120).
STAGES = ("running the strategy", "its search and its benchmarks", "the look-ahead oracle",
          "its reports", "the verdict and its checks")  # fmt: skip
CAPITAL = 100_000.0  # the starting capital, in the venue's currency, for costs and tax


@dataclass(frozen=True)
class Market:
    """The prices that a run trades at, on the share basis of the run's end.

    Attributes:
        times: The times when every ticker has a close, in order.
        closes: Each ticker's close at each of those times.
        dividends: Each ticker's dividends that went ex in each period, by its end time.
        spreads: Each ticker's estimated proportional spread, by month ("YYYY-MM").
        volumes: Each ticker's traded volume at each time it has one (#219).
        cash: The bill return of each period with a known rate, by its end (#461).
        pay_lags: Each ticker's days from ex-date to pay date, by ex-date, where known (#432).
        dividend_sources: Where each ticker's dividends come from (``withholding.source_of``).
        multipliers: Each futures ticker's multiplier, so a fill is charged in contracts (#391).
        rolls: Each futures ticker's estimated roll days, each charged as two fills.
        roll_events: Each futures ticker's contract-level roll events, by bar time (#898).
        highs: Each ticker's bar high at each time it has one (#439).
        lows: Each ticker's bar low at each time it has one (#439).
        carry: Each currency pair's carry a period, long, by the period's end, where both its
            rates were known (#1081). Every pair has an entry, and none takes capital.
        fees: Each ticker that pays its own venue's fees, with that venue (#1347).
        fill: One of ``opens.FILLS``: with ``open``, each "close" is the day's open (#2092).
    """

    times: list[datetime]
    closes: dict[str, dict[datetime, float]]
    dividends: dict[str, dict[datetime, float]]
    spreads: dict[str, dict[str, float]]
    volumes: dict[str, dict[datetime, float]] = field(default_factory=dict)
    cash: dict[datetime, float] = field(default_factory=dict)
    pay_lags: dict[str, dict[date, float]] = field(default_factory=dict)
    dividend_sources: dict[str, str] = field(default_factory=dict)
    multipliers: dict[str, float] = field(default_factory=dict)
    rolls: dict[str, set[date]] = field(default_factory=dict)
    roll_events: dict[str, dict[datetime, futures.Roll]] = field(default_factory=dict)
    highs: dict[str, dict[datetime, float]] = field(default_factory=dict)
    lows: dict[str, dict[datetime, float]] = field(default_factory=dict)
    carry: dict[str, dict[datetime, float]] = field(default_factory=dict)
    fees: dict[str, str] = field(default_factory=dict)
    fill: str = opens.AT_CLOSE

    @cached_property
    def reported(self) -> dict[str, datetime]:
        """Each ticker's first time with a volume above 0, from when it reports volume (#2646).

        A bar of 0 from that time on means that nothing traded in it. Before that time, a 0
        means that the source reports no volume. A ticker with no volume above 0, such as a spot
        currency pair, has no entry. Each time is the earliest, so the map reads no future bar.
        """
        return {t: min(k for k, v in vs.items() if v > 0)
                for t, vs in self.volumes.items() if any(v > 0 for v in vs.values())}  # fmt: skip


def market(tickers: Mapping[str, Sequence[dict[str, Any]]], end: datetime,
           delays: Mapping[str, timedelta | None] | None = None,
           quotes: Mapping[str, Spread | None] | None = None,
           fill: str = opens.AT_CLOSE) -> Market:  # fmt: skip
    """The tickers' closes, dividends and lagged spreads, as known at ``end``.

    Args:
        tickers: Each ticker's stored lines, from its first source.
        end: The time of the run's end.
        delays: Each ticker's back-fill delay (``fetchers.BACKFILL``), where it has one.
        quotes: Each ticker's quoted spread from the registry, where it has one (#841).
        fill: The price that the orders fill at, one of ``opens.FILLS`` (#2092).

    Returns:
        The market.

    Raises:
        ValueError: There is no ticker, or fewer than 2 times when any ticker has a close.
    """
    if not tickers:
        raise ValueError("a run needs at least one ticker")
    closes, dividends, spreads, volumes, highs, lows = {}, {}, {}, {}, {}, {}
    for ticker, records in tickers.items():
        shown = basis(records, end, (delays or {}).get(ticker))
        parsed = opens.priced([(datetime.fromisoformat(b.time), b.values) for b in shown], fill)
        closes[ticker] = {t: c for t, v in parsed if (c := v.get(CLOSE)) is not None and c > 0}
        dividends[ticker] = {t: d for t, v in parsed if (d := v.get(DIVIDEND))}
        months = {b.time[:7] for b in shown}  # "YYYY-MM", as simulate looks a spread up
        spreads[ticker] = quoted(lagged(monthly(shown)), (quotes or {}).get(ticker), months)
        volumes[ticker] = {t: v["Volume"] for t, v in parsed if "Volume" in v}
        highs[ticker] = {t: v["High"] for t, v in parsed if "High" in v}
        lows[ticker] = {t: v["Low"] for t, v in parsed if "Low" in v}
    # Daily bars from different markets, by trading date (#846), on every ticker's times (#854).
    times, closes = carry(by_day(closes))
    if len(times) < 2:
        raise ValueError(f"{len(times)} time(s): a run needs at least 2")
    return Market(times, closes, dividends, spreads, volumes, highs=by_day(highs),
                  lows=by_day(lows), fill=fill)  # fmt: skip


def simulate(m: Market, policy: Policy, model: CostModel, capital: float,  # long-function: one loop
             horizon: str | None = None, *, maker: bool = False) -> Run:  # fmt: skip
    """Hold the policy's weights from each shared time to the next, net of costs.

    The share 1 − Σw earns the period's bill rate (``m.cash``). Over 100% invested, the share is
    negative, and the borrowing pays it. A currency pair (``m.carry``) is a forward: its weight is
    not in Σw, and it earns w times its carry (#1081). A future (``m.multipliers``) also posts no
    capital: its weight is not in Σw, and it pays no margin spread or borrow fee (#1129). Each fill
    of a pair pays the fee of the venue ``costs.FX_VENUE`` (#1189). A ticker in ``m.fees`` pays its
    own venue's fee (#1347), and each other fill pays ``model``'s fee. With a ``horizon``, the
    policy acts at the first time of each of its periods only, as the tick does (``schedule.due``,
    #835). With ``maker`` true, each rebalance rests at the bar's close and fills only when the
    next bar trades strictly through that limit (#439). The rest of a fill that the volume cap cut
    trades at the next bar. A bar of volume 0 in a ticker that reports volume cuts the whole fill
    (#2646). The rest trades at the next bar, until the policy sets a new weight for the ticker. A
    policy that returns the drifted weight, as buy and hold does, keeps it (#1414). A period that
    leaves no capital ruins the run: its return is −100%, and the run holds nothing after it
    (#1069).

    Args:
        m: The market.
        policy: The target weights at a time, given the weights drifted to it.
        model: The venue's cost model. A currency pair's fills don't use it.
        capital: The starting capital, in currency.
        horizon: The strategy's or portfolio's horizon, or None to act at every time.
        maker: Whether orders rest as maker limits filled only on a trade-through (#439).

    Returns:
        The run.
    """
    weights, units = dict[str, float](), dict[str, float]()  # units: what the tax matching reads
    returns, trades, turnovers, held, bills, drags = [], [], [], [], [], []
    costs, short, financed, last = 0.0, False, 0.0, None
    worst, capped, unvolumed = 0.0, 0, 0  # the fills against their bars' volume (#383)
    unfilled, touched = 0, 0  # maker orders that didn't trade through (#439)
    ruined: str | None = None  # the end of the period that lost all the capital (#1069)
    owed: list[paydates.Receivable] = []  # dividends gone ex and not yet paid (#432)
    received: list[Dividend] = []
    # Index dividends once by enclosing bar instead of scanning every bar (#998).
    ex_divs = paydates.by_bar(m.dividends, m.times)
    reinvest_divs = paydates.by_bar(paydates.on_ex_date(m.dividends, m.pay_lags), m.times)
    # The targets of the fills that the volume cap cut (#1069).
    retry: dict[str, float] = {}  # pragma: no mutate, equivalent: the first bar always acts
    for start, end in pairwise(m.times):
        acts = horizon is None or due(last, horizon, start)  # else the weights drift
        raw, last = (policy(start, dict(weights)), start) if acts else (weights | retry, last)
        # A policy that keeps a ticker at its drifted weight, as buy and hold does, sets no new
        # target for it. So the rest of the ticker's cut fill stays in the order (#1414).
        kept = {t: w for t, w in retry.items() if t in weights and raw.get(t) == weights[t]}
        raw = raw | kept  # a new dict: the policy may keep the one it returned
        target = fills.tradable(m.closes, start, end, raw, check=acts)
        cost, retried, retry = 0.0, (kept if acts else retry), {}  # trade, and charge each fill
        for ticker in sorted(set(weights) | set(target)):
            change = target.get(ticker, 0.0) - weights.get(ticker, 0.0)
            if change == 0:
                continue
            price = m.closes[ticker][start]
            stays = price <= 0  # no quantity can be sized at a futures close at or below 0
            if not stays and maker and end in m.closes[ticker]:  # a limit must trade through
                filled, touched_only = fills.limit_fill(m, ticker, end, change, price)
                stays = not filled  # touched_only is False for a fill
                unfilled, touched = unfilled + stays, touched + touched_only
            if stays:
                fills.hold(target, weights, ticker)
                continue
            spread = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0) * price
            quantity, owned = abs(change) * capital / price, units.get(ticker, 0.0)
            if not target.get(ticker) and owned > 0:  # pragma: no mutate, sell out every unit
                quantity = owned
            if end in m.closes[ticker]:  # a ticker that stops trading leaves in full
                wanted, (quantity, share) = quantity, fills.capped(m, ticker, start, quantity)
                unvolumed += share is None and quantity == wanted
                worst = max(worst, share or 0.0)
                if quantity < wanted:  # the rest trades at the next bar, as a desk works it
                    aim = target.get(ticker, 0.0)
                    capped, retry[ticker] = capped + 1, aim
                    moved = math.copysign(quantity * price / capital, change)
                    target[ticker] = fills.partial(weights.get(ticker, 0.0), moved, aim)
                if not quantity:  # nothing traded in the bar, so the order makes no trade (#2646)
                    fills.hold(target, weights, ticker)
                    continue
            units[ticker] = owned + math.copysign(quantity, change)
            fill = futures.fill(fills.payer(m, ticker, model), price, quantity, spread,
                                m.multipliers.get(ticker, 1.0), maker=maker)  # fmt: skip
            cost += fill
            trades.append(Trade(ticker, start.date(), math.copysign(quantity, change),
                                price, fill))  # fmt: skip
        # An exit that a retry finished leaves no weight of 0 behind.
        target = {t: w for t, w in target.items() if w or t not in retried}
        short = short or any(w < 0 for w in target.values())
        # Size rolls from current capital and target weights so roll costs track equity (#652).
        rolled = {t: abs(w) * capital / m.closes[t][start] for t, w in target.items()}
        cost += futures.roll_cost(model, rolled, m, start, end)  # each roll is two fills (#391)
        turnovers.append(sum(abs(target.get(t, 0.0) - weights.get(t, 0.0))
                             for t in set(weights) | set(target)))  # fmt: skip
        bar_divs = ex_divs.get(end, {})
        moves = {t: (futures.period_close(m, t, end) + sum(bar_divs.get(t, {}).values()))
                 / m.closes[t][start] - 1 for t in target}  # hold; the weights drift  # fmt: skip
        later = {t: paydates.deferred(bar_divs[t], m.pay_lags.get(t, {}), start, end)
                 for t in target if t in bar_divs}  # cash comes on their pay date  # fmt: skip
        # Pairs and futures post no capital, so only funded holdings use cash (#1081, #1129).
        funded = {t: w for t, w in target.items() if t not in m.carry and t not in m.multipliers}
        idle = 1 - sum(funded.values()) - sum(share for _, share in owed)  # a receivable earns 0
        owed += [(pay, target[t] * d / m.closes[t][start]) for t, ds in later.items()
                 for pay, d in ds]  # fmt: skip
        if bar_divs:
            received += paydates.received(bar_divs, m.closes, m.pay_lags, m.dividend_sources,
                                          target, capital - cost, start, end)  # fmt: skip
        bills.append(m.cash.get(end, 0.0))
        invested = sum(w * (moves[t] + m.carry.get(t, {}).get(end, 0.0)) for t, w in target.items())
        gross = invested + idle * bills[-1]
        fee = cash.financing(funded, cash.days(start, end), model) * capital
        after = (capital - cost) * (1 + gross) - fee
        returns.append(max(after, 0.0) / capital - 1)  # a loss stops at all the capital
        drags.append(cost * (1 + gross) / capital)  # the return that the costs took (#1873)
        held.append(dict(target))
        if after <= 0:  # no capital is left to trade, so the run stops in ruin (#1069)
            ruined, costs, financed = end.isoformat(), costs + cost, financed + fee
            break
        weights = {t: w * (1 + moves[t] - sum(d for _, d in later.get(t, ())) / m.closes[t][start])
                   / (1 + gross) for t, w in target.items()}  # fmt: skip
        owed = paydates.settle(owed, 1 + gross, end)
        if bar_reinvest := reinvest_divs.get(end):  # reinvested on the ex-date
            trades += reinvested(target, units, bar_reinvest, m.closes, start, end)
        costs, capital, financed = costs + cost, after, financed + fee
    rest = m.times[len(returns) + 1 :]  # after a ruin, each period holds nothing
    returns, turnovers = returns + [0.0] * len(rest), turnovers + [0.0] * len(rest)
    held, bills = held + [{} for _ in rest], bills + [m.cash.get(t, 0.0) for t in rest]
    drags += [0.0] * len(rest)
    return Run(tuple(t.isoformat() for t in m.times[1:]), tuple(returns),
               statistics.fmean(turnovers), costs, tuple(trades), short, tuple(held),
               tuple(bills) if m.cash else (), financed, worst, capped, unvolumed,
               tuple(received), unfilled, touched, ruined,
               cash.gaps(m.cash, m.times[1:]), tuple(drags))  # fmt: skip


def benchmark_runs(m: Market, tickers: Sequence[str], model: CostModel, capital: float,
                   horizon: str | None = None) -> BenchmarkRuns:  # fmt: skip
    """Buy-and-hold and horizon-reset runs (harder first), plus 1/N for 2+ tickers (#1903).

    Args:
        m: The market.
        tickers: The strategy's universe.
        model: The venue's cost model.
        capital: The starting capital, in currency.
        horizon: How often ``reset`` resets every ticker (and ``fxcarry.resized`` resizes an
            unfunded pair or future); None is daily. 1/N sets its weights at each time.

    Returns:
        The ordered runs, carrying the non-gating ``benchmark`` check.
    """
    return pair_runs(m, tickers, model, capital, horizon)


def strategy_policy(registry: Registry, strategy: Strategy, records: Records,
                    targets: Targets, feed: Feed = basis,
                    *, events: Feed | None = None) -> Policy:  # fmt: skip
    """A strategy's code as a policy: at each time, it sees only the bars the feed gives.

    Args:
        registry: The registry.
        strategy: The strategy.
        records: Each of its series' stored lines.
        targets: Its ``targets`` function.
        feed: What it may see at a time. The default is the bars known then (``basis``). For
            a dataset in ``vintages.ESTIMATED``, the feed reads the lines with their estimated
            first releases (``vintages.estimate``, #1133).
        events: Optional scheduled-event feed shared by a portfolio (#1036).

    Returns:
        The policy, which checks each set of targets (``strategies.checked``).
    """
    # The cash's rates are in the records for the harness, not for the strategy, unless it
    # names them (#461, #1081). A rule that reads ``carry`` names its pairs' rates (#1415).
    wanted, shown = visible_records(registry, strategy, records)
    # The same bars as basis, kept up to date as the run moves on, not rebuilt (#839).
    read, ev = (incremental(), incremental_scheduled()) if feed is basis else (feed, events)
    first = releases(delays := backfill(bar_horizon(strategy.horizon)))  # once, #1074, #1229
    splits_at = carried(shown, delays)  # each price series' splits, indexed once (#2311)
    earnings_cache: EarningsCache = {}

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The strategy's checked targets at ``now``, buffered when configured (#1429).

        Args:
            now: The time.
            drifted: Weights drifted to ``now``, read only when a trading buffer is set.

        Returns:
            The targets.
        """
        lazy = Lazy(shown, now, read, delays, events=ev)
        data = Data(registry, lazy, lambda src: first(wanted[src], src.dataset), earnings_cache,
                    now, splits_at(now))  # fmt: skip
        out = checked(strategy, targets(data, now))
        if (buf := buffer_of(strategy)) is not None:
            return checked(strategy, apply_buffer(out, drifted, buf, strategy.leverage))
        return out

    return policy


Family = tuple[list[list[float]], float]  # the other trials' returns, and the ratios' variance
# From a run's own times, returns and bills; the ratios are over the bills (#1562).
FamilyOf = Callable[[tuple[str, ...], tuple[float, ...], tuple[float, ...]], Family | None]


@dataclass(frozen=True)
class Settings:
    """How a strategy is evaluated.

    Attributes:
        venue: The cost model of the venue it trades on.
        regime: The tax regime's code (``tax.REGIMES``).
        capital: The starting capital, in the venue's currency.
        seed: StepM's random seed.
        feed: What the strategy may see at a time. Only a test of the oracle changes it.
        factor: A stress series among the records, such as FRED's BAA10Y, whose changes
            the stress report tests the returns against (#219). None skips that part.
        vol_window: The past periods that the inverse-volatility benchmark's σ spans (#332).
        features: The precomputed series it reads, each checked for look-ahead (#370).
        conditions: The factor series that the stress report finds market conditions in (#328).
        graphs: Reads a dependency graph's version as of a time, such as ``Store.graph``, for
            the edges a strategy rests on (#430). None reports no edges.
        maker: Whether the strategy places resting limit orders filled only on a trade-through
            (#439).
        bad_tick_sigmas: Trailing standard-deviation threshold for bad-tick warnings (#439).
    """

    venue: CostModel
    regime: str = "uk"
    capital: float = CAPITAL
    seed: int = 0
    feed: Feed = basis
    factor: Source | None = None
    vol_window: int = 60
    features: tuple[Feature, ...] = ()
    conditions: tuple[Source, ...] = ()
    graphs: edges.Reader | None = None
    maker: bool = False
    bad_tick_sigmas: float = quality.BAD_TICK


def strategy_market(registry: Registry, records: Records, strategy: Strategy, at: datetime,
                    settings: Settings) -> Market:  # fmt: skip
    """The market that a strategy's own backtest trades on (:func:`market_setup.prepared`).

    Args:
        registry: The registry.
        records: Each of the strategy's series' stored lines.
        strategy: The strategy.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The tax regime and the feed.

    Returns:
        The market of the strategy's tickers.
    """
    firsts = {t: registry.tickers[t].price_in(records) for t in strategy.tickers}
    m = market({t: records[s] for t, s in firsts.items()}, at, _ticker_delays(registry, [strategy]),
               {t: registry.tickers[t].spread for t in strategy.tickers},
               strategy.fill)  # fmt: skip
    return prepared(m, registry, records, strategy, at, settings.regime, settings.feed)


def evaluate(  # long-function: one run, then its benchmarks, its oracle and its checks
    registry: Registry, records: Records, strategy: Strategy, targets: Targets, at: datetime,
    settings: Settings, family: Family | FamilyOf | None = None,
) -> Evaluation:  # fmt: skip
    """Backtest a strategy, run its benchmarks and the oracle, and give the verdict.

    Args:
        registry: The registry.
        records: Each of the strategy's series' stored lines: its tickers' first sources and
            its other series.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The venue, the tax regime, the capital and StepM's seed.
        family: The other trials of its ledger family, as returns on this run's times, and
            the variance of the family's Sharpe ratios. The run's own returns join them as
            the last row. Or a function of the run's times, returns and bills that gives them
            (#956). The variance is over the excess over the bills (#1562). None for one trial.

    Returns:
        The evaluation record, with the verdict and the harness's own checks.
    """
    tickers = list(strategy.tickers)
    firsts = {t: registry.tickers[t].price_in(records) for t in tickers}
    records, dropped = bad_prints.cleaned(records, firsts)  # for the market and the feed (#2414)
    m = strategy_market(registry, records, strategy, at, settings)
    stages = Stages(len(STAGES))  # an evaluation can take minutes, so it says where it is (#1120)
    stages.next(f"{strategy.id}: {STAGES[0]}")
    pol = strategy_policy(registry, strategy, records, targets, settings.feed)
    run = simulate(m, pol, settings.venue, settings.capital, strategy.horizon, maker=settings.maker)
    stages.next(f"{strategy.id}: {STAGES[1]}")
    found = searched(registry, records, strategy, m, settings, run.bills)  # #435, #485
    given = family(run.times, run.returns, run.bills) if callable(family) else family
    family = given or ((found[0], found[1]) if found else None)  # #956, #435
    pm, pc = (found[2], found[3]) if found else ({}, ())
    # The benchmarks, on the same times and costs. StepM takes the primary benchmark (#961).
    held = (runs := named_runs(registry, records, strategy, m, at, settings))[0]
    stages.next(f"{strategy.id}: {STAGES[2]}")
    oracle = Oracle(tickers[0])
    probe = strategy_policy(registry, strategy, records, oracle, settings.feed)
    any(probe(t, {}) and oracle.saw_future for t in m.times[:-1])  # pragma: no mutate, equivalent
    excess = min(_excess(run, b, settings) for b in runs)
    # With no family there is one trial, whose DSR is its PSR, which takes no variance.
    others, variance = family if family else ([], 0.0)  # pragma: no mutate, equivalent
    case = Case("strategies", strategy.id, at.isoformat(), run.times[0], run.times[-1],
                [*others, list(run.returns)], len(others), variance, held.returns, excess,
                not oracle.saw_future, strategy.model is not None, min(5, len(run.returns)),
                min(5, len(run.returns) - 1), settings.seed, exposure=mean_gross(run.held),
                cash_benchmark=strategy.benchmark == CASH, bills=run.bills)  # fmt: skip
    series = tuple((run.times[i], run.returns[i], held.returns[i]) for i in range(len(run.times)))
    stages.next(f"{strategy.id}: {STAGES[3]}")
    cm, cc = side_reports(registry, records, strategy, run, runs, m, at, settings)  # #961, #1184
    extra = (report(run, m, records, at, settings, strategy.horizon, held)
             | betas.report(run, held, m.times, records, at)
             | factors.report(run, m.times, records, at) | cm | pm  # factors: #1842
             | _fragility(run, m, records, registry, strategy, targets, settings))  # fmt: skip
    stages.next(f"{strategy.id}: {STAGES[4]}")
    survivor = survivorship.of(registry, records, tickers, [strategy.rule], run.times, at)
    e = _report(replace(judge(case), series=series, bills=run.bills), run, registry, tickers,
                settings, extra, survivor, strategy.leverage)  # fmt: skip
    extra_c = (cc + pc + quality.checks(registry, records, firsts, at, strategy.horizon,
               settings.bad_tick_sigmas) + bad_prints.checks(dropped)
               + pointintime.checks(settings.features, m)
               + fxcarry.check(m, run))  # fmt: skip
    if strategy.source is not None:  # only a strategy that names its paper is split (#1342)
        extra_c += (out_of_sample.check(out_of_sample.split(strategy.source, series)),)
    return replace(e, checks=e.checks + extra_c + edges.check(strategy.edges, settings.graphs, at))
