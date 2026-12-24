"""Run the Congress factor-model and paired block-bootstrap study (#1765).

This script reads staged Congress trades, cached Yahoo Finance prices, and daily Kenneth French
factors (#330). It fits Fama–French five-factor plus momentum regressions with Newey–West HAC
errors on daily calendar-time portfolios. It also computes paired circular block-bootstrap
errors over filing weeks for purchases minus sales. It merges its ``factor-*`` and
``overlap-*`` rows into ``papers/congress-trades/results.jsonl`` while keeping existing rows.

Usage::

    uv run python scripts/congress_factors_run.py --staging <the congress store> --no-pull
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import click
import congress_buys as cb
import congress_buys_run as cbr
import congress_decay_run as cdr
import congress_factors as cf
import numpy as np
from labinacan.progress import Stages

from open_familyoffice.data.filings import congress
from open_familyoffice.data.markets.fetchers import FETCHERS
from open_familyoffice.schedule import DAILY
from open_familyoffice.store import pullcache
from open_familyoffice.store.store import Store
from open_familyoffice.tick import pull

OUT = Path("papers/congress-trades/results.jsonl")


def load_factors(
    shared: Store,
    now: datetime,
    *,
    pull_factors: bool = True,
) -> tuple[dict[str, dict[str, float]], dict[str, float]]:
    """Load daily FF5 + momentum factors and RF from the shared pull cache.

    Args:
        shared: The pull cache's shared store.
        now: Pull timestamp when fetching from the French library.
        pull_factors: Whether to refresh French factors before reading.

    Returns:
        ``(factors, rf)`` where ``factors`` maps each factor name to ``{day: value}`` and
        ``rf`` maps ``day`` to the daily risk-free rate.
    """
    all_sources = [*cf.FACTOR_SOURCES.values(), cf.RF_SOURCE]
    missing = [s for s in all_sources if not shared.bars(s)]
    if pull_factors or missing:
        targets = all_sources if pull_factors else missing
        # Pull only the requested French series into the shared local cache.
        pull(shared, FETCHERS, {(s, DAILY): DAILY for s in targets}, now)
    factors: dict[str, dict[str, float]] = {}
    for name, src in cf.FACTOR_SOURCES.items():
        factors[name] = {
            b.time[:10]: float(b.values["value"]) for b in shared.bars(src) if "value" in b.values
        }
    rf = {
        b.time[:10]: float(b.values["value"])
        for b in shared.bars(cf.RF_SOURCE)
        if "value" in b.values
    }
    return factors, rf


def factor_trials(
    p: cb.Panel,
    evs: Sequence[cb.Event],
    factors: Mapping[str, Mapping[str, float]],
    rf: Mapping[str, float],
) -> list[dict[str, Any]]:
    """FF5 + momentum calendar-time regressions for all nine hold-by-weight trials.

    Args:
        p: Price panel.
        evs: Filing-date stock events.
        factors: Daily French factor series.
        rf: Daily risk-free rate series.

    Returns:
        One ``factor-trial`` row per ``(hold, weight)`` with Holm rejection flags.
    """
    buys = [e for e in evs if e.side == "buy"]
    sells = [e for e in evs if e.side == "sell"]
    rows: list[dict[str, Any]] = []
    # Fit both net and gross calendar-time portfolios for buys, sells, and buy-minus-sell.
    for hold, weight in cb.TRIALS:
        b_days, b_net, b_cnt = cf.calendar_returns(p, buys, hold, weight, net=True)
        s_days, s_net, s_cnt = cf.calendar_returns(p, sells, hold, weight, net=True)
        d_days, d_net = cf.spread_series(b_days, b_net, s_days, s_net)

        bg_days, b_gross, _ = cf.calendar_returns(p, buys, hold, weight, net=False)
        sg_days, s_gross, _ = cf.calendar_returns(p, sells, hold, weight, net=False)
        dg_days, d_gross = cf.spread_series(bg_days, b_gross, sg_days, s_gross)

        rows.append(
            {
                "kind": "factor-trial",
                "hold": hold,
                "weight": weight,
                "mean_active_buys": float(np.mean(b_cnt)),
                "mean_active_sells": float(np.mean(s_cnt)),
                "buys": cf.factor_regression(b_days, b_net, factors, rf, hold),
                "sells": cf.factor_regression(s_days, s_net, factors, rf, hold),
                "difference": cf.factor_regression(d_days, d_net, factors, None, hold),
                "buys_gross": cf.factor_regression(bg_days, b_gross, factors, rf, hold),
                "sells_gross": cf.factor_regression(sg_days, s_gross, factors, rf, hold),
                "difference_gross": cf.factor_regression(dg_days, d_gross, factors, None, hold),
            }
        )
    p_values = [r["buys"]["alpha_daily"]["p_one"] for r in rows]
    for row, rejected in zip(rows, cb.holm(p_values), strict=True):
        row["holm"] = rejected
    return rows


def factor_chambers(
    p: cb.Panel,
    evs: Sequence[cb.Event],
    factors: Mapping[str, Mapping[str, float]],
    rf: Mapping[str, float],
) -> list[dict[str, Any]]:
    """FF5 + momentum calendar-time regressions for House versus Senate purchases.

    Args:
        p: Price panel.
        evs: Filing-date stock events.
        factors: Daily French factor series.
        rf: Daily risk-free rate series.

    Returns:
        One ``factor-chamber`` row per hold and weight (``"equal"``, ``"member"``).
    """
    house_buys = [e for e in evs if e.side == "buy" and e.chamber == "house"]
    senate_buys = [e for e in evs if e.side == "buy" and e.chamber == "senate"]
    rows: list[dict[str, Any]] = []
    # Check both equal and member weights so concentration in a few senators is visible.
    for hold in cb.HOLDS:
        for weight in ("equal", "member"):
            h_days, h_ret, h_cnt = cf.calendar_returns(p, house_buys, hold, weight, net=True)
            s_days, s_ret, s_cnt = cf.calendar_returns(p, senate_buys, hold, weight, net=True)
            d_days, d_ret = cf.spread_series(h_days, h_ret, s_days, s_ret)
            rows.append(
                {
                    "kind": "factor-chamber",
                    "hold": hold,
                    "weight": weight,
                    "mean_active_house": float(np.mean(h_cnt)),
                    "mean_active_senate": float(np.mean(s_cnt)),
                    "house": cf.factor_regression(h_days, h_ret, factors, rf, hold),
                    "senate": cf.factor_regression(s_days, s_ret, factors, rf, hold),
                    "difference": cf.factor_regression(d_days, d_ret, factors, None, hold),
                }
            )
    return rows


def overlap_trials(p: cb.Panel, evs: Sequence[cb.Event]) -> list[dict[str, Any]]:
    """Paired filing-week circular block bootstrap for Table 1 purchases minus sales.

    Args:
        p: Price panel.
        evs: Filing-date stock events.

    Returns:
        One ``overlap-trial`` row per ``(hold, weight)`` with horizon-matched and 1-week blocks.
    """
    buys = [e for e in evs if e.side == "buy"]
    sells = [e for e in evs if e.side == "sell"]
    rows: list[dict[str, Any]] = []
    # Match each hold's block length to its calendar-week overlap, and also record 1-week blocks.
    for hold in cb.HOLDS:
        ret = cb.Returns(p, hold, net=True)
        block = cf.block_weeks(hold)
        for weight in cb.WEIGHTS:
            main_boot = cf.overlap_difference(ret, buys, sells, weight, block=block)
            block1 = cf.overlap_difference(ret, buys, sells, weight, block=1)
            rows.append(
                {
                    "kind": "overlap-trial",
                    "hold": hold,
                    "weight": weight,
                    "bootstrap": main_boot,
                    "block1": block1,
                }
            )
    return rows


def overlap_splits(p: cb.Panel, evs: Sequence[cb.Event]) -> list[dict[str, Any]]:
    """Paired filing-week circular block bootstrap for the owner and chamber splits.

    Args:
        p: Price panel.
        evs: Filing-date stock events.

    Returns:
        One ``overlap-owner`` row and three ``overlap-chamber`` rows.
    """
    rows: list[dict[str, Any]] = []
    ret60 = cb.Returns(p, 60, net=True)
    own = [e for e in evs if e.side == "buy" and e.owner == "self"]
    family = [e for e in evs if e.side == "buy" and e.owner != "self"]
    rows.append(
        {
            "kind": "overlap-owner",
            "hold": 60,
            "weight": "equal",
            "bootstrap": cf.overlap_difference(
                ret60, own, family, "equal", block=cf.block_weeks(60)
            ),
            "block1": cf.overlap_difference(ret60, own, family, "equal", block=1),
        }
    )
    # Apply the same paired filing-week bootstrap to House minus Senate purchases.
    house = [e for e in evs if e.side == "buy" and e.chamber == "house"]
    senate = [e for e in evs if e.side == "buy" and e.chamber == "senate"]
    for hold in cb.HOLDS:
        ret = cb.Returns(p, hold, net=True)
        block = cf.block_weeks(hold)
        rows.append(
            {
                "kind": "overlap-chamber",
                "hold": hold,
                "weight": "equal",
                "bootstrap": cf.overlap_difference(ret, house, senate, "equal", block=block),
                "block1": cf.overlap_difference(ret, house, senate, "equal", block=1),
            }
        )
    return rows


def benchmark_row(
    p: cb.Panel,
    first_day: str,
    factors: Mapping[str, Mapping[str, float]],
    rf: Mapping[str, float],
) -> dict[str, Any]:
    """FF5 + momentum regression of SPY's daily excess returns over the study span.

    Args:
        p: Price panel holding the benchmark series.
        first_day: First calendar-time trading day to include.
        factors: Daily French factor series.
        rf: Daily risk-free rate series.

    Returns:
        One ``factor-benchmark`` row for SPY.
    """
    bench_ret = p.benchmark[1:] / p.benchmark[:-1] - 1.0
    days = [d for d in p.days[1:] if d >= first_day]
    # Keep returns aligned with ``days`` starting at ``first_day``.
    offset = len(p.days[1:]) - len(days)
    fit = cf.factor_regression(days, bench_ret[offset:], factors, rf, 60)
    return {"kind": "factor-benchmark", "symbol": cb.BENCHMARK, "fit": fit}


def build_rows(
    p: cb.Panel,
    evs: Sequence[cb.Event],
    factors: Mapping[str, Mapping[str, float]],
    rf: Mapping[str, float],
) -> list[dict[str, Any]]:
    """Run every stage of the factor-model and overlap study and return its result rows.

    Args:
        p: Price panel.
        evs: Filing-date stock events.
        factors: Daily French factor series.
        rf: Daily risk-free rate series.

    Returns:
        Ordered list of ``factor-*`` and ``overlap-*`` result dicts.
    """
    common_factor_days = sorted(set(rf).intersection(*(factors[name] for name in cf.FACTOR_NAMES)))
    stages = Stages(4)
    # Record sample metadata before fitting factor regressions and block bootstraps.
    rows: list[dict[str, Any]] = [
        {
            "kind": "factor-sample",
            "events": len(evs),
            "buys": sum(e.side == "buy" for e in evs),
            "sells": sum(e.side == "sell" for e in evs),
            "filed": [evs[0].filed, evs[-1].filed],
            "panel_days": [p.days[0], p.days[-1]],
            "factor_days": [common_factor_days[0], common_factor_days[-1]],
            "factors": list(cf.FACTOR_NAMES),
            "bootstrap_reps": cf.BOOTSTRAP_REPS,
            "seed": cb.SEED,
        }
    ]
    stages.next("FF5 + momentum regressions on the nine trials")
    trial_rows = factor_trials(p, evs, factors, rf)
    first_day = trial_rows[0]["buys"]["span"][0]
    rows.append(benchmark_row(p, first_day, factors, rf))
    rows += trial_rows
    stages.next("FF5 + momentum regressions by chamber")
    rows += factor_chambers(p, evs, factors, rf)
    stages.next("paired circular block bootstrap for Table 1 differences")
    rows += overlap_trials(p, evs)
    stages.next("paired circular block bootstrap for owner and chamber splits")
    rows += overlap_splits(p, evs)
    return rows


def merge_results(out: Path, new_rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep unrelated lines in ``out`` and replace previous ``factor-*``/``overlap-*`` rows.

    Args:
        out: Path to ``results.jsonl``.
        new_rows: Newly computed rows.

    Returns:
        Combined rows written to ``out``.
    """
    existing = []
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("kind") not in cf.KINDS:
                existing.append(row)
    combined = existing + list(new_rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in combined),
        encoding="utf-8",
    )
    return combined


