"""Why the graph's daily PCMCI runs as of 2013 and 2016 find so many links (#2754).

The graph's builds as of 2013 and 2016 found five to ten times the PCMCI discoveries of the
others (#2726). This script reads one build from its store. It makes the daily PCMCI run's data
again with the build's own steps: ``graphs.events``, ``graphs.changes``, ``graphs._screen`` and
``graphs._window``. Then it writes:

- the build's daily PCMCI discoveries, by the kind of each end (FRED or market) and by member.
- the run's data: its members, dates and missing values, and how heavy each member's tails are.
- the daily run again under each variant of :data:`VARIANTS`: the discoveries, and the size
  of PC1's parent sets. "as-built" is a check that the run matches the build.

It writes only counts, shares and statistics to ``papers/graph-pcmci-discovery-counts/``, never
a value of a series. Run it as that paper's Appendix A says.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import kurtosis, norm, rankdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from labinacan.progress import Stages  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.stats.haircut import bh  # noqa: E402
from open_familyoffice.graph import pcmci_parallel  # noqa: E402
from open_familyoffice.graph.graph import (  # noqa: E402
    FDR,
    HOLDOUT,
    LAGS,
    LEVEL,
    MISSING,
    PC_ALPHA,
    PERIODS,
    Edge,
    _split,
    _spread,
)
from open_familyoffice.graph.graphs import (  # noqa: E402
    NAME,
    _screen,
    _window,
    changes,
    events,
    graph,
    grid,
)
from open_familyoffice.store.store import Store  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-pcmci-discovery-counts"
DAILY = "daily"  # the frequency that holds almost all the extra discoveries
TOP = 15  # the members with the most discoveries that a line names
EWMA = 0.94  # the decay of the variance that "volatility" divides each change by (RiskMetrics)
WARMUP = 20  # the changes a member's variance is seeded from, left out of "volatility"
TAIL = 6.0  # a change further than this many deviations from its mean is an extreme one
CRISIS = ("2008-09-01", "2009-06-30")  # Lehman's fall to the NBER trough, as ISO dates


def kind(key: str) -> str:
    """The kind of a member: "fred" for an economic series, "market" for any other.

    Args:
        key: The member's key, its dataset and symbol.

    Returns:
        "fred" or "market".
    """
    return "fred" if key.startswith("fred") else "market"


def normal_scores(data: np.ndarray) -> np.ndarray:
    """Each column's ranks, mapped to the normal quantiles, with missing values kept.

    This is the transform that Tigramite's ``RobustParCorr`` makes on each test's sample. Here it
    is made once on each column, so the partial correlations are on ranks.

    Args:
        data: The values, one column per series, with :data:`MISSING` for a missing value.

    Returns:
        The scores, with :data:`MISSING` where ``data`` has it.
    """
    out = data.copy()
    for j in range(data.shape[1]):
        have = data[:, j] != MISSING
        ranks = rankdata(data[have, j])
        out[have, j] = norm.ppf(ranks / (have.sum() + 1))
    return out


def scaled(data: np.ndarray) -> np.ndarray:
    """Each change over the member's volatility the day before, an EWMA of squared changes.

    So the clusters of volatility, such as that of 2008, weigh no more than calm periods.
    A member's first :data:`WARMUP` changes seed its variance and are set missing.

    Args:
        data: The values, one column per series, with :data:`MISSING` for a missing value.

    Returns:
        The scaled changes, with :data:`MISSING` where ``data`` has it and in the warm-up.
    """
    out = np.full(data.shape, MISSING)
    for j in range(data.shape[1]):
        rows = np.flatnonzero(data[:, j] != MISSING)
        values = data[rows, j]
        if len(values) <= WARMUP:
            continue
        var = float(np.mean(values[:WARMUP] ** 2))
        for k in range(WARMUP, len(values)):
            if var > 0:
                out[rows[k], j] = values[k] / np.sqrt(var)
            var = EWMA * var + (1 - EWMA) * values[k] ** 2
    return out


def without_crisis(data: np.ndarray, times: Sequence[str],
                   span: tuple[str, str] = CRISIS) -> np.ndarray:  # fmt: skip
    """The changes with every date of ``span`` set missing.

    Tigramite then leaves out each sample whose lags reach into the crisis.

    Args:
        data: The values, one column per series, with :data:`MISSING` for a missing value.
        times: The dates of the rows, ISO 8601.
        span: Inclusive ISO date bounds ``(start, end)`` to exclude.

    Returns:
        The changes, with :data:`MISSING` on the crisis's rows.
    """
    out = data.copy()
    out[[span[0] <= t[:10] <= span[1] for t in times]] = MISSING
    return out


VARIANTS: dict[str, Callable[[np.ndarray, Sequence[str]], np.ndarray]] = {
    "as-built": lambda data, _times: data,
    "normal-scores": lambda data, _times: normal_scores(data),
    "volatility": lambda data, _times: scaled(data),
    "without-crisis": without_crisis,
}  # how the daily run's changes are changed before PCMCI, by name


def panel(store: Store, as_of: datetime,
          screen: Sequence[Edge]) -> tuple[list[str], list[str], np.ndarray, int]:  # fmt: skip
    """The daily PCMCI run's members, dates and changes, as the build made them.

    Args:
        store: The build's store.
        as_of: The build's time.
        screen: The build's Granger edges, which screen the members (#1511).

    Returns:
        The members, the dates, the changes (one column per member, :data:`MISSING` for none)
        and the first held-out row.
    """
    every = graph(units.load()).members
    found = {m.key: events(store, m, as_of) for m in every}
    members = [m for m in every if m.frequency == DAILY]
    starts = [v[0][0] for v in found.values() if v]  # graphs.build's grid starts here
    first = datetime.fromtimestamp(min(starts), UTC).date()
    days = grid(DAILY, first, (as_of - timedelta(days=1)).date())
    read = {m.key: changes(found[m.key], days, m.transform) for m in members}
    read, _ = _screen(read, screen, DAILY)
    series, kept, _ = _window(read, days)
    while True:
        times = [d.isoformat() for d in kept]
        cut, _ = _split(series, times, LAGS, HOLDOUT, PERIODS)
        names = list(series)
        data = np.array([[MISSING if v is None else v for v in series[n]] for n in names]).T
        flat = [n for i, n in enumerate(names) if not _spread(data[:cut, i])]
        if not flat:
            return names, times, data, cut
        del series[flat[0]]  # as graphs._pcmci does when a member has no spread


def discoveries(edges: Sequence[Edge]) -> list[dict[str, Any]]:
    """The build's daily PCMCI discoveries, by the kinds of their ends and by member.

    Args:
        edges: The build's edges.

    Returns:
        One line for the kinds and one for the members.
    """
    daily = [e for e in edges if e.method == "pcmci" and e.frequency == DAILY]
    found = [e for e in daily if e.q <= FDR]
    kinds = Counter(f"{kind(e.source)}->{kind(e.target)}" for e in found)
    own = sum(q <= FDR for q in bh([e.p for e in daily])) if daily else 0
    tested = Counter(f"{kind(e.source)}->{kind(e.target)}" for e in daily)
    ends = Counter(k for e in found for k in (e.source, e.target))
    return [
        {"experiment": "kinds", "edges": len(daily), "discoveries": len(found),
         "discoveries_daily_q": own,
         "usable": sum(e.usable for e in found), "by_kind": dict(sorted(kinds.items())),
         "tested_by_kind": dict(sorted(tested.items())),
         "by_lag": dict(sorted(Counter(str(e.lag) for e in found).items()))},
        {"experiment": "members", "top": [{"member": k, "discoveries": n}
                                          for k, n in ends.most_common(TOP)],
         "share_top": round(sum(n for _, n in ends.most_common(TOP)) / max(2 * len(found), 1), 4)},
    ]  # fmt: skip


def inflation(fit: np.ndarray) -> np.ndarray:
    """Each ordered pair's variance factor of its lag-1 correlation, when the two are uncorrelated.

    Take two series of changes with mean 0 that are uncorrelated at every lag. Let y(t) have
    mean 0 given the past of both, but let the two volatilities move together. Then the sample
    correlation of x(t-1) and y(t) has a variance of kappa / n. Here, kappa is
    E[x(t-1)² y(t)²] / (E[x²] E[y²]).
    ParCorr's analytic test takes the variance to be 1 / n, which holds when kappa = 1. When
    the two volatilities move together, kappa > 1.

    Args:
        fit: The fit's changes, with no missing value.

    Returns:
        The factor of each pair (source, target), with the diagonal left out.
    """
    x = fit - fit.mean(axis=0)
    sq = x**2
    var = sq.mean(axis=0)
    joint = sq[:-1].T @ sq[1:] / (len(x) - 1)
    kappa = joint / np.outer(var, var)
    return kappa[~np.eye(len(var), dtype=bool)]


def facts(names: Sequence[str], times: Sequence[str], data: np.ndarray, cut: int) -> dict[str, Any]:
    """The daily run's data on its fit: size, missing values and tails.

    Args:
        names: The members.
        times: The dates.
        data: The changes.
        cut: The first held-out row.

    Returns:
        One line of counts and statistics, with the members of the heaviest tails.
    """
    fit = data[:cut]
    have = fit != MISSING
    tails, extreme = {}, {}
    for j, name in enumerate(names):
        values = fit[have[:, j], j]
        tails[name] = float(kurtosis(values))
        z = np.abs(values - values.mean()) / values.std()
        extreme[name] = int((z > TAIL).sum())
    complete = int(have.all(axis=1).sum())
    built = inflation(fit) if complete == cut else np.array([np.nan])
    ranked = inflation(normal_scores(fit)) if complete == cut else np.array([np.nan])
    heavy = sorted(tails, key=tails.__getitem__, reverse=True)[:TOP]
    return {"experiment": "panel", "members": len(names), "dates": len(times), "fit": cut,
            "first": times[0], "last_fit": times[cut - 1], "complete_rows": complete,
            "missing_share": round(float(1 - have.mean()), 4),
            "kurtosis_median": round(statistics.median(tails.values()), 2),
            "extreme_changes": sum(extreme.values()), "tail": TAIL,
            "kappa_median": round(float(np.median(built)), 3),
            "kappa_over_2": round(float(np.mean(built > 2)), 4),
            "kappa_median_scores": round(float(np.median(ranked)), 3),
            "kinds": dict(Counter(kind(n) for n in names)),
            "heaviest": [{"member": n, "kurtosis": round(tails[n], 1), "extreme": extreme[n]}
                         for n in heavy]}  # fmt: skip


def rerun(names: Sequence[str], fit: np.ndarray, times: Sequence[str],
          variant: str, crisis: tuple[str, str] = CRISIS) -> dict[str, Any]:  # fmt: skip
    """The daily run's PC1 and MCI on its fit, after one variant's transform.

    q is Benjamini–Hochberg over the run's own links, so the counts compare across variants.
    It is not the build's q, which is over every frequency's links.

    Args:
        names: The members.
        fit: The fit's changes.
        times: The fit's dates.
        variant: A key of :data:`VARIANTS`.
        crisis: Inclusive ISO date bounds excluded by ``without-crisis``.

    Returns:
        One line: the discoveries, their kinds, and the size of PC1's parent sets.
    """
    data = (without_crisis(fit, times, crisis)
            if variant == "without-crisis" else VARIANTS[variant](fit, times))  # fmt: skip
    # Each variant makes its own data, so PCMCI must not transform it again (#3059).
    res, parents = pcmci_parallel.run_mci(data, names, LAGS, alpha=PC_ALPHA, missing=MISSING,
                                          level=LEVEL, jobs=-1, scores="none")  # fmt: skip
    p = res["p_matrix"]
    links = [(i, j, lag) for i in range(len(names)) for j in range(len(names)) if i != j
             for lag in range(1, LAGS + 1)]  # fmt: skip
    qs = bh([float(p[link]) for link in links])
    found = [link for link, q in zip(links, qs, strict=True) if q <= FDR]
    sizes = [len(parents[j]) for j in range(len(names))]
    kinds = Counter(f"{kind(names[i])}->{kind(names[j])}" for i, j, _ in found)
    ends = Counter(names[k] for i, j, _ in found for k in (i, j))
    return {"experiment": "rerun", "variant": variant, "links": len(links),
            "discoveries": len(found), "by_kind": dict(sorted(kinds.items())),
            "parents_mean": round(statistics.mean(sizes), 2),
            "parents_median": statistics.median(sizes), "parents_none": sizes.count(0),
            "parents_max": max(sizes),
            "top": [{"member": k, "discoveries": n} for k, n in ends.most_common(TOP)]}  # fmt: skip


def _parser() -> argparse.ArgumentParser:
    """The command line.

    Returns:
        The parser.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True, help="the build's store")
    parser.add_argument("--as-of", required=True, help="the build's time, ISO 8601")
    parser.add_argument("--variants", nargs="*", default=list(VARIANTS), choices=list(VARIANTS))
    parser.add_argument(
        "--crisis",
        nargs=2,
        metavar=("START", "END"),
        default=list(CRISIS),
        help="inclusive ISO dates excluded by without-crisis",
    )
    parser.add_argument("--out", type=Path, default=PAPER / "results.jsonl")
    return parser  # fmt: skip


