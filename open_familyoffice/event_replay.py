"""A causal replay of a strategy on Kalshi's event contracts (part of #1496).

A prediction market isn't one series that keeps trading. It is a stream of short-lived
contracts. Each one opens, trades, closes and then settles at a payout of 0, 1 or a fraction.
So a strategy here chooses which contracts to buy, as :mod:`betting` chooses which matches to
bet on. This module replays such a strategy day by day:

- **Choose.** At 00:00 UTC each day, the strategy's ``step`` gets each open contract. It gets
  only the trades up to that time, and never a payout. An hourly strategy's ``step`` also runs
  at each hour between, as :data:`STEPS` says.
- **Enter.** An order with no limit fills as a taker. It fills only at the prices of later
  trades in which a taker bought the same side. So it pays a price that someone asked. An
  order with a limit rests on the book as a maker, and it fills at its limit. It fills only
  at later trades in which a taker bought the other side. The trade's price for this side
  must be strictly below the limit. Such a trade went through the limit, so it would have
  filled the order first. A trade at the limit doesn't fill it, because the queue ahead of
  it is unknown. Each fill takes at most that trade's size. Fills stop one step after the
  decision: a day, or an hour for an hourly strategy. There is no historical order book,
  so the trades are the only evidence of a price. Each fill pays the venue's taker or maker
  fee (``costs.VENUES``).
- **Hold.** A position is marked at its side's last traded price each day, so the returns
  are daily at every horizon. The strategy can't sell before settlement yet.
- **Settle.** A yes contract pays the payout, and a no contract pays 1 less the payout. It
  pays at the first 00:00 UTC at or after the contract's payout bar. The money is tied up
  until then.

Idle cash earns the bill rate (:mod:`cash`). So the verdict, the deflated Sharpe ratio and the
tearsheet apply as for any strategy, against a cash benchmark. Only Kalshi is replayed:
Polymarket's fills can revert on-chain (#1490), and its trades record a side differently.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice import cash, stress, tails
from open_familyoffice.costs import VENUES, Fee
from open_familyoffice.evaluation import Check, Estimate, Evaluation
from open_familyoffice.event_contracts import NO as NO
from open_familyoffice.event_contracts import YES as YES
from open_familyoffice.event_contracts import Contract as Contract
from open_familyoffice.event_contracts import Order as Order
from open_familyoffice.event_contracts import StepFn as StepFn
from open_familyoffice.event_contracts import Trade as Trade
from open_familyoffice.event_contracts import is_contracts as is_contracts
from open_familyoffice.event_contracts import load as load
from open_familyoffice.event_contracts import series_of as series_of
from open_familyoffice.event_contracts import step_for as step_for
from open_familyoffice.harness import CAPITAL, Family, FamilyOf
from open_familyoffice.harness_checks import averages
from open_familyoffice.schedule import HOURLY
from open_familyoffice.units import Strategy
from open_familyoffice.verdict import Case, judge

FEE_VENUE = "kalshi"  # the key of Kalshi's fees in costs.VENUES
FILL_WINDOW = timedelta(days=1)  # how long after a daily decision an order can still fill
DAY = timedelta(days=1)  # the replay's period: its returns are daily
STEPS = {HOURLY: timedelta(hours=1)}  # a horizon's time between decisions, where under a day


@dataclass(frozen=True)
class Fill:
    """What an order bought.

    Attributes:
        quantity: The contracts bought.
        cost: The money paid, with the fees.
        fees: The fees in it.
    """

    quantity: float
    cost: float
    fees: float


@dataclass(frozen=True)
class Replay:
    """The outputs of a causal contract replay.

    Attributes:
        times: The end of each period, ISO 8601.
        returns: The bankroll's return in each period.
        bills: The bill return of each period, or empty when no rate is known.
        bill_gaps: The periods with no known rate, from :func:`cash.gaps`.
        exposures: The marked value of the open positions over the bankroll, each period.
        fees: The fees paid, in currency.
        orders: The orders that the strategy gave.
        filled: The orders that bought at least one contract.
        staked: The money paid for contracts, with fees.
        position_returns: Each settled position's return on its cost.
        oracle_caught: True when no contract given to the strategy held a later trade or a
            payout.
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


