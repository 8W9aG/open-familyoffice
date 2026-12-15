"""The pure measures of the paper on the strategy ``crypto-dollar-falling`` (#2961).

``scripts/dollar_falling_study.py`` runs the harness and passes these functions the rule's
targets, listed coins, and daily returns. Each function reads plain sequences and mappings,
so unit tests can verify it on synthetic series.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import dollar_half_model as dm  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402

from open_familyoffice import cash, metrics  # noqa: E402
from open_familyoffice.harness import Run  # noqa: E402

ANN = 365.0  # crypto trades every calendar day
FAMILY = (
    "crypto-dollar-falling",
    "crypto-dollar-falling-or-trend",
    "crypto-dollar-rising-half",
    "crypto-dollar-rising-year",
)
RECORD_METRICS = (
    "costs",
    "turnover",
    "mean gross exposure",
    "time in market",
    "capital efficiency",
    "dsr",
    "sharpe",
    "sharpe, excess",
    "autocorrelation",
    "ljung-box p",
    "beta, benchmark",
    "beta, market",
    "beta, market down",
    "beta, market up",
    "excess over competitor",
    "excess over exposure-matched buy and hold",
    "exposure null percentile",
    "exposure null p-value",
    "in-market periods",
    "in-market return",
    "in-market excess over benchmark",
    "in-market sharpe",
    "in-market psr",
)


def plan_of(
    targets: Mapping[str, Mapping[str, float]],
    listed: Mapping[str, Sequence[str]],
) -> list[dict[str, Any]]:
    """Build each decision's full-size equal-weight book and realised gross size.

    Handles binary gates whose closed decisions hold zero weight (all bills) by reading
    the listed tickers at each decision time.

    Args:
        targets: The rule's target weights at each decision, keyed by ISO time.
        listed: The listed tickers with a close at each decision time, keyed by ISO time.

    Returns:
        One ``{"at", "full", "size"}`` row per decision, in time order.

    Raises:
        ValueError: A decision has no listed ticker.
    """
    out = []
    for at in sorted(targets):
        coins = list(listed.get(at, ()))
        if not coins:
            raise ValueError(f"no listed ticker at {at}")
        weights = targets[at]
        size = math.fsum(weights.values())
        full = (
            {k: v / size for k, v in weights.items()}
            if size > 0
            else {k: 1.0 / len(coins) for k in coins}
        )
        out.append({"at": at, "full": full, "size": size})
    return out


def vol_matched_size(rule_returns: Sequence[float], full_returns: Sequence[float]) -> float:
    """Constant quarterly size whose volatility matches the binary rule's volatility.

    Args:
        rule_returns: The rule's daily returns.
        full_returns: The full-size book's daily returns on the same days.

    Returns:
        The target constant size, clipped to ``[0, 1]``.

    Raises:
        ValueError: ``full_returns`` has zero standard deviation or fewer than 2 returns.
    """
    if len(rule_returns) < 2 or len(full_returns) < 2:
        raise ValueError("need at least 2 returns to match volatility")
    full_sd = statistics.stdev(full_returns)
    if full_sd == 0.0:
        raise ValueError("full_returns has zero volatility")
    return min(1.0, max(0.0, statistics.stdev(rule_returns) / full_sd))


def lo_sharpe(
    returns: Sequence[float],
    bills: Sequence[float],
    ann: float = ANN,
) -> dict[str, float]:
    """Per-period, IID-annualised, and Lo-annualised excess Sharpe ratios (#2745).

    Args:
        returns: Daily returns.
        bills: Daily three-month bill returns on the same days.
        ann: Periods per year (365 for daily crypto).

    Returns:
        Dict with ``daily_sharpe``, ``rho1``, ``eta``, ``iid_sharpe`` and ``lo_sharpe``.
    """
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    daily = cash.excess_sharpe(returns, bills).value
    rho1 = metrics.lag1(excess)
    factor = metrics.annual(excess, ann)
    return {
        "daily_sharpe": daily,
        "rho1": rho1,
        "eta": factor,
        "iid_sharpe": daily * math.sqrt(ann),
        "lo_sharpe": daily * factor,
    }


def flip_quarters(
    rose: Sequence[bool],
    labels: Sequence[str],
    flipped: Mapping[str, bool],
) -> list[bool]:
    """Return a copy of the gate states with named quarters overridden.

    Args:
        rose: Original boolean dollar-rose states for each quarter.
        labels: Quarter labels such as ``"2018Q4"``.
        flipped: Mapping from quarter label to replacement state.

    Returns:
        Updated boolean states in the same order.
    """
    return [flipped.get(q, r) for q, r in zip(labels, rose, strict=True)]


def time_in_market(held: Sequence[Mapping[str, float]], floor: float = 1e-9) -> float:
    """Share of periods with total absolute weight above ``floor``.

    Args:
        held: Each period's held weight mapping.
        floor: Threshold above which a period counts as in the market.

    Returns:
        Fraction in ``[0, 1]``.
    """
    if not held:
        return 0.0
    return sum(sum(abs(w) for w in h.values()) > floor for h in held) / len(held)


def window_return(values: Sequence[float], window: int) -> float | None:
    """Return over the last ``window`` steps of a level series.

    Args:
        values: Series values in time order.
        window: Step count (for example, 63).

    Returns:
        Simple return, or ``None`` if fewer than ``window + 1`` values exist or the base is 0.
    """
    if len(values) <= window or values[-1 - window] == 0.0:
        return None
    return values[-1] / values[-1 - window] - 1.0


def record_line(recorded: Mapping[str, Any]) -> dict[str, Any]:
    """Snapshot of the recorded backtest: verdict, metrics, checks, factors, in-market.

    Args:
        recorded: Parsed ``backtests/crypto-dollar-falling.json``.

    Returns:
        The ``record`` line.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    met = recorded["metrics"]
    return {
        "experiment": "record",
        "verdict": recorded["verdict"],
        "run": recorded["run"][:10],
        "start": recorded["start"][:10],
        "end": recorded["end"][:10],
        "periods": recorded["periods"],
        "fingerprint": recorded["fingerprint"],
        "net": recorded["strategy, net"],
        "benchmark": recorded["buy and hold"],
        "one_over_n": recorded["1/N"],
        "metrics": {k: met[k] for k in RECORD_METRICS if k in met},
        "factors": recorded.get("factors", {}),
        "in_market": recorded.get("in_market", {}),
        "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
        "bad_ticks": len(recorded["checks"]) - len(checks),
    }


def family_lines(backtests_dir: Path) -> list[dict[str, Any]]:
    """Summary of all four trials in the ``crypto-dollar-falling`` family.

    Args:
        backtests_dir: Folder holding recorded backtest JSON files.

    Returns:
        One ``family`` line per strategy in :data:`FAMILY`.
    """
    out = []
    # Read each sibling backtest so all four family trials sit beside the parent.
    for name in FAMILY:
        rec = json.loads((backtests_dir / f"{name}.json").read_text())
        ex = next(c for c in rec["checks"] if c["name"] == "excess after costs and tax")
        pool = next(c for c in rec["checks"] if c["name"] == "pool candidate")
        net = rec["strategy, net"]
        out.append(
            {
                "experiment": "family",
                "strategy": name,
                "verdict": rec["verdict"],
                "start": rec["start"][:10],
                "end": rec["end"][:10],
                "periods": rec["periods"],
                "a_year": net["a year"],
                "volatility": net["volatility"],
                "sharpe": net["sharpe"],
                "max_dd": net["max drawdown"],
                "exposure": rec["metrics"]["mean gross exposure"],
                "dsr": rec["metrics"]["dsr"],
                "excess_passed": ex["passed"],
                "pool_passed": pool["passed"],
                "pool_null_p": rec["metrics"].get("exposure null p-value"),
            }
        )
    return out


def vintage_detail(
    at_iso: str,
    by_obs: Mapping[str, tuple[float, float]],
    all_by_obs: Mapping[str, tuple[float, float]],
    window: int,
    ret: float | None,
) -> dict[str, Any]:
    """Build the borderline vintage detail record for ``2018Q4``.

    Args:
        at_iso: Decision ISO timestamp.
        by_obs: Observations visible at ``at_iso`` as ``obs -> (known_ts, value)``.
        all_by_obs: Earliest known observation for every date in the series.
        window: Trailing observation window (63).
        ret: Computed 63-value return visible at ``at_iso``.

    Returns:
        The ``vintage`` result line.
    """
    keys = sorted(by_obs)
    last_obs, base_obs = keys[-1], keys[-1 - window]
    # Record the next two observations to show how a one-day lag flips 2018Q4.
    after = [o for o in sorted(all_by_obs) if o > last_obs][:2]
    next_info = []
    for j, obs in enumerate(after, 1):
        b_key = keys[-1 - window + j]
        n_known, n_val = all_by_obs[obs]
        b_val = by_obs[b_key][1]
        next_info.append(
            {
                "observed": obs[:10],
                "estimated_known": datetime.fromtimestamp(n_known, UTC).strftime("%Y-%m-%d"),
                "value": n_val,
                "base_observed": b_key[:10],
                "base_value": b_val,
                "return_63": n_val / b_val - 1.0,
            }
        )
    return {
        "experiment": "vintage",
        "quarter": "2018Q4",
        "decision_at": at_iso[:10],
        "last_visible_observed": last_obs[:10],
        "last_visible_known": datetime.fromtimestamp(by_obs[last_obs][0], UTC).strftime("%Y-%m-%d"),
        "last_visible_value": by_obs[last_obs][1],
        "base_observed": base_obs[:10],
        "base_value": by_obs[base_obs][1],
        "return_63": ret,
        "next_observations": next_info,
    }


def risk_line(name: str, returns: list[float], bills: list[float], **extra: Any) -> dict[str, Any]:
    """One run's return, volatility, IID and Lo Sharpe ratios, Sortino, and drawdown.

    Args:
        name: The run's name.
        returns: Its daily returns.
        bills: Daily bill returns on the same days.
        **extra: More metadata fields.

    Returns:
        The result line.
    """
    got = cm.risk(returns, bills, dd_se=False)
    keep = (
        "periods", "total", "a_year", "volatility", "sharpe",
        "excess_sharpe", "excess_sharpe_se", "sortino", "max_dd", "cvar",
    )  # fmt: skip
    return {
        "experiment": "run",
        "name": name,
        **extra,
        **{k: got[k] for k in keep},
        **lo_sharpe(returns, bills),
    }


def split_line(
    span: str,
    full: list[float],
    rose: list[bool],
    draws: int,
    seed: int,
    labels: list[str] | None = None,
) -> dict[str, Any]:
    """One ``split`` line with Welch t, permutation p, and optional shift and jackknife.

    Args:
        span: Span name such as ``"all"`` or ``"2015-2019"``.
        full: Full-size quarterly returns.
        rose: Boolean dollar-rose flags.
        draws: Number of random shuffles.
        seed: Random seed.
        labels: Quarter labels when shift and jackknife tests are requested.

    Returns:
        The ``split`` line.
    """
    line: dict[str, Any] = {
        "experiment": "split",
        "span": span,
        **dm.split(full, rose),
        "permutation_p": dm.permutation_p(full, rose, dm.shuffles(rose, draws, seed)),
        "draws": draws,
        "seed": seed,
    }
    if labels is not None:
        line["shift_p"] = dm.permutation_p(full, rose, dm.rolled(rose))
        line["jackknife"] = dm.jackknife(full, rose, labels)
    return line


def gap_lines(
    runs: Mapping[str, Run],
    bills: list[float],
    chains: Sequence[tuple[str, Sequence[str]]],
    comparators: Sequence[str],
    block: int,
    replicates: int,
    seed: int,
) -> list[dict[str, Any]]:
    """Wealth attributions and paired circular block-bootstrap Sharpe gaps.

    Args:
        runs: Runs by name.
        bills: Daily bill returns.
        chains: ``(target, chain_names)`` pairs for wealth attribution.
        comparators: Comparator names for bootstrap Sharpe gaps.
        block: Circular block length in days.
        replicates: Number of bootstrap draws.
        seed: Random seed.

    Returns:
        ``attribution`` lines followed by ``bootstrap`` lines.
    """
    returns = {k: list(v.returns) for k, v in runs.items()}
    out: list[dict[str, Any]] = [
        {
            "experiment": "attribution",
            "target": target,
            "chain": list(chain),
            "steps": mm.attribution(returns, chain),
            "total_log_gap": mm.log_gap(returns["rule"], returns[target]),
        }
        for target, chain in chains
    ]
    # Pair excess returns over bills so each bootstrap draw resamples shared days.
    excess = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in returns.items()}
    for other in comparators:
        got = mm.sharpe_gap(
            excess["rule"], excess[other], block=block, replicates=replicates, seed=seed
        )
        out.append(
            {
                "experiment": "bootstrap",
                "against": other,
                "block": block,
                "replicates": replicates,
                "seed": seed,
                "log_gap": mm.log_gap(returns["rule"], returns[other]),
                **got,
            }
        )
    return out


