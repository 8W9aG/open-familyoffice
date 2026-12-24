"""The pool score and its greedy selection: parts S2 and S6 (#596).

The score is the rise in the pool's achievable return when a strategy joins
(``docs/soundness.md`` §6). The pool weights its members by inverse volatility
(``crash.weights``). It is then scaled by $k = \\min(\\sigma^*/\\sigma_P,\\ L/\\hat c_P)$, so that
it meets a risk target and a cap on capital use. The achievable return is $A = k\\,\\mu_P$.

- :func:`achievable` gives $A$ of a set of members, and :func:`score` the rise $\\Delta$.
- :func:`select` adds strategies one at a time, while a score's 5% bootstrap quantile is
  above 0. Each step's draws are one paired stationary bootstrap.
- :func:`record` writes each strategy scored at each step to the trial ledger (#7).

The risk target and the cap have no defaults. The maintainer sets them (decision 3).
A strategy is scored whatever its verdict label (#598).
"""

from __future__ import annotations

import contextlib
import math
import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.costs.capital import gross, pool_use
from open_familyoffice.evaluation.crash import Q, weights
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats.bootstrap import stationary

if TYPE_CHECKING:  # the harness imports modules that this one would import
    from open_familyoffice.evaluation.harness import Run
    from open_familyoffice.evaluation.trials import Ledger, Trial, Value

LEVEL = 0.95  # the share of draws in which one score must beat another to rank above it
LOW = 0.05  # the quantile of a score's draws that must be above 0 for it to join


# A candidate's crash correlation with the pool at a step, and its down beta, or None (#609).
Ties = Callable[[Sequence[str], str], tuple[float, float] | None]


@dataclass(frozen=True)
class Member:
    """One strategy's series, on the pool's times.

    Attributes:
        returns: Each period's return over the bill rate.
        use: Each period's capital use, its gross exposure (``capital.gross``).
    """

    returns: tuple[float, ...]
    use: tuple[float, ...]


@dataclass(frozen=True)
class Step:
    """One step of the greedy selection.

    Attributes:
        pool: The pool's members before the step.
        scores: Each candidate's score, with the spread of its draws as its error.
        low: Each candidate's 5% quantile of its draws, or None with no draw.
        chosen: The strategy added, or None when the selection stopped.
    """

    pool: tuple[str, ...]
    scores: dict[str, Estimate]
    low: dict[str, float | None]
    chosen: str | None


def member(run: Run) -> Member:
    """A run's member: its returns over its bills, and its gross exposure.

    Args:
        run: The run. With no bills, its returns are taken raw.

    Returns:
        The member.
    """
    bills = run.bills or (0.0,) * len(run.returns)
    excess = tuple(r - b for r, b in zip(run.returns, bills, strict=True))
    return Member(excess, tuple(gross(run)))


def achievable(members: Sequence[Member], risk: float, cap: float) -> float:
    """The pool's achievable return: its mean excess return, scaled to the risk or the cap.

    Args:
        members: The pool's members, each on the same periods.
        risk: The risk target, $\\sigma^*$, per period.
        cap: The cap on capital use, $L$.

    Returns:
        $k\\,\\mu_P$, per period. A pool that is empty or holds nothing has 0.
        ``crash.weights`` raises ValueError when a member's returns have no spread.
    """
    if not members:
        return 0.0
    ws = weights([m.returns for m in members])
    named = {str(i): m for i, m in enumerate(members)}
    use = pool_use({k: m.use for k, m in named.items()}, {str(i): w for i, w in enumerate(ws)})
    peak = max(use)  # weights needs 2 periods or more, so the use isn't empty
    if peak <= 0:
        return 0.0
    # weights gives one weight per member, so ``strict`` can't fail here.
    returns = [sum(w * m.returns[t] for w, m in zip(ws, members, strict=True))  # pragma: no mutate
               for t in range(len(use))]  # fmt: skip
    spread = statistics.pstdev(returns)
    k = min(risk / spread if spread > 0 else math.inf, cap / peak)
    return k * statistics.fmean(returns)


def score(candidate: str, pool: Sequence[str], members: Mapping[str, Member], risk: float,
          cap: float) -> float:  # fmt: skip
    """The rise in the pool's achievable return when ``candidate`` joins it.

    Args:
        candidate: The strategy's id.
        pool: The pool's members' ids.
        members: Every strategy's series, by its id.
        risk: The risk target, per period.
        cap: The cap on capital use.

    Returns:
        $A(P \\cup \\{s\\}) - A(P)$.
    """
    before = [members[s] for s in pool]
    return achievable([*before, members[candidate]], risk, cap) - achievable(before, risk, cap)


def _drawn(members: Mapping[str, Member], idx: list[int]) -> dict[str, Member]:
    """Every member on some drawn periods.

    Args:
        members: The members.
        idx: The drawn periods.

    Returns:
        The members on those periods, in that order.
    """
    return {s: Member(tuple(m.returns[i] for i in idx), tuple(m.use[i] for i in idx))
            for s, m in members.items()}  # fmt: skip


def _quantile(values: Sequence[float], share: float) -> float:
    """A quantile of some values: the value at the share's rank, rounded down.

    Args:
        values: The values, at least 1.
        share: The share, in [0, 1].

    Returns:
        The value.
    """
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, math.floor(share * len(ordered)))]


