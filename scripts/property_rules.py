"""Replay three point-in-time buying rules for homes in England and Wales (#4572).

It runs after ``scripts/property_pull.py``. Run ``uv run python scripts/property_rules.py``.

It fits the repeat-sales index at each date using only sales registered by then. It caches
the vintages in :data:`STAGING`, then replays three pre-registered rules after costs and tax:

1. ``yield-spread``: buy cells whose known gross yield exceeds the landlord mortgage rate by
   at least 2 percentage points.
2. ``regional-fall``: buy cells in regions whose point-in-time 12-month index change is below
   zero.
3. ``reits-up``: buy all cells when UK listed property firms (``IUKP.L``) rose over the prior
   12 months.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from labinacan.progress import Progress, Stages  # noqa: E402
from property_pull import CELLS, MONTHS, REGIONS, RENTS_FROM, STAGING, TYPES  # noqa: E402
from property_study import CASH, ERAS, HOLDS, LOAN, market, typical  # noqa: E402

from open_familyoffice.property import funds, repeat_sales, rules, taxes  # noqa: E402
from open_familyoffice.property.funds import Fund  # noqa: E402
from open_familyoffice.property.replay import Market, replay  # noqa: E402
from open_familyoffice.property.taxes import Floats, Months  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "property-rules.jsonl"
OWNERS = {"cash": CASH, "mortgage": LOAN}
TYPES_PER_REGION = len(TYPES)
LONDON_SE = {"London", "South East"}


def _fit_one(args: tuple[Months, Months, Floats, Months]) -> Floats:
    """Fit one series' point-in-time vintages in a worker process.

    Args:
        args: ``(bought, sold, returns, cutoffs)``.

    Returns:
        Vintage matrix from :func:`repeat_sales.vintages`.
    """
    return repeat_sales.vintages(*args)


def _run_tasks(
    tasks: list[tuple[Months, Months, Floats, Months]], workers: int, bar: Progress
) -> Floats:
    """Run vintage fits sequentially or across worker processes.

    Args:
        tasks: List of ``(bought, sold, returns, cutoffs)`` tuples.
        workers: Maximum worker processes (1 runs in-process).
        bar: Progress reporter.

    Returns:
        Stacked vintage array.
    """
    results: list[Floats] = []
    if workers <= 1:
        for task in tasks:
            results.append(_fit_one(task))
            bar.step()
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for result in pool.map(_fit_one, tasks):
                results.append(result)
                bar.step()
    return np.array(results)


def fit_vintages(root: Path, fresh: bool = False, workers: int | None = None) -> dict[str, Floats]:
    """Fit or load point-in-time repeat-sales indices for all regions and cells.

    Args:
        root: The staging folder containing ``pairs.parquet``.
        fresh: Whether to refit even when ``vintages.npz`` exists.
        workers: Maximum worker processes (1 runs in-process).

    Returns:
        Dictionary with ``regional``, ``regional_full``, and ``cell`` arrays.
    """
    cache = root / "vintages.npz"
    if cache.exists() and not fresh:
        with np.load(cache) as kept:
            return {name: kept[name] for name in kept.files}
    with duckdb.connect() as db:
        found = db.execute(
            "SELECT cell, bought, sold, ln(sale / price) AS gain "
            "FROM read_parquet(?) WHERE NOT new",
            [str(root / "pairs.parquet")],
        ).fetchnumpy()
    cell = np.asarray(found["cell"], dtype=np.int64)
    bought = np.asarray(found["bought"], dtype=np.int64)
    sold = np.asarray(found["sold"], dtype=np.int64)
    gain = np.asarray(found["gain"], dtype=np.float64)
    region = cell // TYPES_PER_REGION
    cutoffs = np.arange(MONTHS, dtype=np.int64)
    reg_tasks = [
        (bought[m], sold[m], gain[m], cutoffs) for r in range(len(REGIONS)) for m in (region == r,)
    ]
    cell_tasks = [
        (bought[m], sold[m], gain[m], cutoffs) for c in range(len(CELLS)) for m in (cell == c,)
    ]
    n_workers = min(8, os.cpu_count() or 1) if workers is None else workers
    bar = Progress("vintages", len(reg_tasks) + len(cell_tasks))
    out = {
        "regional": _run_tasks(reg_tasks, n_workers, bar),
        "regional_full": np.array(
            [repeat_sales.build(b, s, g, MONTHS).levels for b, s, g, _ in reg_tasks]
        ),
        "cell": _run_tasks(cell_tasks, n_workers, bar),
    }
    np.savez_compressed(cache, **out)  # type: ignore[arg-type]
    return out


def reit_close(bars: list[Any]) -> Floats:
    """Extract month-end closing prices of a listed property fund.

    Args:
        bars: Daily ``[iso_time, values]`` rows from Yahoo Finance.

    Returns:
        Month-end closes of shape ``(MONTHS,)``, with ``nan`` where no bar exists.
    """
    close = np.full(MONTHS, np.nan)
    for when, values in bars:
        month = taxes.number(datetime.fromisoformat(when).date())
        if 0 <= month < MONTHS and np.isfinite(values["Close"]):
            close[month] = float(values["Close"])
    return close


def revision_stats(
    vintages: Floats, full: Floats, names: list[str], kind: str
) -> list[dict[str, Any]]:
    """Measure how much the point-in-time 12-month return revises against the full-sample fit.

    Args:
        vintages: Point-in-time levels of shape ``(n, MONTHS, MONTHS)``.
        full: Full-sample levels of shape ``(n, MONTHS)``.
        names: Label for each row.
        kind: Output record kind label.

    Returns:
        One summary dict for each series plus an overall summary.
    """
    lb, ks = rules.LOOKBACK, np.arange(rules.LOOKBACK, MONTHS)
    lines, diffs, flips_total = [], [], 0
    # Compare each cutoff's point-in-time 12-month return against the full-sample fit.
    for i, name in enumerate(names):
        pit_now, pit_prev = vintages[i, ks, ks], vintages[i, ks, ks - lb]
        valid = np.isfinite(pit_now) & np.isfinite(pit_prev)
        pit_ret = pit_now[valid] / pit_prev[valid] - 1.0
        full_ret = full[i, ks[valid]] / full[i, ks[valid] - lb] - 1.0
        diff = np.abs(pit_ret - full_ret)
        flips = int(((pit_ret < 0) != (full_ret < 0)).sum())
        diffs.append(diff)
        flips_total += flips
        n_valid = int(valid.sum())
        lines.append(
            {
                "kind": kind,
                "name": name,
                "first_valid_month": int(ks[valid][0]),
                "months": n_valid,
                "mean_abs_revision": float(diff.mean()),
                "max_abs_revision": float(diff.max()),
                "sign_flips": flips,
                "sign_flip_share": flips / n_valid,
            }
        )
    joined = np.concatenate(diffs)
    summary = {
        "kind": f"{kind}_summary",
        "series": len(names),
        "series_months": len(joined),
        "mean_abs_revision": float(joined.mean()),
        "p95_abs_revision": float(np.quantile(joined, 0.95)),
        "max_abs_revision": float(joined.max()),
        "sign_flips": flips_total,
        "sign_flip_share": flips_total / len(joined),
    }
    # All three rules and their lags are fixed before reading any forward returns.
    return [summary, *lines]


def _era_mask(months: int, era_slice: slice) -> rules.Bools:
    """Boolean mask for one era over ``months`` purchase months.

    Args:
        months: Number of purchase months.
        era_slice: Slice defining the era.

    Returns:
        Boolean mask of shape ``(months,)``.
    """
    mask = np.zeros(months, dtype=np.bool_)
    mask[era_slice] = True
    return mask


def _replay_cache(m: Market, cash_fund: Fund) -> dict[tuple[str, int], tuple[Floats, Floats]]:
    """Precompute after-cost, after-tax multiples for every owner and hold.

    Args:
        m: The market.
        cash_fund: After-tax cash fund (Treasury bills).

    Returns:
        Mapping from ``(owner, years)`` to ``(multiples, cash_multiples)``.
    """
    cache: dict[tuple[str, int], tuple[Floats, Floats]] = {}
    for years in HOLDS:
        bought = np.arange(MONTHS - years * 12)
        cash_m = funds.hold(cash_fund, bought, years * 12, m.prices)
        picked = typical(m, years)
        for owner, terms in OWNERS.items():
            found = replay(m, picked, terms)
            mult = (found.final / found.paid).reshape(len(CELLS), -1)
            cache[(owner, years)] = (mult, cash_m)
    return cache


def _eval_trials(
    trials: list[tuple[int, str, dict[str, Any], rules.Bools, rules.Bools]],
    replayed: dict[tuple[str, int], tuple[Floats, Floats]],
    weights: Floats,
) -> list[dict[str, Any]]:
    """Evaluate all pre-registered trials across holds, owners, and eras.

    Args:
        trials: List of ``(number, name, params, pick, eligible)`` tuples.
        replayed: Precomputed ``(multiples, cash)`` per ``(owner, years)``.
        weights: Cell weights summing to 1.

    Returns:
        List of JSON-serialisable trial rows.
    """
    eras = dict(ERAS) | {"since 2015": slice(RENTS_FROM, None)}
    rows: list[dict[str, Any]] = []
    # Add a since-2015 check for yield-spread because ONS rent levels start in 2015.
    for number, name, params, pick, eligible in trials:
        for years in HOLDS:
            starts = MONTHS - years * 12
            for owner in OWNERS:
                mult, cash_m = replayed[(owner, years)]
                for era_name, era_slice in eras.items():
                    if era_name == "since 2015" and name != "yield-spread":
                        continue
                    elig = eligible[:starts] & _era_mask(starts, era_slice)
                    if not elig.any():
                        continue
                    summary = rules.evaluate(mult, cash_m, weights, pick[:, :starts], elig, years)
                    rows.append(
                        {
                            "kind": "trial",
                            "trial": number,
                            "rule": name,
                            "parameters": params,
                            "owner": owner,
                            "years": years,
                            "bought": era_name,
                            **summary,
                        }
                    )
    return rows


def _build_trials(
    m: Market, vint: dict[str, Floats], uk_close: Floats
) -> list[tuple[int, str, dict[str, Any], rules.Bools, rules.Bools]]:
    """Build the three pre-registered rule trials.

    Args:
        m: The market.
        vint: Fitted vintage dictionary.
        uk_close: Month-end closing prices for ``IUKP.L``.

    Returns:
        List of ``(number, name, params, pick, eligible)`` tuples.
    """
    return [
        # All three rules and their lags are fixed before reading any forward returns.
        (
            1,
            "yield-spread",
            {
                "threshold": rules.YIELD_SPREAD,
                "rent_lag": rules.RENT_LAG,
                "sales_lag": rules.SALES_LAG,
                "rate_lag": rules.RATE_LAG,
            },
            *rules.yield_spread(m.rent, m.average, m.mortgage),
        ),
        (
            2,
            "regional-fall",
            {"lookback": rules.LOOKBACK, "sales_lag": rules.SALES_LAG},
            *rules.regional_fall(vint["regional"], TYPES_PER_REGION),
        ),
        (
            3,
            "reits-up",
            {"ticker": "IUKP.L", "lookback": rules.LOOKBACK, "reit_lag": rules.REIT_LAG},
            *rules.reits_up(uk_close, len(CELLS)),
        ),
    ]


def _diag(name: str, owner: str, years: int, summary: dict[str, Any]) -> dict[str, Any]:
    """Format one diagnostic output row.

    Args:
        name: Diagnostic name.
        owner: Owner label.
        years: Holding period in years.
        summary: Result from :func:`rules.evaluate`.

    Returns:
        JSON-serialisable dictionary.
    """
    return {
        "kind": "diagnostic",
        "name": name,
        "owner": owner,
        "years": years,
        "bought": "all",
    } | summary


def _eval_diagnostics(
    vint: dict[str, Floats],
    reit_pick: rules.Bools,
    reit_elig: rules.Bools,
    replayed: dict[tuple[str, int], tuple[Floats, Floats]],
    weights: Floats,
) -> list[dict[str, Any]]:
    """Evaluate look-ahead and regional-subset diagnostics.

    Args:
        vint: Fitted vintage dictionary.
        reit_pick: Selection mask for ``reits-up``.
        reit_elig: Eligibility mask for ``reits-up``.
        replayed: Precomputed ``(multiples, cash)`` per ``(owner, years)``.
        weights: Cell weights summing to 1.

    Returns:
        List of JSON-serialisable diagnostic rows.
    """
    rows: list[dict[str, Any]] = []
    # Compare the full-sample index against the point-in-time index to measure look-ahead bias.
    full = np.broadcast_to(vint["regional_full"][:, None, :], (len(REGIONS), MONTHS, MONTHS))
    la_pick, la_elig = rules.regional_fall(full.copy(), TYPES_PER_REGION)
    for years in HOLDS:
        starts = MONTHS - years * 12
        for owner in OWNERS:
            mult, cash_m = replayed[(owner, years)]
            s = rules.evaluate(mult, cash_m, weights, la_pick[:, :starts], la_elig[:starts], years)
            rows.append(_diag("regional-fall-full-sample", owner, years, s))
    is_lse = np.array([region in LONDON_SE for region, _ in CELLS], dtype=np.bool_)
    for label, sub in (("london-south-east", is_lse), ("other-regions", ~is_lse)):
        sub_w = weights * sub / (weights * sub).sum()
        for years in (5, 10):
            starts = MONTHS - years * 12
            elig = reit_elig[:starts]
            if not elig.any():
                continue
            for owner in OWNERS:
                mult, cash_m = replayed[(owner, years)]
                s = rules.evaluate(mult, cash_m, sub_w, reit_pick[:, :starts], elig, years)
                rows.append(_diag(f"reits-up-{label}", owner, years, s))
    return rows


def run_study(root: Path, out: Path, fresh: bool = False, workers: int | None = None) -> None:
    """Run the point-in-time fit and replay all three rules.

    Args:
        root: The staging folder.
        out: Output JSONL file path.
        fresh: Whether to refit point-in-time vintages from scratch.
        workers: Maximum worker processes for fitting vintages.
    """
    stages = Stages(3)
    stages.next("point-in-time vintages")
    vint = fit_vintages(root, fresh=fresh, workers=workers)
    # Precompute after-cost, after-tax multiples once for all holds and owners.
    stages.next("replaying homes")
    with np.load(root / "paths.npz") as kept:
        paths = {name: kept[name] for name in kept.files}
    m = market(paths)
    weights = np.asarray(paths["pairs"] / paths["pairs"].sum(), dtype=np.float64)
    bills = paths["bills"] / 12
    cash_fund = Fund(
        np.zeros(MONTHS), np.append(np.nan, bills[1:]), interest=True, exempt=True, cost=0.0
    )
    replayed = _replay_cache(m, cash_fund)
    stages.next("evaluating rules")
    uk_close = reit_close(json.loads((root / "raw" / "IUKP.L.json").read_text()))
    trials = _build_trials(m, vint, uk_close)
    lines = revision_stats(vint["regional"], vint["regional_full"], list(REGIONS), "revision")
    lines += revision_stats(
        vint["cell"], paths["index"], [f"{r} {t}" for r, t in CELLS], "cell_revision"
    )
    lines += _eval_trials(trials, replayed, weights)
    lines += _eval_diagnostics(vint, trials[2][3], trials[2][4], replayed, weights)
    out.write_text("".join(json.dumps(line) + "\n" for line in lines))


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: Command-line arguments, or None for sys.argv.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging folder")
    parser.add_argument("--out", type=Path, default=OUT, help="the JSONL output file")
    parser.add_argument("--fresh", action="store_true", help="refit point-in-time vintages")
    parser.add_argument("--workers", type=int, default=None, help="worker processes")
    args = parser.parse_args(argv)
    run_study(args.root, args.out, fresh=args.fresh, workers=args.workers)


if __name__ == "__main__":
    main()
