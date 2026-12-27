"""A causal replay of a rule that buys shares in paintings and waits for their sale (#1710).

A painting has no market price. Its shares have an offering price. The company that
sells them states an estimate of their value about once a quarter. They get one payment, when
the painting is sold. So a rule
here chooses which offerings to buy, and then holds each one until its sale. It never sells
earlier: the company's bulletin board matches no orders, and may refuse holders outside the US.
The replay goes day by day, at 00:00 UTC:

- **Buy.** An offering is seen from the filing time of its circular. The rule gets the painting
  as it was known then, with no value and no sale. It gives the share of the starting bankroll
  to put in. The replay pays the offering price. An order that the cash can't pay in full is
  not made.
- **Hold.** The position is worth what :data:`MARKS` says: its cost, the company's last
  estimate, or that estimate less a haircut. The money stays locked up.
- **Receive.** At the first report of the payment for each share, the position becomes cash. The
  payment is after the yearly fee and the share of the profit, as the company states it, so the
  replay charges neither again.

Idle cash earns the bill rate. An unsold painting stays in the result at its mark. So the replay
keeps the losers that a list of sales leaves out.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice.art import filing_text as fields
from open_familyoffice.bootstrap_blocks.harness_gap import cash_gap_test
from open_familyoffice.costs import cash
from open_familyoffice.costs.matching import PREDICTION, Payoff
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness import CAPITAL
from open_familyoffice.evaluation.harness_checks import after_tax_cash
from open_familyoffice.evaluation.verdict import Case, judge
from open_familyoffice.store.store import Bar

DAY = timedelta(days=1)
COST, STATED, HAIRCUT = "cost", "stated", "haircut"
MARKS = (COST, STATED, HAIRCUT)  # how an unsold painting is valued
CUT = 0.2  # the part of the stated value that HAIRCUT takes off


@dataclass(frozen=True)
class Painting:
    """One painting's shares, from the offering to the sale.

    Attributes:
        id: Its ticker's id, such as MW-013.
        offered: When its terms were first public.
        price: The offering price of a share.
        raised: The most that the offering can raise.
        cost: What the company pays for the painting, or None when no circular says.
        values: Each stated value of a share, with the time of its report, oldest first.
        sold: The time of the first report of the payment, or None.
        paid: The payment for each share, or None.
        stated_return: The yearly return that the company reports for the sale, or None.
    """

    id: str
    offered: datetime
    price: float
    raised: float
    cost: float | None = None
    values: tuple[tuple[datetime, float], ...] = ()
    sold: datetime | None = None
    paid: float | None = None
    stated_return: float | None = None

    def known(self, at: datetime) -> Painting:
        """The painting as it was known at a time.

        Args:
            at: The time.

        Returns:
            The painting, with only the values and the sale that were public by then.
        """
        seen = tuple(v for v in self.values if v[0] <= at)
        if self.sold is not None and self.sold <= at:
            return replace(self, values=seen)
        return replace(self, values=seen, sold=None, paid=None, stated_return=None)

    def mark(self, at: datetime, how: str) -> float:
        """What a share is worth in the replay's books.

        Args:
            at: The time.
            how: One of :data:`MARKS`.

        Returns:
            The value of a share. It is the offering price until the first stated value.
        """
        seen = [v for when, v in self.values if when <= at]
        if how == COST or not seen:
            return self.price
        return seen[-1] * (1 - CUT if how == HAIRCUT else 1.0)


# The painting as known at the time gives the share of the starting bankroll to put in.
Choose = Callable[[datetime, Painting], float]


@dataclass(frozen=True)
class Replay:
    """The outputs of a replay.

    Attributes:
        times: The end of each day, ISO 8601.
        returns: The bankroll's return on each day.
        bills: The bill return of each day, or empty when no rate is known.
        exposures: The share of the bankroll that is in paintings, at the start of each day.
        payoffs: The gain or the loss of each sale, in currency.
        bought: The number of paintings bought.
        missed: The orders that the cash could not pay.
        caught: True when no painting given to the rule held a later value or a sale.
    """

    times: tuple[str, ...]
    returns: tuple[float, ...]
    bills: tuple[float, ...]
    exposures: tuple[float, ...]
    payoffs: tuple[Payoff, ...]
    bought: int
    missed: int
    caught: bool


def painting(name: str, bars: Sequence[Bar]) -> Painting | None:
    """A painting from its ticker's bars.

    Args:
        name: The ticker's id.
        bars: The bars of all its sources, in time order.

    Returns:
        The painting, or None when no circular states its terms. An offering can be replaced
        before it is sold, under the same number. So the terms are the last ones before the
        first stated value, from the time when they were first public.
    """
    values = tuple((datetime.fromisoformat(b.time), b.values[fields.NAV]) for b in bars
                   if fields.NAV in b.values)  # fmt: skip
    offers = [b for b in bars if fields.PRICE in b.values]
    if not offers:
        return None
    early = [b for b in offers if not values or datetime.fromisoformat(b.time) < values[0][0]]
    terms = (early or offers)[-1].values
    first = next(b for b in offers if b.values == terms)
    paid = next((b for b in bars if fields.PAID in b.values), None)
    stated = next((b.values[fields.RETURN] for b in bars if fields.RETURN in b.values), None)
    return Painting(
        name, datetime.fromisoformat(first.time), terms[fields.PRICE], terms[fields.RAISED],
        terms.get(fields.COST), values,
        None if paid is None else datetime.fromisoformat(paid.time),
        None if paid is None else paid.values[fields.PAID], stated,
    )  # fmt: skip


def _later(seen: Painting, at: datetime) -> bool:
    """Whether a painting given to the rule holds something from after a time.

    Args:
        seen: The painting that the rule was given.
        at: The time.

    Returns:
        True when it holds a later value or a later sale.
    """
    return (seen.sold is not None and seen.sold > at) or any(t > at for t, _ in seen.values)


def _settle(held: dict[str, tuple[Painting, float]], day: datetime, gains: list[Payoff]) -> float:
    """Take each painting whose payment is public out of the positions.

    Args:
        held: Each painting held, and the number of its shares. It loses the paid ones.
        day: The end of the day.
        gains: The gain or the loss of each sale so far. It gets the new ones.

    Returns:
        The cash that comes in.
    """
    cash_in = 0.0
    for key, (p, shares) in list(held.items()):
        if p.sold is not None and p.paid is not None and p.sold <= day:
            del held[key]
            cash_in += shares * p.paid
            gains.append(Payoff(day.date(), shares * (p.paid - p.price), PREDICTION))
    return cash_in


def replay(
    paintings: Sequence[Painting], choose: Choose, at: datetime,
    bill_records: Sequence[Mapping[str, Any]] = (), capital: float = CAPITAL, *,
    how: str = STATED, feed: Callable[[Painting, datetime], Painting] = Painting.known,
) -> Replay:  # fmt: skip
    """Replay a rule over the offerings into the bankroll's daily returns.

    Args:
        paintings: The paintings.
        choose: The rule.
        at: The end of the run.
        bill_records: The bill rate's stored lines, for idle cash, or none.
        capital: The starting bankroll.
        how: How an unsold painting is valued: one of :data:`MARKS`.
        feed: What the rule is given of a painting at a time. The tests plant an oracle here.

    Returns:
        The :class:`Replay`.

    Raises:
        ValueError: ``how`` is not one of :data:`MARKS`, or the run has fewer than 2 days.
    """
    if how not in MARKS:
        raise ValueError(f"{how!r} is not one of {', '.join(MARKS)}")
    queue = sorted((p for p in paintings if p.offered <= at), key=lambda p: (p.offered, p.id))
    start = (queue[0].offered if queue else at).astimezone(UTC)
    first = datetime(start.year, start.month, start.day, tzinfo=UTC) + DAY
    days = [first + n * DAY for n in range(max((at - first) // DAY + 1, 0))]
    if len(days) < 3:
        raise ValueError(f"{len(days)} day(s): a replay needs at least 2 periods")
    earned = cash.bill_returns([dict(r) for r in bill_records], days)
    money, equity, caught = capital, capital, True
    held: dict[str, tuple[Painting, float]] = {}  # each painting, and the number of shares
    returns, bills, exposures, payoffs = list[float](), [], [], list[Payoff]()
    bought = missed = 0
    for n, day in enumerate(days):
        if n:
            bill = earned.get(day, 0.0)
            exposures.append(1 - money / equity)
            money *= 1 + bill
            money += _settle(held, day, payoffs)
            now = money + sum(shares * p.mark(day, how) for p, shares in held.values())
            returns.append(now / equity - 1)
            bills.append(bill)
            equity = now
        while queue and queue[0].offered <= day:
            p = queue.pop(0)
            seen = feed(p, day)
            caught = caught and not _later(seen, day)
            stake = choose(day, seen) * capital
            if stake > money:
                missed += 1
            elif stake > 0:
                held[p.id] = (p, stake / p.price)
                money -= stake
                bought += 1
    return Replay(
        tuple(d.isoformat() for d in days[1:]), tuple(returns), tuple(bills) if earned else (),
        tuple(exposures), tuple(payoffs), bought, missed, caught,
    )  # fmt: skip


def evaluate(unit: str, rep: Replay, at: datetime, capital: float = CAPITAL,
             regime: str = "uk", seed: int = 0) -> Evaluation:  # fmt: skip
    """Judge a replay against cash, after costs and tax, as the harness judges a strategy.

    A gain on a sale is taxed as a chargeable gain. The stated value of a painting comes
    from an appraisal and changes about four times a year. So the daily returns are far smoother
    than the price that a buyer would pay. The Sharpe ratio, and each check that reads it, is
    then too high (Geltner, 1991).

    Args:
        unit: The rule's name.
        rep: The replay.
        at: The time of the evaluation.
        capital: The starting bankroll.
        regime: The tax regime's code.
        seed: The bootstrap's random seed.

    Returns:
        The evaluation, with its verdict, checks and metrics.
    """
    bench = rep.bills if rep.bills else (0.0,) * len(rep.returns)
    excess, gap = after_tax_cash(rep.times, rep.returns, rep.bills, rep.payoffs, regime, capital)
    size = min(5, len(rep.returns) - 1)
    return judge(Case(
        "strategies", unit, at.isoformat(), rep.times[0], rep.times[-1], [list(rep.returns)], 0,
        0.0, bench, excess, rep.caught, seed=seed, lags=size, block=size,
        exposure=statistics.fmean(rep.exposures), cash_benchmark=True, bills=rep.bills,
        sharpe_gap=gap, bets=rep.bought, times=rep.times,
        gap_test=cash_gap_test(rep.times, rep.returns, rep.bills, rep.payoffs, regime, capital,
                               seed),
    ))  # fmt: skip