def _beats(a: Sequence[float | None], b: Sequence[float | None]) -> bool:
    """Whether a beats b in at least :data:`LEVEL` of the draws where both have a score.

    Args:
        a: One candidate's score in each draw, None where it has none.
        b: Another's, on the same draws.

    Returns:
        True if a ranks above b.
    """
    both = [(x, y) for x, y in zip(a, b, strict=True) if x is not None and y is not None]
    return bool(both) and sum(x > y for x, y in both) >= LEVEL * len(both)


def _step(pool: list[str], left: list[str], members: Mapping[str, Member], risk: float,
          cap: float, draws: list[list[int]], ties: Ties | None) -> Step:  # fmt: skip
    """One step: score every candidate on the sample and on each draw, then choose one.

    Args:
        pool: The pool's members.
        left: The candidates.
        members: Every strategy's series.
        risk: The risk target, per period.
        cap: The cap on capital use.
        draws: The bootstrap's drawn periods.
        ties: The crash correlation and down beta of a candidate with the pool at this step,
            for ties, or None.

    Returns:
        The step. Its choice is None when no candidate's 5% quantile is above 0.
    """
    per: dict[str, list[float | None]] = {s: [] for s in left}
    for idx in draws:
        sample = _drawn(members, idx)
        for s in left:
            value = None
            with contextlib.suppress(ValueError):  # a member with no spread in this draw
                value = score(s, pool, sample, risk, cap)
            per[s].append(value)
    scores, low = {}, {}
    for s in left:
        found = [v for v in per[s] if v is not None]
        error = statistics.stdev(found) if len(found) > 1 else None
        scores[s] = Estimate(score(s, pool, members, risk, cap), error)
        low[s] = _quantile(found, LOW) if found else None
    able = [s for s in left if (low[s] or 0.0) > 0]
    if not able:
        return Step(tuple(pool), scores, low, None)
    best = max(able, key=lambda s: (scores[s].value, s))
    tied = [s for s in able if s == best or not _beats(per[best], per[s])]
    worst = (math.inf, math.inf)
    breaks = {s: (ties(pool, s) if ties else None) or worst for s in tied}
    chosen = min(tied, key=lambda s: (*breaks[s], s))
    return Step(tuple(pool), scores, low, chosen)


def select(members: Mapping[str, Member], start: Sequence[str], risk: float, cap: float,
           *, reps: int = 1000, seed: int = 0,
           ties: Ties | None = None) -> list[Step]:  # fmt: skip
    """Greedy selection: add the best strategy, recompute, and repeat until none adds.

    Every step uses the same bootstrap draws, so its scores are paired. The pool that the
    selection starts from is part of the record, because a greedy pool depends on it.

    Args:
        members: Every strategy's series, by its id, each on the same periods.
        start: The pool's members at the start.
        risk: The risk target, per period.
        cap: The cap on capital use.
        reps: The number of bootstrap draws.
        seed: The random seed.
        ties: A candidate's crash correlation with the pool at the step (#594) and its down
            beta (#593), lowest first, which break a tie (#609). A candidate for which it
            gives None ranks last among those it ties with.

    Returns:
        Each step, the last with no choice, unless every strategy joined.

    Raises:
        ValueError: The series differ in length, or a start member is unknown.
    """
    lengths = {len(m.returns) for m in members.values()} | {len(m.use) for m in members.values()}
    if len(lengths) > 1:
        raise ValueError("every member's series must be on the same periods")
    unknown = sorted(set(start) - set(members))
    if unknown:
        raise ValueError(f"the start pool has unknown members: {', '.join(unknown)}")
    if not members:
        return []
    n = lengths.pop()
    # One set of draws for every step and candidate, so that their scores are paired.
    rng = random.Random(seed)
    draws = [stationary(n, Q, rng) for _ in range(reps)] if n else []
    # Add the chosen strategy, and score the rest again against the larger pool.
    pool, steps = list(start), []
    left = sorted(set(members) - set(start))
    while left:
        step = _step(pool, left, members, risk, cap, draws, ties)
        steps.append(step)
        if step.chosen is None:
            break
        pool.append(step.chosen)
        left.remove(step.chosen)
    return steps


def record(ledger: Ledger, name: str, steps: Sequence[Step], now: datetime,
           agent: str = "") -> list[Trial]:  # fmt: skip
    """Write each strategy scored at each step as a trial of the pool, in its own family.

    Args:
        ledger: The trial ledger.
        name: The pool's name. The family is "pool-<name>".
        steps: The selection's steps.
        now: When it ran.
        agent: Who ran it.

    Returns:
        The trials, one per candidate per step. Each has its step, the candidate, its
        score, whether it was chosen, and its 5% quantile when it has one.
    """
    choices: list[dict[str, Value]] = []
    for k, step in enumerate(steps):
        for s, e in sorted(step.scores.items()):
            chosen: dict[str, Value] = {"step": k, "candidate": s, "score": e.value,
                                        "chosen": s == step.chosen}  # fmt: skip
            low = step.low[s]
            if low is not None:  # a candidate with no draw has no quantile
                chosen["low"] = low
            choices.append(chosen)
    return ledger.add_all(f"pool-{name}", choices, now, agent=agent)
