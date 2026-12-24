"""The measures of the paper on ``kalshi-cpi-nowcast-value`` (#2845).

``scripts/cpi_nowcast_value_study.py`` runs the contract replays and gives their positions to
these functions. Each function here reads only its arguments, so the tests can check it
without the local store.

The rule decides at 00:00 UTC, and the replay fills its order at the taker trades of the next
day. Some of those trades are after the CPI release at 8:30 a.m. Eastern time, when the price
can jump. :func:`until_release` and :func:`without_hour` give two fills that refuse them.
"""

from __future__ import annotations

import bisect
import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import Any

from taker_flow_fade_measures import at_least, group

from open_familyoffice.betting.contract_fills import FILL_WINDOW
from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_gap import ERROR, chance
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_momentum import NOWCAST, nowcast
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold

HOUR = timedelta(hours=1)
CHANCE_BANDS = ((0.25, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.0))  # side's chance
DAY_BANDS = ((0, 7), (7, 14), (14, 21), (21, 31))  # whole days from decision to the release
BEST = (1, 5)  # the counts of best positions that the concentration groups leave out


@dataclass(frozen=True)
class Decision:
    """What the rule read when it ordered one side of one market.

    Attributes:
        nowcast: The nowcast of the market's month, in percent.
        level: The market's threshold, in percent.
        chance: The nowcast's chance that the side bought pays.
    """

    nowcast: float
    level: float
    chance: float


@dataclass
class Noter:
    """The rule's ``step``, wrapped to keep what it read for each order.

    Attributes:
        step: The rule's ``step``.
        notes: Each order's :class:`Decision`, by (market, side, time of the decision).
    """

    step: Callable[..., Any]
    notes: dict[tuple[str, str, datetime], Decision] = field(default_factory=dict)

    def __call__(self, at: datetime, open_: Sequence[Contract], params: Mapping[str, Any],
                 state: Any = None) -> tuple[list[Any], Any]:  # fmt: skip
        """Run the rule, and note the nowcast and the chance of each order.

        Args:
            at: The time of the decision.
            open_: The open contracts.
            params: The rule's parameters, with the nowcast's bars as known at ``at``.
            state: The rule's state.

        Returns:
            The rule's ``(orders, state)``, unchanged.
        """
        orders, state = self.step(at, open_, params, state)
        bars = params.get(SIGNALS, {}).get(NOWCAST, [])
        error = float(params.get("error", ERROR))
        for o in orders:
            month, level = reference_month(o.market), threshold(o.market)
            forecast = nowcast(bars, month, at) if month is not None else None
            if forecast is None or level is None:
                continue
            yes = chance(forecast, level, error)
            self.notes[(o.market, o.side, at)] = Decision(
                forecast, level, yes if o.side == YES else 1.0 - yes
            )
        return orders, state


@dataclass(frozen=True)
class Position:
    """One position of a replay, with what the rule read at its decision.

    Attributes:
        market: The market's id.
        side: The side bought.
        decided: The time of the decision.
        quantity: The contracts bought.
        cost: Their cost, with the fees.
        fees: The fees in it.
        payout: What one contract of the side paid, or None when it isn't settled by the end.
        chance: The nowcast's chance that the side pays, or None when no note was found.
        last: The side's last traded price at the decision.
        budget: The money that the order could spend, before fees.
        filled: The time of the last fill, or None when the fill gave none.
        release: The first CPI release after the decision, or None when none is known.
    """

    market: str
    side: str
    decided: datetime
    quantity: float
    cost: float
    fees: float
    payout: float | None
    chance: float | None
    last: float
    budget: float
    filled: datetime | None
    release: datetime | None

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

    @property
    def days(self) -> int | None:
        """The whole days from the decision to the release, or None with no release."""
        return None if self.release is None else (self.release - self.decided).days

    @property
    def after_release(self) -> bool:
        """True when the last fill is at or after the release."""
        return None not in (self.filled, self.release) and self.filled >= self.release


def next_release(releases: Sequence[datetime], after: datetime) -> datetime | None:
    """The first release strictly after a time.

    Args:
        releases: The release times, in order.
        after: The time.

    Returns:
        The release, or None when none is after ``after``.
    """
    i = bisect.bisect_right(releases, after)
    return releases[i] if i < len(releases) else None


