"""Run the experiments of the paper on Filecoin's overnight move and the next US session (#1542).

It reads the bars that ``scripts/fil_overnight_data.py`` pulled into its staging store. It
writes one JSON line per result to ``papers/filecoin-overnight/results.jsonl``:

    uv run python scripts/fil_overnight_data.py
    uv run python scripts/fil_overnight_experiments.py [--root DIR]

The main sample ends before :data:`HOLDOUT`. The nights from then on are kept for the paper
trade, and only counted here.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fil_overnight_data as fd  # noqa: E402
import fil_overnight_model as fm  # noqa: E402

from open_familyoffice.data.macro import nyse_calendar
from open_familyoffice.data.markets import coinbase  # noqa: E402
from open_familyoffice.evaluation.stats.haircut import bh  # noqa: E402
from open_familyoffice.evaluation.stats.selection import stepm  # noqa: E402
from open_familyoffice.schedule import DAILY, HOURLY  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "filecoin-overnight" / "results.jsonl"
COIN = "FIL-USD"
CONTROLS = ("BTC-USD", "ETH-USD")
HOLDOUT = date(2026, 12, 2)  # the first day of the paper trade, which the tests never see
MIN_NIGHTS = 500  # the fewest main-sample nights that a coin of the family needs
ALPHA = 0.05  # StepM's family-wise error rate
BLOCK = 5  # StepM's bootstrap block, in sessions
REPS = 2000  # StepM's bootstrap samples
SEED = 1542  # StepM's seed


def aligned(x: Mapping[date, float], y: Mapping[date, float],
            days: Sequence[date]) -> tuple[list[date], list[float], list[float]]:  # fmt: skip
    """The days on which both series have a value, with the two series on them.

    Args:
        x: The first series, by day.
        y: The second series, by day.
        days: The days to keep, in order.

    Returns:
        The days, then the two series on them.
    """
    kept = [d for d in days if d in x and d in y]
    return kept, [x[d] for d in kept], [y[d] for d in kept]


def counts(found: Sequence[date], x: Mapping[date, float], weekend: set[date]) -> dict[str, Any]:
    """How many nights pass the gate: in total, each year, and on weekday and weekend nights.

    Args:
        found: The main sample's days.
        x: The coin's overnight returns.
        weekend: The days whose night spans a weekend or a holiday.

    Returns:
        The counts of nights and of gated nights, up and down.
    """
    gated = [d for d in found if abs(x[d]) >= fm.GATE]
    years = Counter(d.year for d in found)
    up = Counter(d.year for d in gated if x[d] > 0)
    down = Counter(d.year for d in gated if x[d] < 0)
    return {"nights": len(found), "gated": len(gated), "first": found[0].isoformat(),
            "last": found[-1].isoformat(),
            "weekday": {"nights": sum(d not in weekend for d in found),
                        "gated": sum(d not in weekend for d in gated)},
            "weekend": {"nights": sum(d in weekend for d in found),
                        "gated": sum(d in weekend for d in gated)},
            "years": [{"year": k, "nights": years[k], "up": up[k], "down": down[k]}
                      for k in sorted(years)]}  # fmt: skip


def coin_lines(coin: str, x: Mapping[date, float], spy: Mapping[str, Mapping[date, float]],
               found: Sequence[date], weekend: set[date]) -> list[dict[str, Any]]:  # fmt: skip
    """Every test of one coin: the regressions, the gate, its subsamples and the descriptions.

    Args:
        coin: The coin's product id.
        x: Its overnight returns, by day.
        spy: SPY's ``open_close``, ``close_close`` and ``gap``, by day.
        found: The main sample's days.
        weekend: The days whose night spans a weekend or a holiday.

    Returns:
        The result lines.
    """
    days, xs, ys = aligned(x, spy["open_close"], found)
    gaps = [spy["gap"][d] for d in days]
    up = [1.0 if v >= fm.GATE else 0.0 for v in xs]
    down = [1.0 if v <= -fm.GATE else 0.0 for v in xs]
    half = len(days) // 2
    lines: list[dict[str, Any]] = [
        {"kind": "counts", "coin": coin, **counts(days, x, weekend)},
        {"kind": "regression", "coin": coin, "model": "x", **fm.hac(ys, {"x": xs})},
        {"kind": "regression", "coin": coin, "model": "x+gap",
         **fm.hac(ys, {"x": xs, "gap": gaps})},
        {"kind": "regression", "coin": coin, "model": "gate",
         **fm.hac(ys, {"up": up, "down": down})},
        {"kind": "regression", "coin": coin, "model": "gate+gap",
         **fm.hac(ys, {"up": up, "down": down, "gap": gaps})},
    ]  # fmt: skip
    subsets = {"main": range(len(days)), "first half": range(half),
               "second half": range(half, len(days)),
               "weekday": [i for i, d in enumerate(days) if d not in weekend],
               "weekend": [i for i, d in enumerate(days) if d in weekend]}  # fmt: skip
    for name, idx in subsets.items():
        sub = [days[i] for i in idx]
        lines.append({"kind": "gate", "coin": coin, "sample": name, "first": sub[0].isoformat(),
                      "last": sub[-1].isoformat(),
                      **fm.gated([xs[i] for i in idx], [ys[i] for i in idx], fm.GATE)})  # fmt: skip
    cd, cx, cy = aligned(x, spy["close_close"], found)
    lines += [
        {"kind": "close-close", "coin": coin, **fm.gated(cx, cy, fm.GATE),
         "regression": fm.hac(cy, {"x": cx})},
        {"kind": "deciles", "coin": coin, "rows": fm.deciles(xs, ys)},
        {"kind": "big-days", "coin": coin, **fm.big_days(xs, ys, fm.GATE)},
        {"kind": "thresholds", "coin": coin,
         "rows": [fm.gated(xs, ys, g) for g in fm.THRESHOLDS]},
    ]  # fmt: skip
    return lines


def family_line(moves: Mapping[str, Mapping[date, float]], y: Mapping[date, float],
                found: Sequence[date], k: float) -> dict[str, Any]:  # fmt: skip
    """The gate's test on every coin of the family, with the family-wise corrections.

    Args:
        moves: Each coin's overnight returns, by day.
        y: SPY's sessions, by day.
        found: The main sample's days.
        k: FIL's gate as a multiple of its trailing volatility.

    Returns:
        A row for each coin with enough nights, FIL's rank, the Benjamini–Hochberg q-values,
        Holm's p-values, and the coins that StepM finds in either direction.
    """
    rows = []
    for coin, x in sorted(moves.items()):
        days, xs, ys = aligned(x, y, found)
        g = fm.gated(xs, ys, fm.GATE)
        if len(days) < MIN_NIGHTS or g["signed"] is None or math.isnan(g["signed"]["t"]):
            continue
        v = fm.vol_gated(xs, ys, k)
        rows.append({"coin": coin, "nights": len(days), "gated": g["up"] + g["down"],
                     "mean": g["signed"]["mean"], "t": g["signed"]["t"], "p": g["signed"]["p"],
                     "hit": g["hit"], "beta": fm.hac(ys, {"x": xs})["x"],
                     "vol_gated": v["up"] + v["down"],
                     "vol_mean": v["signed"]["mean"] if v["signed"] else None,
                     "vol_t": v["signed"]["t"] if v["signed"] else None})  # fmt: skip
    ps = [r["p"] for r in rows]
    for r, q, h in zip(rows, bh(ps), fm.holm(ps), strict=True):
        r["q"], r["holm"] = q, h
    series = [fm.signed_series(moves[r["coin"]], y, found, fm.GATE) for r in rows]
    both = [*series, *[[-v for v in s] for s in series]]
    found_rows = stepm(both, [0.0] * len(found), ALPHA, BLOCK, fm.LAGS, reps=REPS, seed=SEED)
    for i in found_rows:
        rows[i % len(rows)]["stepm"] = "long" if i < len(rows) else "short"
    by_t = {r["coin"]: abs(r["t"]) for r in rows}
    return {"kind": "family", "coins": len(rows), "alpha": ALPHA, "block": BLOCK, "reps": REPS,
            "seed": SEED, "fil_rank": fm.rank(by_t, COIN), "rows": rows}  # fmt: skip


def cumulative_line(coin: str, x: Mapping[date, float], oc: Mapping[date, float],
                    cc: Mapping[date, float], found: Sequence[date]) -> dict[str, Any]:  # fmt: skip
    """Cumulative signed SPY return on gated nights: open-to-close beside close-to-close.

    Args:
        coin: The coin's product id.
        x: Its overnight returns, by day.
        oc: SPY's open-to-close returns, by day.
        cc: SPY's close-to-close returns, by day.
        found: The main sample's days.

    Returns:
        Points ``[day, oc_sum, cc_sum]`` over the gated nights, oldest first.
    """
    oc_sum = 0.0
    cc_sum = 0.0
    points = []
    for d in found:
        if d in x and d in oc and d in cc and abs(x[d]) >= fm.GATE:
            s = fm.sign(x[d])
            oc_sum += s * oc[d]
            cc_sum += s * cc[d]
            points.append([d.isoformat(), round(oc_sum, 6), round(cc_sum, 6)])
    return {"kind": "cumulative", "coin": coin, "gate": fm.GATE, "points": points}


def futures_line(x: Mapping[date, float], es: Mapping[date, float], nq: Mapping[date, float],
                 y: Mapping[date, float], found: Sequence[date]) -> dict[str, Any]:  # fmt: skip
    """FIL's move against ES's and NQ's over the same nights, on the span Yahoo keeps.

    Args:
        x: FIL's overnight returns.
        es: ES's overnight returns, from Yahoo's hourly ES=F.
        nq: NQ's, from NQ=F.
        y: SPY's sessions.
        found: The main sample's days.

    Returns:
        The span, the correlations of FIL with ES and NQ, and the regressions of SPY's
        session on FIL alone, on ES and NQ, and on all three.
    """
    days = [d for d in found if d in x and d in es and d in nq and d in y]
    xs, e, q, ys = ([s[d] for d in days] for s in (x, es, nq, y))
    return {"kind": "futures", "first": days[0].isoformat(), "last": days[-1].isoformat(),
            "nights": len(days), "corr_es": statistics.correlation(xs, e),
            "corr_nq": statistics.correlation(xs, q),
            "fil": fm.hac(ys, {"x": xs}), "futures": fm.hac(ys, {"es": e, "nq": q}),
            "all": fm.hac(ys, {"x": xs, "es": e, "nq": q}),
            "gate": fm.gated(xs, ys, fm.GATE)}  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    """Read the staged bars, run every test, and write the results.

    Args:
        argv: The arguments, or None for the command line's.

    Returns:
        0.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=fd.STAGING, help="the staging store")
    parser.add_argument("--out", type=Path, default=OUT, help="the results file")
    args = parser.parse_args(argv)
    store = Store(args.root)
    spy_bars = store.bars(Source(fd.YAHOO, fd.SPY), DAILY)
    last = date.fromisoformat(spy_bars[-1].time[:10])
    early = {d: t for d, (t, _) in nyse_calendar.read(last).early.items()}
    found = fm.sessions(spy_bars, early)
    all_nights = fm.nights(found)
    weekend = {n.day for n in all_nights if n.weekend}
    spy = {"open_close": {s.day: s.open_close for s in found},
           "close_close": {s.day: s.close_close for s in found if s.close_close is not None},
           "gap": {s.day: s.gap for s in found if s.gap is not None}}  # fmt: skip
    family = json.loads((args.root / fd.FAMILY).read_text(encoding="utf-8"))
    moves = {c: fm.overnight(fm.closes(store.bars(Source(coinbase.DATASET, c), HOURLY)), all_nights)
             for c in family}  # fmt: skip
    start = min(moves[COIN])
    main_days = [n.day for n in all_nights if start <= n.day < HOLDOUT and n.day in spy["gap"]]
    held = [d for d in moves[COIN] if d >= HOLDOUT]
    k = fm.vol_multiple([moves[COIN][d] for d in main_days if d in moves[COIN]])
    lines: list[dict[str, Any]] = [{"kind": "holdout", "from": HOLDOUT.isoformat(),
                                    "nights": len(held)}]  # fmt: skip
    for coin in (COIN, *CONTROLS):
        lines += coin_lines(coin, moves[coin], spy, main_days, weekend)
        days, xs, ys = aligned(moves[coin], spy["open_close"], main_days)
        lines.append({"kind": "vol-gate", "coin": coin, **fm.vol_gated(xs, ys, k)})
        lines.append(cumulative_line(coin, moves[coin], spy["open_close"], spy["close_close"],
                                     main_days))  # fmt: skip
    futures = {f: fm.overnight(fm.closes(store.bars(Source(fd.YAHOO, f), HOURLY)), all_nights)
               for f in fd.FUTURES}  # fmt: skip
    lines.append(futures_line(moves[COIN], futures["ES=F"], futures["NQ=F"],
                              spy["open_close"], main_days))  # fmt: skip
    lines.append(family_line(moves, spy["open_close"], main_days, k))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
    print(f"wrote {len(lines)} lines to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
