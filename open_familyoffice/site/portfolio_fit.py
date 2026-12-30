"""What a strategy adds to the live portfolio, from the recorded series (#4437).

A strategy's verdict reads only its own record. So a strategy with a high Sharpe ratio can add
nothing to the live portfolio, because the portfolio holds a strategy like it already. This
module gives two figures for each strategy, from the records in the repository. No backtest
runs again, and no figure changes a verdict.

- :func:`weekly_correlation`: the correlation of the strategy's weekly excess returns with
  the live portfolio's.
- :func:`marginal`: the change in the portfolio's Sharpe ratio when the strategy joins at
  equal risk, or, for a member, when the member leaves.

The site computes both at build time (:func:`fit`). They depend on the live portfolio, so a
figure in each record would go stale when the live portfolio changes.

The model adds a strategy's excess return, times its size, to the portfolio's. The pool can
ask for more than its budget, and the model does not scale the request down then. So a large
sleeve's figure is a little high.
"""

from __future__ import annotations

import math
import statistics
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.backtests import PORTFOLIO_BACKTESTS, load
from open_familyoffice.evaluation.evaluation import PROMOTED, VERDICTS
from open_familyoffice.phases.portfolio_backtests import load_portfolio
from open_familyoffice.units import LIVE

MIN_WEEKS = 52  # the fewest common weeks that a correlation here is computed on
DAYS_A_YEAR = 365.25  # the calendar days a year, to annualise a daily Sharpe ratio
TOP = 25  # the rows of the strategies index's table of what each strategy adds
KEPT = (VERDICTS[1], PROMOTED)  # not rejected: the labels candidate and paper trade


@dataclass(frozen=True)
class Fit:
    """A strategy's figures against the live portfolio.

    Attributes:
        portfolio: The live portfolio's id.
        correlation: The weekly correlation with the portfolio, or for a member with the rest
            of the portfolio (:func:`without`). None with fewer than :data:`MIN_WEEKS` weeks.
        marginal: The change in the portfolio's yearly Sharpe ratio, or None when it can't
            be computed.
        member: True when the portfolio holds the strategy. Then ``marginal`` is the change
            when the strategy leaves.
    """

    portfolio: str
    correlation: float | None
    marginal: float | None
    member: bool


def daily_excess(series: Sequence[Sequence[Any]], bills: Sequence[float]) -> dict[date, float]:
    """Each day's net return less the bill rate, summed over the day's periods.

    Args:
        series: A record's rows: each period's end, as an ISO 8601 time, then its net return.
        bills: Each period's bill return, on the same rows. A missing one counts as 0.

    Returns:
        The day's excess return, by day.
    """
    out: dict[date, float] = defaultdict(float)
    for i, row in enumerate(series):
        bill = bills[i] if i < len(bills) else 0.0
        out[_day(str(row[0])[:10])] += float(row[1]) - bill
    return dict(out)


@cache
def _day(text: str) -> date:
    """A day from its ISO 8601 text, parsed once: an hourly record repeats each day.

    Args:
        text: The day, such as ``2020-01-31``.

    Returns:
        The day.
    """
    return date.fromisoformat(text)


@cache
def _week(day: date) -> tuple[int, int]:
    """A day's ISO year and week, found once for each day.

    Args:
        day: The day.

    Returns:
        The ISO year and week.
    """
    year, week, _ = day.isocalendar()
    return year, week


def _weekly(days: Mapping[date, float]) -> dict[tuple[int, int], float]:
    """Each ISO week's sum of the days' returns.

    Args:
        days: Returns by day.

    Returns:
        The week's sum, by ISO year and week.
    """
    out: dict[tuple[int, int], float] = defaultdict(float)
    for day, value in days.items():
        out[_week(day)] += value
    return dict(out)


def weekly_correlation(a: Mapping[date, float], b: Mapping[date, float]) -> float | None:
    """The correlation of two daily series' weekly sums, from the later of their first weeks.

    Args:
        a: The first series, by day.
        b: The second series, by day.

    Returns:
        The correlation on the weeks that both have, or None with fewer than
        :data:`MIN_WEEKS` such weeks or with no spread.
    """
    return _correlation(_weekly(a), _weekly(b))