@click.command()
@click.option(
    "--staging",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="The store that holds the congress/ folder of kept reports.",
)
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=OUT)
@click.option(
    "--pull/--no-pull",
    default=True,
    help="Pull missing or stale Yahoo prices before running.",
)
@click.option(
    "--pull-factors/--no-pull-factors",
    default=True,
    help="Refresh Kenneth French daily factors before running.",
)
def main(
    staging: Path,
    out: Path,
    pull: bool = True,
    pull_factors: bool = True,
) -> None:
    """Run the factor-model and paired block-bootstrap study and merge into ``out``.

    Args:
        staging: Store with the kept Congress reports.
        out: Results JSONL path (defaults to ``papers/congress-trades/results.jsonl``).
        pull: Whether to pull Yahoo prices before reading the shared cache.
        pull_factors: Whether to refresh French factors before reading the shared cache.
    """
    now = datetime.now(UTC)
    evs, _ = cb.events(congress.kept(staging))
    evs = [e for e in evs if e.filed <= cf.LAST]
    shared = Store(pullcache.CACHE / pullcache.SHARED)
    symbols = sorted({e.ticker for e in evs} | {cb.BENCHMARK})
    series = cbr.prices(shared, symbols, now) if pull else cdr.cached_prices(shared, symbols)
    factors, rf = load_factors(shared, now, pull_factors=pull_factors)
    p = cb.panel(series)
    rows = build_rows(p, evs, factors, rf)
    combined = merge_results(out, rows)
    print(
        f"wrote {len(rows)} factor/overlap rows ({len(combined)} total) to {out}",
        file=sys.stderr,
    )


if __name__ == "__main__":  # pragma: no cover
    main()
