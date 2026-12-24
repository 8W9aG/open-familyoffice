"""Do supplier and customer industries still predict returns after 2010? (#3887).

It tests the finding of Menzly and Ozbas (2010) out of sample. The rules were posted on #3887
before any return was read. In short:

- **The industries** are the 49 of the Kenneth R. French Data Library, value-weighted.
- **The links** are the flows of ``scripts/industry_links_map.py``. A table counts from the
  month-end on or after the date of the file that the study holds (:data:`KNOWN`).
- **The signal** is last month's mean return of an industry's suppliers, of its customers, or
  the mean of both. Flows within an industry are left out.
- **The test** buys the fifth of industries with the highest signal, sells the lowest fifth,
  and holds them for one month at equal weights.

It reads the daily returns from a store, and the industries' sizes from the library's monthly
file. It writes ``papers/industry-links-after-publication/results.jsonl``:

    uv run python scripts/industry_links_study.py --store <store> --sizes <monthly file>
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from industry_links_panel import Panel, load  # noqa: E402
from industry_links_stats import (  # noqa: E402
    SEED,
    YEAR,
    holm,
    measured,
    newey_west,
    resampled,
    slopes,
    unexplained,
)

from open_familyoffice.store.store import Store  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "industry-links-after-publication"
# The month-end from which each table counts: the date of the file that the study holds.
KNOWN = {
    1982: "1991-11",
    1987: "1994-06",
    1992: "1997-11",
    1997: "2003-02",
    2002: "2008-04",
    2007: "2014-11",
    2012: "2021-09",
    2017: "2024-09",
}
# The same for the date on which the BEA first released each table.
RELEASED = {
    1982: "1991-07",
    1987: "1994-04",
    1992: "1997-11",
    1997: "2002-12",
    2002: "2007-09",
    2007: "2013-12",
    2012: "2018-11",
    2017: "2023-09",
}
# "draft" is the replication, on the months of the authors' draft. "early" describes the part of
# it that no table covers, and was added after the results were read.
SPANS = {
    "draft": ("1963-07", "2002-12"),
    "early": ("1963-07", "1991-11"),
    "before": ("1991-12", "2010-07"),
    "after": ("2010-08", "2026-10"),
}
SORTS = ("supplier", "customer", "composite")
FIFTH = 5
RELABELLED = 2_000
LEFT_OUT = ("Whlsl", "Rtail")  # the draft drops trade
Weights = Mapping[int, tuple[np.ndarray, np.ndarray]]  # each table: suppliers, customers
Held = tuple[np.ndarray, np.ndarray]  # the monthly spreads, and the units traded


def shares(
    rows: Iterable[Mapping[str, Any]], names: Sequence[str]
) -> dict[int, tuple[np.ndarray, np.ndarray]]:
    """Turn the flows into each table's supplier and customer weights.

    Args:
        rows: The rows of ``flows.jsonl``.
        names: The industries.

    Returns:
        Each table's two matrices, one row per industry. A row holds the shares of the other
        industries that sell to it, or that buy from it. It is all zero when there are none.
    """
    at = {name: i for i, name in enumerate(names)}
    flows: dict[int, np.ndarray] = {}
    for row in rows:
        table = flows.setdefault(row["table"], np.zeros((len(names), len(names))))
        for buyer, value in row["sells_to"].items():
            if buyer != row["seller"]:
                table[at[row["seller"]], at[buyer]] = value
    return {year: (normal(f.T), normal(f)) for year, f in flows.items()}


def normal(matrix: np.ndarray) -> np.ndarray:
    """Divide each row by its sum, and leave an empty row at zero.

    Args:
        matrix: The matrix, with no negative number.

    Returns:
        The shares.
    """
    total = matrix.sum(axis=1, keepdims=True)
    return np.divide(matrix, total, out=np.zeros_like(matrix), where=total > 0)


def related(weights: np.ndarray, returns: np.ndarray) -> np.ndarray:
    """The weighted mean return of each industry's related industries.

    Args:
        weights: One row of shares per industry.
        returns: The industries' returns, where NaN is missing.

    Returns:
        The mean over the related industries that have a return, or NaN when there is none.
    """
    there = np.isfinite(returns)
    total = weights @ there
    mean = weights @ np.where(there, returns, 0.0)
    return np.divide(mean, total, out=np.full(len(returns), np.nan), where=total > 0)


def table_at(month: str, known: Mapping[int, str]) -> int:
    """The newest table that counts at a month-end.

    Args:
        month: The month.
        known: The first month-end of each table.

    Returns:
        The table's year. It is the oldest table before any was known, which looks ahead.
    """
    return max((y for y, first in known.items() if first <= month), default=min(known))


def signals(
    panel: Panel,
    weights: Weights,
    known: Mapping[int, str] = KNOWN,
) -> dict[str, np.ndarray]:
    """Every month's signals.

    Args:
        panel: The returns.
        weights: Each table's weights (:func:`shares`).
        known: The first month-end of each table.

    Returns:
        One matrix for each of :data:`SORTS`, and "own" for the industry's own return. An
        industry with no return in a month has no signal, because it cannot be held yet.
    """
    out = {s: np.full(panel.returns.shape, np.nan) for s in ("supplier", "customer")}
    for t, month in enumerate(panel.months):
        supplier, customer = weights[table_at(month, known)]
        out["supplier"][t] = related(supplier, panel.returns[t])
        out["customer"][t] = related(customer, panel.returns[t])
    for matrix in out.values():
        matrix[~np.isfinite(panel.returns)] = np.nan
    out["composite"] = (out["supplier"] + out["customer"]) / 2
    out["own"] = panel.returns
    return out


def legs(signal: np.ndarray, size: np.ndarray | None = None) -> np.ndarray:
    """The weights of the strategy that buys the top fifth and sells the bottom fifth.

    Args:
        signal: The industries' signals. An industry with NaN is not ranked.
        size: The industries' market values, or None for equal weights.

    Returns:
        The weights: the long side sums to 1 and the short side to −1.
    """
    ranked = np.flatnonzero(np.isfinite(signal))
    ranked = ranked[np.argsort(signal[ranked], kind="stable")]
    count = round(len(ranked) / FIFTH)
    out = np.zeros(len(signal))
    for side, chosen in ((-1.0, ranked[:count]), (1.0, ranked[len(ranked) - count :])):
        share = np.ones(count) if size is None else size[chosen]
        out[chosen] = side * share / share.sum()
    return out


def run(
    signal: np.ndarray, held: np.ndarray, size: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Hold the strategy for a month at a time.

    Args:
        signal: Each month's signals.
        held: Each month's returns of the industries.
        size: Each month's market values, or None for equal weights.

    Returns:
        For each month after the first, the return on one unit of each side, and the units
        traded at its start. A held industry keeps the weight that it drifted to, and
        earns nothing in a month without a return.
    """
    spread, traded = [], []
    before = np.zeros(held.shape[1])
    for t in range(len(signal) - 1):
        now = legs(signal[t], None if size is None else size[t])
        gain = np.nan_to_num(np.where(now != 0, held[t + 1], 0.0))
        spread.append(float(now @ gain))
        traded.append(float(np.abs(now - before).sum()))
        before = now * (1 + gain)
    return np.array(spread), np.array(traded)


