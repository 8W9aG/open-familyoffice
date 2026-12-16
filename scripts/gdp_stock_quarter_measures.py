"""The measures of the paper on ``kalshi-gdp-stock-quarter`` (#3170).

``scripts/gdp_stock_quarter_study.py`` runs the contract replays and gives their positions to
these functions. Each function here reads only its arguments, so the tests can check it
without the local store.

The rule buys one side of each Kalshi GDP market after the S&P 500 fund moved 5% in the
quarter that the market resolves on. All of a quarter's markets settle on one print of the
BEA's advance estimate, so the positions of one quarter are not independent. These functions
report each measure by position and by quarter.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from taker_flow_fade_measures import at_least, group

from open_familyoffice.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.kalshi_gdp_stock_quarter import (
    SIGNAL,
    next_quarter,
    quarter_move,
)
from open_familyoffice.strategies.kalshi_gdp_nowcast import quarter_of

PRICE_BANDS = ((0.15, 0.35), (0.35, 0.5), (0.5, 0.65), (0.65, 0.86))  # the side's price paid
BEST = (1, 3)  # the counts of best quarters that the concentration groups leave out


@dataclass
class Noter:
    """The rule's ``step``, wrapped to keep the stock move that each order read.

    Attributes:
        step: The rule's ``step``.
        notes: The fund's log change in the market's quarter, by (market, side, decision).
    """

    step: Callable[..., Any]
    notes: dict[tuple[str, str, datetime], float] = field(default_factory=dict)

    def __call__(self, at: datetime, open_: Sequence[Contract], params: Mapping[str, Any],
                 state: Any = None) -> tuple[list[Order], Any]:  # fmt: skip
        """Run the rule, and note the move that each order read.

        Args:
            at: The time of the decision.
            open_: The open contracts.
            params: The rule's parameters, with the fund's bars as known at ``at``.
            state: The rule's state.

        Returns:
            The rule's ``(orders, state)``, unchanged.
        """
        orders, state = self.step(at, open_, params, state)
        bars = params.get(SIGNALS, {}).get(SIGNAL)
        closes = {c.market: c.closes for c in open_}
        for o in orders:
            moved = quarter_move(bars, quarter_of(closes[o.market]))
            if moved is not None:
                self.notes[(o.market, o.side, at)] = moved
        return orders, state


def opposite(step: Callable[..., Any]) -> Callable[..., Any]:
    """The rule with each order on the other side: the study's control.

    The control orders the same markets on the same days, at the same stake. Only the side
    differs, so it pays the other side's price.

    Args:
        step: The rule's ``step``.

    Returns:
        A ``step`` that gives each of the rule's orders with the other side.
    """

    def flipped(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any],
                state: Any = None) -> tuple[list[Order], Any]:  # fmt: skip
        """Run the rule, and flip the side of each order.

        Args:
            at: The time of the decision.
            open_: The open contracts.
            params: The rule's parameters.
            state: The rule's state.

        Returns:
            The rule's orders with the other side, and its state.
        """
        orders, state = step(at, open_, params, state)
        return [Order(o.market, NO if o.side == YES else YES, o.stake)
                for o in orders], state  # fmt: skip

    return flipped


@dataclass(frozen=True)
class Position:
    """One position of a replay, with the move that its order read.

    Attributes:
        market: The market's id.
        side: The side bought.
        decided: The time of the decision.
        closes: When the market closes, at the advance estimate's release.
        quantity: The contracts bought.
        cost: Their cost, with the fees.
        fees: The fees in it.
        payout: What one contract of the side paid, or None when it isn't settled by the end.
        move: The fund's log change in the quarter at the decision, or None with no note.
        last: The side's last traded price at the decision.
        budget: The money that the order could spend, before fees.
    """

    market: str
    side: str
    decided: datetime
    closes: datetime
    quantity: float
    cost: float
    fees: float
    payout: float | None
    move: float | None
    last: float
    budget: float

    @property
    def quarter(self) -> str:
        """The first day of the quarter that the market resolves on."""
        return quarter_of(self.closes)

    @property
    def ended(self) -> bool:
        """True when the quarter had ended at the decision, so its whole move was known."""
        return self.decided.date().isoformat() >= next_quarter(self.quarter)

    @property
    def price(self) -> float:
        """The mean price of one contract, before the fee."""
        return (self.cost - self.fees) / self.quantity

    @property
    def unit_cost(self) -> float:
        """The mean cost of one contract, with the fee."""
        return self.cost / self.quantity

    @property
    def ret(self) -> float | None:
        """The return on the cost at settlement, or None when it isn't settled."""
        return None if self.payout is None else self.quantity * self.payout / self.cost - 1.0

    @property
    def profit(self) -> float | None:
        """The money that the position made at settlement, or None when it isn't settled."""
        return None if self.payout is None else self.quantity * self.payout - self.cost