def main(argv: Sequence[str] | None = None) -> None:
    """Read one build, make its daily run again, and append the lines to ``--out``.

    Args:
        argv: The arguments, or None for the command line's.

    Raises:
        SystemExit: The store has no build of the graph as of ``--as-of``.
    """
    args = _parser().parse_args(argv)
    stages = Stages(2 + len(args.variants))
    as_of = datetime.fromisoformat(args.as_of)
    store = Store(args.store)
    stages.next("Reading the build")
    at, edges = store.graph(NAME, as_of)
    if at is None:
        raise SystemExit(f"no build of {NAME} as of {as_of.isoformat()} in {args.store}")
    stages.next("Making the daily run's data again")
    names, times, data, cut = panel(store, as_of, [e for e in edges if e.method == "granger"])
    lines = [*discoveries(edges), facts(names, times, data, cut)]
    crisis = (args.crisis[0], args.crisis[1])
    for variant in args.variants:
        stages.next(f"PCMCI on the fit: {variant}")
        lines.append(rerun(names, data[:cut], times[:cut], variant, crisis=crisis))
        print(json.dumps({k: lines[-1][k] for k in ("variant", "discoveries", "parents_mean")}),
              flush=True)  # fmt: skip
    head = {"build": at.date().isoformat()}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("a") as out:
        out.writelines(json.dumps({**head, **line}, sort_keys=True) + "\n" for line in lines)
    print(f"wrote {len(lines)} lines to {args.out}")


if __name__ == "__main__":
    main()
