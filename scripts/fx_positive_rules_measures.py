"""The measures of the paper on the weekly currency portfolio (#4242).

``scripts/fx_positive_rules_study.py`` calls them on the runs of
``scripts/fx_positive_rules_lab.py``. Each one gives rows of ``results.jsonl``.

The harness sets a member's weight from the volatility of the positions that it holds now. To
mix thousands of books, :func:`sizes` uses each member's own past returns in its place. The
paper calls such a mix an estimate, and compares it with the harness on every book of both.
"""

from __future__ import annotations

import itertools
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fx_positive_rules_lab as fx  # noqa: E402
from bonds_events_credit_study import _aggregate, _boot_sr_diff, _summary  # noqa: E402
from commodities_three_sleeves_study import (  # noqa: E402
    DAILY_BLOCK,
    MONTHLY_BLOCK,
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    _drawdown,
    _mask,
)

from open_familyoffice.evaluation.stats import metrics  # noqa: E402

Slim = Mapping[str, Any]  # a run's times, returns, bills and costs (fx_positive_rules_lab.slim)

WINDOW = 252  # the portfolio's window, in daily bars
FIRST_DAYS = 21  # the fewest past days in the market that give a member a size
END = "2027-01-01"
SPANS = {
    "full": ("1996-11-01", END),
    "late": (fx.LATE, END),
    "2002-2007": ("2002-03-26", "2008-01-01"),
    "2008-2014": ("2008-01-01", "2015-01-01"),
    "2015-2020": ("2015-01-01", "2021-01-01"),
    "2021-2026": ("2021-01-01", END),
}
# Novy-Marx (2015), Table 1: the best 3 of 10 signals, mixed at equal weights, have the bias of
# the best of 164 single ones.
SINGLES = 164


def years(times: Sequence[str]) -> float:
    """The periods a year of a span.

    Args:
        times: Its times, ISO 8601.
    """
    first, last = (np.datetime64(times[i][:10]) for i in (0, -1))
    return len(times) / ((last - first).astype(int) + 1) * 365.25


def cut(run: Slim, span: str, freq: str = "daily") -> tuple[np.ndarray, np.ndarray, float]:
    """A run's returns and bills on a span, and its periods a year.

    Args:
        run: The run.
        span: The span's name in :data:`SPANS`.
        freq: ``daily`` or ``monthly``.
    """
    m = _mask([t[:10] for t in run["times"]], *SPANS[span])
    times = [t for t, inside in zip(run["times"], m, strict=True) if inside]
    returns, bills = np.array(run["returns"])[m], np.array(run["bills"])[m]
    if freq == "monthly":
        _, got = _aggregate(times, {"r": returns, "b": bills}, lambda t: t[:7])
        return got["r"], got["b"], MONTHLY_PPY
    return returns, bills, years(times)


def ratio(excess: np.ndarray, ppy: float) -> float:
    """The Sharpe ratio a year of excess returns, or 0 for a series that doesn't vary.

    Args:
        excess: The returns over bills.
        ppy: The periods a year.
    """
    spread = float(excess.std(ddof=1))
    return float(excess.mean() / spread * math.sqrt(ppy)) if spread > fx.NONE else 0.0


def sizes(excess: np.ndarray) -> np.ndarray:
    """Each member's size on each day: one over its past volatility, or 0 on a day in bills.

    The volatility on a day reads the member's last :data:`WINDOW` days in the market before it.

    Args:
        excess: The members' returns over bills, a row a day and a column a member.
    """
    out = np.zeros_like(excess)
    for j in range(excess.shape[1]):
        on = np.flatnonzero(np.abs(excess[:, j]) > fx.NONE)
        x = excess[on, j]
        total = np.concatenate([[0.0], np.cumsum(x)])
        square = np.concatenate([[0.0], np.cumsum(x * x)])
        for k in range(FIRST_DAYS, len(on)):
            lo = max(0, k - WINDOW)
            mean = (total[k] - total[lo]) / (k - lo)
            out[on[k], j] = ((square[k] - square[lo]) / (k - lo) - mean**2) ** -0.5
    return out


def mixed(excess: np.ndarray, size: np.ndarray, held: np.ndarray) -> np.ndarray:
    """The excess return of the members at weights in proportion to their sizes.

    Args:
        excess: The members' returns over bills.
        size: Their sizes, from :func:`sizes`.
        held: Which members are in the mix: one flag a member, or a row of flags a day.

    Returns:
        One return a day, and 0 on a day on which every member is in bills.
    """
    w = size * held
    total = w.sum(axis=1)
    return np.divide((w * excess).sum(axis=1), total, out=np.zeros(len(w)), where=total > 0)