@dataclass
class Recorder:
    """The replay's ``fill``, wrapped to keep each order that bought a contract.

    Attributes:
        fill: The replay's ``fill``.
        notes: The :class:`Noter`'s notes.
        found: The positions, in the order of their fills.
    """

    fill: Callable[..., Any]
    notes: Mapping[tuple[str, str, datetime], float]
    found: list[Position] = field(default_factory=list)

    def __call__(self, contract: Contract, side: str, after: datetime, budget: float,
                 *args: Any, **kwargs: Any) -> Any:  # fmt: skip
        """Fill the order, and keep the position when it bought.

        Args:
            contract: The contract.
            side: The side.
            after: The time of the decision.
            budget: The money to spend before fees.
            *args: The replay's other arguments to ``fill``.
            **kwargs: Its keywords.

        Returns:
            The fill.
        """
        got = self.fill(contract, side, after, budget, *args, **kwargs)
        if got.quantity > 0:
            paid = None
            if contract.payout is not None:
                paid = contract.payout if side == YES else 1.0 - contract.payout
            self.found.append(Position(
                contract.market, side, after, contract.closes, got.quantity, got.cost,
                got.fees, paid, self.notes.get((contract.market, side, after)),
                contract.known(after).trades[-1].side_price(side), budget,
            ))  # fmt: skip
        return got


def described(name: str, positions: Sequence[Position]) -> dict[str, Any]:
    """The line of one group, with its quarters, the money paid and the profit.

    Args:
        name: The group's name.
        positions: Its settled positions.

    Returns:
        :func:`taker_flow_fade_measures.group`'s line, with the quarters, the money paid and
        the profit.
    """
    line = group(name, positions)
    if positions:
        line.update({"quarters": len({p.quarter for p in positions}),
                     "paid": sum(p.cost for p in positions),
                     "profit": sum(p.profit or 0.0 for p in positions)})  # fmt: skip
    return line


def by_quarter(positions: Sequence[Position]) -> dict[str, list[Position]]:
    """The settled positions of each quarter, in the quarters' order.

    Args:
        positions: The positions.

    Returns:
        The settled positions, by the quarter's first day.
    """
    out: dict[str, list[Position]] = {}
    for p in sorted(positions, key=lambda p: (p.quarter, p.decided, p.market)):
        if p.payout is not None:
            out.setdefault(p.quarter, []).append(p)
    return out


