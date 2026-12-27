"""A price strategy as a sleeve of a mixed portfolio's bankroll (#1709).

A betting strategy has no price bars, so a portfolio that holds one can't be one run of
:func:`harness.simulate`. So each price strategy runs alone, on the market of its own backtest
(:func:`harness.strategy_market`). :mod:`betting_portfolios` holds that run as a sleeve, beside
the betting and contract sleeves.

- **The sleeve's returns** are its own run's, net of its venue's costs.
- **Its exposure** in a period is the run's gross weight, Σ|w|, in that period.
- **Money moved in or out at a rebalance** pays the venue's costs (:func:`moving_cost`). It is
  one fill of each ticker that the sleeve holds in the period. The run doesn't see that money,
  so its own costs don't hold that fill. The fill pays the price impact of the day's whole
  order, after the run's own fills on that day (#3492).

The trades of two sleeves on one ticker don't net out, as they do in one ``simulate``. So a
portfolio of price strategies only is still one run of ``simulate``.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from open_familyoffice.costs import futures
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.costs.fills import payer
from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.evaluation.harness import (
    Market,
    Records,
    Settings,
    benchmark_runs,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.evaluation.oracle import Oracle
from open_familyoffice.evaluation.runs import Run
from open_familyoffice.fees import duty
from open_familyoffice.fees.impact import Impact
from open_familyoffice.strategies import Targets
from open_familyoffice.units import Registry, Strategy


@dataclass(frozen=True)
class PriceSleeve:
    """A price strategy's run alone, as a sleeve of a portfolio's bankroll.

    Attributes:
        times: The end time of each of the run's periods, as ISO 8601 times.
        returns: Each period's return, net of costs.
        bills: The bill return of each period, or none when no rate was known.
        exposures: The gross weight, Σ|w|, held over each period.
        oracle_caught: Whether the strategy saw no future bar, by the planted oracle.
        run: The run.
        market: The market that the run traded on.
        model: The venue's cost model.
        capital: The run's starting capital, in currency. A sleeve's value of 1 is this much.
        hold: Buy and hold of the strategy's tickers, on the same market, as a reference.
        impact: The price impact on the market, with the run's own fills in each day's order
            (:func:`ordered`), or None for no impact.
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    bills: tuple[float, ...]
    exposures: tuple[float, ...]
    oracle_caught: bool
    run: Run
    market: Market
    model: CostModel
    capital: float
    hold: Run
    impact: Impact | None = None


def sleeve(registry: Registry, records: Records, strategy: Strategy, targets: Targets,
           at: datetime, settings: Settings) -> PriceSleeve:  # fmt: skip
    """Run a price strategy alone, on the market of its own backtest, as a sleeve.

    Args:
        registry: The registry.
        records: Each of the strategy's series' stored lines.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The venue, the tax regime, the capital and the feed.

    Returns:
        The sleeve.
    """
    m = strategy_market(registry, records, strategy, at, settings)
    model, capital = settings.venue, settings.capital
    policy = strategy_policy(registry, strategy, records, targets, settings.feed)
    run = simulate(m, policy, model, capital, strategy.horizon, maker=settings.maker,
                   max_gross=strategy.leverage)  # fmt: skip
    oracle = Oracle(strategy.tickers[0])
    simulate(m, strategy_policy(registry, strategy, records, oracle, settings.feed), model, capital)
    hold = benchmark_runs(m, strategy.tickers, model, capital, strategy.horizon)[0]
    gross = tuple(sum(abs(w) for w in h.values()) for h in run.held)
    return PriceSleeve(run.times, run.returns, run.bills, gross, not oracle.saw_future, run, m,
                       model, capital, hold, ordered(run, m))  # fmt: skip


def ordered(run: Run, m: Market) -> Impact:
    """The harness's price impact on a market, with a run's fills in each day's order.

    Args:
        run: The run.
        m: The market it ran on.

    Returns:
        The impact, at the harness's Y.
    """
    impact = Impact(m)
    for trade in run.trades:
        impact.add(trade.asset, trade.day, trade.quantity)
    return impact


def moving_cost(s: PriceSleeve, at: str, moved: float) -> float:
    """The venue's cost of moving money in or out of a sleeve at a rebalance.

    The money goes in or out at the start of the sleeve's period that holds ``at``, at that
    start's closes. Each ticker that the sleeve holds in the period makes one fill of
    ``moved × capital × |w| / price`` units. :func:`futures.fill` charges it as
    :func:`harness.simulate` does: with the ticker's venue (:func:`fills.payer`), its spread
    then and its multiplier. It also pays the price impact of adding it to the day's
    order (``impact.Impact.quote``, #3492). It pays the venue's stamp duty (``fees.duty``). The move
    isn't added to that order, so each move is priced alone after the run's own fills. Before the
    run's first period and after its last, the sleeve is cash, so a move costs nothing.

    Args:
        s: The sleeve.
        at: The end of the portfolio's period that the rebalance starts, as an ISO 8601 time.
        moved: The money moved in or out, as a share of the starting capital.

    Returns:
        The cost, as a share of the starting capital.
    """
    times, impact = s.times, s.impact
    if not times or not times[0] <= at <= times[-1]:
        return 0.0
    k = bisect_left(times, at)  # the period that ends at or after ``at``
    m, start = s.market, s.market.times[k]
    cost = 0.0
    for ticker, w in s.run.held[k].items():
        price = m.closes[ticker][start]
        if price <= 0:  # no quantity can be sized at a futures close at or below 0
            continue
        quantity = moved * s.capital * abs(w) / price
        if quantity <= 0:
            continue
        spread = m.spread(ticker, start) * price
        share = impact.quote(ticker, start, quantity) if impact is not None else 0.0
        venue = payer(m, ticker, s.model)
        cost += futures.fill(venue, price, quantity, spread, m.multipliers.get(ticker, 1.0),
                             impact=share or 0.0)  # fmt: skip
        # ``moved`` has no sign, so a stamp duty is the higher one: a sale's (#1547).
        cost += duty.charge(venue.duties, trading_date(start), -quantity * price)
    return cost / s.capital


def trades(sleeves: Sequence[PriceSleeve]) -> int:
    """The fills that the sleeves' own runs made.

    Args:
        sleeves: The sleeves.

    Returns:
        The count.
    """
    return sum(len(s.run.trades) for s in sleeves)
