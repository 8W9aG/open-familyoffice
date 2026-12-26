"""Pure measures for the paper on the strategy ``crypto-dollar-rising-year`` (#2962).

``scripts/dollar_rising_year_study.py`` runs the harness and passes these functions the
rule's decisions and daily returns. Every function takes plain sequences and mappings so the
unit tests can verify every branch on small synthetic inputs.
"""

from __future__ import annotations

import json
import math
import statistics
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

STATES = ("both_fell", "q_fell_y_rose", "q_rose_y_fell", "both_rose")
FAMILY = (
    "crypto-dollar-falling",
    "crypto-dollar-falling-or-trend",
    "crypto-dollar-rising-half",
    "crypto-dollar-rising-year",
)


def state_of(q_fell: bool, y_fell: bool) -> str:
    """Classify one quarter's dollar state from its 63-day and 252-day signs.

    Args:
        q_fell: True when the 63-day dollar return is below zero.
        y_fell: True when the 252-day dollar return is below zero.

    Returns:
        One of :data:`STATES`.
    """
    if q_fell and y_fell:
        return "both_fell"
    if q_fell:
        return "q_fell_y_rose"
    if y_fell:
        return "q_rose_y_fell"
    return "both_rose"


def build_plan(
    full_targets: Mapping[str, Mapping[str, float]],
    rule_targets: Mapping[str, Mapping[str, float]],
    parent_targets: Mapping[str, Mapping[str, float]],
    year_targets: Mapping[str, Mapping[str, float]],
) -> list[dict[str, Any]]:
    """Combine each quarter's full-size book with the two-window dollar states.

    Unlike ``dollar_half_model.plan_of``, the binary rule holds zero in closed quarters, so
    each quarter's full-size equal-weight book comes from ``full_targets``.

    Args:
        full_targets: Non-empty targets at every decision, giving the listed coins.
        rule_targets: The ``crypto-dollar-rising-year`` targets at each decision.
        parent_targets: The 63-day ``crypto-dollar-falling`` targets at each decision.
        year_targets: The 252-day-only targets at each decision.

    Returns:
        One dict per decision in time order with ``at``, ``full``, ``size``, ``q_fell``,
        ``y_fell``, ``both_rose`` and ``state``.

    Raises:
        ValueError: A full-size decision holds nothing, keys do not align, or the rule
            disagrees with ``q_fell or y_fell``.
    """
    keys = sorted(full_targets)
    if (
        keys != sorted(rule_targets)
        or keys != sorted(parent_targets)
        or keys != sorted(year_targets)
    ):
        raise ValueError("decision times do not match across the rules")
    out: list[dict[str, Any]] = []
    for at in keys:
        base = full_targets[at]
        total = math.fsum(base.values())
        if total <= 0:
            raise ValueError(f"full-size book at {at} holds nothing")
        full = {k: v / total for k, v in base.items()}
        size = math.fsum(rule_targets[at].values())
        q_fell = math.fsum(parent_targets[at].values()) > 0
        y_fell = math.fsum(year_targets[at].values()) > 0
        if (size > 0) != (q_fell or y_fell):
            raise ValueError(f"rule disagrees with q_fell or y_fell at {at}")
        out.append(
            {
                "at": at,
                "full": full,
                "size": size,
                "q_fell": q_fell,
                "y_fell": y_fell,
                "both_rose": not q_fell and not y_fell,
                "state": state_of(q_fell, y_fell),
            }
        )
    return out


def welch_gap(a: Sequence[float], b: Sequence[float]) -> dict[str, float]:
    """Difference of means (``a`` minus ``b``) and Welch's t-statistic.

    Args:
        a: First group of returns.
        b: Second group of returns.

    Returns:
        Counts, means, medians, gap and Welch's t (0 when either group has under 2 items or
        zero combined variance).
    """
    if not a or not b:
        return {
            "n_a": len(a),
            "n_b": len(b),
            "mean_a": statistics.fmean(a) if a else 0.0,
            "mean_b": statistics.fmean(b) if b else 0.0,
            "gap": 0.0,
            "welch_t": 0.0,
        }
    mean_a, mean_b = statistics.fmean(a), statistics.fmean(b)
    gap = mean_a - mean_b
    t = 0.0
    if len(a) > 1 and len(b) > 1:
        se = math.sqrt(statistics.variance(a) / len(a) + statistics.variance(b) / len(b))
        t = gap / se if se > 0 else 0.0
    return {
        "n_a": len(a),
        "n_b": len(b),
        "mean_a": mean_a,
        "mean_b": mean_b,
        "gap": gap,
        "welch_t": t,
    }


def four_state_summary(values: Sequence[float], states: Sequence[str]) -> dict[str, Any]:
    """Summaries of quarterly returns across the four ``(63-day, 252-day)`` dollar states.

    Args:
        values: One quarterly full-size return per decision.
        states: One state name from :data:`STATES` per decision.

    Returns:
        Per-state count, mean, median and positive count, plus two key comparisons:
        ``added_vs_exited`` (``q_rose_y_fell`` minus ``both_rose``) and
        ``added_vs_parent_held`` (``q_rose_y_fell`` minus parent-held quarters).
    """
    grouped: dict[str, list[float]] = {s: [] for s in STATES}
    for v, s in zip(values, states, strict=True):
        grouped[s].append(v)
    by_state: dict[str, dict[str, float | int]] = {}
    for s in STATES:
        vs = grouped[s]
        by_state[s] = {
            "n": len(vs),
            "mean": statistics.fmean(vs) if vs else 0.0,
            "median": statistics.median(vs) if vs else 0.0,
            "positive": sum(x > 0 for x in vs),
        }
    parent_held = grouped["both_fell"] + grouped["q_fell_y_rose"]
    added = grouped["q_rose_y_fell"]
    exited = grouped["both_rose"]
    return {
        "states": by_state,
        "added_vs_exited": welch_gap(added, exited),
        "added_vs_parent_held": welch_gap(added, parent_held),
    }


def binary_sizes(flags: Sequence[bool], held: float = 1.0, out: float = 0.0) -> list[float]:
    """Sizes for a binary gate: ``out`` when ``flag`` is True, ``held`` otherwise.

    Args:
        flags: True for quarters where the gate exits to bills.
        held: Size when the gate is open.
        out: Size when the gate is closed.

    Returns:
        One size per decision.
    """
    return [out if f else held for f in flags]


def family_lines(root: Path) -> list[dict[str, Any]]:
    """Summary of each member of the ``crypto-dollar-falling`` family from its record.

    Args:
        root: Repository root containing ``backtests/``.

    Returns:
        One ``family`` line per strategy in :data:`FAMILY`.
    """
    out: list[dict[str, Any]] = []
    for name in FAMILY:
        rec = json.loads((root / "backtests" / f"{name}.json").read_text())
        excess = next(c for c in rec["checks"] if c["name"] == "excess after costs and tax")
        pool = next((c for c in rec["checks"] if c["name"] == "pool candidate"), None)
        out.append(
            {
                "experiment": "family",
                "strategy": name,
                "verdict": rec["verdict"],
                "start": rec["start"][:10],
                "end": rec["end"][:10],
                "periods": rec["periods"],
                "net": rec["strategy, net"],
                "exposure": rec["metrics"]["mean gross exposure"],
                "time_in_market": rec["metrics"]["time in market"],
                "dsr": rec["metrics"]["dsr"],
                "turnover": rec["metrics"]["turnover"],
                "null_p": rec["metrics"].get("exposure null p-value"),
                "pool_passed": pool["passed"] if pool else None,
                "excess_reason": excess["reason"],
            }
        )
    return out
