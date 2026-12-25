"""Choose a pool from past data only: the strongest strategies, or offsetting ones (#2268).

``pool_selection_study.py`` runs these rules over the registry's backtest records. Nothing here
reads a file.

A :class:`Panel` holds each strategy's return over the bills on every day. A choice on a date
reads only the days before it. It cuts them into weeks that end on the day before. So no week
crosses the date.

Two rules choose members. :func:`strongest` takes the strategies with the highest z-score of the
probabilistic Sharpe ratio. :func:`offsetting` adds strategies one at a time. Each is the one
that most raises the Sharpe ratio of the equal-risk pool. That is the pool score of
``docs/soundness.md`` §6 (S2) when the risk binds.

:func:`walk` holds each choice for a year in one shared pool of capital. Past data set its scale,
to meet a risk target.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date

import numpy as np

from open_familyoffice.autocorrelation import lag1, sr_variance
from open_familyoffice.evaluation.stats.metrics import moments
from open_familyoffice.pooling.sleeve_pool import pooled
from open_familyoffice.pooling.sleeves import Sleeve
from open_familyoffice.portfolio_weights import hrp_from_covariance, ledoit_wolf_cc

WEEK = 7
WEEKS_A_YEAR = 365.25 / WEEK
RANK_WEEKS = 260  # the most weeks that a strategy's rank reads: 5 years.
MIN_WEEKS = 156  # the least history of a candidate, and the window of the correlations: 3 years.
MIN_ACTIVE = 26  # the least weeks in the market, of the last MIN_WEEKS.
FRESH = 28  # a candidate has a period in this many days before the choice.
RISK = 0.10  # the pool's volatility target a year, as the maintainer set on #3483.
COST = 0.0010  # the cost of capital moved between strategies at a choice.
WEIGHTS = ("invvol", "hrp")


@dataclass(frozen=True)
class Panel:
    """Every strategy's run on one calendar that has every day.

    Attributes:
        first: The ordinal of the first day.
        ids: The strategies' ids, one a column.
        excess: The return over the bills, one row a day. It is 0 on a day with no period.
        used: The exposure, one row a day. It is 0 on a day with no period.
        starts: The ordinal of each strategy's first day.
        sleeves: Each strategy's run, by its id.
    """

    first: int
    ids: tuple[str, ...]
    excess: np.ndarray
    used: np.ndarray
    starts: np.ndarray
    sleeves: Mapping[str, Sleeve]


def panel(sleeves: Mapping[str, Sleeve], first: date, last: date) -> Panel:
    """The strategies' runs from ``first`` to ``last``, on one calendar.

    Args:
        sleeves: Each strategy's run, by its id.
        first: The first day.
        last: The last day.

    Returns:
        The panel. A strategy with no day in it is left out.
    """
    origin, end = first.toordinal(), last.toordinal()
    days = {s: np.array([date.fromisoformat(d).toordinal() for d in v.days])
            for s, v in sleeves.items()}  # fmt: skip
    ids = tuple(sorted(s for s, d in days.items() if ((d >= origin) & (d <= end)).any()))
    excess = np.zeros((end - origin + 1, len(ids)))
    used = np.zeros_like(excess)
    for j, s in enumerate(ids):
        inside = (days[s] >= origin) & (days[s] <= end)
        rows = days[s][inside] - origin
        excess[rows, j] = np.array(sleeves[s].excess)[inside]
        used[rows, j] = np.array(sleeves[s].exposures)[inside]
    starts = np.array([days[s][0] for s in ids], dtype=int)
    return Panel(origin, ids, excess, used, starts, sleeves)


def weekly(values: np.ndarray, end: int, weeks: int) -> np.ndarray:
    """The sums of the last ``weeks`` whole weeks before row ``end``.

    Args:
        values: One row a day.
        end: The first row that is not read.
        weeks: The number of weeks. Each has 7 rows, and the last ends at row ``end`` − 1.

    Returns:
        One row a week, in time order.

    Raises:
        ValueError: The rows before ``end`` hold fewer weeks.
    """
    start = end - weeks * WEEK
    if start < 0:
        raise ValueError(f"{weeks} weeks before row {end} need {-start} more days")
    sums: np.ndarray = values[start:end].reshape(weeks, WEEK, *values.shape[1:]).sum(axis=1)
    return sums


def z_score(values: Sequence[float]) -> float:
    """The z-score of the probabilistic Sharpe ratio against 0, with the lag-1 autocorrelation.

    The PSR itself rounds to 1 for many strategies, so it can't rank them. Its z-score can.

    Args:
        values: The returns, in time order. They vary.

    Returns:
        The Sharpe ratio over its standard error under a true ratio of 0.
    """
    row = np.asarray(values, dtype=float)
    ratio = float(row.mean() / row.std(ddof=1))
    skew, kurt = moments(list(row))
    return ratio * math.sqrt(len(row) / sr_variance(0.0, skew, kurt, lag1(list(row))))


@dataclass(frozen=True)
class Past:
    """What a choice may read: the candidates' weeks before the date.

    Attributes:
        ids: The candidates.
        ratio: Each one's Sharpe ratio a week, on :data:`RANK_WEEKS` weeks at most.
        z: Each one's :func:`z_score`, on the same weeks.
        recent: Their returns in the last :data:`MIN_WEEKS` weeks, one row a week.
        usual: Each one's mean exposure on the days of those weeks with a position.
    """

    ids: tuple[str, ...]
    ratio: np.ndarray
    z: np.ndarray
    recent: np.ndarray
    usual: np.ndarray


def past(p: Panel, day: date, allowed: Callable[[str], bool] = lambda _: True) -> Past:
    """The candidates on ``day``, from the days before it.

    Args:
        p: The panel.
        day: The day of the choice. Neither it nor a later day is read.
        allowed: Whether a strategy may be a candidate at all.

    Returns:
        The candidates with enough history, activity and a positive mean return.
    """
    end = day.toordinal() - p.first
    recent = weekly(p.excess, end, MIN_WEEKS)
    active = (weekly((p.used > 0).astype(float), end, MIN_WEEKS) > 0).sum(axis=0)
    span = p.used[end - MIN_WEEKS * WEEK:end]  # fmt: skip
    kept, ratio, z, usual = [], [], [], []
    for j, s in enumerate(p.ids):
        weeks = min((day.toordinal() - int(p.starts[j])) // WEEK, RANK_WEEKS, end // WEEK)
        if weeks < MIN_WEEKS or active[j] < MIN_ACTIVE or not allowed(s):
            continue
        before = [d for d in p.sleeves[s].days if d < day.isoformat()]
        if day.toordinal() - date.fromisoformat(before[-1]).toordinal() > FRESH:
            continue
        row = weekly(p.excess[:, j], end, weeks)
        if row.mean() <= 0 or recent[:, j].std() == 0:
            continue
        kept.append(j)
        ratio.append(float(row.mean() / row.std(ddof=1)))
        z.append(z_score(row))
        held = span[:, j]
        usual.append(float(held[held > 0].mean()))
    return Past(tuple(p.ids[j] for j in kept), np.array(ratio), np.array(z), recent[:, kept],
                np.array(usual))  # fmt: skip


def strongest(seen: Past, k: int) -> list[int]:
    """The ``k`` candidates with the highest z-scores.

    Args:
        seen: The candidates.
        k: The most members.

    Returns:
        Their columns, the strongest first. A tie goes to the lower id.
    """
    return sorted(range(len(seen.ids)), key=lambda j: (-seen.z[j], seen.ids[j]))[:k]


def correlation(recent: np.ndarray) -> np.ndarray:
    """The shrunk correlation matrix of Ledoit and Wolf (2004).

    Args:
        recent: The returns, one row a week.

    Returns:
        The matrix.
    """
    cov = ledoit_wolf_cc(recent)
    sd = np.sqrt(np.diag(cov))
    out: np.ndarray = cov / np.outer(sd, sd)
    return out


def offsetting(seen: Past, k: int) -> list[int]:
    """Add the candidate that most raises the equal-risk pool's Sharpe ratio, up to ``k``.

    At equal risk, the pool's ratio is Σ SRᵢ / √(Σᵢⱼ ρᵢⱼ) over its members.

    Args:
        seen: The candidates.
        k: The most members.

    Returns:
        Their columns, in the order they joined. It stops early when none raises the ratio.
    """
    chosen: list[int] = []
    if not seen.ids:
        return chosen
    rho = correlation(seen.recent)
    total, spread, cross, best = 0.0, 0.0, np.zeros(len(seen.ids)), 0.0
    while len(chosen) < min(k, len(seen.ids)):
        after = (total + seen.ratio) / np.sqrt(spread + 2 * cross + 1.0)
        after[chosen] = -math.inf
        j = int(np.argmax(after))
        if after[j] <= best:
            break
        best = float(after[j])
        total, spread = total + float(seen.ratio[j]), spread + 2 * float(cross[j]) + 1.0
        cross = cross + rho[j]
        chosen.append(j)
    return chosen


def sizes(seen: Past, chosen: Sequence[int], weights: str, risk: float = RISK) -> np.ndarray:
    """Each member's size, so that the pool's past volatility is the target.

    Args:
        seen: The candidates.
        chosen: The members' columns.
        weights: One of :data:`WEIGHTS`.
        risk: The volatility target, a year.

    Returns:
        The factor on each member's returns and exposures.

    Raises:
        ValueError: The weights have an unknown name.
    """
    cov = ledoit_wolf_cc(seen.recent[:, list(chosen)])
    if weights == "invvol":
        w = 1 / np.sqrt(np.diag(cov))
    elif weights == "hrp":
        w = hrp_from_covariance(cov)
    else:
        raise ValueError(f"unknown weights {weights!r}: use one of {WEIGHTS}")
    out: np.ndarray = w * risk / math.sqrt(float(w @ cov @ w) * WEEKS_A_YEAR)
    return out


@dataclass(frozen=True)
class Walk:
    """A pool that is chosen again each year.

    Attributes:
        returns: The pool's return over the bills, one a day.
        use: The capital in use, one a day.
        members: The members chosen at each date.
        moved: The capital moved at each date, as a share of the pool.
    """

    returns: np.ndarray
    use: np.ndarray
    members: dict[str, list[str]]
    moved: dict[str, float]


def capital(size: np.ndarray, usual: np.ndarray, cap: float) -> np.ndarray:
    """The capital that each member holds on a usual day in the market, inside the cap.

    Args:
        size: Each member's size.
        usual: Each member's usual exposure.
        cap: The pool's capital.

    Returns:
        The capital, cut pro rata when the sum is above the cap.
    """
    asked = np.minimum(size * usual, cap)
    out: np.ndarray = asked * min(1.0, cap / float(asked.sum()))
    return out


# The members' columns, from what the choice may read. The second argument is the date.
Rule = Callable[[Past, date], Sequence[int]]


def hold(p: Panel, size: Mapping[str, float], day: date, until: date,
         cap: float) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The shared pool of the members, from ``day`` up to the day before ``until``.

    Args:
        p: The panel.
        size: Each member's size, by its id.
        day: The first day.
        until: The day after the last.
        cap: The pool's capital: the cap on capital in use.

    Returns:
        The return over the bills and the capital in use, one a day.
    """
    out = np.zeros(((until - day).days, 2))
    lo, hi = day.isoformat(), until.isoformat()
    inside = {s: [i for i, d in enumerate(p.sleeves[s].days) if lo <= d < hi] for s in size}
    owns = {s: [p.sleeves[s].days[i] for i in ks] for s, ks in inside.items() if ks}
    days = sorted({d for own in owns.values() for d in own})
    earned = {s: dict(zip(own, (p.sleeves[s].excess[i] * size[s] for i in inside[s]), strict=True))
              for s, own in owns.items()}  # fmt: skip
    pool = pooled(days, owns,
                  {s: [p.sleeves[s].exposures[i] * size[s] for i in inside[s]] for s in owns},
                  {s: [earned[s].get(d, 0.0) for d in days] for s in owns},
                  [0.0] * len(days), budget=cap)  # fmt: skip
    rows = [date.fromisoformat(d).toordinal() - day.toordinal() for d in days]
    out[rows, 0], out[rows, 1] = pool.returns, pool.exposures
    return out[:, 0], out[:, 1]