@dataclass
class Recorder:
    """The replay's ``fill``, wrapped to keep each order that bought a contract.

    Attributes:
        fill: The fill to call: the replay's own, or one of this module's.
        notes: The :class:`Noter`'s notes.
        releases: The CPI release times, in order.
        found: The positions, in the order of their fills.
    """

    fill: Callable[..., Any]
    notes: Mapping[tuple[str, str, datetime], Decision]
    releases: Sequence[datetime]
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
            note = self.notes.get((contract.market, side, after))
            known = contract.known(after)
            paid = None
            if contract.payout is not None:
                paid = contract.payout if side == YES else 1.0 - contract.payout
            self.found.append(Position(
                contract.market, side, after, got.quantity, got.cost, got.fees, paid,
                None if note is None else note.chance, known.trades[-1].side_price(side),
                budget, got.last, next_release(self.releases, after),
            ))  # fmt: skip
        return got


def until_release(fill: Callable[..., Any], releases: Sequence[datetime]) -> Callable[..., Any]:
    """A fill that cancels what is left of an order at the next CPI release.

    Args:
        fill: The replay's ``fill``.
        releases: The release times, in order.

    Returns:
        A ``fill`` whose window ends at the first release after the decision.
    """

    def cut(contract: Contract, side: str, after: datetime, budget: float, fee: Any,
            limit: float | None = None, window: timedelta = FILL_WINDOW,
            **kwargs: Any) -> Any:  # fmt: skip
        """Fill as the replay does, up to the next release.

        Args:
            contract: The contract.
            side: The side.
            after: The time of the decision.
            budget: The money to spend before fees.
            fee: The venue's fee.
            limit: The maker's limit, or None for a taker.
            window: The replay's window.
            **kwargs: The replay's other keywords.

        Returns:
            The fill.
        """
        release = next_release(releases, after)
        if release is not None:
            window = min(window, release - after)
        return fill(contract, side, after, budget, fee, limit, window, **kwargs)

    return cut


def without_hour(fill: Callable[..., Any], releases: Sequence[datetime]) -> Callable[..., Any]:
    """A fill that can't fill at a trade in the hour that starts at a CPI release.

    Args:
        fill: The replay's ``fill``.
        releases: The release times, in order.

    Returns:
        A ``fill`` that skips the trades from each release to an hour after it.
    """

    def skip(contract: Contract, side: str, after: datetime, budget: float, *args: Any,
             **kwargs: Any) -> Any:  # fmt: skip
        """Fill as the replay does, at the trades outside the release hours.

        Args:
            contract: The contract.
            side: The side.
            after: The time of the decision.
            budget: The money to spend before fees.
            *args: The replay's other arguments.
            **kwargs: Its keywords.

        Returns:
            The fill.
        """
        kept = tuple(t for t in contract.trades if not in_hour(t.time, releases))
        return fill(replace(contract, trades=kept), side, after, budget, *args, **kwargs)

    return skip


def in_hour(time: datetime, releases: Sequence[datetime]) -> bool:
    """Whether a time is in the hour that starts at a release.

    Args:
        time: The time.
        releases: The release times, in order.

    Returns:
        True when a release is at or before ``time``, less than an hour before it.
    """
    i = bisect.bisect_right(releases, time)
    return i > 0 and time - releases[i - 1] < HOUR


