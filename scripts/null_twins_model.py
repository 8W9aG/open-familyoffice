"""Null twins of the recorded strategies, and a climb fast enough to test with them (#4823).

``null_twins_study.py`` runs these over the registry's backtest records. Nothing here reads a
file.

A null twin (:func:`twin`) copies one strategy's days and exposures. Its returns lose their
mean, and each block of them gets a random sign. So the twin has its strategy's volatility,
idle days and capital use, and no skill. A climb that admits a twin admits luck.

``climb_pool.step`` scores one candidate at a time. :func:`scored` gives the same scores for
every candidate at once: it runs ``sleeve_pool.pooled`` as arrays, with one row a candidate.
:func:`climb` then follows the rules of ``climb_pool.climb``. The tests hold the two equal.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from open_familyoffice.evaluation.crash import Q
from open_familyoffice.evaluation.pool_score import LOW
from open_familyoffice.evaluation.stats.bootstrap import stationary
from open_familyoffice.pooling.climb_pool import Calendar
from open_familyoffice.pooling.pool_spec import BAND
from open_familyoffice.pooling.regimes import parent
from open_familyoffice.pooling.sleeve_pool import spans
from open_familyoffice.pooling.sleeves import Sleeve

BLOCK = 21  # the periods that share one sign: a month of trading days
CHUNK = 2500  # the candidates scored at once, which bounds the memory
TOP = 64  # the days of highest use that :func:`peaks` looks at first
TWIN = "~null"  # the ending of a twin's id, before any regime's


def twin(sleeve: Sleeve, rng: np.random.Generator, block: int = BLOCK) -> Sleeve:
    """A null twin: the sleeve with no mean, and a random sign for each block of its periods.

    Args:
        sleeve: The sleeve.
        rng: The source of the signs, and of the place where the first block ends.
        block: The periods in a block.

    Returns:
        The twin. A period out of the market with no return keeps a return of 0.
    """
    x, used = np.array(sleeve.excess), np.array(sleeve.exposures)
    active = (used > 0) | (x != 0)
    if active.any():
        x = np.where(active, x - x[active].mean(), 0.0)
    blocks = (np.arange(len(x)) + int(rng.integers(block))) // block
    signs = rng.choice([-1.0, 1.0], size=len(x) // block + 2)
    return Sleeve(sleeve.days, tuple((x * signs[blocks]).tolist()), sleeve.exposures, "null")


def twins(sleeves: Mapping[str, Sleeve], seed: int) -> dict[str, Sleeve]:
    """One null twin of each sleeve, each with its own signs.

    Args:
        sleeves: Each sleeve, by its id.
        seed: The random seed.

    Returns:
        Each twin, by its strategy's id with :data:`TWIN` after it.
    """
    rng = np.random.default_rng(seed)
    return {f"{s}{TWIN}": twin(sleeves[s], rng) for s in sorted(sleeves)}


def is_null(candidate: str) -> bool:
    """Whether a candidate is a twin, gated by a regime or not.

    Args:
        candidate: The candidate's id.

    Returns:
        True for a twin.

    Examples:
        >>> is_null("a~null"), is_null("a~null@calm"), is_null("a@calm")
        (True, True, False)
    """
    return parent(candidate).endswith(TWIN)


@dataclass(frozen=True)
class Grid:
    """Every candidate's run as arrays: one row a calendar day, one column a candidate.

    Attributes:
        ids: The candidates, one a column.
        excess: The return over the bills, at the candidate's size.
        exposures: The exposure of the candidate's period that covers the day, or 0.
        inside: Whether the day is in the candidate's dates.
        starts: Whether one of the candidate's periods starts on the day.
    """

    ids: tuple[str, ...]
    excess: np.ndarray
    exposures: np.ndarray
    inside: np.ndarray
    starts: np.ndarray


def grid(cal: Calendar) -> Grid:
    """A calendar's candidates as arrays.

    Args:
        cal: The calendar.

    Returns:
        The grid, with the candidates in the order of their ids.
    """
    ids = tuple(sorted(cal.sleeves))
    shape = (len(cal.days), len(ids))
    excess, exposures = np.zeros(shape), np.zeros(shape)
    inside, starts = np.zeros(shape, dtype=bool), np.zeros(shape, dtype=bool)
    covers: dict[tuple[str, ...], np.ndarray] = {}  # a strategy, its twin and gates share days
    for j, s in enumerate(ids):
        own = cal.sleeves[s].days
        if own not in covers:
            covers[own] = np.array([-1 if k is None else k for k in spans(own, cal.days)])
        k = covers[own]
        excess[:, j] = cal.excess[s]
        inside[:, j] = k >= 0
        exposures[:, j] = np.where(k >= 0, np.array(cal.exposures[s])[k], 0.0)
        starts[:, j] = (k >= 0) & (k != np.concatenate(([-1], k[:-1])))
    return Grid(ids, excess, exposures, inside, starts)


def beside(a: Grid, b: Grid) -> Grid:
    """Two grids on the same days as one.

    Args:
        a: The first grid.
        b: The second.

    Returns:
        The grid with the columns of ``a``, then those of ``b``.
    """
    return Grid(a.ids + b.ids, np.hstack([a.excess, b.excess]),
                np.hstack([a.exposures, b.exposures]), np.hstack([a.inside, b.inside]),
                np.hstack([a.starts, b.starts]))  # fmt: skip


def take(g: Grid, columns: Sequence[int]) -> Grid:
    """Some of a grid's candidates.

    Args:
        g: The grid.
        columns: The candidates' columns.

    Returns:
        The grid with only those columns, in their order.
    """
    js = list(columns)
    return Grid(tuple(g.ids[j] for j in js), g.excess[:, js], g.exposures[:, js], g.inside[:, js],
                g.starts[:, js])  # fmt: skip


def paths(g: Grid, pool: Sequence[int], left: Sequence[int],
          budget: float) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The shared pool of ``pool`` and one candidate more, for every candidate at once.

    It follows ``sleeve_pool.pooled`` with no bills, no charge and no cap on one sleeve.

    Args:
        g: The grid.
        pool: The pool's columns.
        left: The candidates' columns.
        budget: The capital that the pool shares.

    Returns:
        The return over the bills and the capital in use: one row a day, one column a
        candidate.
    """
    columns = np.array([[*pool, c] for c in left], dtype=int)
    size, capital = np.zeros(columns.shape), np.zeros(columns.shape)
    wealth = np.ones(len(left))
    returns = np.zeros((len(g.excess), len(left)))
    used = np.zeros_like(returns)
    for t in range(len(g.excess)):
        demand, inside, starts = g.exposures[t][columns], g.inside[t][columns], g.starts[t][columns]
        size, capital = size * inside, capital * inside  # past its last date, its capital is free
        asks = np.where(starts, np.minimum(demand, budget), 0.0)
        total = asks.sum(axis=1)
        free = np.maximum(budget - np.where(starts, 0.0, capital).sum(axis=1), 0.0)
        cut = np.where(total > free, free / np.where(total > 0, total, 1.0), 1.0)
        given = asks * cut[:, None]
        asking = starts & (demand > 0)
        new = np.where(asking, given / np.where(demand > 0, demand, 1.0), size)
        keep = asking & (capital > 0) & (size <= new) & (new <= size * (1 + BAND))
        capital = np.where(starts, np.where(keep, size * demand, given), capital)
        size = np.where(keep, size, new)
        alive = wealth > 0  # a ruined pool holds nothing
        r = np.maximum((size * g.excess[t][columns]).sum(axis=1), -1.0) * alive
        wealth = wealth * (1 + r)
        returns[t], used[t] = r, (size * demand).sum(axis=1) * alive
    return returns, used


