"""How long a purge and an embargo keep cross-validation clean, by horizon (#31, RQ4).

Each replicate draws one long path of returns. It scores a model on the first part by
purged k-fold (``open_familyoffice.evaluation.stats.splits.purged_kfold``). Then it fits
the same model on all of that part, and scores it on a later stretch of the path. The gap
between the two scores is the leak: with a clean split, the two agree on average.

The world:

- Returns rₜ = mₜ + eₜ, with Normal noise eₜ. The drift mₜ is an AR(1) process with a stated
  half-life, or zero. A drift gives neighbouring labels a common part.
- Features at t, from returns up to t: trailing means over :data:`WINDOWS` bars, and a
  trailing deviation. Two slow state series stand for features such as a rate level. They
  are AR(1) with a half-life of :data:`STATE_LIFE` days, and independent of the returns. They
  carry no signal, but they tell a flexible learner when an observation was made. The
  label of t is the sum of the next h returns.
- Three learners: ridge regression, and k-nearest neighbours on every feature. The third
  is a "time-keyed" k-nearest neighbours on the slow states only. It finds the observations
  made near the same time, so it is an upper bound for a learner that memorises.
- Beside purged k-fold, a shuffled k-fold assigns observations to folds at random, with
  no purge. That is the common mistake that the purge and the embargo prevent.
- The score is the rank correlation of the predictions with the labels, in each test
  fold and then averaged. The pooled score over all folds is kept too.

Run it with ``uv run python scripts/purge_experiments.py``. It writes
``papers/purge-embargo/results.jsonl``, one line per cell. Each cell's seed comes from
its settings.
"""

from __future__ import annotations

import json
import math
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from open_familyoffice.evaluation.stats.splits import purged_kfold

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "purge-embargo" / "results.jsonl"
SD = 0.01  # the noise's deviation per day
DRIFT_SHARE = 0.05  # the drift's stationary deviation, as a share of the noise's
WINDOWS = (5, 21, 63, 252)  # the trailing windows of the features, in days
YEARS = {1: 10, 7: 3}  # the years in each part of a path, by bars a day
DAYS = 252  # trading days a year
RIDGE = 1.0  # the ridge penalty on standardized features
NEIGHBOURS = 20  # k of the nearest-neighbour learner
STATES, STATE_LIFE = 2, 252  # the slow state series, and their half-life in days
REPLICATES = 200  # replicates per cell
EMBARGO_DAYS = (0, 21, 63, 126, 252)  # the embargoes in days, beside 0, h, 2h and 0.01T
LEARNERS = ("ridge", "knn", "time")
TIME_NEIGHBOURS = 5  # k of the time-keyed learner
Rng = np.random.Generator
Array = np.ndarray


@dataclass(frozen=True)
class Cell:
    """One setting.

    Attributes:
        experiment: "leak" for the purge and embargo grid, or "folds" for the k test.
        horizon: The horizon's name, such as "monthly".
        h: The label's length, in bars.
        per_day: Bars a day: 1, or 7 for hourly bars.
        half_life: The drift's half-life in days, or 0 for no drift.
        folds: The folds k.
    """

    experiment: str
    horizon: str
    h: int
    per_day: int
    half_life: int
    folds: int = 5


def seed(cell: Cell) -> int:
    """The seed of a cell, from its settings.

    Args:
        cell: The cell.

    Returns:
        The seed.
    """
    return zlib.crc32(json.dumps(asdict(cell), sort_keys=True).encode())


def path(rng: Rng, bars: int, per_day: int, half_life: int) -> Array:
    """One path of returns: noise plus an AR(1) drift with the stated half-life.

    Args:
        rng: The random generator.
        bars: The bars in the path.
        per_day: Bars a day. The noise's deviation per bar is SD/√per_day.
        half_life: The drift's half-life in days, or 0 for none.

    Returns:
        The returns.
    """
    sd = SD / math.sqrt(per_day)
    noise = sd * rng.standard_normal(bars)
    if not half_life:
        return noise
    phi = 0.5 ** (1 / (half_life * per_day))
    shocks = DRIFT_SHARE * sd * math.sqrt(1 - phi**2) * rng.standard_normal(bars)
    drift = np.empty(bars)
    drift[0] = DRIFT_SHARE * sd * rng.standard_normal()
    for t in range(1, bars):
        drift[t] = phi * drift[t - 1] + shocks[t]
    return np.asarray(noise + drift)


def features(r: Array, per_day: int) -> Array:
    """The features at each bar, from the returns up to it.

    Args:
        r: The returns.
        per_day: Bars a day, which scales the windows.

    Returns:
        An array of shape (bars, 5): the trailing means over :data:`WINDOWS` days, and the
        trailing deviation over 21 days. Rows before the longest window are NaN.
    """
    c = np.concatenate([[0.0], np.cumsum(r)])
    c2 = np.concatenate([[0.0], np.cumsum(r**2)])
    out = np.full((r.size, len(WINDOWS) + 1), np.nan)
    for j, days in enumerate(WINDOWS):
        w = days * per_day
        out[w - 1 :, j] = (c[w:] - c[:-w]) / w
    w = 21 * per_day
    mean = (c[w:] - c[:-w]) / w
    out[w - 1 :, -1] = np.sqrt(np.maximum((c2[w:] - c2[:-w]) / w - mean**2, 0.0))
    return out