def fill(
    contract: Contract,
    side: str,
    after: datetime,
    budget: float,
    fee: Fee,
    limit: float | None = None,
    window: timedelta = FILL_WINDOW,
) -> Fill:
    """Buy one side of a contract as a taker or as a maker, at the trades after a decision.

    Only trades after ``after``, within ``window`` and before the close, can fill.
    With no ``limit``, the order is a taker's. Each trade in which a taker bought the same side
    fills at its price, up to its size, and pays the taker fee. With a ``limit``, the order is
    a maker's. Each trade in which a taker bought the other side can fill it. The trade's
    price for this side must be strictly below the limit. It fills at the limit, up to the
    trade's size, and pays the maker fee. The fills stop when the budget can't buy one more
    contract. Each fill pays the fee as one order.

    Args:
        contract: The contract, with its trades.
        side: :data:`YES` or :data:`NO`.
        after: The time of the decision.
        budget: The money to spend before fees.
        fee: The venue's fee.
        limit: None for a taker, or the maker's price of one contract of ``side``.
        window: How long after ``after`` a trade can still fill the order.

    Returns:
        What it bought. Nothing is bought when no trade fits.
    """
    maker = limit is not None
    quantity = cost = fees = 0.0
    end = min(after + window, contract.closes)
    for t in contract.trades:
        # A taker order matches a taker of the same side; a maker order, of the other side.
        if t.time <= after or t.yes_taker == ((side == YES) == maker):
            continue
        if t.time >= end:
            break
        price = t.side_price(side)
        if limit is not None:
            if price >= limit:
                continue
            price = limit
        if price <= 0:
            continue
        take = min(t.size, math.floor((budget - (cost - fees)) / price))
        if take <= 0:
            break
        charge = fee(price, take, maker)
        quantity, cost, fees = quantity + take, cost + price * take + charge, fees + charge
    return Fill(quantity, cost, fees)


def _leaks(visible: Sequence[Contract], at: datetime) -> bool:
    """Whether a contract given to the strategy holds a payout or a trade after ``at``.

    Args:
        visible: The contracts given to the strategy.
        at: The time of the decision.

    Returns:
        True when the feed leaked the future.
    """
    # The trades are in time order, so the last one is the latest.
    return any(c.payout is not None or (c.trades and c.trades[-1].time > at) for c in visible)


