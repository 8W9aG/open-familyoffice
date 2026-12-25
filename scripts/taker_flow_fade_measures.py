"""The measures of the paper on ``polymarket-btc-monthly-taker-flow-fade`` (#1982).

``scripts/taker_flow_fade_study.py`` runs the contract replays and gives their positions to
these functions. Each function here reads only its arguments, so the tests can check it
without the local store.
"""

from __future__ import annotations

import math
import random
import re
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, YES, Contract
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import CAPITAL
from open_familyoffice.site.labels import summary
from open_familyoffice.strategies.kalshi.trading import kalshi_taker_flow_fade as rule

HOUR = timedelta(hours=1)
YEAR = 365.25  # days a year, as scripts/backtest.py counts them
SOURCE_END = "2025-05-01"  # the first day after the source's sample, which ends in April 2025
REPS = 10_000  # the draws of the bootstrap and of the nulls
SEED = 0
Z_ALPHA, Z_POWER = 1.6449, 0.8416  # a one-sided test at 5%, with 80% power
SHARPE_YEARS = 6.18  # the paper-trading-length paper's years at a live Sharpe ratio of 1
BANDS = ((0.15, 0.40), (0.40, 0.60), (0.60, 0.85))  # the bands of the price paid
FEE = VENUES["polymarket-economics"].fee  # Polymarket's crypto taker fee
# "Will Bitcoin reach $150,000 in March?", "Will Bitcoin dip to $70k ...", "... hit $1m ...".
_QUESTION = re.compile(r"\b(reach|hit|dip to|drop to|fall to)\s+\$([\d,]*\.?\d+)\s*([km]?)\b",
                       re.IGNORECASE)  # fmt: skip
_DOWN = ("dip to", "drop to", "fall to")


@dataclass(frozen=True)
class Position:
    """One position of a replay, with what was known at its decision.

    Attributes:
        market: The market's condition id.
        side: The side bought.
        decided: The time of the decision.
        quantity: The contracts bought.
        cost: Their cost, with the fees.
        fees: The fees in it.
        payout: What one contract of the side paid, or None when it isn't settled by the end.
        flow: The takers' imbalance over the lookback, from −1 to +1.
        volume: The contracts that the imbalance is read from.
        last: The last traded yes price at the decision.
        budget: The money that the order could spend, before fees.
    """

    market: str
    side: str
    decided: datetime
    quantity: float
    cost: float
    fees: float
    payout: float | None
    flow: float
    volume: float
    last: float
    budget: float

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


@dataclass
class Recorder:
    """The replay's ``fill``, wrapped to keep each order that bought a contract.

    Attributes:
        fill: The replay's own ``fill``.
        params: The strategy's parameters, to read the flow at each decision.
        found: The positions, in the order of their fills.
    """

    fill: Callable[..., Any]
    params: Mapping[str, Any]
    found: list[Position] = field(default_factory=list)

    def __call__(self, contract: Contract, side: str, after: datetime, budget: float,
                 *args: Any, **kwargs: Any) -> Any:  # fmt: skip
        """Fill the order as the replay does, and keep the position when it bought.

        Args:
            contract: The contract.
            side: The side.
            after: The time of the decision.
            budget: The money to spend before fees.
            *args: The replay's other arguments to ``fill``.
            **kwargs: Its keywords.

        Returns:
            The replay's fill.
        """
        got = self.fill(contract, side, after, budget, *args, **kwargs)
        if got.quantity > 0:
            self.found.append(position(contract, side, after, got, budget, self.params))
        return got


def position(contract: Contract, side: str, after: datetime, got: Any, budget: float,
             params: Mapping[str, Any]) -> Position:  # fmt: skip
    """A fill as a :class:`Position`, with the flow that the rule read at the decision.

    Args:
        contract: The contract, with all its trades and its payout.
        side: The side bought.
        after: The time of the decision.
        got: The fill.
        budget: The order's budget.
        params: The strategy's parameters: ``lookback``.

    Returns:
        The position.
    """
    since = after - timedelta(days=float(params.get("lookback", rule.LOOKBACK)))
    known = contract.known(after)
    flow, volume = rule.imbalance([t for t in known.trades if t.time > since])
    paid = None
    if contract.payout is not None:
        paid = contract.payout if side == YES else 1.0 - contract.payout
    last = known.trades[-1].price if known.trades else math.nan
    return Position(contract.market, side, after, got.quantity, got.cost, got.fees, paid, flow,
                    volume, last, budget)  # fmt: skip


def follow(step: Callable[..., Any]) -> Callable[..., Any]:
    """The mirror of a contract rule: the same orders, on the other side.

    Args:
        step: The rule's ``step``.

    Returns:
        A ``step`` that buys the side that the takers bought.
    """

    def mirrored(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any],
                 state: Any = None) -> tuple[list[Any], Any]:  # fmt: skip
        """The rule's orders for one day, each on the other side.

        Args:
            at: The time of the decision.
            open_: The open contracts.
            params: The rule's parameters.
            state: The rule's state.

        Returns:
            ``(orders, state)``.
        """
        orders, state = step(at, open_, params, state)
        return [replace(o, side=NO if o.side == YES else YES) for o in orders], state

    return mirrored