def walk(p: Panel, seen: Mapping[date, Past], end: date, rule: Rule, weights: str = "invvol",
         cap: float = 1.0, cost: float = COST) -> Walk:  # fmt: skip
    """Choose at each date from the past, and hold the choice to the next date.

    Args:
        p: The panel.
        seen: What each choice may read, by its date, in order (:func:`past`).
        end: The day after the last day held.
        rule: The rule that chooses.
        weights: One of :data:`WEIGHTS`.
        cap: The pool's capital: the cap on capital in use.
        cost: The cost of the capital moved at a choice.

    Returns:
        The pool. It holds cash in a year with no candidate.
    """
    dates = list(seen)
    returns, use, members, moved = [], [], {}, {}
    before: dict[str, float] = {}
    for day, until in zip(dates, [*dates[1:], end], strict=True):
        now = seen[day]
        chosen = list(rule(now, day))
        size = sizes(now, chosen, weights) if chosen else np.zeros(0)
        names = [now.ids[j] for j in chosen]
        held = (
            dict(zip(names, capital(size, now.usual[chosen], cap), strict=True)) if chosen else {}
        )
        turned = sum(abs(held.get(s, 0.0) - before.get(s, 0.0)) for s in sorted({*held, *before}))
        r, u = hold(p, dict(zip(names, size, strict=True)), day, until, cap)
        r[0] -= cost * turned
        returns.append(r)
        use.append(u)
        key = day.isoformat()
        members[key], moved[key], before = names, float(turned), held
    return Walk(np.concatenate(returns), np.concatenate(use), members, moved)


def pairs(p: Panel, least: int = MIN_WEEKS) -> tuple[np.ndarray, np.ndarray]:
    """The correlation of every pair of strategies over the weeks that they share.

    Args:
        p: The panel.
        least: The fewest shared weeks. A pair with fewer has no correlation.

    Returns:
        The correlations (NaN where there is none), and the shared weeks.
    """
    n = len(p.excess) // WEEK
    x = weekly(p.excess, len(p.excess), n)
    offset = len(p.excess) - n * WEEK
    on = (np.arange(n)[:, None] * WEEK + offset + p.first >= p.starts[None, :]).astype(float)
    x = x * on
    shared = on.T @ on
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = x.T @ on / shared, on.T @ x / shared  # each one's mean over the pair's weeks
        va, vb = (x * x).T @ on / shared - a * a, on.T @ (x * x) / shared - b * b
        rho = (x.T @ x / shared - a * b) / np.sqrt(va * vb)
    rho = np.where((shared >= least) & np.isfinite(rho), rho, np.nan)
    return rho, shared
