"""Run the experiments of the paper on the strategy ``crypto-dollar-falling`` (#2961).

Each run uses the harness's own market, simulation, benchmarks, tax model and costs on the
closes of the shared local store that ``scripts/backtest.py`` reads. The rule's net run and
recorded benchmark must match ``backtests/crypto-dollar-falling.json`` on every day, or the
study stops. No run is recorded as a backtest, so the study adds no trial to the family:

    uv run python scripts/dollar_falling_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import dollar_falling_model as fm  # noqa: E402
import dollar_half_model as dm  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402
from dollar_rising_half_study import bare, exposure, free  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units, vintages  # noqa: E402
from open_familyoffice.benchmarks import buy_and_hold, named_runs, one_over_n  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import (  # noqa: E402
    Market,
    Run,
    Settings,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.harness_checks import _after_tax, _tax_shares  # noqa: E402
from open_familyoffice.pullcache import CACHE  # noqa: E402
from open_familyoffice.store import KNOWN, Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "crypto-dollar-falling"
FAMILY = fm.FAMILY
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = CACHE / "shared"
TOLERANCE = 1e-6
WINDOW = 63
SIZES = (0.0, 0.25, 0.5, 0.75, 1.0)
PERIODS = (("2015-2019", "2015-01-01", "2019-12-31"), ("2020-2026", "2020-01-01", "2026-12-31"))
BLOCK, REPLICATES, DRAWS, SEED = 30, 5000, 2000, 0
CHAIN_BTC = ("rule", "control", "full", "btc")
CHAIN_BENCH = ("rule", "control", "full", "benchmark")
NAMES = (
    "rule", "control", "vol-control", "full", "benchmark",
    "half", "inverted", "pre-2321", "equal-daily", "btc",
)  # fmt: skip
TAX_NAMES = ("rule", "control", "vol-control", "full", "benchmark", "half", "pre-2321")
COMPARATORS = (
    "control", "vol-control", "full", "benchmark", "half",
    "inverted", "pre-2321", "equal-daily", "btc",
)  # fmt: skip


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """The unit, its market, and the rule's decisions, to run controls and placebos on."""

    unit: units.Strategy
    settings: Settings
    m: Market
    rule: Run
    benchmark: Run
    plan: list[dict[str, Any]]
    dollar_returns: list[float | None]
    vintage_2018q4: dict[str, Any]

    @property
    def rose(self) -> list[bool]:
        """For each decision, whether the dollar rose (rule closed to bills, size == 0)."""
        return [row["size"] == 0.0 for row in self.plan]

    def run(self, policy: dm.Policy, *, daily: bool = False, gross: bool = False) -> Run:
        """Simulate a policy on the unit's capital.

        Args:
            policy: The policy.
            daily: True to act each day rather than each quarter.
            gross: True for zero spreads and zero fees.

        Returns:
            The simulated run.
        """
        venue = self.settings.venue
        market, model = (bare(self.m), free(venue)) if gross else (self.m, venue)
        horizon = None if daily else self.unit.horizon
        return simulate(market, policy, model, self.settings.capital, horizon)

    def sized(self, sizes: list[float], *, gross: bool = False) -> Run:
        """Simulate the rule's own book at the given quarterly sizes.

        Args:
            sizes: One gross size per decision.
            gross: True for zero spreads and zero fees.

        Returns:
            The simulated run.
        """
        return self.run(dm.fixed(dm.sized(self.plan, sizes)), gross=gross)


def _visible_at(est: list[dict[str, Any]], cutoff: float) -> dict[str, tuple[float, float]]:
    """Latest observation values whose estimated known time is at or before ``cutoff``.

    Args:
        est: Estimated FRED vintage lines.
        cutoff: Decision timestamp in POSIX seconds.

    Returns:
        Mapping from observation ISO date to ``(known_ts, value)``.
    """
    by_obs: dict[str, tuple[float, float]] = {}
    for line in est:
        known = float(line["values"].get(KNOWN, 0.0))
        if known <= cutoff:
            obs = line["time"]
            prev = by_obs.get(obs)
            if prev is None or known >= prev[0]:
                by_obs[obs] = (known, float(line["values"]["value"]))
    return by_obs