def _correlation(wa: Mapping[tuple[int, int], float],
                 wb: Mapping[tuple[int, int], float]) -> float | None:  # fmt: skip
    """The correlation of two weekly series on the weeks that both have.

    Args:
        wa: The first series' weekly sums.
        wb: The second series' weekly sums.

    Returns:
        The correlation, or None with fewer than :data:`MIN_WEEKS` common weeks or no spread.
    """
    common = sorted(set(wa) & set(wb))
    if len(common) < MIN_WEEKS:
        return None
    xs, ys = [wa[k] for k in common], [wb[k] for k in common]
    if statistics.pstdev(xs) == 0 or statistics.pstdev(ys) == 0:
        return None
    return statistics.correlation(xs, ys)


def _yearly_sharpe(values: np.ndarray) -> float | None:
    """A daily series' yearly Sharpe ratio: the mean over the sample deviation, times √365.25.

    Args:
        values: The daily excess returns.

    Returns:
        The ratio, or None with fewer than 2 values or no spread.
    """
    if len(values) < 2:
        return None
    sd = float(np.std(values, ddof=1))
    return None if sd <= 0 else float(np.mean(values)) / sd * math.sqrt(DAYS_A_YEAR)


def yearly_volatility(days: Mapping[date, float]) -> float | None:
    """A daily series' yearly volatility, on the calendar from its first day to its last.

    Days with no value count as 0, as a sleeve in bills earns no excess.

    Args:
        days: Excess returns by day.

    Returns:
        The volatility, or None with fewer than 2 days or no spread.
    """
    if len(days) < 2:
        return None
    sd = float(np.std(Base(days).values, ddof=1))
    return sd * math.sqrt(DAYS_A_YEAR) if sd > 0 else None


