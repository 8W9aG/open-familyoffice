"""A causal replay of a strategy on Kalshi's and Polymarket's event contracts (#1496, #1752).

A prediction market isn't one series that keeps trading. It is a stream of short-lived
contracts. Each one opens, trades, closes and then settles at a payout of 0, 1 or a fraction.
So a strategy here chooses which contracts to buy, as :mod:`betting` chooses which matches to
bet on. This module replays such a strategy day by day:

- **Choose.** At 00:00 UTC each day, the strategy's ``step`` gets each open contract. It gets
  only the trades up to that time, and never a payout. An hourly strategy's ``step`` also runs
  at each hour between, as :data:`STEPS` says. A strategy with signals gets each one's bars
  as they were known then, in ``params[SIGNALS]`` (:mod:`event_contracts`). Each ``step`` also
  gets the payouts of the contracts that settled by then, in ``params[SETTLED]`` (#3041).
- **Enter.** An order with no limit fills as a taker. It fills only at the prices of later
  trades in which a taker bought the same side. So it pays a price that someone asked. An
  order with a limit rests on the book as a maker, and it fills at its limit. It fills only
  at later trades in which a taker bought the other side. The trade's price for this side
  must be strictly below the limit. Such a trade went through the limit, so it would have
  filled the order first. A trade at the limit doesn't fill it, because the queue ahead of
  it is unknown. Each fill takes at most that trade's size. Fills stop one step after the
  decision: a day, or an hour for an hourly strategy. An order with ``until`` keeps the part
  that is not filled on the book, step by step, until that time or the close. A taker's order
  is cancelled at the first scheduled event of its series after its decision, such as a CPI
  release (``Contract.events``, #2852). A real taker's order fills at once, at the decision.
  There is no historical order book, so the trades are the only evidence of a price. Each
  fill pays the taker or maker fee of its contract's venue (``costs.VENUES``), from its
  ticker's ``fees``. The fee is the one that the venue's schedule gives at the fill's time
  (``CostModel.fee_at``, #2507, #2513). At Polymarket, a share of each matched trade reverts
  on-chain (#1490), so a haircut cuts the size that each trade can fill
  (``polymarket.REVERT_HAIRCUT``).
- **Hold.** A position is marked at its side's last traded price each day, so the returns
  are daily at every horizon.
- **Exit.** A :class:`Sell` order, or an order's ``hold`` days after its last fill, starts a
  sale. The sale is a taker's. It sells only at the prices of later trades in which a taker
  sold the same side, that is, bought the other side. So it gets a price that someone bid.
  Like a taker's buy, each step's sale stops at the first scheduled event of its series after
  it starts (#2856). The exit stays in force each step until the position is sold, or it
  settles.
- **Settle.** A yes contract pays the payout, and a no contract pays 1 less the payout. It
  pays at the first 00:00 UTC at or after the contract's payout bar. The money is tied up
  until then. Polymarket's payout bar is at UMA's resolution, which can be 4 to 6 days after
  the close when the result is disputed.

Idle cash earns the bill rate (:mod:`cash`). So the verdict, the deflated Sharpe ratio and the
tearsheet apply as for any strategy, against a cash benchmark. A Polymarket market's first
outcome, such as Up, is :data:`YES`, and its second is :data:`NO` (:mod:`event_contracts`).
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice.betting.contract_fills import FILL_WINDOW as FILL_WINDOW
from open_familyoffice.betting.contract_fills import Fill as Fill
from open_familyoffice.betting.contract_fills import (
    Pending,
    day_exposure,
    fill,
    fill_events,
    sale_events,
    sell,
    venue_fee,
)
from open_familyoffice.betting.contract_fills import Sale as Sale
from open_familyoffice.betting.contract_fills import _add as _add
from open_familyoffice.betting.contract_fills import _Position as _Position
from open_familyoffice.betting.event_contracts import FEE_VENUE as FEE_VENUE
from open_familyoffice.betting.event_contracts import NO as NO
from open_familyoffice.betting.event_contracts import SIGNALS as SIGNALS
from open_familyoffice.betting.event_contracts import YES as YES
from open_familyoffice.betting.event_contracts import Contract as Contract
from open_familyoffice.betting.event_contracts import Order as Order
from open_familyoffice.betting.event_contracts import Sell as Sell
from open_familyoffice.betting.event_contracts import Signals
from open_familyoffice.betting.event_contracts import StepFn as StepFn
from open_familyoffice.betting.event_contracts import Trade as Trade
from open_familyoffice.betting.event_contracts import event_times as event_times
from open_familyoffice.betting.event_contracts import held_signals as held_signals
from open_familyoffice.betting.event_contracts import is_contracts as is_contracts
from open_familyoffice.betting.event_contracts import load as load
from open_familyoffice.betting.event_contracts import series_of as series_of
from open_familyoffice.betting.event_contracts import signal_records as signal_records
from open_familyoffice.betting.event_contracts import step_for as step_for
from open_familyoffice.betting.event_contracts import venues_of as venues_of
from open_familyoffice.bootstrap_blocks.harness_gap import cash_gap_test
from open_familyoffice.contract_replay.feeds import SettledFeed, SignalFeed
from open_familyoffice.costs import cash
from open_familyoffice.costs.matching import PREDICTION, Payoff
from open_familyoffice.evaluation import exposure_benchmark, in_market
from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation
from open_familyoffice.evaluation.harness import CAPITAL, Family, FamilyOf
from open_familyoffice.evaluation.harness_checks import after_tax_cash, averages, tax_check
from open_familyoffice.evaluation.stats import stress, tails
from open_familyoffice.evaluation.verdict import Case, judge
from open_familyoffice.fees.rules import Fee
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.units import Strategy

DAY = timedelta(days=1)  # the replay's period: its returns are daily
TICK = timedelta(microseconds=1)  # the resolution of datetime
STEPS = {HOURLY: timedelta(hours=1)}  # a horizon's time between decisions, where under a day


@dataclass(frozen=True)
class Replay:
    """The outputs of a causal contract replay.

    Attributes:
        times: The end of each period, ISO 8601.
        returns: The bankroll's return in each period.
        bills: The bill return of each period, or empty when no rate is known.
        bill_gaps: The periods with no known rate, from :func:`cash.gaps`.
        exposures: Time-weighted gross exposure over each daily period, relative to start-of-day
            bankroll (#3125).
        fees: The fees paid, in currency.
        orders: Buy orders the replay tried to fill, including each resting order once.
        filled: The orders that bought at least one contract.
        staked: The money paid for contracts, with fees.
        position_returns: Each settled position's return on its cost, and each sale's return
            on the cost of the contracts that it sold.
        oracle_caught: True when no contract given to the strategy held a later trade or a
            payout.
        sales: The sales that sold at least one contract.
        payoffs: Realised net gain or loss of each settlement and pre-settlement sale (#2916).
        active: Fraction of each daily period with at least one open position (#3125).
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    bills: tuple[float, ...]
    bill_gaps: tuple[int, int]
    exposures: tuple[float, ...]
    fees: float
    orders: int
    filled: int
    staked: float
    position_returns: tuple[float, ...]
    oracle_caught: bool
    sales: int
    payoffs: tuple[Payoff, ...] = ()
    active: tuple[float, ...] = ()


def _leaks(visible: Sequence[Contract], at: datetime) -> bool:
    """Whether a contract given to the strategy holds a payout, future proposal or later trade.

    Args:
        visible: The contracts given to the strategy.
        at: The time of the decision.

    Returns:
        True when the feed leaked the future.
    """
    # The trades are in time order, so the last one is the latest.
    return any(
        c.payout is not None
        or (c.proposed is not None and c.proposed > at)
        or (c.trades and c.trades[-1].time > at)
        for c in visible
    )


def _days(contracts: Sequence[Contract], at: datetime) -> list[datetime]:
    """The replay's decision times: each 00:00 UTC from the first open to the run's end.

    Args:
        contracts: The contracts.
        at: The end of the run.

    Returns:
        The times. The last is the latest 00:00 UTC at or before ``at``, or the last
        settlement's next day when that is earlier.
    """
    first = min(c.opened for c in contracts)
    start = datetime(first.year, first.month, first.day, tzinfo=UTC) + DAY
    ends = [c.settled or c.closes for c in contracts]
    end = min(at, max(ends) + DAY)
    days, t = [], start
    while t <= end:
        days.append(t)
        t += DAY
    return days


def step_of(horizon: str) -> timedelta:
    """The time between a strategy's decisions in the replay.

    Args:
        horizon: The strategy's horizon.

    Returns:
        An hour for an hourly strategy, else :data:`DAY`.
    """
    return STEPS.get(horizon, DAY)


def _times(day: datetime, every: timedelta, end: datetime) -> list[datetime]:
    """The decision times of one day: ``day``, then each ``every`` after it before the next day.

    Args:
        day: A day's 00:00 UTC.
        every: The time between decisions, at most :data:`DAY`.
        end: The end of the run. No time is after it.

    Returns:
        The times, in order. The first is ``day``, also when it is after ``end``.
    """
    times, t = [day], day + every
    while t < day + DAY and t <= end:
        times.append(t)
        t += every
    return times


def replay(  # long-function: one causal day loop that settles, marks, decides and fills
    contracts: Sequence[Contract],
    step: StepFn,
    params: Mapping[str, Any],
    at: datetime,
    bill_records: Sequence[dict[str, Any]] = (),
    capital: float = CAPITAL,
    *,
    fee: Fee | None = None,
    feed: Callable[[Contract, datetime], Contract] = Contract.known,
    every: timedelta = DAY,
    signals: Signals | None = None,
) -> Replay:
    """Replay a contract strategy day by day into the bankroll's daily returns.

    Each day, the strategy decides at 00:00 UTC and at each ``every`` after it. Each order can
    fill for ``every`` after its decision. An order with ``until`` stays on the book until
    ``until`` or the close. At each decision time, it fills for ``every`` with the budget that
    is left, and at most the cash on hand. Its budget is fixed at its decision. A later order for
    a market is dropped while such an order is on the book, or once the market has a fill.
    A payout made during a day is paid at the next 00:00 UTC, so an hourly order can't spend
    it before then.

    Args:
        contracts: The contracts, from :func:`load`.
        step: The strategy: ``(time, open contracts, params, state) -> (orders, state)``.
        params: The strategy's parameters.
        at: The end of the run.
        bill_records: The bill rate's stored lines, for idle cash, or none.
        capital: The starting bankroll.
        fee: The fee on each fill, or None for each contract's venue's fee, from its start.
        feed: What the strategy is given of a contract at a time. The tests plant an oracle
            through it.
        every: The time between decisions: :data:`DAY`, or less for an hourly strategy.
        signals: Each signal's lines (:func:`signal_records`), given to ``step`` as known.

    Returns:
        The :class:`Replay`.

    Raises:
        ValueError: The run has fewer than 2 periods, or no contract.
    """
    if not contracts:
        raise ValueError("no contracts: a contract replay needs at least one")
    days = _days(contracts, at)
    if len(days) < 3:
        raise ValueError(f"{len(days)} day(s): a contract replay needs at least 2 periods")
    by_id = {c.market: c for c in contracts}
    bill_by = cash.bill_returns(bill_records, days)
    feed_signals = SignalFeed(signals or {}, DAILY if every >= DAY else HOURLY)
    feed_settled = SettledFeed(contracts)
    state: Any = None
    money, equity, caught = capital, capital, True
    held: dict[str, _Position] = {}
    pending: dict[str, Pending] = {}
    bought: set[str] = set()
    times, returns, bills, exposures, active, settled_returns = [], [], [], [], [], []
    payoffs: list[Payoff] = []
    day_events: list[tuple[datetime, float, int]] = []
    day_start, open_dollars, open_count = days[0], 0.0, 0
    fees = staked = 0.0
    orders = filled = sales = 0
    for i, t in enumerate(days):
        if i:
            bill = bill_by.get(t, 0.0)
            money += money * bill
            settling = [
                (m, p.contract.settled)
                for m, p in held.items()
                if p.contract.settled is not None and p.contract.settled <= t
            ]
            for market, settled in settling:
                p = held.pop(market)
                day_events.append((settled, -p.day_value, -1))
                paid = p.paid()
                money += paid
                settled_returns.append(paid / p.cost - 1.0)
                payoffs.append(Payoff(t.date(), paid - p.cost, PREDICTION))
            exp, act = day_exposure(day_start, t, open_dollars, open_count, day_events, equity)
            exposures.append(exp)
            active.append(act)
            marked = 0.0
            for p in held.values():
                p.day_value = p.mark(t)
                marked += p.day_value
            now = money + marked
            times.append(t.isoformat())
            returns.append(now / equity - 1.0 if equity > 0 else 0.0)
            bills.append(bill)
            equity = now
            day_start, open_dollars, open_count, day_events = t, marked, len(held), []
        for when in _times(t, every, at):
            visible = [feed(c, when) for c in contracts if c.opened <= when < c.closes]
            caught = caught and not _leaks(visible, when)
            given = feed_settled.params(feed_signals.params(params, when), when)
            chosen, state = step(when, visible, given, state)
            for order in chosen:
                if isinstance(order, Sell):
                    # An earlier exit has sold from then on, so the exit can start now.
                    if order.market in held:
                        held[order.market].exit = when
                    continue
                contract = by_id.get(order.market)
                if (contract is None or order.market in bought or order.market in pending
                        or order.side not in (YES, NO)):  # fmt: skip
                    continue
                orders += 1
                budget = min(order.stake * equity, money)
                if order.until is not None:
                    # A taker's order also leaves the book at the next event (#2852).
                    until = contract.cut(when, order.until) if order.limit is None else order.until
                    pending[order.market] = Pending(order, contract, until, budget)
                    continue
                got = fill(contract, order.side, when, budget, None, order.limit, every,
                           fee_at=venue_fee(contract, fee))  # fmt: skip
                if got.quantity <= 0:
                    continue
                bought.add(order.market)
                _add(held, order, contract, got, when)
                held[order.market].day_value += got.cost
                day_events.extend(fill_events(got.legs, True))
                money -= got.cost
                fees, staked, filled = fees + got.fees, staked + got.cost, filled + 1
            for market, rest in list(pending.items()):
                # A continuation starts a TICK before its step, so that a trade on the step's
                # boundary can fill it: fill's start is exclusive.
                after = when if rest.since is None else rest.since - TICK
                end = min(rest.until, when + every)
                got = fill(rest.contract, rest.order.side, after, min(rest.left, money),
                           None, rest.order.limit, end - after,
                           fee_at=venue_fee(rest.contract, fee))  # fmt: skip
                rest.since = end
                if end >= min(rest.until, rest.contract.trade_end()):
                    pending.pop(market)
                if got.quantity <= 0:
                    continue
                opening = market not in held
                filled += market not in bought
                bought.add(market)
                _add(held, rest.order, rest.contract, got, when)
                held[market].day_value += got.cost
                day_events.extend(fill_events(got.legs, opening))
                rest.left -= got.cost - got.fees
                money -= got.cost
                fees, staked = fees + got.fees, staked + got.cost
            for market, p, start in [(m, p, p.exit) for m, p in held.items()
                                     if p.exit is not None]:  # fmt: skip
                sale = sell(p.contract, p.side, p.quantity, max(start, when), when + every,
                            fee_at=venue_fee(p.contract, fee))  # fmt: skip
                if sale.quantity <= 0:
                    continue
                rem = p.quantity - sale.quantity
                full = rem <= 0
                day_events.extend(sale_events(sale.legs, p.quantity, p.day_value, full))
                part = p.cost * sale.quantity / p.quantity
                p.day_value *= rem / p.quantity
                settled_returns.append(sale.proceeds / part - 1.0)
                if i < len(days) - 1:
                    payoffs.append(Payoff(when.date(), sale.proceeds - part, PREDICTION))
                money, fees, sales = money + sale.proceeds, fees + sale.fees, sales + 1
                p.quantity, p.cost = rem, p.cost - part
                if full:
                    held.pop(market)
    return Replay(
        tuple(times), tuple(returns), tuple(bills) if bill_by else (),
        cash.gaps(bill_by, days[1:]), tuple(exposures), fees, orders, filled, staked,
        tuple(settled_returns), caught, sales, tuple(payoffs), tuple(active),
    )  # fmt: skip


def _reports(rep: Replay, capital: float,
             regime: str = "uk") -> tuple[dict[str, Estimate], tuple[Check, ...]]:  # fmt: skip
    """The contract replay's own metrics and checks, beside the verdict's.

    Args:
        rep: The replay.
        capital: The starting bankroll.
        regime: The tax regime's code.

    Returns:
        ``(metrics, checks)``.
    """
    bench = rep.bills if rep.bills else (0.0,) * len(rep.returns)
    # Include capital efficiency and in-market excess figures beside daily totals.
    metrics = {
        "costs": Estimate(rep.fees / capital),
        "mean gross exposure": Estimate(statistics.fmean(rep.exposures)),
        "time in market": Estimate(statistics.fmean(rep.active)),
        "sharpe, excess": cash.excess_sharpe(rep.returns, rep.bills),
        "contracts bought": Estimate(float(rep.filled)),
        **averages(rep.returns),
        **exposure_benchmark.capital_efficiency_metric(
            rep.returns, rep.exposures, rep.bills, rep.times
        ),
        **in_market.in_market(rep.returns, bench, rep.exposures, rep.bills),
    }
    if rep.position_returns:
        metrics["return on stake"] = Estimate(statistics.fmean(rep.position_returns))
    tail_m, tail_c = tails.report(rep.returns)
    fills = Check(
        "contract fills", True,
        f"{rep.filled} of {rep.orders} orders filled at later trades; {rep.sales} sales "
        f"before settlement; fees {rep.fees / capital:.2%} of starting capital",
    )  # fmt: skip
    checks = (cash.check(rep.bills, rep.bill_gaps), fills, tax_check(regime),
              stress.coverage(rep.times), *tail_c)  # fmt: skip
    return {**metrics, **tail_m}, checks


def evaluate(
    strategy: Strategy, contracts: Sequence[Contract], step: StepFn, at: datetime, *,
    bill_records: Sequence[dict[str, Any]] = (), capital: float = CAPITAL, seed: int = 0,
    family: Family | FamilyOf | None = None,
    feed: Callable[[Contract, datetime], Contract] = Contract.known,
    signals: Signals | None = None, regime: str = "uk",
) -> Evaluation:  # fmt: skip
    """Replay a contract strategy and judge it against cash, after costs and tax (#2916).

    Args:
        strategy: The strategy.
        contracts: The contracts, from :func:`load`.
        step: The strategy's ``step``.
        at: The time of the evaluation, and the end of the run.
        bill_records: The bill rate's stored lines.
        capital: The starting bankroll.
        seed: StepM's random seed.
        family: The family's other trials, or a function that gives them.
        feed: What the strategy is given of a contract at a time.
        signals: Each signal's lines, from :func:`signal_records`.
        regime: The tax regime's code (``tax.REGIMES``).

    Returns:
        The :class:`Evaluation`, with its verdict, checks and daily series.
    """
    rep = replay(contracts, step, strategy.parameters, at, bill_records, capital,
                 feed=feed, every=step_of(strategy.horizon), signals=signals)  # fmt: skip
    bench = rep.bills if rep.bills else (0.0,) * len(rep.returns)
    excess, gap = after_tax_cash(rep.times, rep.returns, rep.bills, rep.payoffs, regime, capital)
    given = family(rep.times, rep.returns, rep.bills) if callable(family) else family
    others, variance = given if given else ([], 0.0)
    exposure = statistics.fmean(rep.exposures)
    case = Case(
        "strategies", strategy.id, at.isoformat(), rep.times[0], rep.times[-1],
        [*others, list(rep.returns)], len(others), variance, bench, excess, rep.oracle_caught,
        seed=seed, lags=min(5, len(rep.returns) - 1), block=min(5, len(rep.returns)),
        pbo_blocks=16 if len(rep.returns) >= 16 else None,
        # Over bills, a falsy cash_benchmark also gives r − b (verdict.alphas), so it's equivalent.
        exposure=exposure, cash_benchmark=True, bills=rep.bills,  # pragma: no mutate
        sharpe_gap=gap, bets=rep.filled, times=rep.times,
        gap_test=cash_gap_test(rep.times, rep.returns, rep.bills, rep.payoffs, regime, capital,
                               seed),  # #3583
    )  # fmt: skip
    base = judge(case)
    series = tuple((rep.times[k], rep.returns[k], bench[k]) for k in range(len(rep.returns)))
    extra_m, extra_c = _reports(rep, capital, regime)
    return replace(base, metrics={**base.metrics, **extra_m}, checks=base.checks + extra_c,
                   series=series, bills=rep.bills, exposures=rep.exposures)  # fmt: skip
