"""Compute the recorded results for the commodity, trend and relegation pool's paper (#3766).

``scripts/relegation_pool.py`` replays the four members and pools them in any mix. This study
first checks the replay against the recorded backtest. It then writes:

- the results by span of the pool, of each member and of each smaller pool.
- the split of the gap between the thesis's ratio and the result.
- the pool without the contracts that the index and the trend sleeve both hold.
- the change after June 2021, by member.
- the factor loadings, Lo's correction, the deepest fall and the length of a paper trade.

It writes ``papers/futures-monthly-commodity-trend-relegation-pool/results.jsonl``.

    uv run python scripts/relegation_pool_study.py --store <a store with every member's series>
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from commodities_three_sleeves_study import (  # noqa: E402
    PAPER_TRADE_CONST,
    _drawdown,
    _episode,
)
from eight_sources_study import _lo_sharpe  # noqa: E402
from past_risk_study import Frame, _cut  # noqa: E402
from relegation_pool import (  # noqa: E402
    MEMBERS,
    SHARED,
    UNIT,
    Book,
    kept,
    replay,
)
from relegation_pool_measures import (  # noqa: E402
    ALL_FOUR,
    CORE,
    POOL,
    SPANS,
    TESTED,
    bet_days,
    compare,
    evidence,
    fall,
    frame_of,
    gap_split,
    live_ratios,
    longest_fall,
    name,
    overlap,
    span_rows,
)

from open_familyoffice.costs import cash  # noqa: E402
from open_familyoffice.evaluation import factors  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / UNIT / "results.jsonl"
RECORD = ROOT / "backtests" / "portfolios" / f"{UNIT}.json"
SAME = 2e-6  # the rounding of a record's returns.
NEAR = 1e-5  # The widest gap allowed. Only the last two bars come near it.


def loadings(book: Book, returns: np.ndarray, store: Path, at: datetime) -> list[dict]:
    """The pool's loadings on the US stock factors, by the harness's own regression.

    Args:
        book: The members' runs.
        returns: The pool's returns.
        store: The local store, with the factors.
        at: The time of the record.

    Returns:
        One ``factors`` row a span.
    """
    records = {s: Store(store).records(s) for s in factors.SOURCES}
    rows = []
    for label, lo, hi in (s for s in SPANS if s[0] in TESTED):
        keep = [i for i, t in enumerate(book.times) if lo <= t[:10] < hi]
        stamps = [datetime.fromisoformat(book.times[i]) for i in [max(keep[0] - 1, 0), *keep]]
        found = factors.fits(stamps, [float(returns[i] - book.bills[i]) for i in keep],
                             records, at)  # fmt: skip
        fits = {k: {"value": v.value, "se": v.se} for k, v in found.items()}
        rows.append({"kind": "factors", "span": label, "fits": fits})
    return rows


def paper_trade(rows: list[dict]) -> dict:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        rows: The rows so far.

    Returns:
        One ``paper trade`` row: the years for each ratio.
    """
    by = {r["span"]: r["series"] for r in rows if r["kind"] == "span" and r["freq"] == "monthly"}
    ratios = {label: by[label][POOL]["sharpe"] for label in (*TESTED, "July 2021-2026")}
    ratios["trend and platinum"] = by["all four"][name(CORE)]["sharpe"]
    ratios["lo"] = next(r for r in rows if r["kind"] == "smoothing")["full"]["lo"]
    return {"kind": "paper trade", "ratio": ratios,
            "years": {k: PAPER_TRADE_CONST / v**2 for k, v in ratios.items()}}  # fmt: skip


def path_rows(frame: Frame) -> list[dict]:
    """Month-end growth, the fall from the peak, and each member's summed part.

    Args:
        frame: The monthly series.

    Returns:
        One ``path`` row a month.
    """
    months, mo = frame
    names = (POOL, name(CORE), "bills")
    wealth = {k: np.cumprod(1 + mo[k]) for k in names}
    down = {k: _drawdown(mo[k]) for k in names}
    parts = {s: np.cumsum(mo[f"part {s}"]) for s in MEMBERS}
    return [{"kind": "path", "month": m, **{k: round(float(wealth[k][i]), 5) for k in names},
             **{f"{k} fall": round(float(down[k][i]), 5) for k in names[:2]},
             "parts": {s: round(float(parts[s][i]), 5) for s in MEMBERS}}
            for i, m in enumerate(months)]  # fmt: skip