def no_fee(_price: float, _quantity: float, _maker: bool) -> float:
    """No fee, for the run before fees.

    Args:
        _price: The price of one contract.
        _quantity: The contracts.
        _maker: Whether the fill rested on the book.

    Returns:
        0.
    """
    return 0.0


def run_line(name: str, rep: Any, positions: Sequence[Position]) -> dict[str, Any]:
    """The metrics of one replay.

    Args:
        name: The run's name.
        rep: The :class:`event_replay.Replay`.
        positions: Its positions.

    Returns:
        The line: the summary over bills, the fills and the return on each dollar staked.
    """
    start, end = (datetime.fromisoformat(rep.times[k]) for k in (0, -1))
    m = summary(list(rep.returns), (end - start).days / YEAR, list(rep.bills))
    settled = [p for p in positions if p.payout is not None]
    return {
        "experiment": "run", "run": name, "a_year": m["a year"], "sharpe": m["sharpe"],
        "max_dd": -m["max drawdown"], "volatility": m["volatility"], "total": m["total"],
        "orders": rep.orders, "filled": rep.filled, "settled": len(settled),
        "fees": rep.fees / CAPITAL, "staked": rep.staked / CAPITAL,
        "exposure": statistics.fmean(rep.exposures),
        "on_stake": on_stake(settled) if settled else None,
        "won": sum(p.payout == 1.0 for p in settled) / len(settled) if settled else None,
    }  # fmt: skip


def on_stake(positions: Sequence[Position]) -> float:
    """The return on each dollar staked: what the positions paid over what they cost, less 1.

    Args:
        positions: Settled positions.

    Returns:
        The return.
    """
    paid = sum(p.quantity * (p.payout or 0.0) for p in positions)
    return paid / sum(p.cost for p in positions) - 1.0


def group(name: str, positions: Sequence[Position]) -> dict[str, Any]:
    """The line of one group of settled positions.

    Args:
        name: The group's name.
        positions: Its settled positions.

    Returns:
        The count, the mean price and cost of one contract, the share that won, the return on
        each dollar staked, and the wins less the wins that the prices paid imply.
    """
    if not positions:
        return {"experiment": "group", "group": name, "count": 0}
    won = sum(p.payout == 1.0 for p in positions)
    return {
        "experiment": "group", "group": name, "count": len(positions), "won": won,
        "won_share": won / len(positions),
        "price": statistics.fmean(p.price for p in positions),
        "unit_cost": statistics.fmean(p.unit_cost for p in positions),
        "on_stake": on_stake(positions),
        "excess_wins": won - sum(p.price for p in positions),
    }  # fmt: skip


def at_least(wins: int, chances: Sequence[float]) -> float:
    """The chance of at least ``wins`` wins in independent bets with the given chances.

    The distribution of the sum is Poisson binomial, which this builds exactly.

    Args:
        wins: The wins seen.
        chances: Each bet's chance to win.

    Returns:
        The one-sided p-value.
    """
    dist = [1.0]
    for p in chances:
        nxt = [0.0] * (len(dist) + 1)
        for k, d in enumerate(dist):
            nxt[k] += d * (1.0 - p)
            nxt[k + 1] += d * p
        dist = nxt
    return sum(dist[wins:])