def _dollar_history(
    raw_lines: list[dict[str, Any]],
    starts: list[str],
) -> tuple[list[float | None], dict[str, Any]]:  # pragma: no cover (local store)
    """Compute the 63-value DTWEXBGS return visible at each decision time under #2321.

    Args:
        raw_lines: Stored FRED DTWEXBGS records.
        starts: ISO times of each quarterly decision.

    Returns:
        Tuple of (per-decision 63-value returns, 2018Q4 vintage detail).
    """
    est = vintages.estimate(raw_lines)
    all_by_obs: dict[str, tuple[float, float]] = {}
    for line in est:
        obs, known = line["time"], float(line["values"].get(KNOWN, 0.0))
        prev = all_by_obs.get(obs)
        if prev is None or known < prev[0]:
            all_by_obs[obs] = (known, float(line["values"]["value"]))
    out: list[float | None] = []
    detail: dict[str, Any] = {}
    for at_iso in starts:
        by_obs = _visible_at(est, datetime.fromisoformat(at_iso).timestamp())
        ret = fm.window_return([by_obs[o][1] for o in sorted(by_obs)], WINDOW)
        out.append(ret)
        if at_iso.startswith("2018-10"):
            detail = fm.vintage_detail(at_iso, by_obs, all_by_obs, WINDOW, ret)
    return out, detail


def lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the unit and market as of the recorded run and verify exact replication.

    Args:
        recorded: Parsed ``backtests/crypto-dollar-falling.json``.

    Returns:
        The :class:`Lab`.
    """
    registry = units.load()
    unit = registry.strategies[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(STORE), [unit])
    at = datetime.fromisoformat(recorded["run"])
    m = strategy_market(registry, data, unit, at, settings)
    policy = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    seen, listed = {}, {}

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """Record the rule's targets and listed coins at each quarterly decision.

        Args:
            now: Decision timestamp.
            drifted: Drifted portfolio weights at ``now``.

        Returns:
            The strategy's target weights.
        """
        targets = policy(now, drifted)
        seen[now.isoformat()] = dict(targets)
        listed[now.isoformat()] = [t for t in unit.tickers if now in m.closes.get(t, {})]
        return targets

    # Check that both the rule and benchmark match the recorded backtest on every day.
    rule = simulate(m, spy, settings.venue, settings.capital, unit.horizon)
    if (
        w := max(abs(a - b[1]) for a, b in zip(rule.returns, recorded["series"], strict=True))
    ) > TOLERANCE:
        raise SystemExit(f"the rule's run differs from the recorded backtest by {w:.2e}")
    bench = named_runs(registry, data, unit, m, at, settings)[0]
    if (
        wb := max(abs(a - b[2]) for a, b in zip(bench.returns, recorded["series"], strict=True))
    ) > TOLERANCE:
        raise SystemExit(f"the benchmark differs from the recorded backtest by {wb:.2e}")
    plan = fm.plan_of(seen, listed)
    dollar_rets, detail = _dollar_history(data[Source("fred", "DTWEXBGS")], [r["at"] for r in plan])
    return Lab(unit, settings, m, rule, bench, plan, dollar_rets, detail)


def all_runs(lab_: Lab) -> tuple[dict[str, Run], float, float]:  # pragma: no cover (harness)
    """Run the rule, controls, comparators, benchmarks, and gross twins.

    Args:
        lab_: The lab.

    Returns:
        Tuple of ``(runs_by_name, control_size, vol_control_size)``.
    """
    n, rose, tickers = len(lab_.plan), lab_.rose, list(lab_.unit.tickers)
    own = [row["size"] for row in lab_.plan]
    full = lab_.sized([1.0] * n)
    exp_size = exposure(lab_.rule)
    vol_size = fm.vol_matched_size(list(lab_.rule.returns), list(full.returns))
    labels = [mm.quarter_starts([row["at"]])[0][0] for row in lab_.plan]
    # Build exposure-matched, volatility-matched, and pre-#2321 comparators on the same book.
    rose_pre = fm.flip_quarters(rose, labels, {"2018Q4": False})
    runs = {
        "rule": lab_.rule,
        "control": lab_.sized([exp_size] * n),
        "vol-control": lab_.sized([vol_size] * n),
        "full": full,
        "benchmark": lab_.benchmark,
        "half": lab_.sized(dm.gate_sizes(rose, 0.5)),
        "inverted": lab_.sized([1.0 if r else 0.0 for r in rose]),
        "pre-2321": lab_.sized(dm.gate_sizes(rose_pre, 0.0)),
        "equal-daily": lab_.run(one_over_n(tickers, lab_.m), daily=True),
        "btc": lab_.run(buy_and_hold(["BTC-USD"], lab_.m), daily=True),
        "rule-gross": lab_.sized(own, gross=True),
        "control-gross": lab_.sized([exp_size] * n, gross=True),
        "vol-control-gross": lab_.sized([vol_size] * n, gross=True),
        "full-gross": lab_.sized([1.0] * n, gross=True),
    }
    again = lab_.sized(own)
    if (
        w := max(abs(a - b) for a, b in zip(again.returns, lab_.rule.returns, strict=True))
    ) > TOLERANCE:
        raise SystemExit(f"the rule's book at its own sizes differs from the rule by {w:.2e}")
    for name, run in runs.items():
        if run.times != lab_.rule.times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs, exp_size, vol_size


def run_lines(
    runs: dict[str, Run], bills: list[float], exp_size: float, vol_size: float
) -> list[dict[str, Any]]:
    """Each run's metrics over the whole span and both halves.

    Args:
        runs: Runs by name.
        bills: Daily bill returns.
        exp_size: Target quarterly size of the exposure-matched control.
        vol_size: Target quarterly size of the volatility-matched control.

    Returns:
        Result lines for every run and span.
    """
    times = runs["rule"].times
    sizes = {"control": exp_size, "vol-control": vol_size}
    out = [
        fm.risk_line(
            k,
            list(runs[k].returns),
            bills,
            span="all",
            exposure=exposure(runs[k]),
            time_in_market=fm.time_in_market(runs[k].held),
            target_size=sizes.get(k),
        )
        for k in NAMES
    ]
    # Report both the full span and the descriptive 2015-2019 and 2020-2026 halves.
    for label, start, end in PERIODS:
        idx = [i for i, t in enumerate(times) if start <= t[:10] <= end]
        for name in NAMES:
            r = list(runs[name].returns)
            out.append(fm.risk_line(name, [r[i] for i in idx], [bills[i] for i in idx], span=label))
    return out


def tax_lines(runs: dict[str, Run], bills: list[float], settings: Settings) -> list[dict[str, Any]]:
    """UK after-tax metrics for each key run and gaps versus the benchmark.

    Args:
        runs: Runs by name.
        bills: Daily bill returns.
        settings: Harness settings (``regime="uk"``).

    Returns:
        One ``tax`` line per comparator in :data:`TAX_NAMES`.
    """
    bench_at = _after_tax(runs["benchmark"], settings, runs["benchmark"].short)
    bench_lo = fm.lo_sharpe(bench_at, bills)
    out = []
    for name in TAX_NAMES:
        run = runs[name]
        shares, after = _tax_shares(run, settings), _after_tax(run, settings, run.short)
        got, lo = cm.risk(after, bills, dd_se=False), fm.lo_sharpe(after, bills)
        out.append({
            "experiment": "tax", "name": name, "regime": settings.regime,
            "tax_drag_sum": math.fsum(shares), "tax_days": sum(s > 0 for s in shares),
            "total": got["total"], "a_year": got["a_year"], "volatility": got["volatility"],
            "max_dd": got["max_dd"], **lo,
            "daily_sharpe_gap_vs_benchmark": lo["daily_sharpe"] - bench_lo["daily_sharpe"],
            "iid_sharpe_gap_vs_benchmark": lo["iid_sharpe"] - bench_lo["iid_sharpe"],
            "mean_daily_excess_vs_benchmark": statistics.fmean(
                a - b for a, b in zip(after, bench_at, strict=True)),
        })  # fmt: skip
    return out


def quarter_lines(lab_: Lab, runs: dict[str, Run]) -> list[dict[str, Any]]:
    """Quarter-by-quarter returns and split tests between dollar-fell and dollar-rose states.

    Args:
        lab_: The lab.
        runs: Runs by name.

    Returns:
        Split summary lines plus 45 per-quarter lines.
    """
    times = [t.isoformat() for t in lab_.m.times]
    spans = dm.segments(times, [row["at"] for row in lab_.plan])
    tracked = ("rule", "control", "vol-control", "full", "benchmark", "half", "btc")
    by_run = {k: dm.period_returns(list(runs[k].returns), spans) for k in tracked}
    rose, full = lab_.rose, by_run["full"]
    labels = [mm.quarter_starts([row["at"]])[0][0] for row in lab_.plan]
    rose_pre = fm.flip_quarters(rose, labels, {"2018Q4": False})
    out = [
        fm.split_line("all", full, rose, DRAWS, SEED, labels),
        fm.split_line("all-pre-2321", full, rose_pre, DRAWS, SEED, labels),
    ]
    # Report both the full span and the descriptive 2015-2019 and 2020-2026 halves.
    for label, start, end in PERIODS:
        keep = [i for i, row in enumerate(lab_.plan) if start <= row["at"][:10] <= end]
        out.append(
            fm.split_line(label, [full[i] for i in keep], [rose[i] for i in keep], DRAWS, SEED)
        )
    for i, (row, (a, b)) in enumerate(zip(lab_.plan, spans, strict=True)):
        out.append({
            "experiment": "quarter", "quarter": labels[i], "start": row["at"][:10],
            "days": b - a, "rose": rose[i], "size": row["size"],
            "dtwexbgs_return": lab_.dollar_returns[i], "coins": sorted(row["full"]),
            "returns": {k: v[i] for k, v in by_run.items()},
        })  # fmt: skip
    return out


def gap_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Wealth attributions and paired circular block-bootstrap Sharpe gaps.

    Args:
        runs: Runs by name.
        bills: Daily bill returns.

    Returns:
        Two ``attribution`` lines and one ``bootstrap`` line per comparator.
    """
    chains = (("benchmark", CHAIN_BENCH), ("btc", CHAIN_BTC))
    return fm.gap_lines(runs, bills, chains, COMPARATORS, BLOCK, REPLICATES, SEED)


