"""The results of the paper on credit in the regime model (#4608), from the study's saved runs.

``scripts/regime_credit_study.py report`` calls :func:`write`. It reads the fitted models and
the strategies' runs, makes the forecasts, and writes ``results.jsonl``: one line per finding,
each with its ``kind``.
"""

from __future__ import annotations

import json
from bisect import bisect_left
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import regime_credit_measures as cm
import regime_credit_study as study
from regime_conditions import read_at
from studentised_gap import p_value

Row = dict[str, Any]
Array = np.ndarray
TARGETS = {"SPY variance": "qlike", "SPY return": "squares", "VWEHX return": "squares"}
REGRESSIONS = {"without credit": 2, "with credit": 3}  # the inputs that each one reads


def blocks(days: Sequence[date], returns: Mapping[date, float], other: Mapping[date, float],
           bills: Mapping[date, float], size: int = cm.BLOCK,
           ) -> tuple[list[date], Array]:  # fmt: skip
    """The forecasts' blocks: each one's start, and its three outcomes.

    A block starts at the close of its start day. Its outcomes are those of the ``size`` days
    after: SPY's realised variance a year, and the excess returns of SPY and of high yield.

    Args:
        days: SPY's days, oldest first.
        returns: SPY's return on each day.
        other: The high-yield fund's return on each day that it has one.
        bills: The bill yield known at each start, in percent a year.
        size: The days in a block.

    Returns:
        The start of each full block, and one row of outcomes per block.
    """
    starts, rows = [], []
    for i in range(0, len(days) - size, size):
        start, inside = days[i], days[i + 1 : i + 1 + size]
        r = np.array([returns[d] for d in inside])
        junk = [v for d, v in other.items() if start < d <= inside[-1]]
        cash = bills[start] / 100 * size / cm.YEAR
        starts.append(start)
        rows.append([float(r @ r) * cm.YEAR / size, float(np.prod(1 + r)) - 1 - cash,
                     float(np.prod(1 + np.array(junk))) - 1 - cash])  # fmt: skip
    return starts, np.array(rows)


def losses(target: str, y: Array, forecast: Array) -> Array:
    """Each block's loss, after the warm-up.

    Args:
        target: One of :data:`TARGETS`.
        y: The outcomes.
        forecast: The forecasts, NaN in the warm-up.

    Returns:
        QLIKE for a variance, or the squared error in squared percentage points.
    """
    a, f = y[cm.WARM :], forecast[cm.WARM :]
    if TARGETS[target] == "qlike":
        return cm.qlike(a, f)
    out: Array = ((a - f) * 100) ** 2
    return out


def forecast_rows(y: Array, probs: Mapping[str, Sequence[Array]], raw: Array) -> list[Row]:
    """The forecast test of each target.

    Args:
        y: The outcomes, one column per target.
        probs: Each model's and placebo's histories (``cm.by_state``).
        raw: The raw factors at each block's start: the VIX, the term spread and credit.

    Returns:
        One row per target.
    """
    rows = []
    for j, target in enumerate(TARGETS):
        out = y[:, j]
        loss = {k: losses(target, out, cm.by_state(p, out)) for k, p in probs.items()}
        mean = np.array([out[:t].mean() if t else np.nan for t in range(len(out))])
        loss["mean"] = losses(target, out, mean)
        log = TARGETS[target] == "qlike"
        for name, k in REGRESSIONS.items():
            x = np.column_stack([np.log(raw[:, 0]) if log else raw[:, 0], raw[:, 1:k]])
            loss[name] = losses(target, out, cm.regressed(x, out, log=log))
        placebos = [float(v.mean()) for k, v in loss.items() if k.startswith("placebo")]
        t, p = cm.loss_test(loss["V"], loss["P"])
        rt, rp = cm.loss_test(loss["without credit"], loss["with credit"])
        better = {n: sum(v < float(loss[n].mean()) for v in placebos) for n in ("V", "P")}
        rows.append({
            "kind": "forecast", "placebos better": better,
            "target": target, "blocks": len(loss["V"]),
            "loss": {k: float(v.mean()) for k, v in loss.items() if not k.startswith("placebo")},
            "t": t, "p": p, "placebo p": cm.rank_p(-float(loss["P"].mean()),
                                                   [-v for v in placebos]),
            "placebos": placebos, "regression t": rt, "regression p": rp,
        })  # fmt: skip
    return rows


def _month(year_month: str) -> int:
    """A month's count, to make lists of months.

    Args:
        year_month: The month, as YYYY-MM.

    Returns:
        The months since year 0.
    """
    return int(year_month[:4]) * 12 + int(year_month[5:7]) - 1