def relabelled(
    panel: Panel,
    weights: Weights,
    span: slice,
    draws: int = RELABELLED,
    seed: int = SEED,
) -> np.ndarray:
    """The composite spread when each industry gets another industry's links.

    Args:
        panel: The returns.
        weights: Each table's weights.
        span: The months held, as positions in the spreads.
        draws: How many random orders.
        seed: The random seed.

    Returns:
        Each draw's yearly mean. A draw uses one order of the industries in every month.
    """
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(draws):
        order = rng.permutation(len(panel.names))
        moved = {
            y: (s[np.ix_(order, order)], c[np.ix_(order, order)]) for y, (s, c) in weights.items()
        }
        part = Panel(
            panel.months[span.start : span.stop + 1],
            panel.names,
            panel.returns[span.start : span.stop + 1],
            panel.late,
            panel.sizes,
            panel.factors,
        )
        spread, _ = run(signals(part, moved)["composite"], part.returns)
        out.append(spread.mean() * YEAR)
    return np.array(out)


def spans(months: Sequence[str]) -> dict[str, slice]:
    """Where each span lies in the spreads, whose first month is the panel's second.

    Args:
        months: The panel's months.

    Returns:
        Each span's positions.
    """
    held = list(months[1:])
    return {
        name: slice(held.index(first), held.index(last) + 1)
        for name, (first, last) in SPANS.items()
    }


def versions(panel: Panel, weights: Weights) -> dict[tuple[str, str], Held]:
    """Hold every sort, and the composite sort under each check.

    Args:
        panel: The returns.
        weights: Each table's weights.

    Returns:
        The spreads and the units traded, by the version and the sort.
    """
    signal, returns = signals(panel, weights), panel.returns
    comp = signal["composite"]
    no_trade = comp.copy()
    no_trade[:, [panel.names.index(n) for n in LEFT_OUT]] = np.nan
    first = signals(panel, weights, RELEASED)["composite"]
    return {("main", s): run(signal[s], returns) for s in (*SORTS, "own")} | {
        ("size weights", "composite"): run(comp, returns, panel.sizes),
        ("no wholesale or retail", "composite"): run(no_trade, returns),
        ("one day skipped", "composite"): run(comp, panel.late),
        ("tables at first release", "composite"): run(first, returns),
        ("own return removed", "composite"): run(unexplained(comp, returns), returns),
    }


def spread_rows(done: Mapping[tuple[str, str], Held], where: Mapping[str, slice],
                factors: np.ndarray) -> list[dict[str, Any]]:  # fmt: skip
    """Measure every version in every span, with Holm's correction over the three sorts.

    Args:
        done: The versions.
        where: The spans.
        factors: Each held month's factors.

    Returns:
        The rows.
    """
    rows: list[dict[str, Any]] = []
    for span, at in where.items():
        part = [
            {"row": "spread", "span": span, "version": version, "sort": sort}
            | measured(spread[at], traded[at], factors[at])
            for (version, sort), (spread, traded) in done.items()
        ]
        main = [r for r in part if r["version"] == "main" and r["sort"] in SORTS]
        for row, p in zip(main, holm([r["p"] for r in main]), strict=True):
            row["holm"] = p
        rows += part
    return rows


