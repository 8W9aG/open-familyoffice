"""Which metrics before a source's date rank strategies by their results after it (#4412).

It reads ``results-units.jsonl`` (``scripts/metric_trial_measures.py``) and writes
``results.jsonl`` for the paper ``papers/metrics-after-publication``. The statistics are in
``scripts/metric_trial_ranks.py``.

    uv run python scripts/metric_trial_study.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, rankdata, spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from metric_trial_ranks import (  # noqa: E402
    ALPHA,
    GROUPINGS,
    MAIN,
    METRICS,
    OUTCOMES,
    REPS,
    SCREEN,
    SEED,
    Line,
    Table,
    cell,
    group_part,
    shares,
    table,
)

from open_familyoffice.evaluation.stats.selection import stepm  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "metrics-after-publication"
UNITS = PAPER / "results-units.jsonl"
CUTS = (None, -1.0, 0.0)  # the least Sharpe ratios before the date of the check on weak ones
LONG = 3.0  # years on each side, for the check on long splits
FEWER = 999  # samples for the ranks inside markets, which are slow, and for each null
NULLS = 1000  # simulated outcomes with no link to any metric, for the calibration


def calibration(units: Sequence[Line], pool: str, nulls: int = NULLS, reps: int = FEWER) -> Line:
    """How often StepM finds any metric when the outcome has no link to any of them.

    Each simulated outcome keeps the real metrics and groups. It is a Normal effect shared by
    each group, plus Normal noise. The group's part is that of the real outcome's ranks.

    Args:
        units: The strategies' lines.
        pool: "all" or "screen".
        nulls: The number of simulated outcomes.
        reps: The bootstrap samples of each StepM.

    Returns:
        One line, with the share of the outcomes in which StepM rejects at least one metric.
    """
    t = table(units)
    t = t.take(t.passed) if pool == "screen" else t
    rng, hits = np.random.default_rng(SEED), 0
    part = group_part(rankdata(t.y[:, 0]), t.group)
    for k in range(nulls):
        effect = rng.normal(size=t.group.max() + 1)[t.group]
        y = np.sqrt(part) * effect + np.sqrt(1 - part) * rng.normal(size=len(effect))
        rows = shares(Table(t.x, y[:, None], t.passed, t.market, t.group), 0)
        both = np.vstack([rows, -rows]).tolist()
        hits += bool(stepm(both, [0.0] * rows.shape[1], ALPHA, 1, 0, reps=reps, seed=k))
    return {"experiment": "calibration", "pool": pool, "group_part": part, "nulls": nulls,
            "rejected": hits / nulls}  # fmt: skip


def at_publication(units: Sequence[Line]) -> list[Line]:
    """The strategies split at their source's publication day, not at its sample end.

    Args:
        units: The strategies' lines.

    Returns:
        Those that can be split there, with that split's sides.
    """
    return [{**u, **u["publication"]} for u in units if u["publication"]]


def long_splits(units: Sequence[Line]) -> list[Line]:
    """The strategies with at least ``LONG`` years on each side of the date.

    Args:
        units: The strategies' lines.

    Returns:
        Those strategies.
    """
    return [u for u in units if min(u["years_before"], u["years_after"]) >= LONG]


def before_costs(units: Sequence[Line]) -> list[Line]:
    """The strategies with a simulation, with the Sharpe ratio after the date before costs.

    Args:
        units: The strategies' lines.

    Returns:
        Those strategies. Only the outcome changes: the metrics and the screen stay net.
    """
    return [{**u, "after": {**u["after"], "sharpe": u["gross_sharpe_after"]}}
            for u in units if u["gross_sharpe_after"] is not None]  # fmt: skip


def with_costs(units: Sequence[Line]) -> list[Line]:
    """The strategies of :func:`before_costs`, with their own outcome, so the two compare.

    Args:
        units: The strategies' lines.

    Returns:
        Those strategies, unchanged.
    """
    return [u for u in units if u["gross_sharpe_after"] is not None]


def sample(units: Sequence[Line]) -> Line:
    """The counts and medians of the strategies, over all and inside the screen.

    Args:
        units: The strategies' lines.

    Returns:
        One line.
    """
    inside = [u for u in units if u["metrics"]["sharpe"] >= SCREEN]
    line: Line = {"experiment": "sample", "simulated": sum(u["simulated"] for u in units),
                  "at": dict(sorted(Counter(u["at"] for u in units).items())),
                  "markets": dict(Counter(u["market"] for u in units).most_common()),
                  "horizons": dict(Counter(u["horizon"] for u in units).most_common()),
                  "groups": {g: len({f(u) for u in units})
                             for g, f in GROUPINGS.items()}}  # fmt: skip
    for pool, mine in (("all", units), ("screen", inside)):
        line[pool] = {
            "units": len(mine),
            "sharpe_before": float(np.median([u["metrics"]["sharpe"] for u in mine])),
            "sharpe_after": float(np.median([u["after"]["sharpe"] for u in mine])),
            "positive_after": sum(u["after"]["sharpe"] > 0 for u in mine) / len(mine),
            "drawdown_after": float(np.median([u["after"]["drawdown"] for u in mine])),
            "years_before": float(np.median([u["years_before"] for u in mine])),
            "years_after": float(np.median([u["years_after"] for u in mine])),
        }
    return line


def cuts(units: Sequence[Line]) -> list[Line]:
    """How the links change as the weakest strategies leave (exploratory, #4412).

    Wiecki et al. (2016) leave out a Sharpe ratio below −1 and report Pearson's R². So this
    gives that measure beside the rank correlation.

    Args:
        units: The strategies' lines.

    Returns:
        One line for each least Sharpe ratio before the date in ``CUTS``.
    """
    lines = []
    for least in CUTS:
        mine = [u for u in units if least is None or u["metrics"]["sharpe"] >= least]
        before, after = ([u[side]["sharpe"] for u in mine] for side in ("metrics", "after"))
        shallow = [-u["metrics"]["drawdown"] for u in mine]
        lines.append({"experiment": "cuts", "least": least, "units": len(mine),
                      "sharpe_r2": float(pearsonr(before, after)[0]) ** 2,
                      "sharpe_rho": float(spearmanr(before, after)[0]),
                      "drawdown_rho": float(spearmanr(shallow, after)[0])})  # fmt: skip
    return lines


def fifths(units: Sequence[Line]) -> list[Line]:
    """The median Sharpe ratio after the date in each fifth of each metric.

    Args:
        units: The strategies' lines.

    Returns:
        One line for each pool and metric, from the least preferred fifth to the most.
    """
    t = table(units)
    lines = []
    for pool, mine in (("all", t), ("screen", t.take(t.passed))):
        for k, metric in enumerate(METRICS):
            rows = np.flatnonzero(~np.isnan(mine.x[:, k]))
            order = rows[np.argsort(mine.x[rows, k], kind="stable")]
            lines.append({"experiment": "fifths", "pool": pool, "metric": metric,
                          "median_after": [float(np.median(mine.y[part, 0]))
                                           for part in np.array_split(order, 5)]})  # fmt: skip
    return lines


def verdicts(lines: Sequence[Line]) -> list[Line]:
    """Which metrics hold up, by the rule that #4412's plan fixed before any result.

    StepM rejects at 5% with the main groups. The interval excludes 0 with each other
    grouping. And the sign is the same inside markets.

    Args:
        lines: The lines of :func:`cell`, over every check.

    Returns:
        One line for each pool, outcome and metric.
    """
    at = {(x["check"], x["grouping"], x["pool"], x["outcome"], x["metric"]): x for x in lines}
    out = []
    for pool in ("all", "screen"):
        for outcome in OUTCOMES:
            for metric in METRICS:
                key = (pool, outcome, metric)
                main = at["main", MAIN, *key]
                others = [at["main", g, *key] for g in GROUPINGS if g != MAIN]
                inside = at["within market", MAIN, *key]["rho"]
                parts = {"stepm": main["p_adjusted"] <= ALPHA,
                         "groupings": all(bool(o["low"] * o["high"] > 0) for o in others),
                         "within": bool(inside * main["rho"] > 0)}  # fmt: skip
                out.append({"experiment": "verdict", "pool": pool, "outcome": outcome,
                            "metric": metric, **parts, "holds": all(parts.values())})  # fmt: skip
    return out


def run(units: Sequence[Line], jobs: int = 6, reps: int = REPS,
        nulls: int = NULLS) -> list[Line]:  # fmt: skip
    """Every line of the paper's results.

    Args:
        units: The strategies' lines.
        jobs: The processes to run.
        reps: The number of bootstrap samples.
        nulls: The simulated outcomes of the calibration.

    Returns:
        The sample, the calibration, the fifths, the correlations and the verdicts.
    """
    todo: list[tuple[Sequence[Line], str, str, bool, str, int]] = [
        *((units, "main", g, False, "sharpe", reps) for g in GROUPINGS),
        (units, "within market", MAIN, True, "sharpe", min(reps, FEWER)),
        (at_publication(units), "publication", MAIN, False, "sharpe", reps),
        (units, "raw screen", MAIN, False, "raw_sharpe", reps),
        (long_splits(units), "long splits", MAIN, False, "sharpe", reps),
        (with_costs(units), "after costs", MAIN, False, "sharpe", reps),
        (before_costs(units), "before costs", MAIN, False, "sharpe", reps),
    ]
    # The slow parts share no state, so each runs in its own process. The order of the lines stays.
    with ProcessPoolExecutor(jobs) as pool:
        null = [pool.submit(calibration, units, p, nulls) for p in ("all", "screen")]
        futures = [pool.submit(cell, *args) for args in todo]
        lines = []
        for args, future in zip(todo, futures, strict=True):
            lines += future.result()
            print(f"{args[1]}, by {args[2]}: done", flush=True)
        return [
            sample(units),
            *(n.result() for n in null),
            *cuts(units),
            *fifths(units),
            *lines,
            *verdicts(lines),
        ]


def main() -> None:
    """Write the paper's results."""
    units = [json.loads(line) for line in UNITS.read_text().splitlines()]
    lines = run(units)
    text = "".join(json.dumps(line, sort_keys=True) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)


if __name__ == "__main__":
    main()
