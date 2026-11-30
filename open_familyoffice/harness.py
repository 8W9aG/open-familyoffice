"""The evaluation harness: put a strategy through a backtest and get its verdict (#87).

:func:`evaluate` reads a strategy's series from the store and runs it with :func:`simulate`.
At each time of its tickers' shared closes, the strategy sees only the bars known then, on
that moment's share basis (:func:`actions.basis`). It holds its target weights to the next
time. The venue's cost model charges each rebalance, with the spread estimated from daily
prices (:mod:`open_familyoffice.spreads`).

The same loop runs the benchmarks (#261) on exactly the strategy's times. They are
buy-and-hold of its universe in equal shares, and 1/N rebalanced each period when it holds
two or more tickers. Capital not held in any ticker earns the bill rate (:mod:`cash`,
#461). A planted look-ahead oracle runs through the loop too. The verdict
(:mod:`verdict`, #12) then judges the run, with the tax of each year under a named regime
(:mod:`tax`).
"""

from __future__ import annotations

import math
import operator
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from itertools import pairwise
from typing import Any

from open_familyoffice import betas, cash, dividend_tax, edges, paydates, pointintime, quality
from open_familyoffice.actions import basis, consistent
from open_familyoffice.align import by_day, carry
from open_familyoffice.benchmarks import Policy, _period, buy_and_hold, one_over_n
from open_familyoffice.benchmarks import inverse_volatility as inverse_volatility
from open_familyoffice.costs import CostModel
from open_familyoffice.dividend_tax import Dividend
from open_familyoffice.evaluation import Check, Estimate, Evaluation
from open_familyoffice.feed import Feed, incremental
from open_familyoffice.fetchers import BACKFILL
from open_familyoffice.matching import Trade, reinvested
from open_familyoffice.metrics import min_track_record, moments, sharpe_ratio
from open_familyoffice.oracle import Oracle
from open_familyoffice.pointintime import Feature
from open_familyoffice.quotes import Spread, quoted
from open_familyoffice.schedule import due
from open_familyoffice.spreads import lagged, monthly
from open_familyoffice.strategies import Data, Targets, checked
from open_familyoffice.stress import PARTICIPATION, report
from open_familyoffice.tax import net_dividends
from open_familyoffice.units import Registry, Source, Strategy
from open_familyoffice.verdict import Case, judge

Records = Mapping[Source, Sequence[dict[str, Any]]]  # each series' stored lines
CAPITAL = 100_000.0  # the starting capital, in the venue's currency, for costs and tax


@dataclass(frozen=True)
class Run:
    """One backtest's results.

    Attributes:
        times: The end time of each period, as ISO 8601 times.
        returns: Each period's return, net of costs.
        turnover: The mean of each rebalance's summed absolute weight changes.
        costs: The total cost, in currency.
        trades: Every fill, in currency, for the tax.
        short: Whether it ever held a short position, which puts the tax out of scope.
        held: The weights held over each period (#219).
        bills: The bill return of each period, which idle cash earned, or none when no
            rate was known (#461).
        financing: The total margin spread and borrow fees, in currency (#554).
        max_fill_share: The largest fill's share of its bar's volume (#383).
        capped: The fills cut to :data:`stress.PARTICIPATION` of their bar's volume.
        unvolumed: The fills at a bar with no volume, which no cap could limit.
        dividends: The dividends received on long positions, each at its pay day (#432).
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    turnover: float
    costs: float
    trades: tuple[Trade, ...]
    short: bool
    held: tuple[dict[str, float], ...] = ()
    bills: tuple[float, ...] = ()
    financing: float = 0.0
    max_fill_share: float = 0.0
    capped: int = 0
    unvolumed: int = 0
    dividends: tuple[Dividend, ...] = ()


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
        currencies: Each ticker's currency, for the US tax withheld on its dividends.
    """

    times: list[datetime]
    closes: dict[str, dict[datetime, float]]
    dividends: dict[str, dict[datetime, float]]
    spreads: dict[str, dict[str, float]]
    volumes: dict[str, dict[datetime, float]] = field(default_factory=dict)
    cash: dict[datetime, float] = field(default_factory=dict)
    pay_lags: dict[str, dict[date, float]] = field(default_factory=dict)
    currencies: dict[str, str] = field(default_factory=dict)


