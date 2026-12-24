"""The purge study's follow-up (#738): which splits leak, and does the leak follow the states?

The main study found a leak that no purge or embargo removed. Purged five-fold scores of
ridge regression stayed above the forward score at the monthly and quarterly horizons. Its
hypothesis was two-sided training. A test block with training data on both sides could gain
from structure that outlasts the embargo, such as the slow state series.

- ``split``: ridge regression on simulated paths with no signal, scored four ways. These
  are purged five-fold and two-fold, both with a year's embargo, and an expanding
  walk-forward. The fourth is CPCV with six groups and two in each test. The state series'
  half-life and the longest feature window vary, so the leak can follow them, or not.
- ``real``: the same four splits on the S&P 500's daily price returns. Each window has ten
  years scored, a year's gap and ten years forward. A window starts every five years.

Run it with ``uv run python scripts/purge_followup.py``. It adds its lines to
``papers/purge-embargo/results.jsonl``, and keeps the main study's.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))

from purge_experiments import DAYS, OUT, labels, path, predict, rank_ic  # noqa: E402

from open_familyoffice.evaluation.stats.splits import Split, cpcv, purged_kfold, walk_forward  # noqa: E402

REPLICATES = 200  # replicates per simulated cell, as in the main study
EMBARGO = DAYS  # a year's embargo for the k-fold and CPCV splits, the main study's longest
SPLITS = ("kfold5", "kfold2", "walk", "cpcv")
STATE_LIVES = (21, 252, 1008)  # the state series' half-lives in days
LONGEST = (63, 252)  # the longest feature window in days
SHORT = (5, 21)  # the feature windows that every setting keeps
PART, GAP = 10, 1  # years scored and forward, and the year between them
STEP = 5  # years between the starts of the real windows
INDEX = "^GSPC"  # the S&P 500's price index on Yahoo, daily from 1927
CACHE = Path.home() / ".cache" / "open-familyoffice" / "purge-real"  # never committed
Array = np.ndarray
Rng = np.random.Generator


@dataclass(frozen=True)
class Cell:
    """One setting of the follow-up.

    Attributes:
        experiment: "split" or "real".
        horizon: The label's name, "monthly" or "quarterly".
        h: The label's length in days.
        state_life: The state series' half-life in days, or 0 for real data.
        longest: The longest feature window in days.
    """

    experiment: str
    horizon: str
    h: int
    state_life: int = 0
    longest: int = 252


def seed(cell: Cell) -> int:
    """The seed of a cell, from its settings.

    Args:
        cell: The cell.

    Returns:
        The seed.
    """
    return zlib.crc32(json.dumps(asdict(cell), sort_keys=True).encode())


def features(r: Array, longest: int) -> Array:
    """Trailing means over 5, 21 and ``longest`` days, and the 21-day deviation.

    Args:
        r: The returns.
        longest: The longest window in days.

    Returns:
        An array of shape (bars, 4). Rows before the longest window are NaN.
    """
    c = np.concatenate([[0.0], np.cumsum(r)])
    c2 = np.concatenate([[0.0], np.cumsum(r**2)])
    out = np.full((r.size, len(SHORT) + 2), np.nan)
    for j, w in enumerate((*SHORT, longest)):
        out[w - 1 :, j] = (c[w:] - c[:-w]) / w
    mean = (c[21:] - c[:-21]) / 21
    out[20:, -1] = np.sqrt(np.maximum((c2[21:] - c2[:-21]) / 21 - mean**2, 0.0))
    return out


def states(rng: Rng, bars: int, life: int) -> Array:
    """Two slow state series with no signal, AR(1) with a half-life of ``life`` days.

    Args:
        rng: The random generator.
        bars: The bars.
        life: The half-life in days.

    Returns:
        An array of shape (bars, 2), each column with unit deviation.
    """
    phi = 0.5 ** (1 / life)
    shocks = math.sqrt(1 - phi**2) * rng.standard_normal((bars, 2))
    out = np.empty((bars, 2))
    out[0] = rng.standard_normal(2)
    for t in range(1, bars):
        out[t] = phi * out[t - 1] + shocks[t]
    return out


def splits(n: int, h: int) -> dict[str, list[Split]]:
    """The four splits of ``n`` observations with labels of ``h`` bars.

    Args:
        n: The observations scored.
        h: The label's length, which is the purge.

    Returns:
        Each split's folds, by name: :data:`SPLITS`. The walk-forward trains on the first
        two years, then tests each next year on all the years before it.
    """
    return {
        "kfold5": purged_kfold(n, 5, h, EMBARGO),
        "kfold2": purged_kfold(n, 2, h, EMBARGO),
        "walk": walk_forward(n, 2 * DAYS, DAYS, h, expanding=True),
        "cpcv": cpcv(n, 6, 2, h, EMBARGO),
    }


def scores(x: Array, y: Array, h: int) -> dict[str, float]:
    """Ridge regression's scores under each split: per fold, pooled, and the folds' length.

    Args:
        x: The scored part's features.
        y: Its labels.
        h: The label's length.

    Returns:
        By ``<split>``: the mean of the test folds' rank correlations. By ``<split>:pooled``:
        the rank correlation of every out-of-fold prediction at once, each observation's
        first. By ``<split>:length``: the test folds' mean length.
    """
    out = {}
    for name, folds in splits(y.size, h).items():
        each, pred = [], np.full(y.size, np.nan)
        for split in folds:
            train, test = list(split.train), list(split.test)
            p = predict("ridge", x[train], y[train], x[test])
            each.append(rank_ic(p, y[test]))
            fresh = np.isnan(pred[test])  # CPCV tests a group more than once: keep the first
            pred[np.array(test)[fresh]] = p[fresh]
        seen = ~np.isnan(pred)
        out[name], out[f"{name}:pooled"] = float(np.mean(each)), rank_ic(pred[seen], y[seen])
        out[f"{name}:length"] = float(np.mean([len(s.test) for s in folds]))
    return out


def blocks(pred: Array, y: Array, length: float) -> float:
    """The mean rank correlation over consecutive blocks of about ``length`` observations.

    Args:
        pred: The forward predictions.
        y: The forward labels.
        length: The blocks' length, as the split's test folds.

    Returns:
        The mean of the blocks' scores, which a split's per-fold score is comparable with.
    """
    count = max(1, round(y.size / length))
    edges = np.linspace(0, y.size, count + 1).astype(int)
    pairs = zip(edges, edges[1:], strict=False)
    return float(np.mean([rank_ic(pred[a:b], y[a:b]) for a, b in pairs]))


def window(x: Array, y: Array, start: int, h: int) -> dict[str, float]:
    """The four splits' scores on one scored part, and the forward score, by name.

    Args:
        x: The features of the whole path.
        y: Its labels.
        start: The scored part's first bar.
        h: The label's length.

    Returns:
        :func:`scores`, and ``forward``: ridge fitted on all the scored part and scored on
        the part that starts a year after it ends. Also ``<split>:forward``: the same
        forward predictions scored in blocks as long as the split's test folds.
    """
    part = PART * DAYS
    fit = slice(start, start + part - h)  # its labels end inside the part
    ahead = slice(start + part + GAP * DAYS, start + 2 * part + GAP * DAYS)
    out = scores(x[fit], y[fit], h)
    pred = predict("ridge", x[fit], y[fit], x[ahead])
    out["forward"] = rank_ic(pred, y[ahead])
    for name in SPLITS:
        out[f"{name}:forward"] = blocks(pred, y[ahead], out[f"{name}:length"])
    return out


def simulated(cell: Cell, rng: Rng) -> dict[str, float]:
    """One simulated path's scores: returns with no signal, and two slow states.

    Args:
        cell: A ``split`` cell.
        rng: The random generator.

    Returns:
        :func:`window` of the path.
    """
    warm = max(LONGEST)
    bars = warm + 2 * PART * DAYS + GAP * DAYS + cell.h
    r = path(rng, bars, 1, 0)
    x = np.hstack([features(r, cell.longest), states(rng, bars, cell.state_life)])
    return window(x, labels(r, cell.h), warm, cell.h)


def summary(cell: Cell, rows: list[dict[str, float]]) -> dict[str, object]:
    """Each split's three leaks over the forward score, each with its 95% interval.

    ``leak`` compares the mean of the fold scores with one forward score, as the main study
    did. ``matched`` scores the forward part in blocks as long as the split's test folds.
    ``pooled`` compares the pooled out-of-fold score with the one forward score.

    Args:
        cell: The cell.
        rows: One :func:`window` per replicate, or per real window.

    Returns:
        The cell's line.
    """
    forward = np.array([r["forward"] for r in rows])
    out = asdict(cell) | {"replicates": len(rows), "forward": round(float(forward.mean()), 4)}
    for name in SPLITS:
        pairs = {"leak": (name, "forward"), "matched": (name, f"{name}:forward"),
                 "pooled": (f"{name}:pooled", "forward")}  # fmt: skip
        out[name] = {"length": round(float(np.mean([r[f"{name}:length"] for r in rows])))}
        for kind, (cv, fwd) in pairs.items():
            gap = np.array([r[cv] - r[fwd] for r in rows])
            half = 1.96 * gap.std(ddof=1) / math.sqrt(gap.size)
            out[name][kind] = round(float(gap.mean()), 4)
            out[name][f"{kind}_ci"] = [round(float(gap.mean() - half), 4),
                                       round(float(gap.mean() + half), 4)]  # fmt: skip
    return out


def load() -> Array:  # pragma: no cover (it reads Yahoo over the network)
    """The S&P 500's daily price returns, from the cache or from Yahoo.

    Returns:
        The returns, in time order, to the end of 2025.
    """
    file = CACHE / "gspc.json"
    if not file.is_file():
        import yfinance

        frame = yfinance.Ticker(INDEX).history(start="1927-12-30", end="2026-01-01")
        CACHE.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps([float(v) for v in frame["Close"].dropna()]))
    closes = np.array(json.loads(file.read_text()))
    return np.asarray(closes[1:] / closes[:-1] - 1)


def starts(bars: int, h: int) -> list[int]:
    """The real windows' first bars: after a year's warm-up, then every :data:`STEP` years.

    Args:
        bars: The series' length.
        h: The label's length.

    Returns:
        Each window's first bar, where the whole window fits.
    """
    span = 2 * PART * DAYS + GAP * DAYS + h
    return list(range(DAYS, bars - span + 1, STEP * DAYS))


def run(cell: Cell) -> dict[str, object]:  # pragma: no cover (the network, and minutes)
    """Run one cell.

    Args:
        cell: The cell.

    Returns:
        Its line.
    """
    if cell.experiment == "real":
        r = load()
        x, y = features(r, cell.longest), labels(r, cell.h)
        return summary(cell, [window(x, y, s, cell.h) for s in starts(r.size, cell.h)])
    rng = np.random.default_rng(seed(cell))
    return summary(cell, [simulated(cell, rng) for _ in range(REPLICATES)])


def cells() -> list[Cell]:
    """Every cell of the follow-up.

    Returns:
        The cells: the simulated grid, then the real cells.
    """
    out = [Cell("split", name, h, life, w) for name, h in (("monthly", 21), ("quarterly", 63))
           for life in STATE_LIVES for w in LONGEST]  # fmt: skip
    return out + [Cell("real", name, h) for name, h in (("monthly", 21), ("quarterly", 63))]


def merge(old: list[dict], new: list[dict]) -> list[dict]:
    """The main study's lines, then the follow-up's, replacing any earlier follow-up lines.

    Args:
        old: The results file's lines.
        new: The follow-up's lines.

    Returns:
        The lines to write.
    """
    return [line for line in old if line["experiment"] not in ("split", "real")] + new


def main() -> None:  # pragma: no cover (it runs the study)
    """Run every cell in parallel, and add the lines to the results file."""
    with ProcessPoolExecutor(max_workers=8) as pool:
        new = list(pool.map(run, cells()))
    old = [json.loads(line) for line in OUT.read_text().splitlines()]
    OUT.write_text("".join(json.dumps(line) + "\n" for line in merge(old, new)))


if __name__ == "__main__":
    main()