def groups(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """The groups of the settled positions that the paper's tables report.

    Args:
        positions: The positions.

    Returns:
        One line a group.
    """
    quarters = by_quarter(positions)
    s = [p for q in quarters.values() for p in q]
    out = [
        described("all", s),
        described("bought yes", [p for p in s if p.side == YES]),
        described("bought no", [p for p in s if p.side != YES]),
        described("quarter in progress", [p for p in s if not p.ended]),
        described("quarter ended", [p for p in s if p.ended]),
    ]
    for year in sorted({p.quarter[:4] for p in s}):
        out.append(described(f"year {year}", [p for p in s if p.quarter[:4] == year]))
    # The concentration groups leave out the quarters that made the most.
    best = sorted(quarters, key=lambda q: sum(p.profit or 0.0 for p in quarters[q]),
                  reverse=True)  # fmt: skip
    for n in BEST:
        out.append(described(f"without the {n} best quarters",
                             [p for q in best[n:] for p in quarters[q]]))  # fmt: skip
    return out


def quarter_rows(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """One row for each quarter with a settled position, for Table 2 and Figure 2.

    Args:
        positions: The positions.

    Returns:
        The rows: the quarter, its sides, the positions, the wins, the mean price, the money
        paid, the profit and the largest move that an order read.
    """
    rows = []
    for quarter, s in by_quarter(positions).items():
        moves = [p.move for p in s if p.move is not None]
        rows.append({
            "quarter": quarter, "sides": sorted({p.side for p in s}), "count": len(s),
            "won": sum(p.payout == 1.0 for p in s),
            "price": statistics.fmean(p.price for p in s),
            "paid": sum(p.cost for p in s), "profit": sum(p.profit or 0.0 for p in s),
            "move": max(moves, key=abs) if moves else None,
        })  # fmt: skip
    return rows


def quarters_line(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The quarters as the unit of evidence: the mean profit, its error and a sign test.

    Args:
        rows: The rows of :func:`quarter_rows`.

    Returns:
        The line: the quarters, those that made money, the mean profit and its standard
        error, its t-statistic, the one-sided p-value of the sign test, and the share of the
        profit from the best three quarters.
    """
    profits = [r["profit"] for r in rows]
    mean = statistics.fmean(profits)
    se = statistics.stdev(profits) / math.sqrt(len(profits)) if len(profits) > 1 else 0.0
    made = sum(v > 0 for v in profits)
    total = sum(profits)
    top = sum(sorted(profits, reverse=True)[: BEST[-1]])
    return {"experiment": "quarters", "count": len(profits), "made_money": made,
            "mean": mean, "se": se, "t": mean / se if se else None,
            "p_value_sign": at_least(made, [0.5] * len(profits)),
            "total": total, "top_share": top / total if total else None}  # fmt: skip


def calibration(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """The price paid against the share that won, by band of the price.

    Args:
        positions: The settled positions.

    Returns:
        One line a band with a position: the count, the mean price and the share that won.
    """
    out = []
    for low, high in PRICE_BANDS:
        s = [p for p in positions if low <= p.price < high]
        if s:
            out.append({"experiment": "calibration", "low": low, "high": high,
                        "count": len(s), "price": statistics.fmean(p.price for p in s),
                        "won_share": sum(p.payout == 1.0 for p in s) / len(s)})  # fmt: skip
    return out


def wins_line(positions: Sequence[Position]) -> dict[str, Any]:
    """The wins of the settled positions against the wins that their prices imply.

    Args:
        positions: The settled positions.

    Returns:
        The line: the wins, the wins that the prices and the costs imply, and the one-sided
        p-values for independent positions.
    """
    won = sum(p.payout == 1.0 for p in positions)
    return {"experiment": "wins", "won": won, "count": len(positions),
            "expected_price": sum(p.price for p in positions),
            "expected_cost": sum(p.unit_cost for p in positions),
            "p_value_price": at_least(won, [p.price for p in positions]),
            "p_value_cost": at_least(won, [p.unit_cost for p in positions])}  # fmt: skip


def position_rows(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """Each position as a row of the results.

    Args:
        positions: The positions.

    Returns:
        The rows, in the order of their decisions.
    """
    return [{
        "decided": p.decided.isoformat(), "market": p.market, "quarter": p.quarter,
        "ended": p.ended, "side": p.side, "move": p.move, "last": p.last, "price": p.price,
        "unit_cost": p.unit_cost, "payout": p.payout, "ret": p.ret, "profit": p.profit,
        "cost": p.cost,
    } for p in sorted(positions, key=lambda p: (p.decided, p.market))]  # fmt: skip