def pool(found: Mapping[tuple[str, ...], Any]) -> tuple[list[str], np.ndarray, np.ndarray]:
    """The days, the members' excess returns and their sizes, from their runs alone.

    Args:
        found: The runs by task.
    """
    alone = [found["alone", m] for m in fx.POOL]
    times = alone[0]["times"]
    bills = np.array(alone[0]["bills"])
    excess = np.column_stack([np.array(r["returns"]) - bills for r in alone])
    return times, excess, sizes(excess)


def flags(members: Sequence[str]) -> np.ndarray:
    """One flag for each member of :data:`fx_positive_rules_lab.POOL`.

    Args:
        members: The members in a mix.
    """
    return np.array([m in members for m in fx.POOL], dtype=float)


def book_rows(found: Mapping[tuple[str, ...], Any]) -> list[dict]:
    """Each book's verdict, checks, returns by span, and its estimate from the members' runs.

    Args:
        found: The runs by task.
    """
    times, excess, size = pool(found)
    late = _mask([t[:10] for t in times], *SPANS["late"])
    rows = []
    for name, (members, _) in fx.books().items():
        got = found["book", name]
        run, held = got["run"], got["held"]
        full, last = (_summary(*cut(run, span)) for span in ("full", "late"))
        base = _summary(*cut(held, "full"))
        x = mixed(excess, size, flags(members))
        drag = np.array(run["drags"]).mean() * years(run["times"])
        rows.append({
            "kind": "book", "book": name, "members": list(members), **got["judged"],
            "sharpe": full["sharpe"], "late sharpe": last["sharpe"], "cagr": full["cagr"],
            "vol": full["vol"], "max_drawdown": full["max_drawdown"], "costs": float(drag),
            "benchmark sharpe": base["sharpe"], "benchmark max_drawdown": base["max_drawdown"],
            "estimate": ratio(x, years(times)),
            "late estimate": ratio(x[late], years([t for t, i in zip(times, late, strict=True)
                                                   if i])),
        })  # fmt: skip
    return rows


def fit_rows(rows: Sequence[Mapping[str, Any]]) -> list[dict]:
    """How near the estimate is to the harness, over the books with the portfolio's weighting.

    Args:
        rows: The ``book`` rows.
    """
    out = []
    for span, own, guess in (("full", "sharpe", "estimate"),
                             ("late", "late sharpe", "late estimate")):  # fmt: skip
        twice = ("equal", f"with {fx.FIFTH}", f"without {fx.FAMILIES[2]}")  # or another weighting
        a, b = np.array([(r[own], r[guess]) for r in rows if r["book"] not in twice]).T
        out.append({"kind": "fit", "span": span, "books": len(a),
                    "corr": float(np.corrcoef(a, b)[0, 1]), "bias": float((b - a).mean()),
                    "error": float(np.abs(b - a).mean())})  # fmt: skip
    return out


def scaled_rows(committed: Mapping[str, Any]) -> list[dict]:
    """The best member beside bills, at the portfolio's volatility.

    Args:
        committed: The committed record.
    """
    lines, rows = recorded(committed), []
    for span in ("full", "late"):
        a, bills, ppy = cut(lines["top 3"], span)
        b, _, _ = cut(lines[fx.FAMILIES[0]], span)
        k = float((a - bills).std(ddof=1) / (b - bills).std(ddof=1))
        rows.append({"kind": "scaled", "span": span, "weight": k,
                     **_summary(bills + k * (b - bills), bills, ppy)})  # fmt: skip
    return rows


def check_rows(found: Mapping[tuple[str, ...], Any]) -> list[dict]:
    """The verdict's excess check on crossed benchmarks, other seeds and the late span.

    Args:
        found: The runs by task.
    """
    rows = []
    for (kind, *rest), got in found.items():
        name = rest.pop(0) if rest else ""  # the yearly run has no name
        if kind == "cross":
            test = {k: got["judged"][k] for k in ("gap", "p", "months")}
            own, base = (_summary(*cut(got[k], "full"))["sharpe"] for k in ("run", "held"))
            rows.append({"kind": "cross", "book": name, "basket": rest[0], **test,
                         "sharpe": own, "benchmark sharpe": base})  # fmt: skip
        elif kind in ("seed", "late"):
            rows.append({"kind": kind, "book": name, "seed": int(rest[0]) if rest else 0, **got})
    return rows