def calendar(first: str, last: str) -> dict[str, int]:
    """The place of each month from ``first`` to ``last``.

    Args:
        first: The first month, as YYYY-MM.
        last: The last month.

    Returns:
        The places, from 0.
    """
    return {f"{m // 12:04d}-{m % 12 + 1:02d}": i
            for i, m in enumerate(range(_month(first), _month(last) + 1))}  # fmt: skip


def within(months: Mapping[str, int], span: tuple[str, str]) -> Array:
    """Which months are in a span, its ends included.

    Args:
        months: The places of the months.
        span: The first and the last month.

    Returns:
        One flag per month.
    """
    return np.array([span[0] <= m <= span[1] for m in months])


def gap_rows(monthly: Mapping[str, Array], months: Mapping[str, int]) -> list[Row]:
    """The tests across strategies, for B and C.

    Args:
        monthly: Each run's monthly excess returns, one row per strategy, by its name: ``A``,
            or a model or placebo with its variant, such as ``P B``.
        months: The places of the months.

    Returns:
        One row per variant.
    """
    index = cm.resampled(len(months))
    outside = ~within(months, study.CRISIS)
    calm = cm.resampled(int(outside.sum()))
    rows = []
    for k in study.VARIANTS:
        base, credit, plain = monthly[f"V {k}"], monthly[f"P {k}"], monthly["A"]
        control = cm.sharpes(base)
        test = cm.gap_test(credit, base, index)
        placebos = [float((cm.sharpes(v) - control).mean()) for n, v in monthly.items()
                    if n.startswith("placebo") and n.endswith(f" {k}")]  # fmt: skip
        cycles = {}
        for name, span in study.CYCLES.items():
            inside = within(months, span)
            gaps = np.array([np.nanmean(row) * 12 if np.isfinite(row).any() else np.nan
                             for row in (credit - base)[:, inside]])  # fmt: skip
            cycles[name] = {
                "strategies": int(np.isfinite(gaps).sum()),
                "gap": float(np.nanmean(gaps)) if np.isfinite(gaps).any() else None,
            }
        rows.append({
            "kind": "gap", "variant": k, "strategies": len(base), "months": len(months),
            "P-V": test, "placebo p": cm.rank_p(test["gap"], placebos), "placebos": placebos,
            "higher": int((cm.sharpes(credit) > control).sum()),
            "detectable": cm.detectable(test["se"]),
            "P-A": cm.gap_test(credit, plain, index), "V-A": cm.gap_test(base, plain, index),
            "S1-V": cm.gap_test(monthly[f"S1 {k}"], base, index),
            "S2-V": cm.gap_test(monthly[f"S2 {k}"], base, index),
            "P-V0": cm.gap_test(credit, monthly[f"V0 {k}"], index),
            "without 2007-2009": cm.gap_test(credit[:, outside], base[:, outside], calm),
            "cycles": cycles,
        })  # fmt: skip
    return rows


def mix_row(monthly: Mapping[str, Array]) -> Row:
    """The equal mix of the strategies under each model, against V, by a studentised test.

    The plan did not have this row. It is a second view of the same gap, for one book.

    Args:
        monthly: Each run's monthly excess returns, as :func:`gap_rows` reads them.

    Returns:
        For each variant and model, the mix's Sharpe ratio less V's, and the two-sided p-value.
    """
    out: Row = {"kind": "mix"}
    for k in study.VARIANTS:
        base = np.nanmean(monthly[f"V {k}"], axis=0)
        for name in ("P", "S1", "S2"):
            mix = np.nanmean(monthly[f"{name} {k}"], axis=0)
            gap = cm.sharpes(np.array([mix]))[0] - cm.sharpes(np.array([base]))[0]
            out[f"{name}-V {k}"] = {"gap": float(gap), "p": p_value(mix, base, cm.MONTHS)}
    return out


def decision(rows: Sequence[Row]) -> Row:
    """The decision that the plan on #4608 fixed.

    Args:
        rows: The rows of :func:`gap_rows`.

    Returns:
        For each variant, whether credit helps the model, and whether it goes into the factors.
    """
    out: Row = {"kind": "decision"}
    for r in rows:
        helps = r["P-V"]["p"] < 0.025 and r["placebo p"] < 0.05
        out[r["variant"]] = {"helps": helps, "adopt": helps and r["P-A"]["gap"] > 0}
    return out


