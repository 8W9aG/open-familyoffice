"""The climb over every kind of strategy, in the shared pool of sleeves (#3483).

The climb (``docs/soundness.md`` §6, S7) adds, one at a time, the strategy that most raises
the pool's achievable return. This one differs from :mod:`climb` in three ways:

- **Every kind is a candidate.** The climb reads each strategy from its backtest record
  (:mod:`pooling.sleeves`), with no new simulation. So a betting or contract strategy takes
  part beside the price strategies.
- **Each strategy is sized to the risk target first.** Its returns and its exposures are
  scaled by $\\sigma^*/\\sigma_i$, its volatility over its own dates. That is
  inverse-volatility sizing, which reads no mean return. Without it, a fully invested
  strategy at 16% a year would swamp a book of bets that stakes 5% of its bankroll.
- **The pool shares one budget of capital**, the cap on capital use $L$
  (:mod:`pooling.sleeve_pool`). A strategy holds capital only while it is in the market. So
  one that is seldom in the market costs the pool little capital. Requests above the budget
  are cut pro rata.
- **The score is the achievable return.** It is the pool's mean excess return, scaled to
  a risk target and a cap on capital use. The scale is
  $k = \\min(\\sigma^*/\\sigma_P,\\ L/\\hat c_P)$, with $\\hat c_P$ the pool's peak capital
  in use. When the risk binds, the achievable return is $\\sigma^*$ times the pool's Sharpe
  ratio, so the climb maximises the Sharpe ratio. When the cap binds, it maximises the
  return on the capital.

A step adds the best candidate only when its score's 5% bootstrap quantile is above 0. The
draws are one paired stationary bootstrap of the calendar's days, for every candidate and
step. A score's error is the spread of its draws. The money moved between sleeves pays no
cost here, since the records keep no positions.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date

import numpy as np

from open_familyoffice.evaluation.crash import Q
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.pool_score import LOW, Step
from open_familyoffice.evaluation.stats.bootstrap import stationary
from open_familyoffice.pooling.regimes import parent
from open_familyoffice.pooling.sleeve_pool import pooled
from open_familyoffice.pooling.sleeves import Sleeve, on

YEAR_DAYS = 365.25  # the days of a year, to count the calendar's days a year


@dataclass(frozen=True)
class Calendar:
    """The climb's days, and each sleeve's series on them.

    Attributes:
        days: The days, in order.
        excess: Each sleeve's excess return on each day, by its id, at its size.
        exposures: Each sleeve's exposure in each of its own periods, at its size.
        sleeves: Each sleeve, by its id.
        per_year: The calendar's days a year.
        sizes: Each sleeve's size: the risk target over its own volatility a day.
    """

    days: tuple[str, ...]
    excess: dict[str, list[float]]
    exposures: dict[str, list[float]]
    sleeves: dict[str, Sleeve]
    per_year: float
    sizes: dict[str, float]


def per_year(days: Sequence[str]) -> float:
    """The calendar's days a year.

    Args:
        days: The calendar's days, in order.

    Returns:
        The count a year, or 1 for a calendar of one day.
    """
    span = (date.fromisoformat(days[-1]) - date.fromisoformat(days[0])).days if days else 0
    return (len(days) - 1) / (span / YEAR_DAYS) if span > 0 else 1.0


def size(excess: Sequence[float], risk: float) -> float:
    """A sleeve's size: the risk target over the volatility of its days in its dates.

    Args:
        excess: The sleeve's excess return on each calendar day from its first to its last.
        risk: The risk target, a day.

    Returns:
        The size, or 0 for a sleeve with no spread.
    """
    spread = float(np.std(excess))  # 0 for one day
    return risk / spread if spread > 0 else 0.0


def calendar_of(sleeves: Mapping[str, Sleeve], days: Sequence[str], risk: float) -> Calendar:
    """The sleeves on one calendar, each sized to the risk target.

    Args:
        sleeves: Each sleeve, by its id.
        days: The calendar's days, which hold every sleeve's days.
        risk: The risk target, a day.

    Returns:
        The calendar. A sleeve with no spread is left out.
    """
    index = {d: k for k, d in enumerate(days)}
    raw = {s: on(v, days) for s, v in sleeves.items()}
    sizes = {s: size(raw[s][index[v.days[0]]:index[v.days[-1]] + 1], risk)
             for s, v in sleeves.items()}  # fmt: skip
    kept = [s for s in sleeves if sizes[s] > 0]
    return Calendar(tuple(days), {s: [x * sizes[s] for x in raw[s]] for s in kept},
                    {s: [x * sizes[s] for x in sleeves[s].exposures] for s in kept},
                    {s: sleeves[s] for s in kept}, per_year(days),
                    {s: sizes[s] for s in kept})  # fmt: skip


def with_variants(cal: Calendar, gated: Mapping[str, Sleeve]) -> Calendar:
    """The calendar with gated variants as candidates, each at its strategy's size.

    A variant keeps its strategy's size, so a gate only takes capital away. Sizing it on its
    volatility inside its regime would size it up after the gate is chosen.

    Args:
        cal: The calendar.
        gated: Each gated variant, by its id (:mod:`pooling.regimes`).

    Returns:
        The calendar with the variants whose strategy it holds.
    """
    kept = {s: v for s, v in gated.items() if parent(s) in cal.sizes}
    sizes = {**cal.sizes, **{s: cal.sizes[parent(s)] for s in kept}}
    excess = {s: [x * sizes[s] for x in on(v, cal.days)] for s, v in kept.items()}
    exposures = {s: [x * sizes[s] for x in v.exposures] for s, v in kept.items()}
    return Calendar(cal.days, {**cal.excess, **excess}, {**cal.exposures, **exposures},
                    {**cal.sleeves, **kept}, cal.per_year, sizes)  # fmt: skip


def path(cal: Calendar, members: Sequence[str],
         budget: float) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The shared pool of ``members``: its excess return and its capital in use, each day.

    Args:
        cal: The calendar.
        members: The pool's strategies.
        budget: The capital that the pool shares: the cap on capital use.

    Returns:
        The two series, one value a day. An empty pool has 0 on each day.
    """
    if not members:
        zeros = np.zeros(len(cal.days))
        return zeros, zeros
    p = pooled(cal.days, {s: cal.sleeves[s].days for s in members},
               {s: cal.exposures[s] for s in members}, {s: cal.excess[s] for s in members},
               [0.0] * len(cal.days), budget=budget)  # fmt: skip
    return np.asarray(p.returns), np.asarray(p.exposures)