def span_rows(found: Mapping[tuple[str, ...], Any], committed: Mapping[str, Any]) -> list[dict]:
    """The portfolio, its members alone and its benchmark by span, from the committed record.

    Args:
        found: The runs by task.
        committed: The committed record.
    """
    rows = []
    own = {k: found["book", k]["run"] for k in ("top 4", "top 10", "equal")}
    for name, run in (recorded(committed) | own).items():
        for span, freq in itertools.product(SPANS, ("daily", "monthly")):
            returns, bills, ppy = cut(run, span, freq)
            rows.append({"kind": "span", "book": name, "span": span, "freq": freq,
                         "periods": len(returns), **_summary(returns, bills, ppy)})  # fmt: skip
    return sorted(rows, key=lambda r: (r["book"], list(SPANS).index(r["span"]), r["freq"]))


def recorded(committed: Mapping[str, Any]) -> dict[str, Slim]:
    """The portfolio, the benchmark and each member alone, as the record holds them.

    Args:
        committed: The committed record.
    """
    times = [row[0] for row in committed["series"]]
    columns = {"top 3": [r[1] for r in committed["series"]],
               "benchmark": [r[2] for r in committed["series"]],
               **committed["members"]}  # fmt: skip
    bills = committed["bills"]
    return {k: {"times": times, "returns": v, "bills": bills} for k, v in columns.items()}


def studentised(a: np.ndarray, b: np.ndarray, block: int) -> float:
    """The two-sided p-value of two Sharpe ratios' difference (#4022).

    Args:
        a: The first series of returns over bills.
        b: The second.
        block: The bootstrap's block, in periods.
    """
    return fx.studentised_gap.p_value(a, b, block)


def versus_rows(found: Mapping[tuple[str, ...], Any], committed: Mapping[str, Any]) -> list[dict]:
    """The portfolio against its best member, its other forms and its benchmark.

    Args:
        found: The runs by task.
        committed: The committed record.
    """
    lines = recorded(committed)
    lines["equal"] = found["book", "equal"]["run"]
    rows = []
    for rival, span, freq in itertools.product(
        (fx.FAMILIES[0], "equal", "benchmark"), ("full", "late"), ("daily", "monthly")
    ):
        a, bills, ppy = cut(lines["top 3"], span, freq)
        b, _, _ = cut(lines[rival], span, freq)
        block = DAILY_BLOCK if freq == "daily" else MONTHLY_BLOCK
        rows.append({"kind": "versus", "rival": rival, "span": span, "freq": freq,
                     "sharpe": ratio(a - bills, ppy), "rival sharpe": ratio(b - bills, ppy),
                     **_boot_sr_diff(a, b, bills, ppy, block)})  # fmt: skip
    return rows


def member_rows(found: Mapping[tuple[str, ...], Any], committed: Mapping[str, Any]) -> list[dict]:
    """Each member's weight, share of the return, time in the market and correlations.

    Args:
        found: The runs by task.
        committed: The committed record.
    """
    lines, whole = recorded(committed), sum(committed["contributions"].values())
    own = list(committed["members"])
    late = {k: cut(lines[k], "late") for k in own}
    excess = {k: r - b for k, (r, b, _) in late.items()}
    rows = [{"kind": "member", "member": k, "weight": committed["weights"][k],
             "return share": committed["contributions"][k] / whole,
             "in market": float((np.abs(x) > fx.NONE).mean()),
             "corr": {j: float(np.corrcoef(x, y)[0, 1]) for j, y in excess.items() if j != k}}
            for k, x in excess.items()]  # fmt: skip
    times, every, _ = pool(found)
    for name, got in ((m, every[:, j]) for j, m in enumerate(fx.POOL)):
        first = next(t for t, x in zip(times, got, strict=True) if abs(x) > fx.NONE)[:10]
        rec = fx.record(name, strategy=True)
        inside = np.array([t[:10] >= first for t in times])
        rows.append({"kind": "family", "member": name, "first": first,
                     "recorded": rec["strategy, net"]["sharpe"], "verdict": rec["verdict"],
                     "sharpe": ratio(got[inside], years([t for t in times if t[:10] >= first])),
                     "vol": float(got[np.abs(got) > fx.NONE].std(ddof=1) * math.sqrt(WINDOW)),
                     "in market": float((np.abs(got[inside]) > fx.NONE).mean())})  # fmt: skip
    return rows


