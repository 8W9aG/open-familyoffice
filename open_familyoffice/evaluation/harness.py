"""The evaluation harness: put a strategy through a backtest and get its verdict (#87).

:func:`evaluate` reads a strategy's series from the store and runs it with :func:`simulate`.
At each time of its tickers' shared closes, the strategy sees only the bars known then, on
that moment's share basis (:func:`actions.basis`). It holds its target weights to the next
time. The venue's cost model charges each rebalance, with the spread estimated from daily
prices (:mod:`open_familyoffice.costs.spreads`).

The same loop runs the benchmarks (#261) on exactly the strategy's times. They are buy-and-hold of
its universe in equal shares, and 1/N rebalanced each period when it holds two or more tickers.
Capital not held in any ticker earns the bill rate (:mod:`cash`, #461). A currency pair earns its
two short rates' gap, and takes no capital (:mod:`fxcarry`, #1081). A future also takes no capital
(:mod:`futures`, #1129). A planted look-ahead oracle runs through the loop too. The verdict
(:mod:`verdict`, #12) then judges the run, with each year's tax under a named regime (:mod:`tax`).
"""

from __future__ import annotations

import math
import statistics
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from itertools import pairwise
from typing import Any

from labinacan.progress import Stages

from open_familyoffice import offshore_funds
from open_familyoffice.costs import a_shares, cash, currency, fills, futures, offer_fees
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.costs.dividend_tax import Dividend, for_side
from open_familyoffice.costs.matching import Trade, reinvested
from open_familyoffice.costs.quotes import Spread, own_spreads, quoted, traded
from open_familyoffice.costs.spreads import lagged, monthly
from open_familyoffice.data.markets import paydates
from open_familyoffice.data.markets.actions import CLOSE, DIVIDEND, basis
from open_familyoffice.data.markets.align import by_day, carry, trading_date
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.evaluation.benchmarks import Policy
from open_familyoffice.evaluation.benchmarks import _period as _period
from open_familyoffice.evaluation.benchmarks import buy_and_hold as buy_and_hold
from open_familyoffice.evaluation.benchmarks import inverse_volatility as inverse_volatility
from open_familyoffice.evaluation.benchmarks import one_over_n as one_over_n
from open_familyoffice.evaluation.benchmarks import reset as reset
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness_checks import _excess as _excess
from open_familyoffice.evaluation.market_setup import Market as Market
from open_familyoffice.evaluation.market_setup import prepared
from open_familyoffice.evaluation.one_over_n import BenchmarkRuns, pair_runs
from open_familyoffice.evaluation.runs import Run as Run
from open_familyoffice.evaluation.runs import spells as spells
from open_familyoffice.fees import duty, ledger, rolls
from open_familyoffice.fees.impact import Impact, Y
from open_familyoffice.graph import edges
from open_familyoffice.overnight import opens
from open_familyoffice.phases.simulated import Simulated, used_sources, watched
from open_familyoffice.rules.feed import Feed, Lazy, carried, incremental, incremental_scheduled
from open_familyoffice.rules.ready import visible_records
from open_familyoffice.schedule import bar_horizon, due
from open_familyoffice.sizing import passive
from open_familyoffice.sizing.weights import apply_buffer, buffer_of
from open_familyoffice.storage.insider_days import InsiderCache
from open_familyoffice.store import quality
from open_familyoffice.store.pointintime import Feature
from open_familyoffice.store.vintages import releases
from open_familyoffice.strategies import (
    ENDED,
    Data,
    EarningsCache,
    Targets,
    _ticker_delays,
    at_bars,
    checked,
)
from open_familyoffice.units import Registry, Source, Strategy

Records = Mapping[Source, Sequence[dict[str, Any]]]  # each series' stored lines
# The steps of an evaluation, each said as it starts (#1120).
STAGES = ("running the strategy", "its search and its benchmarks", "the look-ahead oracle",
          "its reports", "the verdict and its checks")  # fmt: skip