def states(rng: Rng, bars: int, per_day: int) -> Array:
    """Slow state series with no signal: AR(1) with a half-life of :data:`STATE_LIFE` days.

    Args:
        rng: The random generator.
        bars: The bars in the path.
        per_day: Bars a day.

    Returns:
        An array of shape (bars, :data:`STATES`), each column with unit deviation.
    """
    phi = 0.5 ** (1 / (STATE_LIFE * per_day))
    shocks = math.sqrt(1 - phi**2) * rng.standard_normal((bars, STATES))
    out = np.empty((bars, STATES))
    out[0] = rng.standard_normal(STATES)
    for t in range(1, bars):
        out[t] = phi * out[t - 1] + shocks[t]
    return out


def labels(r: Array, h: int) -> Array:
    """The label of each bar: the sum of the next ``h`` returns, NaN where it runs out.

    Args:
        r: The returns.
        h: The horizon in bars.

    Returns:
        The labels.
    """
    c = np.concatenate([[0.0], np.cumsum(r)])
    out = np.full(r.size, np.nan)
    out[: r.size - h] = c[1 + h :] - c[1 : r.size - h + 1]
    return out


def predict(learner: str, x: Array, y: Array, new: Array) -> Array:
    """Fit a learner on (x, y) and predict at ``new``. Features use x's scale.

    Args:
        learner: "ridge", "knn", or "time" for k-nearest neighbours on the slow states.
        x: The training features.
        y: The training labels.
        new: The features to predict at.

    Returns:
        The predictions.
    """
    if learner == "time":
        x, new = x[:, -STATES:], new[:, -STATES:]
    mu, sd = x.mean(axis=0), x.std(axis=0)
    xs, ns = (x - mu) / sd, (new - mu) / sd
    if learner == "ridge":
        beta = np.linalg.solve(xs.T @ xs + RIDGE * np.eye(xs.shape[1]), xs.T @ (y - y.mean()))
        return np.asarray(y.mean() + ns @ beta)
    # The squared distances, from the expansion |a − b|² = |a|² − 2a·b + |b|².
    d = (ns**2).sum(axis=1)[:, None] - 2 * ns @ xs.T + (xs**2).sum(axis=1)[None, :]
    k = TIME_NEIGHBOURS if learner == "time" else NEIGHBOURS
    near = np.argpartition(d, k, axis=1)[:, :k]
    return np.asarray(y[near].mean(axis=1))


def rank_ic(a: Array, b: Array) -> float:
    """The rank correlation of two series.

    Args:
        a: One series.
        b: The other, of the same length.

    Returns:
        Spearman's correlation, with no ties expected.
    """
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def embargoes(cell: Cell, n: int) -> list[int]:
    """The embargoes of a cell, in bars: 0, h, 2h, 0.01n and :data:`EMBARGO_DAYS`.

    Args:
        cell: The cell.
        n: The observations in the scored part.

    Returns:
        The distinct embargoes, sorted.
    """
    days = [d * cell.per_day for d in EMBARGO_DAYS]
    return sorted({0, cell.h, 2 * cell.h, round(0.01 * n), *days})


def cv_score(
    learner: str, x: Array, y: Array, folds: int, purge: int, embargo: int
) -> tuple[float, float]:
    """The rank correlation of purged k-fold's out-of-fold predictions with the labels.

    Args:
        learner: "ridge" or "knn".
        x: The features of the scored part.
        y: Its labels.
        folds: k.
        purge: The purge in bars.
        embargo: The embargo in bars.

    Returns:
        The mean of the test folds' scores, and the score of all folds pooled.
    """
    pred, each = np.empty(y.size), []
    for split in purged_kfold(y.size, folds, purge, embargo):
        train, test = list(split.train), list(split.test)
        pred[test] = predict(learner, x[train], y[train], x[test])
        each.append(rank_ic(pred[test], y[test]))
    return float(np.mean(each)), rank_ic(pred, y)


def shuffled_score(learner: str, x: Array, y: Array, folds: int, rng: Rng) -> tuple[float, float]:
    """The same scores as :func:`cv_score`, with folds drawn at random and no purge.

    Args:
        learner: The learner.
        x: The features of the scored part.
        y: Its labels.
        folds: k.
        rng: The random generator.

    Returns:
        The mean of the test folds' scores, and the score of all folds pooled.
    """
    fold = rng.permutation(y.size) % folds
    pred, each = np.empty(y.size), []
    for f in range(folds):
        test, train = fold == f, fold != f
        pred[test] = predict(learner, x[train], y[train], x[test])
        each.append(rank_ic(pred[test], y[test]))
    return float(np.mean(each)), rank_ic(pred, y)