def placebo_line(lab_: Lab, runs: dict[str, Run], bills: list[float]) -> dict[str, Any]:
    """Random and circular-shifted binary gates with the exact same count of bill quarters.

    Args:
        lab_: The lab.
        runs: Runs by name.
        bills: Daily bill returns.

    Returns:
        The ``placebo`` line for both the observed gate and the pre-#2321 gate.
    """
    control = list(runs["control"].returns)
    rule_sr = cm.risk(list(runs["rule"].returns), bills, dd_se=False)["excess_sharpe"]
    pre_sr = cm.risk(list(runs["pre-2321"].returns), bills, dd_se=False)["excess_sharpe"]
    rule_gap = mm.log_gap(list(runs["rule"].returns), control)
    bar = Progress("random binary gates", DRAWS)  # (#1120)
    sharpes, gaps = [], []
    for order in dm.shuffles(lab_.rose, DRAWS, SEED + 1):
        run = lab_.sized(dm.gate_sizes(order, 0.0))
        sharpes.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
        gaps.append(mm.log_gap(list(run.returns), control))
        bar.step()
    shifted = [
        cm.risk(list(lab_.sized(dm.gate_sizes(o, 0.0)).returns), bills, dd_se=False)[
            "excess_sharpe"
        ]
        for o in dm.rolled(lab_.rose)
    ]
    return {
        "experiment": "placebo", "draws": DRAWS, "seed": SEED + 1, "sharpe": rule_sr,
        "pre_2321_sharpe": pre_sr, "log_gap": rule_gap,
        "sharpes": dm.rank_share(rule_sr, sharpes),
        "pre_2321_sharpes": dm.rank_share(pre_sr, sharpes),
        "gaps": dm.rank_share(rule_gap, gaps),
        "shifted": dm.rank_share(rule_sr, shifted),
        "pre_2321_shifted": dm.rank_share(pre_sr, shifted),
        "shifted_values": [round(s, 5) for s in shifted],
        "values": [[round(s, 5), round(g, 5)] for s, g in zip(sharpes, gaps, strict=True)],
    }  # fmt: skip


