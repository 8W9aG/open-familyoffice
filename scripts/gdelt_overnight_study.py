"""Run #2076's test: does the overnight GDELT mention count predict volatility and volume?

#1987 tested a ticker's GDELT count over the 24-hour window ending at 16:00 New York time.
News between the close of t and the open of t+1 was excluded. #2076 tests the overnight
count over (16:00 NY on t, 09:30 NY on t+1], known before day t+1 opens. It keeps #1987's
gap rule, trailing-mean normalisation, HAR baselines, walk-forward OLS, losses, and daily
Diebold–Mariano tests.

The three pre-registered forward trials are written to the trial ledger under
``gdelt-overnight-forecast`` before any test runs. Existing #1987 records in
``papers/news-count-volatility/results.jsonl`` are preserved verbatim, and the overnight
records are appended:

    uv run python scripts/gdelt_overnight_study.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gdelt_volume_model as gm  # noqa: E402
import gdelt_volume_study as gvs  # noqa: E402

from open_familyoffice import scoring, units  # noqa: E402
from open_familyoffice.store import Store  # noqa: E402
from open_familyoffice.trials import Ledger  # noqa: E402

FAMILY = "gdelt-overnight-forecast"  # the ledger's family of #2076's three forward trials
FORWARD = (
    "overnight-volatility-qlike",
    "overnight-volatility-mse",
    "overnight-volume-mse",
)
OVERNIGHT_KINDS = ("overnight_sample", "overnight_ledger", "overnight_verdict", "overnight_counts")
TRIALS = [
    {"trial": "overnight-volatility-qlike", "target": "ln Parkinson variance at t+1",
     "loss": "QLIKE", "added": "overnight abnormal count (16:00 t to 09:30 t+1)",
     "role": "primary"},
    {"trial": "overnight-volatility-mse", "target": "ln Parkinson variance at t+1",
     "loss": "MSE on variance", "added": "overnight abnormal count (16:00 t to 09:30 t+1)",
     "role": "forward"},
    {"trial": "overnight-volume-mse", "target": "ln volume at t+1", "loss": "MSE on ln volume",
     "added": "overnight abnormal count (16:00 t to 09:30 t+1)", "role": "forward"},
]  # fmt: skip

Transform = Callable[[np.ndarray, np.ndarray], np.ndarray]  # forecast, s² -> scored prediction


def _variance_pred(forecast: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """Map a ln-variance forecast and residual variance to the unbiased variance forecast.

    Args:
        forecast: The ln-variance forecasts.
        s2: Each row's residual variance of its fit.

    Returns:
        The variance forecasts ``exp(forecast + s2 / 2)``.
    """
    return np.exp(forecast + s2 / 2)


def _identity_pred(forecast: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """Return ``forecast`` unchanged for targets scored in their own units.

    Args:
        forecast: The forecasts.
        s2: Unused residual variance.

    Returns:
        The forecasts.
    """
    del s2
    return forecast


def score_overnight(
    trial: str,
    p: gvs.Panel,
    days: Sequence[date],
    first: int,
    loss: gvs.Loss,
    names: Sequence[str],
    *,
    mse_transform: tuple[Callable[[np.ndarray], np.ndarray], Transform] | None = None,
) -> list[dict[str, Any]]:
    """Run :func:`gvs.score` and optionally attach Clark and West's (2007) MSPE-adjusted test.

    The registered test remains the unadjusted one-sided Diebold–Mariano statistic from
    :func:`gvs.score`. For MSE trials, ``mse_transform`` maps targets and forecasts to the
    scored scale. Clark and West's adjusted difference is then evaluated on daily means and
    reported as a secondary diagnostic beside unadjusted DM.

    Args:
        trial: The trial's name.
        p: The panel.
        days: The trading days, to date each row's target.
        first: The day index t of the first forecast.
        loss: Each row's loss function.
        names: The added features' names.
        mse_transform: Optional ``(target_map, pred_map)`` for Clark–West MSPE-adjusted.

    Returns:
        The trial's records: test, daily differences, exploratory splits and fits.
    """
    records = gvs.score(trial, p, days, first, loss, names)
    if mse_transform is None:
        return records
    target_map, pred_map = mse_transform
    both = np.column_stack([p.base, p.extra])
    base_f, base_fits = gm.walk_forward(p.days, p.base, p.target, first)
    aug_f, aug_fits = gm.walk_forward(p.days, both, p.target, first)
    tested = ~np.isnan(base_f)
    rows = [d for d, k in zip(p.days, tested, strict=True) if k]
    base_s2 = gvs.residual_variance(p.days, base_fits)
    aug_s2 = gvs.residual_variance(p.days, aug_fits)
    cw_rows = gm.clark_west_adjusted(
        target_map(p.target[tested]),
        pred_map(base_f[tested], base_s2[tested]),
        pred_map(aug_f[tested], aug_s2[tested]),
    )
    _, cw_daily = gm.daily_means(rows, cw_rows)
    cw = scoring.compare(cw_daily, [0.0] * len(cw_daily))
    # Store Clark & West's right-tail sign convention (positive favours the augmented model).
    records[0]["cw_mean"] = -cw.mean
    records[0]["cw_se"] = cw.se
    records[0]["cw_statistic"] = -cw.statistic
    records[0]["cw_p_one_sided"] = gm.one_sided(cw.statistic)
    records[0]["cw_lags"] = cw.lags
    return records


def merge_results(existing: Sequence[dict[str, Any]],
                  overnight: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:  # fmt: skip
    """Keep #1987's records untouched and replace any prior #2076 overnight records.

    Args:
        existing: Existing records from ``papers/news-count-volatility/results.jsonl``.
        overnight: New #2076 overnight records.

    Returns:
        Combined records with #1987 first and #2076 appended.
    """
    kept = [
        r
        for r in existing
        if r.get("kind") not in OVERNIGHT_KINDS and r.get("trial") not in FORWARD
    ]
    return [*kept, *overnight]


def _summary(
    wanted: Sequence[str],
    found: Sequence[str],
    days: Sequence[date],
    covered: Sequence[float | None],
) -> dict[str, Any]:
    """Build the overnight sample summary record.

    Args:
        wanted: Universe tickers.
        found: Tickers with a GDELT file.
        days: Trading days covered.
        covered: Coverage indicator per overnight window (None when missing).

    Returns:
        Sample metadata dict.
    """
    missing = [days[i + 1].isoformat() for i, c in enumerate(covered) if c is None]
    # Keep #1987's sample fields so downstream checks read both runs the same way.
    return {
        "kind": "overnight_sample",
        "universe": gvs.UNIVERSE,
        "wanted": len(wanted),
        "with_gdelt": len(found),
        "absent": sorted(set(wanted) - set(found)),
        "first_day": days[0].isoformat(),
        "last_day": days[-1].isoformat(),
        "trading_days": len(days),
        "missing_windows": len(missing),
        "missing_days": missing,
        "covered": gm.COVERED,
        "window": gm.WINDOW,
        "least": gm.LEAST,
        "floor": gm.FLOOR,
        "step": gm.STEP,
        "test_from": gvs.TEST_FROM.isoformat(),
        "window_hours": "16:00 NY to 09:30 NY",
    }


def _ticker_counts(tickers: Sequence[gvs.Ticker]) -> dict[str, Any]:
    """Mean overnight count per ticker across non-missing windows.

    Args:
        tickers: Loaded ticker series.

    Returns:
        Overnight count summary record.
    """
    rows = []
    for t in tickers:
        kept = [c for c in t.count if c is not None]
        rows.append({"ticker": t.id, "mean": float(np.mean(kept)) if kept else 0.0})
    return {"kind": "overnight_counts", "tickers": rows}


def load(now: datetime) -> tuple[list[date], list[gvs.Ticker], dict[str, Any]]:  # pragma: no cover
    """Every ticker's overnight series and Yahoo prices, and the coverage of overnight windows.

    Element ``i`` of ``count``, ``abnormal`` and ``trailing`` holds the window
    ``(days[i] 16:00 NY, days[i + 1] 09:30 NY]``, known before ``days[i + 1]`` opens. That
    aligns with row ``i`` of :func:`gvs.panel`, whose target is ``days[i + 1]``.

    Args:
        now: The time of the price pulls.

    Returns:
        The trading days, the tickers, and a summary of the overnight sample.
    """
    from labinacan.progress import Progress

    registry = units.load()
    wanted = registry.strategies[gvs.UNIVERSE].tickers
    found = [t for t in wanted if (gvs.GDELT / f"{t}@hourly.jsonl").exists()]
    served = [t for t, _ in gvs.bars(gvs.GDELT / "_all@hourly.jsonl", "articles")]
    end = datetime.fromtimestamp(served[-1], UTC).astimezone(gm.NEW_YORK).date()
    days = gvs.trading_days(end - timedelta(days=1))
    spans = gm.overnight_windows(days)
    covered = gm.daily_counts(spans, served, [])
    store, progress, out = Store(gvs.STORE), Progress("overnight tickers read", len(found)), []
    for t in found:
        symbol = next(s.symbol for s in registry.tickers[t].sources if s.dataset == gvs.YAHOO)
        raw = gm.daily_counts(spans, served, gvs.bars(gvs.GDELT / f"{t}@hourly.jsonl", "mentions"))
        count: list[float | None] = [*raw, None]
        variance, volume = gvs.prices(store, symbol, days, now)
        out.append(gvs.Ticker(t, count, gm.abnormal(count), gm.trailing_mean(count), variance,
                              volume))  # fmt: skip
        progress.step()
    return days, out, _summary(wanted, found, days, covered)


def _overnight_added(t: gvs.Ticker, i: int) -> tuple[float, ...] | None:
    """Single-element tuple holding ticker ``t``'s overnight abnormal count for row ``i``.

    Args:
        t: The ticker.
        i: The day index.

    Returns:
        ``(abnormal[i],)`` or ``None``.
    """
    return None if t.abnormal[i] is None else (t.abnormal[i],)


def _score_all(
    tickers: Sequence[gvs.Ticker], days: Sequence[date], first: int
) -> list[dict[str, Any]]:
    """Run all three overnight trials and compute their Holm verdict.

    Args:
        tickers: Loaded ticker series.
        days: Trading days covered.
        first: Day index t of the first out-of-sample forecast.

    Returns:
        Trial records followed by the Holm verdict record.
    """
    vol = gvs.panel(
        tickers,
        lambda t: gvs.ln(t.variance),
        _overnight_added,
        lambda t, i: None if t.variance[i + 1] is None else math.log(t.variance[i + 1]),
    )
    volume = gvs.panel(tickers, lambda t: t.volume, _overnight_added, lambda t, i: t.volume[i + 1])
    records = score_overnight("overnight-volatility-qlike", vol, days, first,
                              gvs.variance_qlike, ["overnight count"])  # fmt: skip
    records += score_overnight(
        "overnight-volatility-mse",
        vol,
        days,
        first,
        gvs.variance_mse,
        ["overnight count"],
        mse_transform=(np.exp, _variance_pred),
    )
    records += score_overnight(
        "overnight-volume-mse",
        volume,
        days,
        first,
        gvs.squared,
        ["overnight count"],
        mse_transform=(lambda y: y, _identity_pred),
    )
    tests = {r["trial"]: r for r in records if r["kind"] == "test"}
    rejects = gm.holm({k: tests[k]["p_one_sided"] for k in FORWARD})
    records.append({"kind": "overnight_verdict", "holm": rejects, "alpha": gm.ALPHA})
    return records


def run(now: datetime) -> list[dict[str, Any]]:  # pragma: no cover (local store and network)
    """Register the three overnight trials, then run them.

    Args:
        now: The time of the run.

    Returns:
        The overnight study records.
    """
    from claims import agent_id

    days, tickers, summary = load(now)
    registered = Ledger(gvs.LEDGER).add_all(FAMILY, TRIALS, now, agent=agent_id())
    first = days.index(gvs.TEST_FROM) - 1
    records: list[dict[str, Any]] = [
        summary,
        {"kind": "overnight_ledger", "family": FAMILY, "numbers": [t.number for t in registered]},
    ]
    records += _score_all(tickers, days, first)
    records.append(_ticker_counts(tickers))
    return records


def main() -> None:  # pragma: no cover (local store and network)
    """Run the overnight study and append its records to the paper's results file."""
    existing = (
        [json.loads(line) for line in gvs.OUT.read_text(encoding="utf-8").splitlines()]
        if gvs.OUT.exists()
        else []
    )
    found = run(datetime.now(UTC))
    merged = merge_results(existing, found)
    gvs.OUT.parent.mkdir(parents=True, exist_ok=True)
    gvs.OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in merged),
                       encoding="utf-8")  # fmt: skip
    for r in found:
        if r["kind"] in ("test", "overnight_verdict", "overnight_sample", "overnight_ledger"):
            print(json.dumps({k: v for k, v in r.items() if k != "kind"}, sort_keys=True))


if __name__ == "__main__":  # pragma: no cover
    main()