def replicate(cell: Cell, rng: Rng) -> dict[str, float]:
    """One path's scores: by purged k-fold for each purge and embargo, and forward.

    The scored part runs for :data:`YEARS` years after the features' first window. A gap of
    a year separates it from the forward part, which runs as long.

    Args:
        cell: The cell.
        rng: The random generator.

    Returns:
        Each score by its key: "<learner>:forward", and "<learner>:<purge>:<embargo>".
    """
    per_year = DAYS * cell.per_day
    warm, part = WINDOWS[-1] * cell.per_day, YEARS[cell.per_day] * per_year
    bars = warm + 2 * part + per_year + cell.h
    r = path(rng, bars, cell.per_day, cell.half_life)
    x = np.hstack([features(r, cell.per_day), states(rng, bars, cell.per_day)])
    y = labels(r, cell.h)
    # The scored part's labels end inside it, so no label reaches the gap.
    fit = slice(warm, warm + part - cell.h)
    ahead = slice(warm + part + per_year, warm + 2 * part + per_year)
    out = {}
    for learner in LEARNERS:
        forward = predict(learner, x[fit], y[fit], x[ahead])
        out[f"{learner}:forward"] = rank_ic(forward, y[ahead])
        fold, pooled = shuffled_score(learner, x[fit], y[fit], cell.folds, rng)
        out[f"{learner}:shuffled:0"], out[f"{learner}:shuffled:0:pooled"] = fold, pooled
        purges = (0, cell.h) if cell.experiment == "leak" else (cell.h,)
        for purge in purges:
            for embargo in embargoes(cell, fit.stop - fit.start):
                fold, pooled = cv_score(learner, x[fit], y[fit], cell.folds, purge, embargo)
                out[f"{learner}:{purge}:{embargo}"] = fold
                out[f"{learner}:{purge}:{embargo}:pooled"] = pooled
    return out


def _leak(scores: Array, forward: Array) -> dict[str, object]:
    """The mean of CV scores, and their mean leak over the forward scores, with its interval.

    Args:
        scores: One CV score per replicate.
        forward: The same replicates' forward scores.

    Returns:
        The mean score, the mean leak, and the leak's 95% interval.
    """
    leak = scores - forward
    half = 1.96 * leak.std(ddof=1) / math.sqrt(leak.size)
    mean = float(leak.mean())
    return {
        "cv": round(float(scores.mean()), 4),
        "leak": round(mean, 4),
        "ci": [round(mean - half, 4), round(mean + half, 4)],
    }


def run(cell: Cell) -> dict:
    """Run a cell's replicates, and summarise each leak: CV less forward.

    Args:
        cell: The cell.

    Returns:
        The cell's line: each learner's mean forward score, and for each purge and embargo
        the per-fold score's leak and the pooled score's leak.
    """
    rng = np.random.default_rng(seed(cell))
    reps = [replicate(cell, rng) for _ in range(REPLICATES)]
    out = asdict(cell) | {"replicates": REPLICATES, "leaks": []}
    for learner in LEARNERS:
        forward = np.array([r[f"{learner}:forward"] for r in reps])
        out[f"{learner}_forward"] = round(float(forward.mean()), 4)
        for key in reps[0]:
            name, *settings = key.split(":")
            if name != learner or len(settings) != 2:  # the forward and pooled keys
                continue
            shuffled = settings[0] == "shuffled"
            row = {"learner": learner, "split": "shuffled" if shuffled else "purged",
                   "purge": 0 if shuffled else int(settings[0]),
                   "embargo": int(settings[1])}  # fmt: skip
            row |= _leak(np.array([r[key] for r in reps]), forward)
            pooled = _leak(np.array([r[f"{key}:pooled"] for r in reps]), forward)
            row |= {f"pooled_{k}": v for k, v in pooled.items()}
            out["leaks"].append(row)
    return out


HORIZONS = (("quarterly", 63, 1), ("monthly", 21, 1), ("weekly", 5, 1), ("daily", 1, 1),
            ("hourly", 1, 7))  # fmt: skip
HALF_LIVES = (0, 21, 126)  # the drift's half-lives in days, 0 for none


def cells() -> list[Cell]:
    """Every cell of the study, in the order of the results file.

    Returns:
        The cells.
    """
    out = [Cell("leak", name, h, per_day, life) for name, h, per_day in HORIZONS
           for life in HALF_LIVES]  # fmt: skip
    out += [Cell("folds", "monthly", 21, 1, 126, k) for k in (2, 10, 20)]
    return out


def main() -> None:
    """Run every cell, in parallel, and write the results in the cells' order."""
    todo = cells()
    if len(sys.argv) > 1:  # a smoke run of the named horizons only
        todo = [c for c in todo if c.horizon in sys.argv[1:]]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=8) as pool:
        lines = list(pool.map(run, todo))
    # The follow-up's lines (scripts/purge_followup.py, #738) stay at the end.
    kept = [] if not OUT.is_file() else [
        line for line in map(json.loads, OUT.read_text().splitlines())
        if line["experiment"] not in ("leak", "folds")]  # fmt: skip
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines + kept))


if __name__ == "__main__":
    main()