def size_lines(lab_: Lab, bills: list[float]) -> list[dict[str, Any]]:  # pragma: no cover
    """Diagnostic sweep over off-state size (0.0 to 1.0) against exposure-matched flat books.

    Args:
        lab_: The lab.
        bills: Daily bill returns.

    Returns:
        One ``size`` line per size in :data:`SIZES`.
    """
    out, n = [], len(lab_.plan)
    for low in SIZES:
        gated = lab_.sized(dm.gate_sizes(lab_.rose, low))
        mean = exposure(gated)
        flat = lab_.sized([mean] * n)
        g, f = (
            cm.risk(list(gated.returns), bills, dd_se=False),
            cm.risk(list(flat.returns), bills, dd_se=False),
        )
        glo, flo = fm.lo_sharpe(list(gated.returns), bills), fm.lo_sharpe(list(flat.returns), bills)
        out.append({
            "experiment": "size", "low": low, "exposure": mean, "volatility": g["volatility"],
            "flat_volatility": f["volatility"], "excess_sharpe": g["excess_sharpe"],
            "flat_sharpe": f["excess_sharpe"], "lo_sharpe": glo["lo_sharpe"],
            "flat_lo_sharpe": flo["lo_sharpe"], "a_year": g["a_year"], "flat_a_year": f["a_year"],
            "max_dd": g["max_dd"], "flat_max_dd": f["max_dd"], "registered": low == 0.0,
            "log_gap": mm.log_gap(list(gated.returns), list(flat.returns)),
        })  # fmt: skip
    return out


def summary_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Cost shares, weekly curves, and required paper-trading durations.

    Args:
        runs: Runs by name.
        bills: Daily bill returns.

    Returns:
        ``costs``, ``curves``, and ``paper_trade`` lines.
    """
    return fm.summary_lines(runs, bills, NAMES)


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write ``papers/crypto-dollar-falling/results.jsonl``."""
    recorded = json.loads(RECORD.read_text())
    print("running rule and checking against recorded backtest", file=sys.stderr, flush=True)
    lab_ = lab(recorded)
    print("running controls, benchmarks, tax and gross comparators", file=sys.stderr, flush=True)
    runs, exp_size, vol_size = all_runs(lab_)
    bills = list(runs["rule"].bills)
    lines = [
        fm.record_line(recorded), *fm.family_lines(ROOT / "backtests"), lab_.vintage_2018q4,
        *run_lines(runs, bills, exp_size, vol_size), *tax_lines(runs, bills, lab_.settings),
        *quarter_lines(lab_, runs), *gap_lines(runs, bills), *size_lines(lab_, bills),
        *summary_lines(runs, bills), placebo_line(lab_, runs, bills),
    ]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