def _probs(cache: Path, name: str, starts: Sequence[date]) -> Array:  # pragma: no cover
    """A model's probabilities at the end of each block's start day.

    Args:
        cache: The study's folder.
        name: The model or the placebo.
        starts: The start days.

    Returns:
        One row per block.
    """
    sets = study._load(cache, name)
    return np.array([read_at(sets, study.night(d)) for d in starts])


def _model_rows(cache: Path) -> list[Row]:  # pragma: no cover (reads the cache)
    """Each model's conditions, and how often its gate agrees with V's.

    Args:
        cache: The study's folder.

    Returns:
        One row per model, then the share of days that each gate is closed, by month.
    """
    nights = [date(1991, 2, 1) + timedelta(days=i)
              for i in range((date(2026, 12, 23) - date(1991, 2, 1)).days)]  # fmt: skip
    nights = [d for d in nights if d.weekday() < 5]
    labels = {n: _probs(cache, n, nights).argmax(axis=1) for n in study.MODELS}
    rows = [{"kind": "model", "model": n, "days": len(nights),
             "share": (np.bincount(v, minlength=4) / len(v)).tolist(),
             "switches": int((np.diff(v) != 0).sum()),
             "open": float((v <= 1).mean()),
             "gate switches": int((np.diff(v <= 1) != 0).sum()),
             "same condition": float((v == labels["V"]).mean()),
             "same gate": float(((v <= 1) == (labels["V"] <= 1)).mean()),
             "open by cycle": {c: float(np.mean([(x <= 1) for d, x in zip(nights, v, strict=True)
                                                 if a <= d.isoformat()[:7] <= b]))
                               for c, (a, b) in study.CYCLES.items()}}
            for n, v in labels.items()]  # fmt: skip
    months = sorted({d.isoformat()[:7] for d in nights})
    where = np.array([months.index(d.isoformat()[:7]) for d in nights])
    size = np.bincount(where)
    rows.append({"kind": "gate by month", "months": months,
                 **{n: np.round(np.bincount(where, labels[n] <= 1) / size, 3).tolist()
                    for n in ("V", "P")}})  # fmt: skip
    return rows


def write(cache: Path, out: Path) -> None:  # pragma: no cover (reads the store and the cache)
    """Write the results file.

    Args:
        cache: The study's folder.
        out: The file.
    """
    names = [*study.MODELS, *study.placebo_names()]
    rows = _model_rows(cache)
    spy, junk = study._returns(study.SPY), study._returns(study.JUNK)
    days = study.spy_days()
    bills, _ = study._by_day(study.BILLS)
    quoted = sorted(bills)
    known = {d: bills[quoted[bisect_left(quoted, d) - 1]] for d in days}
    starts, y = blocks(days, spy, junk, known)
    k, factors = study._rows("P")
    seen = np.maximum.accumulate(np.array(k))
    raw = np.array([factors[int(np.searchsorted(seen, study.night(d), side="right")) - 1]
                    for d in starts])  # fmt: skip
    probs = {n: study.saved(cache / "histories" / f"{n}.pkl") for n in names}
    for n in ("V", "P"):  # each block with the labels of its own time, as the first run had them
        then = _probs(cache, n, starts)
        probs[f"{n}, labels as numbered then"] = [then[: i + 1] for i in range(len(then))]
    rows += forecast_rows(y, probs, raw)
    runs = {s: study.saved(cache / "gates" / f"{s}.pkl") for s in study.sample()}
    months = calendar(min(r["times"][0][:7] for r in runs.values()),
                      max(r["times"][-1][:7] for r in runs.values()))  # fmt: skip
    keys = ["A", *(f"{n} {v}" for n in names for v in study.VARIANTS)]
    monthly = {key: np.array([cm.monthly(r["times"], np.array(r[key]), np.array(r["bills"]), months)
                              for r in runs.values()]) for key in keys}  # fmt: skip
    main = [key for key in keys if not key.startswith("placebo")]
    for i, (s, r) in enumerate(runs.items()):
        check = {v: float(np.abs(np.array(r[f"V0 {v}"]) - np.array(r["harness"][v])).max())
                 for v in study.VARIANTS}  # fmt: skip
        rows.append({"kind": "strategy", "strategy": s, "start": r["times"][0],
                     "end": r["times"][-1], "check": check,
                     "sharpe": {key: float(cm.sharpes(monthly[key][i : i + 1])[0]) for key in main},
                     "drawdown": {key: cm.drawdown(np.array(r[key])) for key in main},
                     "exposure": {key: r["held"][key] for key in main if key != "A"}})  # fmt: skip
    gaps = gap_rows(monthly, months)
    rows += [*gaps, mix_row(monthly), decision(gaps)]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    print(f"{len(rows)} lines at {out}")