def achievable(excess: np.ndarray, use: np.ndarray, risk: float, cap: float) -> np.ndarray:
    """The achievable return, $k\\,\\mu_P$, per day, along the last axis.

    Args:
        excess: The pool's excess returns: one row, or one row a draw.
        use: The pool's capital in use, of the same shape.
        risk: The risk target $\\sigma^*$, per day.
        cap: The cap on capital use $L$.

    Returns:
        One value a row. A row with no spread or no capital in use gives 0.
    """
    mean, spread, peak = excess.mean(-1), excess.std(-1), use.max(-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        by_risk = np.where(
            spread > 0, risk / spread, np.inf
        )  # pragma: no mutate, equivalent: risk / 0 is inf
        k = np.minimum(by_risk, np.where(peak > 0, cap / peak, np.inf))
    return np.asarray(np.where(np.isfinite(k), k, 0.0) * mean, dtype=float)


# A pool's achievable return on the sample, and on each draw.
Scorer = Callable[[Sequence[str]], "Scored"]


def scorer(cal: Calendar, draws: np.ndarray, risk: float, cap: float,
           sharpes: list[float] | None = None) -> Scorer:  # fmt: skip
    """A pool's achievable return on the sample and on each of the draws.

    Args:
        cal: The calendar.
        draws: The bootstrap's drawn days, one row a draw.
        risk: The risk target, per day.
        cap: The cap on capital use.
        sharpes: Takes each scored pool's Sharpe ratio per day, or None. A pool with no
            spread has none.

    Returns:
        The scorer.
    """

    def score(members: Sequence[str]) -> tuple[float, np.ndarray]:
        """The achievable return of the pool of ``members``.

        Args:
            members: The pool's strategies.

        Returns:
            Its value on the sample, and on each draw.
        """
        excess, use = path(cal, members, cap)
        if sharpes is not None and (spread := float(excess.std())) > 0:
            sharpes.append(float(excess.mean()) / spread)
        whole = float(achievable(excess, use, risk, cap))
        return whole, achievable(excess[draws], use[draws], risk, cap)

    return score


Scored = tuple[float, np.ndarray]  # a pool's achievable return on the sample and on each draw


def step(pool: Sequence[str], left: Sequence[str], score: Scorer,
         base: Scored) -> tuple[Step, Scored | None]:  # fmt: skip
    """Score every candidate against the pool, and choose the best whose 5% quantile is above 0.

    Args:
        pool: The pool's strategies.
        left: The candidates.
        score: The scorer.
        base: The pool's own achievable return, on the sample and on each draw.

    Returns:
        The step, and the pool's achievable return with the chosen strategy in it, or None
        when no candidate joins. Ties go to the lower id.
    """
    scores, low, after = {}, {}, {}
    for s in left:
        after[s] = score([*pool, s])
        rise = after[s][1] - base[1]
        scores[s] = Estimate(after[s][0] - base[0], float(rise.std(ddof=1)) if rise.size > 1
                             else None)  # fmt: skip
        low[s] = float(np.quantile(rise, LOW)) if rise.size else None
    able = [s for s in left if (low[s] or 0.0) > 0]
    if not able:
        return Step(tuple(pool), scores, low, None), None
    chosen = min(able, key=lambda s: (-scores[s].value, s))
    return Step(tuple(pool), scores, low, chosen), after[chosen]


def climb(cal: Calendar, risk: float, cap: float, *, start: Sequence[str] = (),
          reps: int = 200, seed: int = 0,
          tick: Callable[[Step], None] | None = None,
          sharpes: list[float] | None = None) -> list[Step]:  # fmt: skip
    """Greedy selection over every sleeve: add the best, and repeat until none adds.

    When a candidate joins, the climb drops the other variants of its strategy (#3484).

    Args:
        cal: The calendar, with every candidate.
        risk: The risk target, per day.
        cap: The cap on capital use.
        start: The pool's strategies at the start.
        reps: The number of bootstrap draws.
        seed: The random seed.
        tick: Called with each step when it ends, to report progress, or None.
        sharpes: Takes each scored pool's Sharpe ratio per day, for the deflation, or None.

    Returns:
        Each step. The last has no choice, unless every candidate joined.
    """
    rng = random.Random(seed)
    n = len(cal.days)
    draws = np.array([stationary(n, Q, rng) for _ in range(reps)])
    score = scorer(cal, draws, risk, cap, sharpes)
    pool, steps = list(start), []
    held = {parent(s) for s in start}
    left = sorted(s for s in cal.sleeves if parent(s) not in held)
    base = score(pool)
    while left:
        found, after = step(pool, left, score, base)
        steps.append(found)
        if tick is not None:
            tick(found)
        if found.chosen is None or after is None:  # pragma: no mutate, equivalent: both or none
            break
        pool.append(found.chosen)
        left = [s for s in left if parent(s) != parent(found.chosen)]  # one variant a strategy
        base = after
    return steps


@dataclass(frozen=True)
class Summary:
    """A pool's figures a year.

    Attributes:
        members: The pool's strategies.
        sharpe: Its Sharpe ratio over the bills, a year.
        excess: Its achievable return over the bills a year, at the risk and the cap.
        scale: The scale $k$ applied to the pool.
        peak: Its peak capital in use before the scale, as a share of its capital.
        mean_use: Its mean capital in use before the scale.
    """

    members: tuple[str, ...]
    sharpe: float
    excess: float
    scale: float
    peak: float
    mean_use: float


def summary(cal: Calendar, members: Sequence[str], risk: float, cap: float) -> Summary:
    """The pool's figures a year.

    Args:
        cal: The calendar.
        members: The pool's strategies.
        risk: The risk target, per day.
        cap: The cap on capital use.

    Returns:
        The summary.
    """
    excess, use = path(cal, members, cap)
    spread, peak = float(excess.std()), float(use.max())
    sharpe = float(excess.mean()) / spread * math.sqrt(cal.per_year) if spread > 0 else 0.0
    k = min(risk / spread if spread > 0 else math.inf, cap / peak if peak > 0 else math.inf)
    k = k if math.isfinite(k) else 0.0
    return Summary(tuple(members), sharpe, k * float(excess.mean()) * cal.per_year, k, peak,
                   float(use.mean()))  # fmt: skip
