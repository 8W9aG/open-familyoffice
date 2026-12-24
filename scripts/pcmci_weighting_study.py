"""Run the experiments of the paper on a weighting from PCMCI edges alone (#2817).

The store must hold the three backdated builds of the ``all`` graph that #2599 used. They
are as of 2019-11-01, 2019-12-01 and 2020-01-01. The paper's Appendix A gives the commands.
Each strategy's returns come from its committed record, ``backtests/<strategy>.json``. The
script writes to ``papers/pcmci-edges-strategy-weighting/results.jsonl``. It writes only
counts, rates and fitted values, never a value of a series.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import edge_diversity_model as em  # noqa: E402
import edge_strategy_model as sm  # noqa: E402
import edge_strategy_study as ss  # noqa: E402
import pcmci_weighting_model as pm  # noqa: E402
from edge_diversity_study import BUILDS, PRE, SPLIT, TEST, read_builds, tradable  # noqa: E402
from labinacan.progress import Progress, Stages  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "pcmci-edges-strategy-weighting"
MEASURES = ("vol_weekly", "vol_daily", "max_dd", "a_year", "turnover")

# The variants of each base: the name, the kind of scale, and the rise that it applies.
VARIANTS = (("pcmci_gap", "link", "gap"), ("pcmci_level", "link", "level"),
            ("pcmci_exposure", "exposure", "exposure"))  # fmt: skip

Variants = Callable[[Sequence[str]], dict[str, tuple[np.ndarray, float]]]


def groups(builds: Mapping[str, set[em.Key]], tickers: Mapping[str, Sequence[str]],
           ) -> dict[str, Any]:  # fmt: skip
    """The pairs of strategies that the edges link, as #2599 sorted them.

    Args:
        builds: Each backdated build's usable edges.
        tickers: Each strategy's member keys.

    Returns:
        ``linked`` (any persistent edge), ``pcmci`` (a persistent PCMCI edge), ``drop``
        (left out of the PCMCI fit: a common ticker, a link in some builds only, or a link
        by Granger edges alone), ``weight`` (each pair's exposure to PCMCI edges), and the
        counts of edges.
    """
    lasting = em.persistent(list(builds.values()))
    ticker_pairs = set(em.pairs(lasting, "pcmci"))
    linked, shared = sm.links(tickers, set(em.pairs(lasting)))
    ever, _ = sm.links(tickers, set(em.pairs(set.union(*builds.values()))))
    pcmci, _ = sm.links(tickers, ticker_pairs)
    return {"linked": linked, "pcmci": pcmci, "shared": shared,
            "drop": shared | (ever - linked) | (linked - pcmci),
            "weight": pm.exposure(tickers, ticker_pairs), "persistent": len(lasting),
            "persistent_pcmci": sum(1 for k in lasting if k[-1] == "pcmci"),
            "ticker_pairs_pcmci": len(ticker_pairs)}  # fmt: skip


def link_lines(rows: Sequence[Mapping[str, Any]], found: Mapping[str, Any],
               ) -> list[dict[str, Any]]:  # fmt: skip
    """The test of a PCMCI link, in each window after the builds, as #2599 ran it.

    Args:
        rows: The pairs (``edge_strategy_study.pair_rows``).
        found: The groups (:func:`groups`).

    Returns:
        One ``links`` line for each outcome.
    """
    linked = found["pcmci"] - found["shared"]
    return [
        ss.link_test(rows, linked, found["drop"], outcome, "persistent_pcmci")
        for outcome in ("after_weekly", "half1_weekly", "half2_weekly", "gap")
    ]


def books(names_of: Sequence[Sequence[str]], daily: Mapping[str, list[float | None]],
          days: Sequence[date], variants: Variants, pcmci: set[em.Pair],
          ) -> tuple[dict[str, list[dict[str, float]]], list[bool], list[int]]:  # fmt: skip
    """Each weighting's measures on each book, from 2023 on.

    Args:
        names_of: The strategies of each book.
        daily: Each strategy's daily returns on ``days``.
        days: The grid.
        variants: The rises of a book's strategies (:func:`variants_for`).
        pcmci: The pairs that a persistent PCMCI edge links.

    Returns:
        Each weighting's measures, one entry a book, whether each book holds a linked pair,
        and the linked pairs in each book.
    """
    first, starts, weeks, _ = ss.book_setup(daily, days)
    results: dict[str, list[dict[str, float]]] = {}
    has_link, counts = [], []
    bar = Progress("books", len(names_of))
    for names in names_of:
        mat = np.array([daily[s][first:] for s in names], float).T
        links = sm.matrix(pcmci, names)
        has_link.append(bool(links.any()))
        counts.append(int(links.sum() // 2))
        got = ss.run_book(mat, starts, weeks, pm.weighers(variants(names)))
        for name, measured in got.items():
            results.setdefault(name, []).append(measured)
        bar.step()
    return results, has_link, counts


def variants_for(found: Mapping[str, Any], deltas: Mapping[str, float]) -> Variants:
    """The function that gives a book's scale matrices and rises.

    Args:
        found: The groups (:func:`groups`).
        deltas: Each fitted rise, by kind.

    Returns:
        The function of a book's strategies.
    """

    def make(names: Sequence[str]) -> dict[str, tuple[np.ndarray, float]]:
        """Each variant's scale and rise for one book.

        Args:
            names: The book's strategies.

        Returns:
            The scale matrix and the rise, by variant.
        """
        link = sm.matrix(found["pcmci"], names).astype(float)
        weight = pm.weights(found["weight"], names)
        scale = {"link": link, "exposure": weight}
        return {name: (scale[kind], deltas[rise]) for name, kind, rise in VARIANTS}

    return make


def means(results: Mapping[str, Sequence[Mapping[str, float]]],
          keep: Sequence[bool] | None = None) -> dict[str, dict[str, float]]:  # fmt: skip
    """Each weighting's mean measures over the books, or over the kept ones.

    Args:
        results: Each weighting's measures, one entry a book.
        keep: Which books count, or None for all.

    Returns:
        The means, by weighting and measure.
    """
    out = {}
    for name, rs in results.items():
        kept = [r for i, r in enumerate(rs) if keep is None or keep[i]]
        out[name] = {m: float(np.mean([r[m] for r in kept])) for m in MEASURES}
    return out


def basket_line(daily: Mapping[str, list[float | None]], days: Sequence[date],
                found: Mapping[str, Any], deltas: Mapping[str, float],
                ) -> dict[str, Any]:  # fmt: skip
    """The weightings on #2599's 1,000 random baskets of five strategies, from 2023 on.

    Args:
        daily: Each strategy's daily returns.
        days: The grid.
        found: The groups (:func:`groups`).
        deltas: Each fitted rise.

    Returns:
        A ``baskets`` line with the mean measures and each variant's paired difference.
    """
    first, starts, _, full = ss.book_setup(daily, days)
    rng = random.Random(ss.SEED)
    names_of = [rng.sample(full, ss.SIZE) for _ in range(ss.BASKETS)]
    results, has_link, counts = books(names_of, daily, days, variants_for(found, deltas),
                                      found["pcmci"])  # fmt: skip
    names = [v[0] for v in VARIANTS] + ["lag"]
    return {"experiment": "baskets", "baskets": ss.BASKETS, "size": ss.SIZE,
            "universe": len(full), "rebalances": len(starts), "with_link": sum(has_link),
            "linked_pairs": int(np.sum(counts)), "start": str(days[first + starts[0]]),
            "end": str(days[-1]), "means": means(results),
            "means_linked": means(results, has_link),
            "diffs": sm.diffs(results, names, has_link)}  # fmt: skip


def registry_lines(registry: units.Registry, daily: Mapping[str, list[float | None]],
                   days: Sequence[date], found: Mapping[str, Any],
                   deltas: Mapping[str, float]) -> list[dict[str, Any]]:  # fmt: skip
    """The weightings on each registered portfolio's strategies in the study, from 2023 on.

    Args:
        registry: The registry.
        daily: Each strategy's daily returns.
        days: The grid.
        found: The groups (:func:`groups`).
        deltas: Each fitted rise.

    Returns:
        One ``portfolio`` line for each portfolio with two or more strategies of the study,
        then one ``portfolios`` line with the paired differences over them.
    """
    usable = set(ss.book_setup(daily, days)[3])
    held = [(p, sorted({h.strategy for h in p.holdings} & usable))
            for p in sorted(registry.portfolios.values(), key=lambda u: u.id)]  # fmt: skip
    held = [(p, names) for p, names in held if len(names) >= 2]
    results, has_link, counts = books([n for _, n in held], daily, days,
                                      variants_for(found, deltas), found["pcmci"])  # fmt: skip
    lines: list[dict[str, Any]] = []
    for i, (p, names) in enumerate(held):
        lines.append({"experiment": "portfolio", "portfolio": p.id,
                      "weighting": p.weighting or "fixed or equal", "held": len(p.holdings),
                      "strategies": len(names), "linked_pairs": counts[i],
                      "measures": {n: rs[i] for n, rs in results.items()}})  # fmt: skip
    names = [v[0] for v in VARIANTS] + ["lag"]
    lines.append({"experiment": "portfolios", "portfolios": len(held),
                  "with_link": sum(has_link),
                  "diffs": sm.diffs(results, names, has_link)})  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover  # long-function: the stages, in order
    """Run each experiment and write the results."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True)
    args = parser.parse_args()
    store, registry = Store(args.store), units.load()
    stages = Stages(6)  # the correlations and the books take minutes (#1120)
    stages.next("reading the backdated builds")
    keys = {m.key for m in tradable(registry)}
    builds = read_builds(store, keys)
    tickers = ss.chosen(registry, keys)
    found = groups(builds, tickers)
    stages.next("reading the records")
    days = [PRE[0] + timedelta(days=i) for i in range((ss.LAST - PRE[0]).days + 1)]
    days = [d for d in days if d.weekday() <= sm.FRIDAY]
    daily = ss.read_returns(sorted(tickers), days)
    windows = {"after": (date(2020, 1, 1), ss.LAST), "half1": (date(2020, 1, 1), SPLIT),
               "half2": (TEST, ss.LAST)}  # fmt: skip
    before = ss.window(daily, days, PRE[0], PRE[1])
    split = {n: ss.window(daily, days, a, b) for n, (a, b) in windows.items()}
    stages.next("correlating each pair")
    rows = ss.pair_rows(before, split)
    stages.next("testing the links and fitting the rises")
    tested = {r["pair"] for r in rows}
    lines: list[dict[str, Any]] = [{
        "experiment": "edges", "strategies": len(tickers), "pairs_tested": len(rows),
        "persistent": found["persistent"], "persistent_pcmci": found["persistent_pcmci"],
        "ticker_pairs_pcmci": found["ticker_pairs_pcmci"],
        "pairs_pcmci": len(found["pcmci"] & tested),
        "pairs_pcmci_shared": len(found["pcmci"] & found["shared"] & tested),
        "pairs_weighted": len(set(found["weight"]) & tested),
        "pairs_in_fit": sum(1 for r in rows if r["pair"] not in found["drop"])}]  # fmt: skip
    lines += link_lines(rows, found)
    kept = [r for r in rows if r["pair"] not in found["drop"]]
    rises = pm.fit_rises(kept, found["pcmci"] - found["shared"], found["weight"])
    weights = [found["weight"][r["pair"]] for r in kept if r["pair"] in found["weight"]]
    lines.append({"experiment": "rises", **rises, "weight_mean": float(np.mean(weights)),
                  "weight_median": float(np.median(weights))})  # fmt: skip
    deltas = rises["deltas"]
    stages.next("weighting the baskets")
    lines.append(basket_line(daily, days, found, deltas))
    stages.next("weighting the registry's portfolios")
    lines += registry_lines(registry, daily, days, found, deltas)
    read = datetime.now(UTC).date().isoformat()
    lines.append({"experiment": "run", "builds": list(BUILDS), "last": str(ss.LAST),
                  "strategies": len(tickers), "read": read})  # fmt: skip
    PAPER.mkdir(parents=True, exist_ok=True)
    out = PAPER / "results.jsonl"
    out.write_text("".join(json.dumps(x, sort_keys=True, default=str) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {out}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