def market(tickers: Mapping[str, Sequence[dict[str, Any]]], end: datetime,
           delays: Mapping[str, timedelta | None] | None = None,
           quotes: Mapping[str, Spread | None] | None = None) -> Market:  # fmt: skip
    """The tickers' closes, dividends and lagged spreads, as known at ``end``.

    Args:
        tickers: Each ticker's stored lines, from its first source.
        end: The time of the run's end.
        delays: Each ticker's back-fill delay (``fetchers.BACKFILL``), where it has one.
        quotes: Each ticker's quoted spread from the registry, where it has one (#841).

    Returns:
        The market.

    Raises:
        ValueError: There is no ticker, or fewer than 2 times when any ticker has a close.
    """
    if not tickers:
        raise ValueError("a run needs at least one ticker")
    closes, dividends, spreads, volumes = {}, {}, {}, {}
    for ticker, records in tickers.items():
        delay = (delays or {}).get(ticker)
        bars = consistent(records, end, delay)
        closes[ticker] = {b.time: b.close for b in bars if b.close is not None and b.close > 0}
        dividends[ticker] = {b.time: b.dividend for b in bars if b.dividend}
        shown = basis(records, end, delay)
        months = {b.time[:7] for b in shown}  # "YYYY-MM", as simulate looks a spread up
        spreads[ticker] = quoted(lagged(monthly(shown)), (quotes or {}).get(ticker), months)
        volumes[ticker] = {datetime.fromisoformat(b.time): b.values["Volume"]
                           for b in shown if "Volume" in b.values}  # fmt: skip
    # Daily bars from different markets, by trading date (#846), on every ticker's times (#854).
    times, closes = carry(by_day(closes))
    if len(times) < 2:
        raise ValueError(f"{len(times)} time(s): a run needs at least 2")
    return Market(times, closes, dividends, spreads, volumes)


def _capped(m: Market, ticker: str, at: datetime, quantity: float) -> tuple[float, float | None]:
    """A fill's quantity, at most :data:`stress.PARTICIPATION` of its bar's volume (#383).

    Args:
        m: The market.
        ticker: The ticker.
        at: The bar's time, when the fill trades.
        quantity: The quantity the policy wants.

    Returns:
        The quantity to fill, and the wanted quantity's share of the bar's volume. The share
        is None when the bar has no volume, or a volume of 0, and then nothing is capped.
    """
    volume = m.volumes.get(ticker, {}).get(at)
    if not volume or volume < 0:
        return quantity, None
    return min(quantity, PARTICIPATION * volume), quantity / volume


