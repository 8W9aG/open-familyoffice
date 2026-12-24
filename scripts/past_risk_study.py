"""Compute the recorded results for the ``eight-sources-past-risk`` paper (#3755).

``scripts/past_risk_pool.py`` pools the members' own runs under four rules of size. This study
first checks the two ends against the recorded backtests: the portfolio's own and its
parent's. It then splits the gap between the two into the warm-up year and the sizes.

It also writes the paper's other numbers:

- the results by span, and the best member.
- each member's share of the risk and the return, and the pool without it.
- the factor loadings, and Lo's correction.
- the two crises, and the length of a paper trade.

It writes ``papers/eight-sources-past-risk/results.jsonl``.

    uv run python scripts/past_risk_study.py --store <a store with every member's series>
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

from bonds_events_credit_study import _aggregate, _boot_sr_diff, _summary  # noqa: E402
from commodities_three_sleeves_study import (  # noqa: E402
    DAILY_BLOCK,
    MONTHLY_BLOCK,
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    _drawdown,
    _episode,
    _mask,
)
from eight_sources_study import (  # noqa: E402
    COVID,
    GFC,
    MEMBERS,
    SPANS,
    VERSUS,
    _lo_sharpe,
    _ppy,
)
from past_risk_pool import (  # noqa: E402
    HINDSIGHT,
    PARENT,
    PAST,
    RULES,
    SIZES_ONLY,
    UNIT,
    WARM_ONLY,
    Book,
    Sizes,
    replay,
)

from open_familyoffice.evaluation import factors  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / UNIT
OUT = PAPER / "results.jsonl"
RECORDS = ROOT / "backtests" / "portfolios"
SAME = 2e-6  # a record rounds its returns, so a replay can be this far from it

Frame = tuple[list[str], dict[str, np.ndarray]]  # the keys, and each series by name


def _record(unit: str) -> dict:
    """A portfolio's recorded backtest.

    Args:
        unit: The portfolio's id.

    Returns:
        The record.
    """
    return json.loads((RECORDS / f"{unit}.json").read_text(encoding="utf-8"))


def _check(book: Book, returns: np.ndarray, unit: str) -> dict:
    """How closely a replayed pool gives the recorded backtest.

    Args:
        book: The members' runs.
        returns: The replayed pool's returns.
        unit: The recorded portfolio.

    Returns:
        One ``replay`` row.
    """
    rec = {t: r for t, r, _ in _record(unit)["series"]}
    both = [(float(r), rec[t]) for t, r in zip(book.times, returns, strict=True) if t in rec]
    a, b = np.array(both).T
    return {"kind": "replay", "unit": unit, "periods": len(book.times), "recorded": len(rec),
            "shared": len(both), "largest_gap": float(np.abs(a - b).max()),
            "same": float(np.mean(np.abs(a - b) <= SAME)),
            "corr": float(np.corrcoef(a, b)[0, 1])}  # fmt: skip


def _cut(frame: Frame, lo: str, hi: str) -> tuple[dict[str, np.ndarray], float]:
    """A frame's series on one span, and its periods a year.

    Args:
        frame: The daily or the monthly series.
        lo: The span's first day.
        hi: The day after its last.

    Returns:
        The series, and the periods a year.
    """
    keys, ser = frame
    m = _mask(keys, lo, hi)
    inside = [k for k, x in zip(keys, m, strict=True) if x]
    return {k: v[m] for k, v in ser.items()}, (
        MONTHLY_PPY if len(inside[0]) == len("2026-01") else _ppy(inside)
    )


def _sharpe(ser: dict[str, np.ndarray], name: str, ppy: float) -> float:
    """A series' Sharpe ratio over bills, a year.

    Args:
        ser: The series.
        name: The one to measure.
        ppy: The periods a year.

    Returns:
        The ratio.
    """
    return _summary(ser[name], ser["bills"], ppy)["sharpe"]


def _spans(frames: dict[str, Frame]) -> list[dict]:
    """The summary of each rule's pool and each member, and the split of the gap, by span.

    The gap is the hindsight pool's ratio less the past pool's. The warm-up can go first or
    last, and so can the sizes. Each order gives a part, and the split reports their mean.

    Args:
        frames: The daily and the monthly series.

    Returns:
        One ``span`` row and one ``split`` row for each span and frequency.
    """
    rows = []
    for (freq, frame), (label, lo, hi) in itertools.product(frames.items(), SPANS):
        ser, ppy = _cut(frame, lo, hi)
        block = DAILY_BLOCK if freq == "daily" else MONTHLY_BLOCK
        rows.append({"kind": "span", "freq": freq, "span": label, "ppy": ppy,
                     "periods": len(ser["bills"]),
                     "series": {n: _summary(ser[n], ser["bills"], ppy)
                                for n in (*RULES, *MEMBERS)}})  # fmt: skip
        s = {rule: _sharpe(ser, rule, ppy) for rule in RULES}
        warm = [s[HINDSIGHT] - s[WARM_ONLY], s[SIZES_ONLY] - s[PAST]]
        size = [s[HINDSIGHT] - s[SIZES_ONLY], s[WARM_ONLY] - s[PAST]]
        boot = {
            name: _boot_sr_diff(ser[a], ser[b], ser["bills"], ppy, block)
            for name, a, b in (
                ("gap", HINDSIGHT, PAST),
                ("warm-up first", HINDSIGHT, WARM_ONLY),
                ("sizes last", WARM_ONLY, PAST),
                ("sizes first", HINDSIGHT, SIZES_ONLY),
                ("warm-up last", SIZES_ONLY, PAST),
            )
        }
        rows.append({"kind": "split", "freq": freq, "span": label, "sharpe": s,
                     "gap": s[HINDSIGHT] - s[PAST], "warm_up": float(np.mean(warm)),
                     "sizes": float(np.mean(size)), "boot": boot})  # fmt: skip
    return rows


def _swaps(book: Book, rules: dict[str, Sizes], base: np.ndarray) -> list[dict]:
    """The hindsight pool with one member at a time sized from its past.

    Args:
        book: The members' runs.
        rules: The sizes by rule.
        base: The hindsight pool's returns.

    Returns:
        One ``swap`` row a member and part of the rule. ``too small`` keeps only the past
        sizes below the parent's, and ``too large`` only those above it.
    """
    tried = {rule: rules[rule] for rule in (PAST, WARM_ONLY, SIZES_ONLY)}
    for name, pick in (("too small", min), ("too large", max)):  # one side of the sizes' error
        tried[name] = {
            s: [pick(a, b) for a, b in zip(rules[SIZES_ONLY][s], rules[HINDSIGHT][s], strict=True)]
            for s in MEMBERS
        }
    rows = []
    for sid, rule in itertools.product(MEMBERS, tried):
        path = book.pool({**rules[HINDSIGHT], sid: tried[rule][sid]})
        frame = _aggregate(
            book.times,
            {"base": base, "one": path.returns, "bills": np.array(book.bills)},
            lambda t: t[:10],
        )
        change = {}
        for label, lo, hi in SPANS:
            ser, ppy = _cut(frame, lo, hi)
            change[label] = _sharpe(ser, "one", ppy) - _sharpe(ser, "base", ppy)
        rows.append({"kind": "swap", "member": sid, "rule": rule, "change": change})
    return rows


def _size_rows(book: Book, rules: dict[str, Sizes]) -> list[dict]:
    """Each member's size from the past, as a multiple of its size from the whole record.

    Args:
        book: The members' runs.
        rules: The sizes by rule.

    Returns:
        One ``size`` row a member, with the size at each month's end.
    """
    rows = []
    for sid in MEMBERS:
        past, fixed = rules[PAST][sid], rules[HINDSIGHT][sid][0]
        ends = book.ends[sid]
        live = [k for k, x in enumerate(past) if x > 0]
        months = {ends[k][:7]: past[k] / fixed for k in live}  # the month's last size
        changes = sum(past[k] != past[k - 1] for k in live[1:])
        ratio = np.array([past[k] / fixed for k in live])
        rows.append({"kind": "size", "member": sid, "hindsight": fixed, "first": past[live[0]],
                     "last": past[live[-1]], "start": ends[live[0]][:10], "changes": changes,
                     "low": float(ratio.min()), "high": float(ratio.max()),
                     "path": {m: round(v, 4) for m, v in months.items()}})  # fmt: skip
    return rows


def _first_years(book: Book, rules: dict[str, Sizes], parts: dict[str, np.ndarray]) -> list[dict]:
    """What each member earned in its warm-up year, beside its later years, at the parent's size.

    Args:
        book: The members' runs.
        rules: The sizes by rule.
        parts: Each member's part of the pool with the parent's sizes.

    Returns:
        One ``first year`` row a member: its part in the warm-up, and its mean part and the
        standard deviation of its parts over the whole years after it.
    """
    rows = []
    for sid in MEMBERS:
        k = next(k for k, x in enumerate(rules[PAST][sid]) if x > 0)
        start, last = (datetime.fromisoformat(book.ends[sid][i]) for i in (k, -1))
        stamps = [datetime.fromisoformat(t) for t in book.times]
        years: dict[int, float] = {}
        for t, x in zip(stamps, parts[sid], strict=True):
            years[(t - start).days // 365] = years.get((t - start).days // 365, 0.0) + float(x)
        whole = [years.get(n, 0.0) for n in range((last - start).days // 365)]
        rows.append({"kind": "first year", "member": sid, "warm_up": years.get(-1, 0.0),
                     "later_mean": float(np.mean(whole)), "later_sd": float(np.std(whole, ddof=1)),
                     "later_years": len(whole)})  # fmt: skip
    return rows


def _parts(frames: dict[str, Frame], book: Book, sizes: Sizes) -> list[dict]:
    """Each member's share of the risk and the return, and the pool without it, by span.

    Args:
        frames: The daily and the monthly series. The daily hold each member's part.
        book: The members' runs.
        sizes: The portfolio's own sizes.

    Returns:
        One ``parts`` row a span.
    """
    without = {}
    for sid in MEMBERS:
        path = book.pool({**sizes, sid: [0.0] * len(sizes[sid])})
        without[sid] = path.returns
    drop = _aggregate(book.times, {**without, "bills": np.array(book.bills)}, lambda t: t[:10])
    rows = []
    for label, lo, hi in SPANS:
        ser, ppy = _cut(frames["daily"], lo, hi)
        x = np.column_stack([ser[f"part {s}"] for s in MEMBERS])
        cov, mean = np.cov(x.T), x.mean(axis=0)
        left, _ = _cut(drop, lo, hi)
        rows.append({"kind": "parts", "span": label,
                     "risk": dict(zip(MEMBERS, (cov.sum(1) / cov.sum()).tolist(), strict=True)),
                     "return": dict(zip(MEMBERS, (mean / mean.sum()).tolist(), strict=True)),
                     "without": {s: _sharpe(left, s, ppy) for s in MEMBERS}})  # fmt: skip
    return rows


def _versus(frames: dict[str, Frame]) -> list[dict]:
    """The portfolio against its best member on each span of ``VERSUS``.

    Args:
        frames: The daily and the monthly series.

    Returns:
        One ``versus`` row a span and frequency. The best member is the one with the highest
        daily ratio on the span.
    """
    rows = []
    for label, lo, hi in (s for s in SPANS if s[0] in VERSUS):
        day, ppy = _cut(frames["daily"], lo, hi)
        best = max(MEMBERS, key=lambda s: _sharpe(day, s, ppy))  # noqa: B023, read at once
        for freq, block in (("daily", DAILY_BLOCK), ("monthly", MONTHLY_BLOCK)):
            ser, p = _cut(frames[freq], lo, hi)
            boot = _boot_sr_diff(ser[PAST], ser[best], ser["bills"], p, block)
            rows.append({"kind": "versus", "span": label, "freq": freq, "best": best,
                         "periods": len(ser["bills"]), "boot": boot})  # fmt: skip
    return rows


def _loadings(book: Book, returns: np.ndarray, store: Path, at: datetime) -> list[dict]:
    """The portfolio's loadings on the US stock factors, by the harness's own regression.

    Args:
        book: The members' runs.
        returns: The portfolio's returns.
        store: The local store, with the factors.
        at: The time of the record.

    Returns:
        One ``factors`` row a span.
    """
    data = Store(store)
    records = {s: data.records(s) for s in factors.SOURCES}
    rows = []
    for label, lo, hi in SPANS:
        keep = [i for i, t in enumerate(book.times) if lo <= t[:10] < hi]
        stamps = [datetime.fromisoformat(book.times[i]) for i in [max(keep[0] - 1, 0), *keep]]
        y = [float(returns[i] - book.bills[i]) for i in keep]
        found = factors.fits(stamps, y, records, at)
        fits = {k: {"value": v.value, "se": v.se} for k, v in found.items()}
        rows.append({"kind": "factors", "span": label, "fits": fits})
    return rows


def _windows(frames: dict[str, Frame]) -> list[dict]:
    """The portfolio and its parent in the two crises, and each member's part of it.

    Args:
        frames: The daily and the monthly series.

    Returns:
        One ``window`` row a crisis.
    """
    days, d = frames["daily"]
    rows = []
    for name, (lo, hi) in (("covid", COVID), ("gfc", GFC)):
        m = np.array([lo <= k <= hi for k in days])
        row = {"kind": "window", "name": name, "first": lo, "last": hi,
               "parts": {s: float(d[f"part {s}"][m].sum()) for s in MEMBERS},
               "alone": {s: float(np.prod(1 + d[s][m]) - 1) for s in MEMBERS}}  # fmt: skip
        for rule in (PAST, HINDSIGHT):
            over = np.cumprod(1 + d[rule][m]) / np.cumprod(1 + d["bills"][m])
            peak = np.maximum.accumulate(np.concatenate([[1.0], over]))[1:]
            row[rule] = {"return": float(np.prod(1 + d[rule][m]) - 1),
                         "low_over_bills": float((over / peak).min() - 1)}  # fmt: skip
        rows.append(row)
    return rows


def _paper_trade(rows: list[dict]) -> dict:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        rows: The rows so far.

    Returns:
        One ``paper trade`` row: the years for each ratio, and for the gap to the parent.
    """
    ratio = {r["span"]: r["series"][PAST]["sharpe"] for r in rows
             if r["kind"] == "span" and r["freq"] == "monthly"}  # fmt: skip
    lo = next(r for r in rows if r["kind"] == "smoothing")
    ratio |= {f"lo {span}": lo[span][PAST]["lo"] for span in VERSUS}
    ratio["half all eight"] = ratio["all eight"] / 2
    split = next(r for r in rows if r["kind"] == "split" and r["freq"] == "monthly"
                 and r["span"] == "full")  # fmt: skip
    months = next(r["periods"] for r in rows if r["kind"] == "span" and r["span"] == "full"
                  and r["freq"] == "monthly")  # fmt: skip
    gap = split["boot"]["gap"]
    se_year = (gap["ci_hi"] - gap["ci_lo"]) / (2 * 1.96) * (months / MONTHLY_PPY) ** 0.5
    return {"kind": "paper trade", "ratio": ratio,
            "years": {k: PAPER_TRADE_CONST / v**2 for k, v in ratio.items()},
            "gap_se_one_year": se_year,
            "gap_years": PAPER_TRADE_CONST * (se_year / gap["sr_diff"]) ** 2}  # fmt: skip