def summary_lines(
    runs: Mapping[str, Run], bills: list[float], names: Sequence[str]
) -> list[dict[str, Any]]:
    """Cost shares, weekly curves, and required paper-trading durations.

    Args:
        runs: Runs by name.
        bills: Daily bill returns.
        names: Curve names to include.

    Returns:
        ``costs``, ``curves``, and ``paper_trade`` lines.
    """
    out: list[dict[str, Any]] = [
        {
            "experiment": "costs",
            "name": name,
            "turnover": runs[name].turnover,
            **cm.cost_share(list(runs[f"{name}-gross"].returns), list(runs[name].returns)),
        }
        for name in ("rule", "control", "vol-control", "full")
    ]
    times = runs["rule"].times
    out.append({"experiment": "curves", **{k: cm.weekly(times, runs[k].returns) for k in names}})
    # Compute required paper-trade years from the rule's Sharpe and its gaps.
    sr = {
        k: cm.risk(list(runs[k].returns), bills, dd_se=False)["excess_sharpe"]
        for k in ("rule", "control", "vol-control", "benchmark", "half", "pre-2321")
    }
    spans = (
        ("rule", sr["rule"]),
        ("rule over control", sr["rule"] - sr["control"]),
        ("rule over vol-control", sr["rule"] - sr["vol-control"]),
        ("rule over benchmark", sr["rule"] - sr["benchmark"]),
        ("pre-2321 over control", sr["pre-2321"] - sr["control"]),
        ("rule over half", sr["rule"] - sr["half"]),
    )
    for span, sharpe in spans:
        out.append(
            {
                "experiment": "paper_trade",
                "span": span,
                "sharpe": sharpe,
                "years": cm.paper_trade_years(sharpe) if sharpe > 0 else None,
            }
        )
    return out