def simulate(m: Market, policy: Policy, model: CostModel, capital: float,  # long-function: one loop
             horizon: str | None = None) -> Run:  # fmt: skip
    """Hold the policy's weights from each shared time to the next, net of costs.

    The share 1 − Σw earns the period's bill rate (``m.cash``). Over 100% invested, the
    share is negative, and the borrowing pays it. With a ``horizon``, the policy acts at the
    first time of each of its periods only, as the tick does (``schedule.due``, #835).

    Args:
        m: The market.
        policy: The target weights at a time, given the weights drifted to it.
        model: The venue's cost model.
        capital: The starting capital, in currency.
        horizon: The strategy's or portfolio's horizon, or None to act at every time.

    Returns:
        The run.
    """
    weights, units = dict[str, float](), dict[str, float]()  # units: what the tax matching reads
    returns, trades, turnovers, held, bills = [], [], [], [], []
    costs, short, financed, last = 0.0, False, 0.0, None
    worst, capped, unvolumed = 0.0, 0, 0  # the fills against their bars' volume (#383)
    owed: list[paydates.Receivable] = []  # dividends gone ex and not yet paid (#432)
    received: list[Dividend] = []
    for start, end in pairwise(m.times):
        acts = horizon is None or due(last, horizon, start)  # else the weights drift
        target, last = (policy(start, dict(weights)), start) if acts else (dict(weights), last)
        # A ticker with no close at either end isn't listed yet or has stopped: it goes to cash.
        target = {k: w for k, w in target.items() if {start, end} <= m.closes[k].keys()}
        short = short or any(w < 0 for w in target.values())
        cost = 0.0  # trade from the drifted weights to the targets, and charge each fill
        for ticker in sorted(set(weights) | set(target)):
            change = target.get(ticker, 0.0) - weights.get(ticker, 0.0)
            if change == 0:
                continue
            price = m.closes[ticker][start]
            spread = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0) * price
            quantity, owned = abs(change) * capital / price, units.get(ticker, 0.0)
            if not target.get(ticker) and owned > 0:  # pragma: no mutate, sell out every unit
                quantity = owned
            if end in m.closes[ticker]:  # a ticker that stops trading leaves in full
                wanted, (quantity, share) = quantity, _capped(m, ticker, start, quantity)
                unvolumed += share is None
                worst = max(worst, share or 0.0)
                if quantity < wanted:  # the rest waits for the policy's next action
                    capped += 1
                    moved = math.copysign(quantity * price / capital, change)
                    target[ticker] = weights.get(ticker, 0.0) + moved
            units[ticker] = owned + math.copysign(quantity, change)
            fill = model.charge(price, quantity, spread=spread)
            cost += fill
            trades.append(Trade(ticker, start.date(), math.copysign(quantity, change),
                                price, fill))  # fmt: skip
        turnovers.append(sum(abs(target.get(t, 0.0) - weights.get(t, 0.0))
                             for t in set(weights) | set(target)))  # fmt: skip
        moves = {t: _period(m, t, start, end) for t in target}  # hold; the weights drift
        later = {t: paydates.deferred(m.dividends[t], m.pay_lags.get(t, {}), start, end)
                 for t in target}  # dividends whose cash comes on their pay date  # fmt: skip
        idle = 1 - sum(target.values()) - sum(share for _, share in owed)  # a receivable earns 0
        owed += [
            (pay, w * d / m.closes[t][start]) for t, w in target.items() for pay, d in later[t]
        ]
        received += paydates.received(m.dividends, m.closes, m.pay_lags, m.currencies, target,
                                      capital - cost, start, end)  # fmt: skip
        bills.append(m.cash.get(end, 0.0))
        invested = sum(w * moves[t] for t, w in target.items())
        gross = invested + idle * bills[-1]
        fee = cash.financing(target, (end - start).total_seconds() / 86_400, model) * capital
        after = (capital - cost) * (1 + gross) - fee
        returns.append(after / capital - 1)
        held.append(dict(target))
        weights = {t: w * (1 + moves[t] - sum(d for _, d in later[t]) / m.closes[t][start])
                   / (1 + gross) for t, w in target.items()}  # fmt: skip
        owed = paydates.settle(owed, 1 + gross, end)
        now = paydates.on_ex_date(m.dividends, m.pay_lags)  # reinvested on the ex-date
        trades += reinvested(target, units, now, m.closes, start, end)
        costs, capital, financed = costs + cost, after, financed + fee
    return Run(tuple(t.isoformat() for t in m.times[1:]), tuple(returns),
               statistics.fmean(turnovers), costs, tuple(trades), short, tuple(held),
               tuple(bills) if m.cash else (), financed, worst, capped, unvolumed,
               tuple(received))  # fmt: skip


def benchmark_runs(m: Market, tickers: Sequence[str], model: CostModel,
                   capital: float) -> list[Run]:  # fmt: skip
    """The benchmarks' runs on the market's times: buy-and-hold, then 1/N for 2+ tickers.

    Args:
        m: The market.
        tickers: The strategy's universe.
        model: The venue's cost model.
        capital: The starting capital, in currency.

    Returns:
        The runs.
    """
    runs = [simulate(m, buy_and_hold(tickers, m), model, capital)]
    if len(tickers) > 1:
        runs.append(simulate(m, one_over_n(tickers, m), model, capital))
    return runs