def drawn(days: int, reps: int, seed: int) -> np.ndarray:
    """How often each day is in each draw of the climb's bootstrap.

    Args:
        days: The calendar's days.
        reps: The draws.
        seed: The seed. The draws are those of ``climb_pool.climb`` with this seed.

    Returns:
        One row a draw, one column a day.
    """
    rng = random.Random(seed)
    return np.array([np.bincount(stationary(days, Q, rng), minlength=days) for _ in range(reps)],
                    dtype=float)  # fmt: skip


def _scaled(mean: np.ndarray, spread: np.ndarray, peak: np.ndarray, risk: float,
            cap: float) -> np.ndarray:  # fmt: skip
    """The achievable return from a pool's mean, spread and peak use (``climb_pool.achievable``).

    Args:
        mean: The mean excess return a day.
        spread: Its standard deviation.
        peak: The peak capital in use.
        risk: The risk target, a day.
        cap: The cap on capital use.

    Returns:
        The achievable return a day, or 0 with neither spread nor use.
    """
    k = np.minimum(np.where(spread > 0, risk / np.where(spread > 0, spread, 1.0), math.inf),
                   np.where(peak > 0, cap / np.where(peak > 0, peak, 1.0), math.inf))  # fmt: skip
    out: np.ndarray = np.where(np.isfinite(k), k, 0.0) * mean
    return out


def peaks(use: np.ndarray, hit: np.ndarray) -> np.ndarray:
    """The peak capital in use of each pool on each draw.

    Almost every draw holds one of a pool's :data:`TOP` highest days. So only a draw that holds
    none of them reads every day.

    Args:
        use: The capital in use, one row a day, one column a pool.
        hit: Whether each draw holds each day, one row a draw.

    Returns:
        One row a draw, one column a pool.
    """
    out = np.empty((len(hit), use.shape[1]))
    top = min(TOP, len(use))
    for c, own in enumerate(use.T):
        days = np.argpartition(own, -top)[-top:]
        days = days[np.argsort(-own[days])]
        held = hit[:, days]
        out[:, c] = own[days[held.argmax(axis=1)]]
        none = ~held.any(axis=1)
        if none.any():
            out[none, c] = np.where(hit[none], own, -math.inf).max(axis=1)
    return out


