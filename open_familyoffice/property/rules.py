"""Point-in-time buying rules for direct UK property (#4572).

Each rule decides, at purchase month ``t``, which cells (region and type) to buy using only
information that was public by ``t``:

- Land Registry repeat-sales index: sales up to ``t - 4`` (:data:`SALES_LAG`), matching the
  four-month registration lag in ``scripts/property_pull.py``.
- ONS private rents: month ``t - 2`` (:data:`RENT_LAG`), published on the 25th of the next
  month.
- Bank of England quoted mortgage rate: month ``t - 1`` (:data:`RATE_LAG`), published on the
  10th of the next month.
- Listed UK property fund (``IUKP.L``): closing price at the end of month ``t - 1``
  (:data:`REIT_LAG`).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

from open_familyoffice.property.replay import Terms
from open_familyoffice.property.taxes import Floats

Bools = npt.NDArray[np.bool_]

SALES_LAG = 4  # months until Land Registry registers sales
RENT_LAG = 2  # months until ONS publishes private rents
RATE_LAG = 1  # months until Bank of England publishes mortgage rates
REIT_LAG = 1  # months until the prior month-end REIT close is public
YIELD_SPREAD = 0.02  # minimum gross yield above the landlord mortgage rate
LOOKBACK = 12  # trailing months for index and REIT changes


def yield_spread(
    rent: Floats,
    average: Floats,
    mortgage: Floats,
    margin: float = Terms().margin,
    threshold: float = YIELD_SPREAD,
) -> tuple[Bools, Bools]:
    """Buy cells whose known gross yield exceeds the landlord mortgage rate by a threshold.

    Args:
        rent: Monthly rent in pounds, shape ``(cells, months)``.
        average: Average price in pounds, shape ``(cells, months)``.
        mortgage: Quoted yearly mortgage rate, shape ``(months,)``.
        margin: Landlord spread above the quoted mortgage rate.
        threshold: Minimum gross yield minus landlord mortgage rate.

    Returns:
        ``(pick, eligible)`` where ``pick`` has shape ``(cells, months)`` and ``eligible`` has
        shape ``(months,)``.
    """
    cells, months = rent.shape
    pick = np.zeros((cells, months), dtype=np.bool_)
    eligible = np.zeros(months, dtype=np.bool_)
    for t in range(SALES_LAG, months):
        gy = 12.0 * rent[:, t - RENT_LAG] / average[:, t - SALES_LAG]
        rate = mortgage[t - RATE_LAG] + margin
        if np.isfinite(gy).all() and np.isfinite(rate):
            eligible[t] = True
            pick[:, t] = (gy - rate) >= threshold
    return pick, eligible


def regional_fall(
    vintages: Floats,
    cells_per_region: int,
    lookback: int = LOOKBACK,
) -> tuple[Bools, Bools]:
    """Buy cells in regions whose point-in-time index fell over the trailing lookback.

    Args:
        vintages: Point-in-time regional index levels of shape ``(regions, months, months)``,
            where ``vintages[r, k, m]`` is region ``r``'s level for month ``m`` fitted only to
            pairs with ``sold <= k``.
        cells_per_region: Number of property types in each region.
        lookback: Trailing window in months.

    Returns:
        ``(pick, eligible)`` where ``pick`` has shape ``(regions * cells_per_region, months)``
        and ``eligible`` has shape ``(months,)``.
    """
    regions, months, _ = vintages.shape
    pick = np.zeros((regions * cells_per_region, months), dtype=np.bool_)
    eligible = np.zeros(months, dtype=np.bool_)
    for t in range(SALES_LAG + lookback, months):
        k = t - SALES_LAG
        now = vintages[:, k, k]
        prev = vintages[:, k, k - lookback]
        if np.isfinite(now).all() and np.isfinite(prev).all():
            eligible[t] = True
            pick[:, t] = np.repeat(now < prev, cells_per_region)
    return pick, eligible


def reits_up(
    close: Floats,
    cells: int,
    lookback: int = LOOKBACK,
) -> tuple[Bools, Bools]:
    """Buy all cells when listed property firms rose over the trailing lookback.

    Args:
        close: Month-end closing price of the listed property fund, shape ``(months,)``.
        cells: Number of property cells.
        lookback: Trailing window in months.

    Returns:
        ``(pick, eligible)`` where ``pick`` has shape ``(cells, months)`` and ``eligible`` has
        shape ``(months,)``.
    """
    months = len(close)
    pick = np.zeros((cells, months), dtype=np.bool_)
    eligible = np.zeros(months, dtype=np.bool_)
    for t in range(REIT_LAG + lookback, months):
        now = close[t - REIT_LAG]
        prev = close[t - REIT_LAG - lookback]
        if np.isfinite(now) and np.isfinite(prev):
            eligible[t] = True
            pick[:, t] = now > prev
    return pick, eligible


def _yearly(multiples: Floats, years: int) -> Floats:
    """Convert wealth multiples to yearly returns, floored at -1.

    Args:
        multiples: End wealth per pound invested.
        years: Holding period in years.

    Returns:
        Yearly returns.
    """
    return np.asarray(
        np.maximum(multiples, 0.0) ** (1.0 / years) - 1.0,
        dtype=np.float64,  # pragma: no mutate, equivalent: expression is already float64
    )


def _active_stats(
    rule_m: Floats, base_m: Floats, both: Bools, elig_base: Floats, years: int
) -> dict[str, Any]:
    """Summary fields for the subset of eligible months when the rule buys.

    Args:
        rule_m: Rule wealth multiples on active months.
        base_m: Baseline wealth multiples across all cells.
        both: Boolean mask of eligible and active months.
        elig_base: Baseline yearly returns on all eligible months.
        years: Holding period in years.

    Returns:
        Dictionary of selected-month return metrics.
    """
    if not both.any():
        return {
            "selected_mean": None,
            "selected_min": None,
            "selected_median": None,
            "baseline_on_active_mean": None,
            "selected_diff": None,
            "selection_diff": None,
            "timing_diff": None,
        }
    # Separate cross-sectional cell selection from market timing on active months.
    sel_y = _yearly(rule_m[both], years)
    base_act = _yearly(base_m[both], years)
    base_mean = float(elig_base.mean())
    return {
        "selected_mean": float(sel_y.mean()),
        "selected_min": float(sel_y.min()),
        "selected_median": float(np.median(sel_y)),
        "baseline_on_active_mean": float(base_act.mean()),
        "selected_diff": float(sel_y.mean() - base_mean),
        "selection_diff": float(sel_y.mean() - base_act.mean()),
        "timing_diff": float(base_act.mean() - base_mean),
    }


def evaluate(
    multiples: Floats,
    cash: Floats,
    weights: Floats,
    pick: Bools,
    eligible: Bools,
    years: int,
) -> dict[str, Any]:
    """Compare a buying rule against buying every cell at every eligible month.

    In months when the rule buys at least one cell, capital is allocated across the selected
    cells in proportion to ``weights``. In months when the rule buys nothing, capital earns
    the after-tax ``cash`` multiple for the same holding period.

    Args:
        multiples: After-cost, after-tax wealth multiples of shape ``(cells, starts)``.
        cash: After-tax cash wealth multiples of shape ``(starts,)``.
        weights: Non-negative cell weights summing to 1, shape ``(cells,)``.
        pick: Boolean selection mask of shape ``(cells, starts)``.
        eligible: Boolean mask of eligible purchase months, shape ``(starts,)``.
        years: Holding period in years.

    Returns:
        Summary dictionary comparing the rule against buying at every date.

    Raises:
        ValueError: No month is eligible.
    """
    if not eligible.any():
        raise ValueError("no eligible month to evaluate")
    # Skipped months earn the after-tax cash multiple over the same holding period.
    base_m = np.asarray(
        weights @ multiples,
        dtype=np.float64,  # pragma: no mutate, equivalent: matmul result is already float64
    )
    sel_w = weights[:, None] * pick
    total_w = sel_w.sum(axis=0)
    active = total_w > 0
    blended_m = cash.copy()
    blended_m[active] = (sel_w[:, active] * multiples[:, active]).sum(axis=0) / total_w[active]
    elig_base = _yearly(base_m[eligible], years)
    elig_blended = _yearly(blended_m[eligible], years)
    both = eligible & active
    n_elig, n_active = int(eligible.sum()), int(both.sum())
    return {
        "eligible_months": n_elig,
        "active_months": n_active,
        "active_share": n_active / n_elig,
        "mean_cells": float(pick[:, eligible].sum(axis=0).mean()),
        "baseline_mean": float(elig_base.mean()),
        "baseline_min": float(elig_base.min()),
        "baseline_median": float(np.median(elig_base)),
        "blended_mean": float(elig_blended.mean()),
        "blended_min": float(elig_blended.min()),
        "blended_median": float(np.median(elig_blended)),
        "blended_diff": float(elig_blended.mean() - elig_base.mean()),
        "blended_beats_baseline": float((blended_m[eligible] > base_m[eligible]).mean()),
        "cash_mean": float(_yearly(cash[eligible], years).mean()),
        **_active_stats(blended_m, base_m, both, elig_base, years),
    }
