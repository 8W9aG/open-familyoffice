"""A causal replay of a rule that buys every token of a kind and sells after some days (#1713).

A day has tens of thousands of launches, so the replay reads cohorts, not tokens. A cohort is
the tokens bought on one day, and what a holding is worth on average at each midnight until its
sale. The replay goes day by day, at 00:00 UTC:

- **Buy.** Each token of the day gets the same stake: a fixed part of the bankroll at the day's
  start. The part is set for :class:`Rule` ``slots`` tokens a day, a number that is fixed before
  the run, over the days that a token is held. So the rule doesn't need to know how many tokens
  the day will have. When the cash can't pay for all of them, every stake is cut.
- **Hold.** A holding is worth what its sale would give at that moment, after the fees.
- **Sell.** The sale is a fixed number of days after the purchase.

Idle cash earns the bill rate. The returns are in the quote coin's terms: its own move against
the dollar is left out.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import pairwise
from typing import Any

from open_familyoffice.bootstrap_blocks.harness_gap import cash_gap_test
from open_familyoffice.costs import cash
from open_familyoffice.costs.matching import PREDICTION, Payoff
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness import CAPITAL
from open_familyoffice.evaluation.harness_checks import after_tax_cash
from open_familyoffice.evaluation.verdict import Case, judge

DAY = timedelta(days=1)


@dataclass(frozen=True)
class Rule:
    """A rule: what it buys and for how long it holds.

    Attributes:
        name: Its name.
        days: The days from a purchase to its sale.
        slots: The purchases a day that the stake is set for.
    """

    name: str
    days: int
    slots: int


@dataclass(frozen=True)
class Cohort:
    """The tokens that a rule buys on one day.

    Attributes:
        day: The midnight at the start of the day.
        count: How many tokens it buys.
        marks: What a holding is worth on average at each midnight after ``day``, as a multiple
            of its cost, for each night that it is held.
        sold: What the sale gives on average, as a multiple of the cost.
    """

    day: datetime
    count: int
    marks: tuple[float, ...]
    sold: float


@dataclass(frozen=True)
class Replay:
    """The outputs of a replay.

    Attributes:
        times: The end of each day, ISO 8601.
        returns: The bankroll's return on each day.
        bills: The bill return of each day, or empty when no rate is known.
        exposures: The part of the bankroll that is in tokens, at the end of each day.
        payoffs: The gain or the loss of each cohort's sale, in currency.
        bought: The number of tokens bought.
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    bills: tuple[float, ...]
    exposures: tuple[float, ...]
    payoffs: tuple[Payoff, ...]
    bought: int


def replay(
    rule: Rule, cohorts: Sequence[Cohort], start: datetime, end: datetime,
    bill_records: Sequence[Mapping[str, Any]] = (), capital: float = CAPITAL,
) -> Replay:  # fmt: skip
    """Replay a rule's cohorts into the bankroll's daily returns.

    Args:
        rule: The rule.
        cohorts: Its cohorts, at most one for each day.
        start: The first midnight.
        end: The last midnight.
        bill_records: The bill rate's stored lines, for idle cash, or none.
        capital: The starting bankroll.

    Returns:
        The :class:`Replay`.

    Raises:
        ValueError: A cohort has a mark for a number of nights other than the rule's, or is not
            sold by ``end``.
    """
    for c in cohorts:
        if len(c.marks) != rule.days:
            raise ValueError(f"{c.day:%Y-%m-%d}: {len(c.marks)} mark(s), not {rule.days}")
        if c.day < start or c.day + (rule.days + 1) * DAY > end:
            raise ValueError(f"{c.day:%Y-%m-%d}: bought or sold outside the replay")
    today = {c.day: c for c in cohorts}
    days = [start + n * DAY for n in range((end - start) // DAY + 1)]
    earned = cash.bill_returns([dict(r) for r in bill_records], days)
    money = equity = capital
    held: list[tuple[Cohort, float]] = []  # each cohort held, and what all of it cost
    returns, bills, exposures, payoffs = list[float](), [], [], list[Payoff]()
    for morning, night in pairwise(days):
        bill, bought = earned.get(night, 0.0), today.get(morning)
        spent = 0.0
        if bought:
            spent = min(equity * bought.count / (rule.slots * rule.days), money)
            held.append((bought, spent))
        money = (money - spent) * (1 + bill)
        worth = 0.0
        for c, cost in list(held):
            nights = (night - c.day) // DAY
            if nights > rule.days:
                held.remove((c, cost))
                money += cost * c.sold
                payoffs.append(Payoff(morning.date(), cost * (c.sold - 1), PREDICTION))
            else:
                worth += cost * c.marks[nights - 1]
        returns.append((money + worth) / equity - 1)
        bills.append(bill)
        equity = money + worth
        exposures.append(worth / equity)
    return Replay(
        tuple(d.isoformat() for d in days[1:]), tuple(returns), tuple(bills) if earned else (),
        tuple(exposures), tuple(payoffs), sum(c.count for c in cohorts),
    )  # fmt: skip


def evaluate(rules: Sequence[Rule], runs: Sequence[Replay], selected: int, at: datetime,
             causal: bool, capital: float = CAPITAL, regime: str = "uk",
             seed: int = 0) -> Evaluation:  # fmt: skip
    """Judge one replay against cash, after costs and tax, as the harness judges a strategy.

    Every rule that was tried is a trial, so the deflated Sharpe ratio counts them all.

    Args:
        rules: The rules that were tried.
        runs: Each one's replay, over the same days.
        selected: Which one to judge.
        at: The time of the evaluation.
        causal: Whether every purchase and sale used reserves from no later than its time.
        capital: The starting bankroll.
        regime: The tax regime's code.
        seed: The bootstrap's random seed.

    Returns:
        The evaluation, with its verdict, checks and metrics.
    """
    run = runs[selected]
    bench = run.bills if run.bills else (0.0,) * len(run.returns)
    excess, gap = after_tax_cash(run.times, run.returns, run.bills, run.payoffs, regime, capital)
    sharpes = [cash.excess_sharpe(r.returns, r.bills).value for r in runs]
    spread = statistics.variance(sharpes) if len(sharpes) > 1 else 0.0
    return judge(Case(
        "strategies", rules[selected].name, at.isoformat(), run.times[0], run.times[-1],
        [list(r.returns) for r in runs], selected, spread if math.isfinite(spread) else 0.0,
        bench, excess, causal, seed=seed, exposure=statistics.fmean(run.exposures),
        cash_benchmark=True, bills=run.bills, sharpe_gap=gap, bets=run.bought, times=run.times,
        gap_test=cash_gap_test(run.times, run.returns, run.bills, run.payoffs, regime, capital,
                               seed),
    ))  # fmt: skip