def strategy_policy(registry: Registry, strategy: Strategy, records: Records,
                    targets: Targets, feed: Feed = basis) -> Policy:  # fmt: skip
    """A strategy's code as a policy: at each time, it sees only the bars the feed gives.

    Args:
        registry: The registry.
        strategy: The strategy.
        records: Each of its series' stored lines.
        targets: Its ``targets`` function.
        feed: What it may see at a time. The default is the bars known then (``basis``).

    Returns:
        The policy, which checks each set of targets (``strategies.checked``).
    """
    # The bill rate is in the records for the cash, not for the strategy, unless it names it.
    named = {
        *strategy.datasets,
        *(s for t in strategy.tickers for s in registry.tickers[t].sources),
    }
    wanted = set(records) - ({cash.RISK_FREE} - named)
    # The same bars as basis, kept up to date as the run moves on, not rebuilt (#839).
    read = incremental() if feed is basis else feed

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The strategy's checked targets at ``now``.

        Args:
            now: The time.
            _drifted: Unused: a strategy sets its weights itself.

        Returns:
            The targets.
        """
        data = Data(registry, {src: read(lines, now, BACKFILL.get(src.dataset))
                               for src, lines in records.items() if src in wanted})  # fmt: skip
        return checked(strategy, targets(data, now))

    return policy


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


def evaluate(registry: Registry, records: Records, strategy: Strategy, targets: Targets,
             at: datetime, settings: Settings,
             family: tuple[list[list[float]], float] | None = None) -> Evaluation:  # fmt: skip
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
            the last row. None for a single trial.

    Returns:
        The evaluation record, with the verdict and the harness's own checks.
    """
    tickers = list(strategy.tickers)
    firsts = {t: registry.tickers[t].sources[0] for t in tickers}
    delays = {t: BACKFILL.get(src.dataset) for t, src in firsts.items()}
    m = market({t: records[src] for t, src in firsts.items()}, at, delays,
               {t: registry.tickers[t].spread for t in tickers})  # fmt: skip
    money = {t: registry.tickers[t].currency for t in tickers}
    pays = {t: s for t in tickers for s in registry.tickers[t].sources
            if s.dataset == paydates.DATASET}  # fmt: skip
    m = replace(
        m,
        dividends=net_dividends(m.dividends, money, settings.regime),
        cash=cash.bill_returns(records.get(cash.RISK_FREE, ()), m.times),
        pay_lags={t: paydates.lags(records.get(s, ()), at) for t, s in pays.items()},
        currencies=money,
    )
    model, capital, feed = settings.venue, settings.capital, settings.feed
    run = simulate(m, strategy_policy(registry, strategy, records, targets, feed), model, capital,
                   strategy.horizon)  # fmt: skip
    # The benchmarks, on the same times and costs. StepM takes buy-and-hold.
    benchmarks = benchmark_runs(m, tickers, model, capital)
    held = benchmarks[0]
    oracle = Oracle(tickers[0])
    simulate(m, strategy_policy(registry, strategy, records, oracle, feed), model, capital)
    excess = min(_excess(run, b, settings) for b in benchmarks)
    # With no family there is one trial, whose DSR is its PSR, which takes no variance.
    others, variance = family if family else ([], 0.0)  # pragma: no mutate, equivalent
    rows = [*others, list(run.returns)]
    case = Case("strategies", strategy.id, at.isoformat(), run.times[0], run.times[-1], rows,
                len(rows) - 1, variance, held.returns, excess, not oracle.saw_future,
                seed=settings.seed, lags=min(5, len(run.returns) - 1),
                block=min(5, len(run.returns)))  # fmt: skip
    series = tuple((run.times[i], run.returns[i], held.returns[i]) for i in range(len(run.times)))
    extra = report(run, m, records, at, settings) | betas.report(run, held, m.times, records, at)
    e = _report(replace(judge(case), series=series), run, registry, tickers, settings, extra)
    faults = quality.checks(registry, records, firsts, at, strategy.horizon)
    relied = edges.check(strategy.edges, settings.graphs, at)  # reported only (#430)
    return replace(e, checks=e.checks + faults + pointintime.checks(settings.features, m) + relied)