def bootstrap(returns: Sequence[float], costs: Sequence[float], reps: int = REPS,
              seed: int = SEED) -> dict[str, float]:  # fmt: skip
    """The bootstrap of the return on each dollar staked, over positions.

    Args:
        returns: Each position's return on its cost.
        costs: Each position's cost, its weight.
        reps: The draws.
        seed: The seed.

    Returns:
        The 5th, 50th and 95th percentiles, and the share of draws at or below 0.
    """
    rng = random.Random(seed)
    n, out = len(returns), []
    for _ in range(reps):
        picks = [rng.randrange(n) for _ in range(n)]
        weight = sum(costs[i] for i in picks)
        out.append(sum(costs[i] * (1 + returns[i]) for i in picks) / weight - 1.0)
    out.sort()
    return {"p05": out[int(0.05 * reps)], "p50": out[reps // 2], "p95": out[int(0.95 * reps)],
            "at_or_below_0": sum(v <= 0 for v in out) / reps}  # fmt: skip


def parse(question: str) -> tuple[str, float] | None:
    """A strike market's direction and strike, from its question.

    Args:
        question: Such as "Will Bitcoin reach $150,000 in March?".

    Returns:
        ("up" or "down", the strike in dollars), or None when the question names no strike.
    """
    m = _QUESTION.search(question)
    if m is None:
        return None
    scale = {"": 1.0, "k": 1e3, "m": 1e6}[m.group(3).lower()]
    direction = "down" if m.group(1).lower() in _DOWN else "up"
    return direction, float(m.group(2).replace(",", "")) * scale


def with_move(side: str, direction: str, move: float) -> bool:
    """Whether the takers' flow followed Bitcoin's move over the lookback.

    The takers bought the side that the rule sells. Yes on an upside strike, and no on a
    downside strike, gain when Bitcoin rises.

    Args:
        side: The side that the rule bought.
        direction: The strike's direction, "up" or "down".
        move: Bitcoin's log change over the lookback.

    Returns:
        True when the takers' side gains from a move of that sign.
    """
    takers = NO if side == YES else YES
    gains_on_rise = (takers == YES) == (direction == "up")
    return gains_on_rise == (move > 0)


def move(closes: Mapping[datetime, float], at: datetime, days: float) -> float | None:
    """Bitcoin's log change over the ``days`` before ``at``, from hourly closes.

    An hourly bar's time is the start of its hour, so the bar that closes at ``at`` starts an
    hour before it.

    Args:
        closes: Each hour's close, by the hour's start.
        at: The time of the decision.
        days: The lookback.

    Returns:
        The log change, or None when an end has no bar.
    """
    end, start = closes.get(at - HOUR), closes.get(at - timedelta(days=days) - HOUR)
    if end is None or start is None:
        return None
    return math.log(end / start)


def position_rows(positions: Sequence[Position], asked: Mapping[str, str],
                  closes: Mapping[datetime, float],
                  lookback: float) -> list[dict[str, Any]]:  # fmt: skip
    """Each position as a row of the results, with its strike and Bitcoin's move.

    Args:
        positions: The positions.
        asked: Each market's question.
        closes: Bitcoin's hourly closes.
        lookback: The lookback in days.

    Returns:
        The rows, in the order of their decisions.
    """
    rows = []
    for p in sorted(positions, key=lambda p: p.decided):
        parsed = parse(asked.get(p.market, "")) or ("", math.nan)
        moved = move(closes, p.decided, lookback)
        spot = closes.get(p.decided - HOUR)
        rows.append({
            "decided": p.decided.date().isoformat(), "market": p.market,
            "question": asked.get(p.market, ""), "direction": parsed[0], "strike": parsed[1],
            "side": p.side, "price": p.price, "unit_cost": p.unit_cost, "payout": p.payout,
            "ret": p.ret, "flow": p.flow, "volume": p.volume, "fill_share": p.cost / p.budget,
            "btc": spot, "move": moved,
            "distance": math.log(parsed[1] / spot) if spot and parsed[0] else None,
            "with_move": (with_move(p.side, parsed[0], moved)
                          if moved is not None and parsed[0] else None),
        })  # fmt: skip
    return rows


def groups(positions: Sequence[Position], rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """The groups of the settled positions that the paper's tables report.

    Args:
        positions: The positions.
        rows: Their rows, from :func:`position_rows`, for the strike and the move.

    Returns:
        One line a group.
    """
    by = {(r["market"]): r for r in rows}
    s = [p for p in positions if p.payout is not None]
    split = datetime.fromisoformat(SOURCE_END).replace(tzinfo=UTC)
    out = [
        group("all", s),
        group("bought no", [p for p in s if p.side == NO]),
        group("bought yes", [p for p in s if p.side == YES]),
        group("upside strike", [p for p in s if by[p.market]["direction"] == "up"]),
        group("downside strike", [p for p in s if by[p.market]["direction"] == "down"]),
        group("before the source's end", [p for p in s if p.decided < split]),
        group("after the source's end", [p for p in s if p.decided >= split]),
        group("flow with Bitcoin's move", [p for p in s if by[p.market]["with_move"] is True]),
        group("flow against Bitcoin's move", [p for p in s if by[p.market]["with_move"] is False]),
    ]
    for low, high in BANDS:
        out.append(group(f"price {low:.2f}-{high:.2f}", [p for p in s if low <= p.price < high]))
    best = sorted(s, key=lambda p: p.ret or 0.0, reverse=True)
    out.append(group("without the 4 best", best[4:]))
    return out


def filled(positions: Sequence[Position]) -> float:
    """The share of the orders' budgets that their fills spent, with the fees.

    Args:
        positions: The positions.

    Returns:
        The money spent over the money that the orders could spend.
    """
    return sum(p.cost for p in positions) / sum(p.budget for p in positions)


def record_line(recorded: Mapping[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, span, metrics and checks.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line.
    """
    return {"experiment": "record", "verdict": recorded["verdict"], "start": recorded["start"],
            "end": recorded["end"], "periods": recorded["periods"],
            "net": recorded["strategy, net"], "bills": recorded["buy and hold"],
            "metrics": recorded["metrics"], "checks": recorded["checks"]}  # fmt: skip


def curve_line(rep: Any) -> dict[str, Any]:
    """The bankroll's and the bills' wealth each day, from 1, for Figure 1.

    Args:
        rep: The replay, with its returns and bills.

    Returns:
        The line.
    """
    wealth, bill, rows = 1.0, 1.0, []
    for t, r, b in zip(rep.times, rep.returns, rep.bills, strict=True):
        wealth, bill = wealth * (1 + r), bill * (1 + b)
        rows.append([t[:10], round(wealth, 6), round(bill, 6)])
    return {"experiment": "curve", "rows": rows}