@dataclass
class Base:
    """The live portfolio's daily excess returns on its calendar, computed once for every strategy.

    Attributes:
        days: The portfolio's excess returns, by day.
        first: The first day of its calendar.
        values: Its excess return on each calendar day from ``first`` to its last day, 0 on a
            day with none.
        weeks: Each calendar day's week, as a number from 0 in the calendar's order.
        sums: Each week's sum of ``values``.
        has: Whether each week has a day with a value.
    """

    days: Mapping[date, float]
    first: int = field(init=False)
    values: np.ndarray = field(init=False)
    weeks: np.ndarray = field(init=False)
    sums: np.ndarray = field(init=False)
    has: np.ndarray = field(init=False)

    def __post_init__(self) -> None:
        """Lay the days out on the calendar, and sum the weeks."""
        start = min(self.days).toordinal() if self.days else 0
        end = max(self.days).toordinal() if self.days else -1
        self.first = start
        codes: dict[tuple[int, int], int] = {}
        self.weeks = np.array([codes.setdefault(_week(date.fromordinal(n)), len(codes))
                               for n in range(start, end + 1)], dtype=int)  # fmt: skip
        self.values, present = self.on_calendar(self.days)
        self.sums, self.has = self._weekly(self.values, present)

    def on_calendar(self, days: Mapping[date, float]) -> tuple[np.ndarray, np.ndarray]:
        """A series' excess returns on the portfolio's calendar, and the days that it has.

        Args:
            days: The excess returns, by day. A day outside the calendar is left out.

        Returns:
            One value for each calendar day, 0 on a day with none, and whether the day has one.
        """
        out, present = np.zeros(len(self.weeks)), np.zeros(len(self.weeks), dtype=bool)
        for day, value in days.items():
            k = day.toordinal() - self.first
            if 0 <= k < len(out):
                out[k], present[k] = value, True
        return out, present

    def _weekly(self, values: np.ndarray, present: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Each week's sum of ``values``, and whether the week has a day that ``present`` marks.

        Args:
            values: One value for each calendar day.
            present: Whether each calendar day has a value.

        Returns:
            The sums and the marks, one for each week.
        """
        count = int(self.weeks.max()) + 1 if len(self.weeks) else 0
        sums = np.bincount(self.weeks, weights=values, minlength=count)
        return sums, np.bincount(self.weeks, weights=present, minlength=count) > 0

    def marginal(self, days: Mapping[date, float], size: float) -> float | None:
        """The change in the yearly Sharpe ratio when ``size`` of the strategy joins.

        Args:
            days: The strategy's excess returns, by day.
            size: The strategy's size. A negative size takes a member out.

        Returns:
            The new Sharpe ratio less the old, or None when either can't be computed.
        """
        before = _yearly_sharpe(self.values)
        after = _yearly_sharpe(self.values + size * self.on_calendar(days)[0])
        return None if before is None or after is None else after - before

    def correlation(self, days: Mapping[date, float]) -> float | None:
        """The weekly correlation of a strategy with the portfolio, on the portfolio's calendar.

        It is :func:`weekly_correlation` on the weeks of the portfolio's calendar.

        Args:
            days: The strategy's excess returns, by day.

        Returns:
            The correlation, or None with fewer than :data:`MIN_WEEKS` common weeks or no spread.
        """
        sums, has = self._weekly(*self.on_calendar(days))
        common = has & self.has
        if int(common.sum()) < MIN_WEEKS:
            return None
        xs, ys = sums[common], self.sums[common]
        if float(np.std(xs)) == 0 or float(np.std(ys)) == 0:
            return None
        return float(np.corrcoef(xs, ys)[0, 1])


def marginal(portfolio: Mapping[date, float], strategy: Mapping[date, float],
             size: float) -> float | None:  # fmt: skip
    """The change in the portfolio's yearly Sharpe ratio when ``size`` of the strategy joins.

    Both series run on every calendar day of the portfolio's span. A day with no value is 0.
    A negative ``size`` takes a member out.

    Args:
        portfolio: The portfolio's excess returns, by day.
        strategy: The strategy's excess returns, by day.
        size: The strategy's size: its capital as a share of the portfolio's.

    Returns:
        The new Sharpe ratio less the old, or None when either can't be computed.
    """
    return Base(portfolio).marginal(strategy, size)


def live(registry: Any) -> Any | None:
    """The one portfolio whose status is ``live``.

    Args:
        registry: The registry.

    Returns:
        The portfolio, or None when no portfolio, or more than one, is live.
    """
    found = [p for p in registry.portfolios.values() if p.status == LIVE]
    return found[0] if len(found) == 1 else None


def risk_per_member(portfolio: Any, member_vols: Mapping[str, float],
                    portfolio_vol: float) -> float:  # fmt: skip
    """The yearly volatility that one member brings to the portfolio.

    For a shared pool with sizes, it is the median of each member's size times its own
    volatility. For any other portfolio, it is the portfolio's volatility over the root of
    its number of members.

    Args:
        portfolio: The portfolio.
        member_vols: Each member's yearly volatility, by its id. A member with none is left out.
        portfolio_vol: The portfolio's yearly volatility.

    Returns:
        The volatility.
    """
    pool = getattr(portfolio, "pool", None)
    sizes = getattr(pool, "sizes", None) or {}
    risks = [float(sizes[m]) * v for m, v in member_vols.items() if m in sizes]
    if risks:
        return float(statistics.median(risks))
    return portfolio_vol / math.sqrt(len(portfolio.holdings))


def size_of(strategy: str, portfolio: Any, vol: float | None, risk: float) -> float | None:
    """The strategy's size in the portfolio: a member's own size, or equal risk for another.

    Args:
        strategy: The strategy's id.
        portfolio: The portfolio.
        vol: The strategy's yearly volatility, or None.
        risk: The yearly volatility that one member brings (:func:`risk_per_member`).

    Returns:
        The size, or None when the strategy has no volatility.
    """
    pool = getattr(portfolio, "pool", None)
    sizes = getattr(pool, "sizes", None) or {}
    if strategy in sizes:
        return float(sizes[strategy])
    return None if not vol else risk / vol


def fit(strategy: str, days: Mapping[date, float], portfolio: Any, base: Base,
        risk: float) -> Fit:  # fmt: skip
    """A strategy's figures against the live portfolio.

    Args:
        strategy: The strategy's id.
        days: The strategy's excess returns, by day.
        portfolio: The live portfolio.
        base: The portfolio's excess returns on its calendar (:class:`Base`).
        risk: The yearly volatility that one member brings (:func:`risk_per_member`).

    Returns:
        The figures. A member's marginal is the change when it leaves.
    """
    member = strategy in {h.strategy for h in portfolio.holdings}
    size = size_of(strategy, portfolio, yearly_volatility(days), risk)
    change = None if size is None else base.marginal(days, -size if member else size)
    if member and size is not None:  # a member is compared with the rest of the portfolio
        return Fit(portfolio.id, weekly_correlation(days, without(base.days, days, size)),
                   change, member)  # fmt: skip
    return Fit(portfolio.id, base.correlation(days), change, member)


def without(portfolio: Mapping[date, float], member: Mapping[date, float],
            size: float) -> dict[date, float]:  # fmt: skip
    """The portfolio's excess returns with ``size`` of a member taken out.

    A member's correlation with the whole portfolio counts the member's own part. So a
    member is compared with the rest of the portfolio.

    Args:
        portfolio: The portfolio's excess returns, by day.
        member: The member's excess returns, by day.
        size: The member's size.

    Returns:
        The rest's excess returns, on the portfolio's days.
    """
    return {d: v - size * member.get(d, 0.0) for d, v in portfolio.items()}


def strategy_days(registry: Any, folder: Path) -> dict[str, dict[date, float]]:
    """Each strategy's daily excess returns, from its recorded backtest.

    Args:
        registry: The registry.
        folder: The folder of the strategies' recorded backtests.

    Returns:
        The returns (:func:`daily_excess`), by the strategy's id. A strategy with no record, or
        with no series, is left out.
    """
    days = {}
    for sid, unit in registry.strategies.items():
        record = load(unit, folder)
        if record is not None and record.series:
            days[sid] = daily_excess(record.series, record.bills)
    return days


def weekly_matrix(days: Mapping[str, Mapping[date, float]]) -> np.ndarray:
    """Every strategy's weekly excess returns, on one calendar of ISO weeks (#4987).

    Args:
        days: Each strategy's excess returns by day, by its id.

    Returns:
        One row for each strategy, in the order of ``days``, and one column for each week that
        any of them has, oldest first. A week that a strategy doesn't have is NaN.
    """
    sums = [_weekly(d) for d in days.values()]
    column = {week: i for i, week in enumerate(sorted({w for s in sums for w in s}))}
    out = np.full((len(sums), len(column)), np.nan)
    for i, weeks in enumerate(sums):
        out[i, [column[w] for w in weeks]] = list(weeks.values())
    return out


def fits(registry: Any, folder: Path,
         days: Mapping[str, Mapping[date, float]] | None = None) -> dict[str, Fit]:  # fmt: skip
    """Each strategy's figures against the live portfolio, from the recorded backtests.

    Args:
        registry: The registry.
        folder: The folder of the strategies' recorded backtests. The portfolios' records are
            in its ``portfolios`` folder.
        days: Each strategy's excess returns by day (:func:`strategy_days`), or None to read
            them from the folder.

    Returns:
        Each strategy's figures, by its id. A strategy with no record, or with no series, is
        left out. With no live portfolio, or no record of it, the result is empty.
    """
    portfolio = live(registry)
    kept = None if portfolio is None else load_portfolio(
        portfolio, registry, folder / PORTFOLIO_BACKTESTS.name)  # fmt: skip
    if portfolio is None or kept is None or not kept.series:
        return {}
    pdays = daily_excess(kept.series, kept.bills)
    if days is None:
        days = strategy_days(registry, folder)
    vols = {h.strategy: v for h in portfolio.holdings
            if h.strategy in days and (v := yearly_volatility(days[h.strategy]))}  # fmt: skip
    risk = risk_per_member(portfolio, vols, yearly_volatility(pdays) or 0.0)
    base = Base(pdays)
    return {sid: fit(sid, d, portfolio, base, risk) for sid, d in days.items()}


def ranked(found: Mapping[str, Fit], verdicts: Mapping[str, str | None],
           count: int = TOP) -> list[tuple[str, Fit]]:  # fmt: skip
    """The not-rejected strategies outside the portfolio that add most to its Sharpe ratio.

    Args:
        found: Each strategy's figures, by its id (:func:`fits`).
        verdicts: Each strategy's verdict label, by its id.
        count: The most rows.

    Returns:
        The strategies and their figures, the largest change first, ties by id.
    """
    rows = [(sid, f) for sid, f in found.items()
            if not f.member and f.marginal is not None and verdicts.get(sid) in KEPT]  # fmt: skip
    rows.sort(key=lambda r: (-(r[1].marginal or 0.0), r[0]))
    return rows[:count]