def calibration(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """The nowcast's chance against the share that won, by band of the chance.

    Args:
        positions: The settled positions that have a chance.

    Returns:
        One line a band: the count, the mean chance, the share that won and the mean price.
    """
    out = []
    for low, high in CHANCE_BANDS:
        s = [p for p in positions if p.chance is not None and low <= p.chance < high]
        if s:
            out.append({
                "experiment": "calibration", "low": low, "high": high, "count": len(s),
                "chance": statistics.fmean(p.chance for p in s),
                "won_share": sum(p.payout == 1.0 for p in s) / len(s),
                "price": statistics.fmean(p.price for p in s),
            })  # fmt: skip
    return out


def described(name: str, positions: Sequence[Position]) -> dict[str, Any]:
    """The line of one group, with its mean chance and its profit.

    Args:
        name: The group's name.
        positions: Its settled positions.

    Returns:
        :func:`taker_flow_fade_measures.group`'s line, with the mean chance, the money paid
        and the profit.
    """
    line = group(name, positions)
    if positions:
        chances = [p.chance for p in positions if p.chance is not None]
        line.update({
            "chance": statistics.fmean(chances) if chances else None,
            "paid": sum(p.cost for p in positions),
            "profit": sum(p.profit or 0.0 for p in positions),
        })  # fmt: skip
    return line


def groups(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """The groups of the settled positions that the paper's tables report.

    Args:
        positions: The positions.

    Returns:
        One line a group.
    """
    # Only settled positions have a profit, so every group reads these.
    s = [p for p in positions if p.payout is not None]
    out = [
        described("all", s),
        described("bought yes", [p for p in s if p.side == YES]),
        described("bought no", [p for p in s if p.side != YES]),
        described("filled before the release", [p for p in s if not p.after_release]),
        described("filled at or after the release", [p for p in s if p.after_release]),
    ]
    for low, high in DAY_BANDS:
        out.append(
            described(
                f"days {low}-{high - 1}",
                [p for p in s if p.days is not None and low <= p.days < high],
            )
        )
    for year in sorted({p.decided.year for p in s}):
        out.append(described(f"year {year}", [p for p in s if p.decided.year == year]))
    # The concentration groups leave out the positions that made the most.
    best = sorted(s, key=lambda p: p.profit or 0.0, reverse=True)
    out += [described(f"without the {n} best", best[n:]) for n in BEST]
    return out


def at_most(wins: int, chances: Sequence[float]) -> float:
    """The chance of at most ``wins`` wins in independent bets with the given chances.

    Args:
        wins: The wins seen.
        chances: Each bet's chance to win.

    Returns:
        The one-sided p-value against chances that are too high.
    """
    return 1.0 - at_least(wins + 1, chances)


def wins_line(positions: Sequence[Position]) -> dict[str, Any]:
    """The wins of the settled positions against their prices and against their chances.

    Args:
        positions: The settled positions that have a chance.

    Returns:
        The line: the wins, the wins that the prices and the chances imply, and the one-sided
        p-values of the two tests.
    """
    won = sum(p.payout == 1.0 for p in positions)
    chances = [p.chance for p in positions if p.chance is not None]
    return {
        "experiment": "wins", "won": won, "count": len(positions),
        "expected_price": sum(p.price for p in positions),
        "expected_cost": sum(p.unit_cost for p in positions),
        "expected_chance": sum(chances),
        "p_value_price": at_least(won, [p.price for p in positions]),
        "p_value_cost": at_least(won, [p.unit_cost for p in positions]),
        "p_value_chance": at_most(won, chances),
    }  # fmt: skip


def releases_line(positions: Sequence[Position]) -> dict[str, Any]:
    """The profit of each CPI release, summed over its settled positions.

    Args:
        positions: The settled positions.

    Returns:
        The line: the releases, those that made money, the mean profit and its standard error.
    """
    by: dict[datetime | None, float] = {}
    for p in positions:
        by[p.release] = by.get(p.release, 0.0) + (p.profit or 0.0)
    profits = list(by.values())
    sd = statistics.stdev(profits) if len(profits) > 1 else 0.0
    return {"experiment": "releases", "count": len(profits),
            "made_money": sum(v > 0 for v in profits), "mean": statistics.fmean(profits),
            "se": sd / len(profits) ** 0.5}  # fmt: skip


def position_rows(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """Each position as a row of the results.

    Args:
        positions: The positions.

    Returns:
        The rows, in the order of their decisions.
    """
    return [{
        "decided": p.decided.isoformat(), "market": p.market, "side": p.side,
        "chance": p.chance, "last": p.last, "price": p.price, "unit_cost": p.unit_cost,
        "payout": p.payout, "ret": p.ret, "profit": p.profit, "cost": p.cost,
        "days": p.days, "after_release": p.after_release,
    } for p in sorted(positions, key=lambda p: (p.decided, p.market))]  # fmt: skip


def sharpe_se(sharpe: float, periods: int, per_year: float) -> float:
    """Lo's (2002) standard error of a yearly Sharpe ratio, for independent returns.

    Args:
        sharpe: The yearly Sharpe ratio.
        periods: The periods of the sample.
        per_year: The periods a year.

    Returns:
        The standard error, in the same yearly units.
    """
    period = sharpe / math.sqrt(per_year)
    return math.sqrt((1.0 + period**2 / 2.0) / periods) * math.sqrt(per_year)