@dataclass
class _Position:
    """An open position: the contract, the side, the contracts held and their cost."""

    contract: Contract
    side: str
    quantity: float
    cost: float

    def mark(self, at: datetime) -> float:
        """The position's value at its side's last traded price, or its cost with no trade.

        Args:
            at: The time.

        Returns:
            The value in currency.
        """
        last = self.contract.last(at)
        return self.quantity * last.side_price(self.side) if last else self.cost

    def paid(self) -> float:
        """What the position pays at settlement.

        Returns:
            The payout in currency.
        """
        payout = self.contract.payout or 0.0
        return self.quantity * (payout if self.side == YES else 1.0 - payout)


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
    fee: Fee = VENUES[FEE_VENUE].fee,
    feed: Callable[[Contract, datetime], Contract] = Contract.known,
    every: timedelta = DAY,
) -> Replay:
    """Replay a contract strategy day by day into the bankroll's daily returns.

    Each day, the strategy decides at 00:00 UTC and at each ``every`` after it. Each order can
    fill for ``every`` after its decision. A payout made during a day is paid at the next
    00:00 UTC, so an hourly order can't spend it before then.

    Args:
        contracts: The contracts, from :func:`load`.
        step: The strategy: ``(time, open contracts, params, state) -> (orders, state)``.
        params: The strategy's parameters.
        at: The end of the run.
        bill_records: The bill rate's stored lines, for idle cash, or none.
        capital: The starting bankroll.
        fee: The venue's fee on each fill.
        feed: What the strategy is given of a contract at a time. The tests plant an oracle
            through it.
        every: The time between decisions: :data:`DAY`, or less for an hourly strategy.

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
    state: Any = None
    money, equity, caught = capital, capital, True
    held: dict[str, _Position] = {}
    bought: set[str] = set()
    times, returns, bills, exposures, settled_returns = [], [], [], [], []
    fees = staked = 0.0
    orders = filled = 0
    for i, t in enumerate(days):
        if i:
            bill = bill_by.get(t, 0.0)
            money += money * bill
            for market in [m for m, p in held.items() if p.contract.settled is not None
                           and p.contract.settled <= t]:  # fmt: skip
                p = held.pop(market)
                money += p.paid()
                settled_returns.append(p.paid() / p.cost - 1.0)
            marked = sum(p.mark(t) for p in held.values())
            now = money + marked
            times.append(t.isoformat())
            returns.append(now / equity - 1.0 if equity > 0 else 0.0)
            bills.append(bill)
            exposures.append(marked / now if now > 0 else 0.0)
            equity = now
        for when in _times(t, every, at):
            visible = [feed(c, when) for c in contracts if c.opened <= when < c.closes]
            caught = caught and not _leaks(visible, when)
            chosen, state = step(when, visible, params, state)
            for order in chosen:
                orders += 1
                contract = by_id.get(order.market)
                if contract is None or order.market in bought or order.side not in (YES, NO):
                    continue
                budget = min(order.stake * equity, money)
                got = fill(contract, order.side, when, budget, fee, order.limit, every)
                if got.quantity <= 0:
                    continue
                bought.add(order.market)
                held[order.market] = _Position(contract, order.side, got.quantity, got.cost)
                money -= got.cost
                fees, staked, filled = fees + got.fees, staked + got.cost, filled + 1
    return Replay(
        tuple(times), tuple(returns), tuple(bills) if bill_by else (),
        cash.gaps(bill_by, days[1:]), tuple(exposures), fees, orders, filled, staked,
        tuple(settled_returns), caught,
    )  # fmt: skip


def _reports(rep: Replay, capital: float) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """The contract replay's own metrics and checks, beside the verdict's.

    Args:
        rep: The replay.
        capital: The starting bankroll.

    Returns:
        ``(metrics, checks)``.
    """
    metrics = {
        "costs": Estimate(rep.fees / capital),
        "mean gross exposure": Estimate(statistics.fmean(rep.exposures)),
        "time in market": Estimate(sum(e > 0 for e in rep.exposures) / len(rep.exposures)),
        "sharpe, excess": cash.excess_sharpe(rep.returns, rep.bills),
        "contracts bought": Estimate(float(rep.filled)),
        **averages(rep.returns),
    }
    if rep.position_returns:
        metrics["return on stake"] = Estimate(statistics.fmean(rep.position_returns))
    tail_m, tail_c = tails.report(rep.returns)
    fills = Check(
        "contract fills",
        True,
        f"{rep.filled} of {rep.orders} orders filled at later taker trades; fees "
        f"{rep.fees / capital:.2%} of starting capital",
    )
    checks = (cash.check(rep.bills, rep.bill_gaps), fills, stress.coverage(rep.times), *tail_c)
    return {**metrics, **tail_m}, checks


def evaluate(
    strategy: Strategy,
    contracts: Sequence[Contract],
    step: StepFn,
    at: datetime,
    *,
    bill_records: Sequence[dict[str, Any]] = (),
    capital: float = CAPITAL,
    seed: int = 0,
    family: Family | FamilyOf | None = None,
    feed: Callable[[Contract, datetime], Contract] = Contract.known,
) -> Evaluation:
    """Replay a contract strategy and judge it against cash.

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

    Returns:
        The :class:`Evaluation`, with its verdict, checks and daily series.
    """
    rep = replay(
        contracts,
        step,
        strategy.parameters,
        at,
        bill_records,
        capital,
        feed=feed,
        every=step_of(strategy.horizon),
    )
    bench = rep.bills if rep.bills else (0.0,) * len(rep.returns)
    # bench has one row per return, so a mutant of strict is equivalent.
    pairs = zip(rep.returns, bench, strict=True)  # pragma: no mutate
    excess = statistics.fmean(r - b for r, b in pairs)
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
    )  # fmt: skip
    base = judge(case)
    series = tuple((rep.times[k], rep.returns[k], bench[k]) for k in range(len(rep.returns)))
    extra_m, extra_c = _reports(rep, capital)
    return replace(base, metrics={**base.metrics, **extra_m}, checks=base.checks + extra_c,
                   series=series, bills=rep.bills)  # fmt: skip