def _excess(run: Run, benchmark: Run, settings: Settings) -> float:
    """The run's mean excess over a benchmark per period, after costs and, if it can, tax.

    Args:
        run: The strategy's run.
        benchmark: The benchmark's run, on the same times.
        settings: The tax regime and the capital.

    Returns:
        The mean excess, less the difference in tax spread over the periods.

    Raises:
        ValueError: The benchmark's times differ from the run's.
    """
    if benchmark.times != run.times:
        raise ValueError("the benchmark's times differ from the strategy's")
    gap = statistics.fmean(map(operator.sub, run.returns, benchmark.returns))
    if run.short:
        return gap
    # Each run's tax over its years, with each year's losses carried to the next.
    extra = dividend_tax.total(settings.regime, run.trades, run.dividends) - dividend_tax.total(
        settings.regime, benchmark.trades, benchmark.dividends
    )
    return gap - extra / settings.capital / len(run.returns)


def _report(e: Evaluation, run: Run, registry: Registry, tickers: Sequence[str],
            settings: Settings, extra: dict[str, Estimate]) -> Evaluation:  # fmt: skip
    """The verdict's record, with the harness's own metrics and checks added.

    Args:
        e: The verdict's record.
        run: The strategy's run.
        registry: The registry.
        tickers: The tickers it trades: a strategy's, or the union of a portfolio's.
        settings: The settings.
        extra: More metrics to add, such as the stress report's.

    Returns:
        The record. The added checks don't change the verdict.
    """
    metrics = {**e.metrics, "turnover": Estimate(run.turnover),
               "costs": Estimate(run.costs / settings.capital),
               "financing": Estimate(run.financing / settings.capital), **extra}  # fmt: skip
    sr = sharpe_ratio(run.returns)
    if sr is not None and sr > 0:  # pragma: no mutate, equivalent: no float run's ratio is 0
        skew, kurt = moments(run.returns)
        metrics["min track record"] = Estimate(min_track_record(sr, skew, kurt))
    metrics["sharpe, excess"] = cash.excess_sharpe(run.returns, run.bills)
    sources = {s for t in tickers for s in registry.tickers[t].sources}
    biased = sorted({s.dataset for s in sources
                     if registry.datasets[s.dataset].survivorship == "biased"})  # fmt: skip
    loose = sorted(t for t in tickers if not registry.tickers[t].regulated)
    checks: tuple[Check, ...] = (
        cash.check(run.bills),
        Check("tax", not run.short, f"after tax under {settings.regime}, with open positions "
              "not sold at the end" if not run.short else
              "it holds short positions, which the tax rules here don't cover: before tax"),
        Check("survivorship", not biased, "a warning that doesn't change the verdict (#231): "
              + (f"it reads {', '.join(biased)}, which drop delisted assets" if biased
                 else "its data keep delisted assets")),
        Check("regulated venues", not loose, "a warning that doesn't change the verdict "
              "(#231): " + (f"{', '.join(loose)} trade on unregulated venues" if loose
                            else "every ticker trades on a regulated venue")),
    )  # fmt: skip
    unadjusted = sorted(t for t in tickers if (c := registry.tickers[t].contract) is not None
                        and c.adjustment == "none")  # fmt: skip
    if unadjusted:  # each roll is a jump in the returns: a warning that doesn't change the verdict
        checks += (Check("futures roll", False, "a warning that doesn't change the verdict "
                         f"(#464): {', '.join(unadjusted)} put one contract after another, "
                         "unadjusted, so each roll is a price jump in the returns that no one "
                         "could trade"),)  # fmt: skip
    if run.short:  # a default fee, not each stock's: a warning that doesn't change the verdict
        checks += (Check("borrow fee", False, "a warning that doesn't change the verdict (#554): "
                         f"shorts pay a default fee of {settings.venue.borrow_fee:.2%} a year, "
                         "not each stock's own rate"),)  # fmt: skip
    return replace(e, metrics=metrics, checks=e.checks + checks)