CAPITAL = 100_000.0  # the starting capital, in the run's currency, for costs and tax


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
    bar_spreads = {}  # each bar's own quote (#3296)
    for ticker, records in tickers.items():
        shown = basis(records, end, (delays or {}).get(ticker))
        parsed = opens.priced([(datetime.fromisoformat(b.time), b.values) for b in shown], fill)
        closes[ticker] = {t: c for t, v in parsed if (c := v.get(CLOSE)) is not None and c > 0}
        dividends[ticker] = {t: d for t, v in parsed if (d := v.get(DIVIDEND))}
        months = {b.time[:7] for b in shown}  # "YYYY-MM", as simulate looks a spread up
        spreads[ticker] = quoted(lagged(monthly(shown)), (quotes or {}).get(ticker), months)
        bar_spreads[ticker] = own_spreads(parsed, (quotes or {}).get(ticker))
        volumes[ticker] = traded(parsed)
        highs[ticker] = {t: v["High"] for t, v in parsed if "High" in v}
        lows[ticker] = {t: v["Low"] for t, v in parsed if "Low" in v}
    # Daily bars from different markets, by trading date (#846), on every ticker's times (#854).
    times, closes = carry(by_day(closes))
    if len(times) < 2:
        raise ValueError(f"{len(times)} time(s): a run needs at least 2")
    return Market(times, closes, dividends, spreads, volumes, highs=by_day(highs),
                  lows=by_day(lows), fill=fill, bar_spreads=bar_spreads)  # fmt: skip