def fall_rows(found: Mapping[tuple[str, ...], Any]) -> list[dict]:
    """The deepest fall of the portfolio and of the rule as written, and who made it.

    Args:
        found: The runs by task.
    """
    times, excess, size = pool(found)
    rows = []
    for name in ("top 3", "top 4"):
        run = found["book", name]["run"]
        returns = np.array(run["returns"])
        depth = _drawdown(returns)
        trough = int(depth.argmin())
        peak = int(np.argmax(np.cumprod(1 + returns)[: trough + 1]))
        lo, hi = run["times"][peak][:10], run["times"][trough][:10]
        inside = np.array([lo < t[:10] <= hi for t in times])
        w = size * flags(fx.books()[name][0])
        total = w.sum(axis=1, keepdims=True)
        share = np.divide(w, total, out=np.zeros_like(w), where=total > 0)
        parts = (share * excess)[inside].sum(axis=0)
        held = [(j, m) for j, m in enumerate(fx.POOL) if m in fx.books()[name][0]]
        rows.append({"kind": "fall", "book": name, "depth": float(depth[trough]), "peak": lo,
                     "trough": hi, "parts": {m: float(parts[j]) for j, m in held},
                     "mean weights": {m: float(share[:, j].mean()) for j, m in held}})  # fmt: skip
    return rows


def searched(strategies: Mapping[str, Any]) -> dict[str, list[str]]:
    """The trials that stand behind the choice, by how widely they are counted.

    Args:
        strategies: The registry's strategies, by id.

    Returns:
        The strategies' ids: the eleven candidates, and every trial of their families.
    """
    roots = {strategies[s].family or s for s in fx.POOL}
    return {"the eleven candidates": list(fx.POOL),
            "their families": sorted(k for k, s in strategies.items()
                                     if (s.family or k) in roots)}  # fmt: skip


def trial_rows(committed: Mapping[str, Any], strategies: Mapping[str, Any]) -> list[dict]:
    """The deflated Sharpe ratio of the portfolio under wider counts of the trials.

    Args:
        committed: The committed record.
        strategies: The registry's strategies, by id.
    """
    excess = [r[1] - b for r, b in zip(committed["series"], committed["bills"], strict=True)]
    t = statistics.fmean(excess) / statistics.stdev(excess) * math.sqrt(len(excess))
    rows = [{"kind": "trials", "counted": "the record's", "trials": 1, "t": t,
             "dsr": metrics.psr(excess), "best by luck": 0.0}]  # fmt: skip
    counts = [(said, ids, len(ids) + 1) for said, ids in searched(strategies).items()]
    counts.append(("the best 3 of 10 as single trials", list(fx.POOL), SINGLES))
    for said, ids, trials in counts:
        ratios = []
        for unit in ids:
            rec = fx.record(unit, strategy=True)
            x = np.array([r[1] for r in rec["series"]]) - np.array(rec["bills"])
            ratios.append(float(x.mean() / x.std(ddof=1)))
        v = statistics.variance(ratios)
        rows.append({"kind": "trials", "counted": said, "trials": trials,
                     "dsr": metrics.dsr(excess, trials, v),
                     "best by luck": metrics.expected_max(trials, v) * WINDOW**0.5})  # fmt: skip
    return rows


def length_rows(rows: Sequence[Mapping[str, Any]]) -> list[dict]:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        rows: The rows so far.
    """
    own = next(r for r in rows if r["kind"] == "span" and r["freq"] == "monthly"
               and (r["book"], r["span"]) == ("top 3", "late"))  # fmt: skip
    ten = next(r for r in rows if r["kind"] == "span" and r["freq"] == "monthly"
               and (r["book"], r["span"]) == ("top 10", "late"))  # fmt: skip
    lucky = next(r for r in rows if r["kind"] == "null" and r["rule"] == "the choice")
    less = own["sharpe"] - lucky["mean"]
    cases = {"the record's ratio": own["sharpe"], "no choice by result": ten["sharpe"],
             "the ratio less the choice's mean from noise": less}  # fmt: skip
    return [{"kind": "length", "of": k, "ratio": s,
             "years": PAPER_TRADE_CONST / s**2 if s > 0 else None}
            for k, s in cases.items()]  # fmt: skip


def path_rows(found: Mapping[tuple[str, ...], Any], committed: Mapping[str, Any]) -> list[dict]:
    """Month-end growth of 1 of the portfolio, its rivals and bills, for the figures.

    Args:
        found: The runs by task.
        committed: The committed record.
    """
    lines = recorded(committed)
    lines = {"portfolio": lines["top 3"], "best member": lines[fx.FAMILIES[0]],
             "benchmark": lines["benchmark"], "rule": found["book", "top 4"]["run"],
             "all ten": found["book", "top 10"]["run"]}  # fmt: skip
    lines["bills"] = {**lines["portfolio"], "returns": lines["portfolio"]["bills"]}
    wealth: dict[str, dict[str, float]] = {}
    for name, run in lines.items():
        months, got = _aggregate(run["times"], {"r": np.array(run["returns"])}, lambda t: t[:7])
        for month, w in zip(months, np.cumprod(1 + got["r"]), strict=True):
            wealth.setdefault(month, {})[name] = round(float(w), 5)
    return [{"kind": "path", "month": m, **row} for m, row in sorted(wealth.items())]