def check(book: Book, returns: np.ndarray, rec: dict) -> dict:
    """How closely the replayed pool gives the recorded backtest.

    Args:
        book: The members' runs.
        returns: The replayed pool's returns.
        rec: The record.

    Returns:
        One ``replay`` row.

    Raises:
        SystemExit: The replay doesn't give the record.
    """
    old = {t: r for t, r, _ in rec["series"]}
    if set(old) != set(book.times):
        raise SystemExit("the replay and the record don't hold the same periods")
    far = np.abs(np.array([old[t] for t in book.times]) - returns)
    off = [t[:10] for t, x in zip(book.times, far, strict=True) if x > SAME]
    if far.max() > NEAR:
        raise SystemExit(f"the replay is {far.max():.1e} from the record: check the store")
    return {"kind": "replay", "periods": len(far), "largest_gap": float(far.max()), "off": off}


def main() -> None:  # long-function: one deterministic pass over the pools, row kind by kind
    """Replay the members, pool them in each mix, and write ``results.jsonl``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=CACHE / "portfolios")
    parser.add_argument("--runs", type=Path, default=CACHE.parent / "paper-3766" / "runs",
                        help="the folder that keeps the members' runs")  # fmt: skip
    args = parser.parse_args()
    rec = json.loads(RECORD.read_text(encoding="utf-8"))
    at = datetime.fromisoformat(rec["run"])
    print("replaying the members, or reading their kept runs", flush=True)
    full = kept(args.runs / "full.pkl", lambda: replay(args.store, at))
    less = kept(args.runs / "without-shared.pkl", lambda: replay(args.store, at, SHARED))
    bills = Store(args.store).records(cash.RISK_FREE)
    book = Book(full, bills)
    mixes = [m for n in range(1, 5) for m in itertools.combinations(MEMBERS, n)]
    pools = {name(m): book.pool(m) for m in mixes}
    pool = pools[POOL]
    live = {s: [(t[:10], float(x)) for t, x in zip(book.times, pool.sizes[s], strict=True) if x]
            for s in MEMBERS}  # fmt: skip
    if max(v[0][0] for v in live.values()) != ALL_FOUR:
        raise SystemExit(f"the last member doesn't get its first size on {ALL_FOUR}")
    rows: list[dict] = [{
        "kind": "record", "verdict": rec["verdict"], "start": rec["start"][:10],
        "end": rec["end"][:10], "periods": rec["periods"], "strategy_net": rec["strategy, net"],
        "metrics": rec["metrics"],
        "checks": {c["name"]: {"passed": c["passed"], "reason": c["reason"]}
                   for c in rec["checks"]},
        "scaled": pool.scaled, "resize_cost": pool.resize_cost,
        "sizes": {s: {"start": v[0][0], "first": v[0][1], "last": v[-1][1]}
                  for s, v in live.items()},
    }, check(book, pool.returns, rec)]  # fmt: skip
    print(json.dumps(rows[1]), flush=True)
    frames = {freq: frame_of(book, pools, freq) for freq in ("daily", "monthly")}
    print("the spans, the gap and the comparisons", flush=True)
    rows += span_rows(frames, list(pools))
    rows += gap_split(frames["daily"])
    rows += live_ratios(frames["daily"])
    rows += compare(frames)
    print("the overlap and the fall", flush=True)
    rows += overlap(full, less, bills)
    rows.append(fall(frames["daily"]))
    rows += loadings(book, pool.returns, args.store, at)
    smooth: dict = {"kind": "smoothing"}
    for label, lo, hi in (s for s in SPANS if s[0] in TESTED):
        ser, _ = _cut(frames["monthly"], lo, hi)
        smooth[label] = _lo_sharpe(ser[POOL] - ser["bills"])
    rows.append(smooth)
    days, d = frames["daily"]
    rows += [{"kind": "episode", "pool": n, **_episode(days, d[n])} for n in (POOL, name(CORE))]
    rows.append(longest_fall(book, pool, rows[-2]))
    rows += evidence(book, pools)
    rows += bet_days(book)
    for year in sorted({k[:4] for k in days}):
        m = np.array([k[:4] == year for k in days])
        rows.append({"kind": "year", "year": year, "pool": float((d[POOL] - d["bills"])[m].sum()),
                     "parts": {s: float(d[f"part {s}"][m].sum()) for s in MEMBERS}})  # fmt: skip
    rows.append(paper_trade(rows))
    rows += path_rows(frames["monthly"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