def change_rows(done: Mapping[tuple[str, str], Held], before: slice, after: slice
                ) -> list[dict[str, Any]]:  # fmt: skip
    """Compare the spreads after publication with those before it.

    Args:
        done: The versions.
        before: The months before.
        after: The months after.

    Returns:
        The rows. The two spans are resampled on their own.
    """
    rows = []
    for (version, sort), (spread, _) in done.items():
        low, high = np.quantile(
            resampled(spread[after], SEED + 1) - resampled(spread[before]), [0.025, 0.975]
        )
        change = (spread[after].mean() - spread[before].mean()) * YEAR
        rows.append({"row": "change", "version": version, "sort": sort, "mean": change,
                     "low": low, "high": high})  # fmt: skip
    return rows


def slope_rows(signal: Mapping[str, np.ndarray], returns: np.ndarray, where: Mapping[str, slice]
               ) -> list[dict[str, Any]]:  # fmt: skip
    """Average the monthly regressions across industries in each span.

    Args:
        signal: The signals.
        returns: The industries' returns.
        where: The spans.

    Returns:
        The rows.
    """
    rows = []
    for use in (["composite"], ["composite", "own"], ["supplier", "customer", "own"]):
        monthly = slopes(signal, returns, use)
        for span, at in where.items():
            for k, name in enumerate(use):
                beta, t = newey_west(np.ones((at.stop - at.start, 1)), monthly[at, k])
                rows.append({"row": "slope", "span": span, "beside": "+".join(use),
                             "signal": name, "mean": beta[0] * YEAR, "t": t[0]})  # fmt: skip
    return rows


def null_row(span: str, real: float, null: np.ndarray) -> dict[str, Any]:
    """Set the composite spread beside those of the relabelled links.

    Args:
        span: The span's name.
        real: The yearly spread with the true links.
        null: Each draw's yearly spread.

    Returns:
        The row. Its counts are a histogram in bins of 1% a year from −12%.
    """
    low, high, p95 = np.quantile(null, [0.025, 0.975, 0.95])
    counts = np.histogram(null, bins=np.arange(-0.12, 0.1201, 0.01))[0].tolist()
    return {"row": "null", "span": span, "draws": len(null), "real": real,
            "beaten": float((null < real).mean()), "mean": null.mean(), "low": low,
            "high": high, "p95": p95, "counts": counts}  # fmt: skip


def study(panel: Panel, weights: Weights) -> list[dict[str, Any]]:
    """Run every test.

    Args:
        panel: The returns.
        weights: Each table's weights.

    Returns:
        The rows of the results.
    """
    where, done = spans(panel.months), versions(panel, weights)
    main = {s: done["main", s][0] for s in SORTS}
    rows = spread_rows(done, where, panel.factors[1:])
    rows += change_rows(done, where["before"], where["after"])
    rows += slope_rows(signals(panel, weights), panel.returns, where)
    for span in ("before", "after"):
        real = main["composite"][where[span]].mean() * YEAR
        rows.append(null_row(span, real, relabelled(panel, weights, where[span])))
    rows += [{"row": "month", "month": month} | {s: main[s][t] for s in SORTS}
             for t, month in enumerate(panel.months[1:])]  # fmt: skip
    return rows


def rounded(row: Mapping[str, Any]) -> str:
    """A row as a line of JSON, with six decimals.

    Args:
        row: The row.

    Returns:
        The line.
    """
    return (
        json.dumps({k: round(float(v), 6) if isinstance(v, float) else v for k, v in row.items()})
        + "\n"
    )


def main(args: Sequence[str] | None = None) -> None:
    """Write the results, and print the spreads.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--sizes", type=Path, required=True)
    parser.add_argument("--paper", type=Path, default=PAPER)
    given = parser.parse_args(args)
    text = (given.paper / "flows.jsonl").read_text("utf-8")
    flows = [json.loads(line) for line in text.splitlines()]
    names = list(dict.fromkeys(r["seller"] for r in flows))
    span = min(SPANS.values())[0], max(end for _, end in SPANS.values())
    rows = study(load(Store(given.store), given.sizes, names, *span), shares(flows, names))
    (given.paper / "results.jsonl").write_text("".join(map(rounded, rows)), encoding="utf-8")
    for r in rows:
        if r["row"] == "spread":
            print(
                f"{r['span']:7}{r['version']:24}{r['sort']:10}{r['mean']:+.1%} "
                f"({r['low']:+.1%} to {r['high']:+.1%}) t {r['t']:+.2f}, "
                f"break-even {r['break_even'] * 1e4:.0f} bp"
            )


if __name__ == "__main__":  # pragma: no cover
    main()