def _paths(frame: Frame) -> list[dict]:
    """Month-end growth of 1 and the fall from the peak, for the figures.

    Args:
        frame: The monthly series.

    Returns:
        One ``path`` row a month.
    """
    months, mo = frame
    names = (PAST, HINDSIGHT, "bills")
    wealth = {k: np.cumprod(1 + mo[k]) for k in names}
    fall = {k: _drawdown(mo[k]) for k in names}
    return [{"kind": "path", "month": m, **{k: round(float(wealth[k][i]), 5) for k in names},
             **{f"{k} fall": round(float(fall[k][i]), 5) for k in names}}
            for i, m in enumerate(months)]  # fmt: skip


def main() -> None:  # long-function: one deterministic pass over the pools, row kind by kind
    """Replay the members, pool them under each rule, and write ``results.jsonl``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=CACHE / "portfolios")
    parser.add_argument("--runs", type=Path, default=CACHE.parent / "paper-3755" / "runs.pkl",
                        help="the file that keeps the members' runs")  # fmt: skip
    args = parser.parse_args()
    rec = _record(UNIT)
    at = datetime.fromisoformat(rec["run"])
    print("replaying the eight members, or reading their kept runs", flush=True)
    book = Book(replay(args.store, at, args.runs))
    rules = book.sizes()
    pools = {rule: book.pool(sizes) for rule, sizes in rules.items()}
    rows: list[dict] = [{
        "kind": "record", "verdict": rec["verdict"], "start": rec["start"][:10],
        "end": rec["end"][:10], "periods": rec["periods"], "strategy_net": rec["strategy, net"],
        "parent_net": _record(PARENT)["strategy, net"], "metrics": rec["metrics"],
        "weights": rec["weights"],
        "checks": {c["name"]: {"passed": c["passed"], "reason": c["reason"]}
                   for c in rec["checks"]},
        "scaled": {r: p.scaled for r, p in pools.items()},
        "resize_cost": {r: p.resize_cost for r, p in pools.items()},
    }]  # fmt: skip
    ends = [_check(book, pools[PAST].returns, UNIT), _check(book, pools[HINDSIGHT].returns, PARENT)]
    for row in ends:
        print(json.dumps(row), flush=True)
    if ends[0]["largest_gap"] > SAME or ends[0]["shared"] != rec["periods"]:
        raise SystemExit(f"the replay doesn't give the record of {UNIT}: check the store")
    rows += ends
    series = {**{r: p.returns for r, p in pools.items()}, "bills": np.array(book.bills),
              **book.alone, **{f"part {s}": x for s, x in pools[PAST].parts.items()}}  # fmt: skip
    frames = {"daily": _aggregate(book.times, series, lambda t: t[:10]),
              "monthly": _aggregate(book.times, series, lambda t: t[:7])}  # fmt: skip
    print("the split, the swaps and the parts", flush=True)
    rows += _spans(frames)
    rows += _swaps(book, rules, pools[HINDSIGHT].returns)
    rows += _size_rows(book, rules)
    rows += _first_years(book, rules, pools[HINDSIGHT].parts)
    rows += _parts(frames, book, rules[PAST])
    rows += _versus(frames)
    rows += _loadings(book, pools[PAST].returns, args.store, at)
    smooth: dict = {"kind": "smoothing"}
    for label, lo, hi in (s for s in SPANS if s[0] in VERSUS):
        ser, _ = _cut(frames["monthly"], lo, hi)
        smooth[label] = {r: _lo_sharpe(ser[r] - ser["bills"]) for r in (PAST, HINDSIGHT)}
    rows.append(smooth)
    rows += [{"kind": "episode", "rule": r, **_episode(frames["daily"][0], frames["daily"][1][r])}
             for r in (PAST, HINDSIGHT)]  # fmt: skip
    rows += _windows(frames)
    rows.append(_paper_trade(rows))
    rows += _paths(frames["monthly"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