def simulate(m: Market, policy: Policy, model: CostModel, capital: float,  # long-function: one loop
             horizon: str | None = None, *, maker: bool = False, y: float = Y,
             max_gross: float = 1.0) -> Run:  # fmt: skip
    """Hold the policy's weights from each shared time to the next, net of costs.

    The cash that isn't in a long position earns the bill rate (``m.cash``), and a short sale's cash
    earns none (#5183). Weights that sum above 1 borrow at that rate. A currency pair (``m.carry``)
    is a forward: its weight is not in Σw, and it earns w times its carry (#1081). A future
    (``m.multipliers``) also posts no capital: its weight is not in Σw, and it pays no margin spread
    or borrow fee (#1129). Each fill of a pair pays the fee of the venue ``costs.FX_VENUE`` (#1189).
    A ticker in ``m.fees`` pays its own venue's fee (#1347), and each other fill pays ``model``'s
    fee. With a ``horizon``, the policy acts at the first time of each of its periods only, as the
    tick does (``schedule.due``, #835). With ``maker`` true, each rebalance rests at the bar's close
    and fills only when the next bar trades strictly through that limit (#439). The rest of a fill
    that the volume cap cut trades at the next bar. A bar of volume 0 in a ticker that reports
    volume cuts the whole fill (#2646). The rest trades at the next bar, until the policy sets a new
    weight for the ticker. A policy that returns the drifted weight, as buy and hold does, keeps it
    (#1414). A purchase uses only the cash that the bar's filled sales and the idle share give, up
    to ``max_gross``. The rest of it waits for the sales that the cap cut (:func:`fills.afford`,
    #4243). A period that leaves no capital ruins the run: its return is −100%, and the run holds
    nothing after it (#1069). Each fill pays the square-root law's impact with the constant ``y``
    (:mod:`impact`, #699). A futures roll pays it too, as two more fills in the day's order (#3492).
    A held options index pays its monthly roll's cost (``m.replications``, #3925).

    Args:
        m: The market.
        policy: The target weights at a time, given the weights drifted to it.
        model: The venue's cost model. A currency pair's fills don't use it.
        capital: The starting capital, in currency.
        horizon: The strategy's or portfolio's horizon, or None to act at every time.
        maker: Whether orders rest as maker limits filled only on a trade-through (#439).
        y: The constant of the square-root impact law (#699).
        max_gross: The most gross exposure, Σ|w|, that a purchase can take the run to (#4243). A
            policy that asks for more when it acts gets what it asks for.

    Returns:
        The run.
    """
    weights, units = dict[str, float](), dict[str, float]()  # units: what the tax matching reads
    returns, trades, turnovers, held, bills, drags = [], [], [], [], [], []
    costs, short, financed, last = 0.0, False, 0.0, None
    worst, unvolumed = 0.0, 0  # the fills against their bars' volume (#383)
    cuts = Counter[str]()  # the fills that the cap cut, by ticker (#4191)
    unfilled, touched = 0, 0  # maker orders that didn't trade through (#439)
    ruined: str | None = None  # the end of the period that lost all the capital (#1069)
    impact = Impact(m, y)  # each day's order so far in each ticker (#699)
    resized: list[Trade] = []  # what the tax reads beside the fills (#4000)
    contracts = ledger.Contracts(m)  # the delivery contract of each position (#4033)
    owed: list[paydates.Receivable] = []  # dividends gone ex and not yet paid (#432)
    received: list[Dividend] = []
    # Index dividends once by enclosing bar instead of scanning every bar (#998).
    ex_divs = paydates.by_bar(m.dividends, m.times)
    reinvest_divs = paydates.by_bar(paydates.on_ex_date(m.dividends, m.pay_lags), m.times)
    # The targets of the fills that the volume cap cut (#1069).
    retry: dict[str, float] = {}  # pragma: no mutate, equivalent: the first bar always acts
    for start, end in pairwise(m.times):
        acts = horizon is None or due(last, horizon, start)  # else the weights drift
        given = dict(weights)  # what the policy sees: buy and hold returns it to trade nothing
        raw, last = (policy(start, given), start) if acts else (weights | retry, last)
        limit = max(max_gross, sum(map(abs, raw.values()))) if acts else max_gross  # (#4243)
        # A policy that keeps a ticker at its drifted weight, as buy and hold does, sets no new
        # target for it. So the rest of the ticker's cut fill stays in the order (#1414).
        # An A share whose first purchase its limit stopped has no weight to compare (#1547).
        kept = {t: w for t, w in retry.items() if (t in weights and raw.get(t) == weights[t])
                or (raw is given and t in m.halts)}  # fmt: skip
        raw = raw | kept  # a new dict: the policy may keep the one it returned
        target = fills.tradable(m.closes, start, end, raw, check=acts)
        cost, retried, retry = 0.0, (kept if acts else retry), {}  # trade, and charge each fill
        orders: dict[str, float] = {}  # each fill's signed quantity, sized before any is charged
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
            quantity = abs(change) * capital / price
            owned = units.get(ticker, 0.0)  # pragma: no mutate, equivalent: a held ticker has units
            if not target.get(ticker) and owned > 0:  # pragma: no mutate, sell out every unit
                quantity = owned
            if end in m.closes[ticker]:  # a ticker that stops trading leaves in full
                wanted, (quantity, share) = quantity, fills.capped(
                    m, ticker, start, quantity, math.copysign(1, change))  # fmt: skip
                unvolumed += share is None and quantity == wanted
                worst = max(worst, share or 0.0)
                if quantity < wanted:  # the rest trades at the next bar, as a desk works it
                    aim = target.get(ticker, 0.0)
                    cuts[ticker], retry[ticker] = cuts[ticker] + 1, aim
                    moved = math.copysign(quantity * price / capital, change)
                    target[ticker] = fills.partial(weights.get(ticker, 0.0), moved, aim)
            # An order of 0 units makes no trade. Either nothing traded in the bar (#2646), or
            # the weight is so small that its quantity rounds to 0 (#2304).
            if quantity:
                orders[ticker] = math.copysign(quantity, change)
            else:
                fills.hold(target, weights, ticker)
        fills.afford(orders, target, weights, retry, limit)
        for ticker, signed in orders.items():  # trade, and charge each fill
            price, quantity, owned = m.closes[ticker][start], abs(signed), units.get(ticker, 0.0)
            spread = m.spread(ticker, start) * price
            units[ticker] = owned + signed
            payer = fills.payer(m, ticker, model)
            fill = futures.fill(payer, price, quantity, spread,
                                m.multipliers.get(ticker, 1.0), maker=maker,
                                impact=impact.share(ticker, start, quantity))  # fmt: skip
            fill += duty.charge(payer.duties, trading_date(start), signed * price)  # (#1547)
            cost += fill
            trades.append(Trade(ticker, start.date(), signed, price,
                                fill, contract=contracts.of(ticker, owned, start)))  # fmt: skip
        # An exit that a retry finished leaves no weight of 0 behind.
        target = {t: w for t, w in target.items() if w or t not in retried}
        short = short or any(w < 0 for w in target.values())
        a_shares.refuse_short(m.halts, target)
        # Size rolls from current capital and target weights so roll costs track equity (#652).
        rolled = {t: abs(w) * capital / m.closes[t][start] for t, w in target.items()}
        rolling = rolls.roll_fills(model, rolled, m, start, end, impact)  # two each (#391, #3492)
        cost += rolls.total(rolling)
        cost += rolls.replicated(target, m, start, end) * capital  # options indices (#3925)
        # The costs and the last period's financing leave fewer units for each weight (#4000).
        resized += ledger.resize(units, target, capital - cost, m.closes, start,
                                 contracts)  # fmt: skip
        resized += ledger.rolled(units, rolling, end, contracts)
        turnovers.append(sum(abs(target.get(t, 0.0) - weights.get(t, 0.0))
                             for t in set(weights) | set(target)))  # fmt: skip
        bar_divs = for_side(ex_divs.get(end, {}), target, m.kept)  # a short pays all (#5170)
        moves = {t: (futures.period_close(m, t, end) + sum(bar_divs.get(t, {}).values()))
                 / m.closes[t][start] - 1 for t in target}  # hold; the weights drift  # fmt: skip
        later = {t: paydates.deferred(bar_divs[t], m.pay_lags.get(t, {}), start, end)
                 for t in target if t in bar_divs}  # cash comes on their pay date  # fmt: skip
        # Pairs and futures post no capital, so only funded holdings use cash (#1081, #1129).
        funded = {t: w for t, w in target.items() if t not in m.carry and t not in m.multipliers}
        waiting = sum(share for _, share in owed)  # a receivable earns nothing
        owed += [(pay, target[t] * d / m.closes[t][start]) for t, ds in later.items()
                 for pay, d in ds]  # fmt: skip
        if bar_divs:
            received += paydates.received(bar_divs, m.closes, m.pay_lags, m.dividend_sources,
                                          target, capital - cost, start, end)  # fmt: skip
        bills.append(m.cash.get(end, 0.0))
        invested = sum(w * (moves[t] + m.carry.get(t, {}).get(end, 0.0)) for t, w in target.items())
        gross = invested + cash.interest(funded, waiting, bills[-1])
        lent = offer_fees.fees(m.borrow, m.loans, start)  # dear while an issuer sells rights
        fee = cash.financing(funded, cash.days(start, end), model, lent) * capital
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
    returns, turnovers, drags = (x + [0.0] * len(rest) for x in (returns, turnovers, drags))
    held, bills = held + [{} for _ in rest], bills + [m.cash.get(t, 0.0) for t in rest]
    return Run(tuple(t.isoformat() for t in m.times[1:]), tuple(returns),
               statistics.fmean(turnovers), costs, tuple(trades), short, tuple(held),
               tuple(bills) if m.cash else (), financed, worst, cuts.total(), unvolumed,
               tuple(received), unfilled, touched, ruined, cash.gaps(m.cash, m.times[1:]),
               tuple(drags), offshore_funds.marks(m.closes), impact.missing,
               tuple(resized), tuple(sorted(cuts.items())))  # fmt: skip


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
    # The strategy's own bars, in a portfolio's records that also hold finer ones (#2614).
    records = at_bars(registry, records, [strategy])
    if isinstance(targets, passive.Hold):  # it reads no signal, only its drifted book (#3933)
        return passive.policy(registry, records, targets)
    # The cash's rates are in the records for the harness, not for the strategy, unless it
    # names them (#461, #1081). A rule that reads ``carry`` names its pairs' rates (#1415).
    wanted, shown = visible_records(registry, strategy, records)
    # The same bars as basis, kept up to date as the run moves on, not rebuilt (#839).
    read, ev = (incremental(), incremental_scheduled()) if feed is basis else (feed, events)
    first = releases(delays := backfill(bar_horizon(strategy.horizon)))  # once, #1074, #1229
    splits_at = carried(shown, delays)  # each price series' splits, indexed once (#2311)
    earnings_cache: EarningsCache = {}
    insider_cache: InsiderCache = {}  # the insider sums, kept across acts (#3494)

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
                    now, splits_at(now), _insider=insider_cache)  # fmt: skip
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
        currency: The currency of the capital, which each price is converted to (#1547).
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
    currency: str = currency.BASE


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
    records = at_bars(registry, records, [strategy])  # its own bars (#2614)
    firsts = {t: registry.tickers[t].price_in(records) for t in strategy.tickers}
    m = market({t: records[s] for t, s in firsts.items()}, at, _ticker_delays(registry, [strategy]),
               {t: registry.tickers[t].spread for t in strategy.tickers},
               strategy.fill)  # fmt: skip
    return prepared(m, registry, records, strategy, at, settings.regime, settings.feed,
                    settings.currency)  # fmt: skip


def evaluated(registry: Registry, records: Records, strategy: Strategy, targets: Targets,
              at: datetime, settings: Settings, family: Family | FamilyOf | None = None,
              ) -> tuple[Simulated, Evaluation]:  # fmt: skip
    """Backtest a strategy and judge it: the simulate phase, then the judge phase (#3196).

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
        The simulate phase's bundle, which a cache can keep, and the evaluation record.
    """
    from open_familyoffice.phases import (
        strategy_phases as phases,  # a cycle: it imports the harness
    )

    stages = Stages(len(STAGES))  # an evaluation can take minutes, so it says where it is (#1120)
    # Only the simulate phase is watched: the files whose functions run key its cache (#3196).
    with used_sources() as used:
        sim = phases.simulated_strategy(registry, records, strategy, targets, at, settings, stages)
    more: set[str] | None = set()
    if phases.needs_reruns(sim, strategy, at, settings, family):  # a paper trade's (#3051)
        with used_sources() as more:
            sim = phases.with_reruns(sim, registry, records, strategy, targets, at, settings)
    sim = replace(sim, used=watched(used, more))
    # Outside the watched blocks, so these checks don't change the cache's key (#2219).
    read = quality.read_checks(registry, records, strategy, at, ENDED)
    sim = replace(sim, checks=sim.checks + read)
    stages.next(f"{strategy.id}: {STAGES[4]}")
    return sim, phases.judged_strategy(sim, registry, strategy, at, settings, family)


def evaluate(
    registry: Registry, records: Records, strategy: Strategy, targets: Targets, at: datetime,
    settings: Settings, family: Family | FamilyOf | None = None,
) -> Evaluation:  # fmt: skip
    """Backtest a strategy, run its benchmarks and the oracle, and give the verdict.

    Args:
        registry: The registry.
        records: Each of the strategy's series' stored lines.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The venue, the tax regime, the capital and StepM's seed.
        family: The other trials of its ledger family (:func:`evaluated`).

    Returns:
        The evaluation record, with the verdict and the harness's own checks.
    """
    return evaluated(registry, records, strategy, targets, at, settings, family)[1]