@dataclass(frozen=True)
class Terms:
    """What a climb is run with.

    Attributes:
        risk: The risk target, a day.
        cap: The cap on capital use.
        counts: The bootstrap's draws (:func:`drawn`).
    """

    risk: float
    cap: float
    counts: np.ndarray


def scored(g: Grid, pool: Sequence[int], left: Sequence[int], terms: Terms,
           floor: bool = True) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The achievable return of the pool with each candidate, on the sample and on each draw.

    Args:
        g: The grid.
        pool: The pool's columns.
        left: The candidates' columns.
        terms: The climb's terms.
        floor: Whether to score the draws, which only the floor reads.

    Returns:
        One value a candidate, and one row a draw. The rows are none without the floor.
    """
    if len(left) > CHUNK:
        parts = [scored(g, pool, left[i:i + CHUNK], terms, floor)
                 for i in range(0, len(left), CHUNK)]  # fmt: skip
        return np.concatenate([w for w, _ in parts]), np.hstack([d for _, d in parts])
    r, use = paths(g, pool, left, terms.cap)
    whole = _scaled(r.mean(axis=0), r.std(axis=0), use.max(axis=0), terms.risk, terms.cap)
    if not floor:
        return whole, np.zeros((0, len(left)))
    n = len(r)
    mean = terms.counts @ r / n
    spread = np.sqrt(np.maximum(terms.counts @ (r * r) / n - mean * mean, 0.0))
    peak = peaks(use, terms.counts > 0)
    return whole, _scaled(mean, spread, peak, terms.risk, terms.cap)


@dataclass(frozen=True)
class Step:
    """One step of a climb.

    Attributes:
        pool: The pool's columns before the step.
        left: The candidates' columns.
        scores: Each candidate's score: the rise in the pool's achievable return.
        able: Whether each candidate may join.
        chosen: The column added, or None when the climb stopped.
    """

    pool: tuple[int, ...]
    left: tuple[int, ...]
    scores: np.ndarray
    able: np.ndarray
    chosen: int | None


def rises(g: Grid, pool: Sequence[int], left: Sequence[int], terms: Terms,
          floor: bool = True) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """Each candidate's score against the pool, and whether it may join.

    Args:
        g: The grid.
        pool: The pool's columns.
        left: The candidates' columns.
        terms: The climb's terms.
        floor: Whether a score's 5% bootstrap quantile must be above 0. If not, the score must.

    Returns:
        The scores, and whether each candidate may join.
    """
    before, base = 0.0, np.zeros((1, 1))
    if pool:
        whole, base = scored(g, pool[:-1], pool[-1:], terms, floor)
        before = float(whole[0])
    after, draws = scored(g, pool, left, terms, floor)
    rise = after - before
    return rise, np.quantile(draws - base, LOW, axis=0) > 0 if floor else rise > 0


def climb(g: Grid, terms: Terms, *, floor: bool = True, most: int | None = None,
          tick: Callable[[Step], None] | None = None) -> list[Step]:  # fmt: skip
    """The greedy climb of ``climb_pool.climb`` over a grid.

    Args:
        g: The grid, with every candidate.
        terms: The climb's terms.
        floor: Whether a candidate needs its 5% bootstrap quantile above 0 to join.
        most: The most members, or None for no limit.
        tick: Called with each step when it ends, or None.

    Returns:
        Each step. The last has no choice, unless the climb had no candidate left or reached
        ``most``.
    """
    pool: list[int] = []
    steps: list[Step] = []
    left = sorted(range(len(g.ids)), key=lambda j: g.ids[j])  # a tie goes to the lower id
    while left and (most is None or len(pool) < most):
        scores, able = rises(g, pool, left, terms, floor)
        best = int(np.argmax(np.where(able, scores, -math.inf))) if able.any() else None
        chosen = None if best is None else left[best]
        steps.append(Step(tuple(pool), tuple(left), scores, able, chosen))
        if tick is not None:
            tick(steps[-1])
        if chosen is None:
            break
        pool.append(chosen)
        own = parent(g.ids[chosen])
        left = [j for j in left if parent(g.ids[j]) != own]  # one variant a strategy
    return steps


def decoys(real: Grid, steps: Sequence[Step], null: Grid, terms: Terms) -> list[dict[str, int]]:
    """Score null twins at each step of a real climb, and admit none.

    Args:
        real: The real climb's grid.
        steps: Its steps.
        null: The twins' grid, on the same days.
        terms: The climb's terms.

    Returns:
        For each step: the twins scored, those that pass the floor, and those that pass it
        with a higher score than the strategy that the step chose.
    """
    members = max((s.pool for s in steps), key=len, default=())  # each step's pool starts it
    both = beside(take(real, members), null)
    left = range(len(members), len(both.ids))
    rows = []
    for s in steps:
        scores, able = rises(both, range(len(s.pool)), left, terms)
        bar = -math.inf if s.chosen is None else float(s.scores[s.left.index(s.chosen)])
        rows.append({"scored": len(left), "pass": int(able.sum()),
                     "beat": int((able & (scores > bar)).sum())})  # fmt: skip
    return rows
