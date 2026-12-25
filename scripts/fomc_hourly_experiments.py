"""Run the experiments of the paper on ``pre-fomc-drift-hourly`` (#2054).

Reads hourly SPY bars and FOMC dates from the local store.
Replicates ``backtests/pre-fomc-drift-hourly.json`` across all 47,348 bars.
Writes every result to ``papers/pre-fomc-drift-hourly/results.jsonl``:

    uv run python scripts/backtest.py pre-fomc-drift-hourly
    uv run python scripts/fomc_hourly_experiments.py
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import fomc_hourly_model as hm  # noqa: E402
from cryptovol_experiments import check_speed, exposure, free, own_fees_off, unspread  # noqa: E402
from lending_experiments import Policy, years_per  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import cash  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold  # noqa: E402
from open_familyoffice.evaluation.harness import (  # noqa: E402
    Market,
    Run,
    Settings,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "pre-fomc-drift-hourly"
FAMILY = ("pre-fomc-drift", "pre-fomc-drift-levered", "fomc-cycle-even-weeks",
          "pre-fomc-drift-overlay")  # fmt: skip
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
NY = ZoneInfo("America/New_York")
TOLERANCE = 1e-6  # recorded series keeps 7 decimal places
INTERIOR_TOL = 1e-9  # interior held bars must match raw SPY close+dividend returns
REPS = 10_000
SEED = 0
SPLIT = "2011-03-31"
DECIMAL_DATE = "2001-04-09"  # SPY quoted 1 bp spread begins after decimalisation
NEIGHBOURS = (-1, 1)
EXTREMES = 6  # largest and worst windows recorded for the appendix
SPANS = (
    ("2000-2005", "2000-01-01", "2005-12-31"), ("2006-2011", "2006-01-01", SPLIT),
    ("2000-2007", "2000-01-01", "2007-12-31"), ("2008-2010", "2008-01-01", "2010-12-31"),
    ("2000-2011", "2000-01-01", SPLIT), ("2011-2015", "2011-04-01", "2015-12-31"),
    ("2016-2020", "2016-01-01", "2020-12-31"), ("2021-2026", "2021-01-01", "2026-12-31"),
    ("2016-2026", "2016-01-01", "2026-12-31"), ("2011-2026", "2011-04-01", "2026-12-31"),
    ("2000-2026", "2000-01-01", "2026-12-31"),
)  # fmt: skip
PART_SPANS = (SPANS[4], SPANS[9], SPANS[8], SPANS[10])
PLACEBO_SPANS = (SPANS[10], SPANS[4], SPANS[9])
PAPER_SPANS = (SPANS[10], SPANS[4], SPANS[9], SPANS[7])


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """Registered hourly unit, its market cut to the recorded end, and its policy.

    Attributes:
        unit: The strategy definition.
        settings: Venue and tax settings of the recorded backtest.
        m: Market cut at ``recorded["end"] + 1h`` so all 47,348 bars match.
        policy: Strategy policy from the harness.
    """

    unit: units.Strategy
    settings: Settings
    m: Market
    policy: Policy

    def run(self, pol: Policy, *, gross: bool = False, horizon: str | None = "unit") -> Run:
        """Simulate a policy on the hourly market.

        Args:
            pol: Policy to simulate.
            gross: Strip spreads and fees when True.
            horizon: ``"unit"`` for the strategy's hourly horizon, or None for every bar.

        Returns:
            The simulated run.
        """
        model = free(self.settings.venue) if gross else self.settings.venue
        m = own_fees_off(unspread(self.m)) if gross else self.m
        when = self.unit.horizon if horizon == "unit" else horizon
        return simulate(m, pol, model, self.settings.capital, when)


def lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the hourly unit and cut its market at the recorded end timestamp.

    Args:
        recorded: Recorded backtest JSON.

    Returns:
        The lab ready for replication.
    """
    registry = units.load()
    unit = registry.strategies[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(CACHE / UNIT), [unit])
    cutoff = datetime.fromisoformat(recorded["end"]) + timedelta(hours=1)
    m = strategy_market(registry, data, unit, cutoff, settings)
    pol = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    return Lab(unit, settings, m, pol)


def spy_bar_returns(m: Market, times: Sequence[str]) -> list[float]:
    """Gross hourly SPY total returns aligned with ``times``.

    Args:
        m: Hourly market holding SPY closes and dividends.
        times: ISO 8601 bar end timestamps from a simulated run.

    Returns:
        One gross total return per bar in ``times``.
    """
    closes, divs = m.closes["SPY"], m.dividends["SPY"]
    ts = [datetime.fromisoformat(t) for t in times]
    first = m.times.index(ts[0])
    prev = m.times[first - 1 : first - 1 + len(ts)]
    return [(closes[t] + divs.get(t, 0.0)) / closes[p] - 1.0 for p, t in zip(prev, ts, strict=True)]


def all_runs(
    lab_: Lab, recorded: dict[str, Any]
) -> tuple[dict[str, Run], list[float]]:  # pragma: no cover
    """Run rule net, rule gross, and SPY hold, verifying exact replication.

    Args:
        lab_: The loaded hourly lab.
        recorded: Recorded backtest JSON that ``rule-net`` must match.

    Returns:
        Mapping of run names to runs, and raw hourly SPY total returns.

    Raises:
        SystemExit: Replication fails against ``recorded`` or raw SPY bars.
    """
    runs: dict[str, Run] = {}
    for name, pol, gross, horizon in (
        ("rule-net", lab_.policy, False, "unit"),
        ("rule-gross", lab_.policy, True, "unit"),
        ("hold", buy_and_hold(["SPY"], lab_.m), False, None),
    ):
        print(f"running {name}", file=sys.stderr, flush=True)
        runs[name] = lab_.run(pol, gross=gross, horizon=horizon)
    # Match both the 7-decimal recorded series and raw SPY close+dividend returns on interior bars.
    net = runs["rule-net"]
    worst = max(abs(a - b[1]) for a, b in zip(net.returns, recorded["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"rule-net differs from recorded backtest by {worst:.2e}")
    spy_r = spy_bar_returns(lab_.m, net.times)
    in_spy = [h.get("SPY", 0.0) > 0 for h in net.held]
    interior = [
        abs(net.returns[i] - spy_r[i]) for i in range(1, len(in_spy)) if in_spy[i] and in_spy[i - 1]
    ]
    if max(interior) > INTERIOR_TOL:
        raise SystemExit(f"interior held bars differ from SPY by {max(interior):.2e}")
    return runs, spy_r


def run_lines(runs: dict[str, Run], ann: float) -> list[dict[str, Any]]:
    """Summary risk metrics for rule-net, rule-gross, SPY hold, and bills.

    Args:
        runs: Simulated runs from :func:`all_runs`.
        ann: Hourly periods per calendar year.

    Returns:
        One result line per series.
    """
    net = runs["rule-net"]
    times, bills = net.times, list(net.bills)
    out = []
    for name in ("rule-net", "rule-gross", "hold"):
        print(f"measuring {name}", file=sys.stderr, flush=True)
        run, ex = runs[name], exposure(runs[name])
        out.append({"experiment": "run", "name": name, "start": times[0][:10],
                    "end": times[-1][:10], **cm.risk(run.returns, bills, dd_se=False, ann=ann),
                    "mean_gross": sum(ex) / len(ex), "turnover": run.turnover})  # fmt: skip
    bill_tot = math.prod(1.0 + b for b in bills) - 1.0
    out.append({"experiment": "run", "name": "bills", "start": times[0][:10],
                "end": times[-1][:10], "periods": len(bills), "total": bill_tot,
                "a_year": (1.0 + bill_tot) ** (ann / len(bills)) - 1.0,
                "volatility": statistics.stdev(bills) * math.sqrt(ann)})  # fmt: skip
    return out


def record_line(recorded: dict[str, Any], family: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Recorded backtest verdict, checks, factor loadings, and 5-trial family summary.

    Args:
        recorded: Recorded backtest for ``pre-fomc-drift-hourly``.
        family: Recorded backtests for the four earlier trials in ``pre-fomc-drift``.

    Returns:
        One result line combining record metadata, checks, factors, and family verdicts.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    return {
        "experiment": "record", "verdict": recorded["verdict"], "dsr": recorded["metrics"]["dsr"],
        "trials": 1 + len(family), "run": recorded["run"][:10], "periods": recorded["periods"],
        "fingerprint": recorded["fingerprint"], "out_of_sample": recorded["out of sample"],
        "net": recorded["strategy, net"], "benchmark": recorded["buy and hold"],
        "metrics": recorded["metrics"], "factors": recorded["factors"],
        "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
        "bad_ticks": len(recorded["checks"]) - len(checks),
        "family": [{"unit": k, "verdict": v["verdict"], "dsr": v["metrics"]["dsr"],
                    "net": v["strategy, net"]} for k, v in family.items()],
    }  # fmt: skip


def window_lines(runs: dict[str, Run], ny_times: Sequence[datetime]) -> list[dict[str, Any]]:
    """Per-span and per-window net and gross excess returns across the 215 held windows.

    Args:
        runs: Simulated runs from :func:`all_runs`.
        ny_times: New York timestamps aligned with ``rule-net``.

    Returns:
        One ``span`` line per span in :data:`SPANS`, plus one ``window_days`` line.
    """
    net, gross = runs["rule-net"], runs["rule-gross"]
    wins = hm.windows_from_mask([h.get("SPY", 0.0) > 0 for h in net.held])
    rows = [
        [
            ny_times[b - 1].strftime("%Y-%m-%d"),
            b - a,
            round(hm.window_excess(gross.returns, net.bills, a, b, include_exit=False), 6),
            round(hm.window_excess(net.returns, net.bills, a, b, include_exit=True), 6),
        ]
        for a, b in wins
    ]
    out: list[dict[str, Any]] = [
        {"experiment": "span", "window": label, "start": start, "end": end,
         "gross": hm.series_stats([r[2] for r in rows if start <= r[0] <= end]),
         "net": hm.series_stats([r[3] for r in rows if start <= r[0] <= end])}
        for label, start, end in SPANS
    ]  # fmt: skip
    by_net = sorted(rows, key=lambda r: r[3])
    out.append({"experiment": "window_days", "count": len(rows),
                "full_windows": sum(1 for r in rows if r[1] == 5),
                "short_windows": [r for r in rows if r[1] != 5], "rows": rows,
                "largest": list(reversed(by_net[-EXTREMES:])),
                "worst": by_net[:EXTREMES]})  # fmt: skip
    return out


def _post_bars(
    spy_r: Sequence[float], bills: Sequence[float], ny_times: Sequence[datetime], b: int
) -> dict[str, float]:
    """Post-statement bar excess returns (13:30, 14:30, 15:30) on statement day.

    Args:
        spy_r: Raw hourly SPY total returns.
        bills: Hourly bill returns.
        ny_times: New York timestamps aligned with ``spy_r``.
        b: First bar index after the held window.

    Returns:
        Combined ``post`` excess and individual ``bar_HHMM`` excesses on statement day.
    """
    day = ny_times[b - 1].date()
    idxs = [k for k in range(b, min(b + 3, len(spy_r))) if ny_times[k].date() == day]
    out: dict[str, float] = {}
    if idxs:
        out["post"] = hm.window_excess(spy_r, bills, idxs[0], idxs[-1] + 1, include_exit=False)
    for k in idxs:
        out[f"bar_{ny_times[k].strftime('%H%M')}"] = spy_r[k] - bills[k]
    return out


def part_lines(
    runs: dict[str, Run], spy_r: Sequence[float], ny_times: Sequence[datetime]
) -> list[dict[str, Any]]:
    """Decomposition of full 5-bar windows into eve, overnight+open, morning, and post-statement.

    Args:
        runs: Simulated runs from :func:`all_runs`.
        spy_r: Raw hourly SPY total returns.
        ny_times: New York timestamps aligned with ``rule-net``.

    Returns:
        One ``parts`` line for each span in :data:`PART_SPANS`.
    """
    net = runs["rule-net"]
    bills = list(net.bills)
    # Keep only complete 5-bar windows so eve, overnight+open, and morning align across meetings.
    wins = [
        (a, b)
        for a, b in hm.windows_from_mask([h.get("SPY", 0.0) > 0 for h in net.held])
        if b - a == 5
    ]
    out: list[dict[str, Any]] = []
    for label, start, end in PART_SPANS:
        cut = [(a, b) for a, b in wins if start <= ny_times[b - 1].strftime("%Y-%m-%d") <= end]
        post = [_post_bars(spy_r, bills, ny_times, b) for _, b in cut]
        morn = [hm.window_excess(spy_r, bills, a + 2, b, include_exit=False) for a, b in cut]
        out.append({"experiment": "parts", "window": label, "count": len(cut),
                    "eve": hm.series_stats([spy_r[a] - bills[a] for a, _ in cut]),
                    "night": hm.series_stats([spy_r[a + 1] - bills[a + 1] for a, _ in cut]),
                    "morning": hm.series_stats(morn),
                    **{k: hm.series_stats([p[k] for p in post if k in p])
                       for k in ("post", "bar_1330", "bar_1430", "bar_1530")}})  # fmt: skip
    return out


def _one_placebo(label: str, sub: list[dict[str, Any]], fomc_dates: set[str]) -> dict[str, Any]:
    """Build one span's random, shifted-calendar, and neighbour placebo summary.

    Args:
        label: Span name.
        sub: Complete 5-bar candidate windows inside the span.
        fomc_dates: Scheduled FOMC statement dates.

    Returns:
        One ``placebo`` result dict for the span.
    """
    print(f"running placebo for {label}", file=sys.stderr, flush=True)
    fomc_idx = [i for i, c in enumerate(sub) if c["date"] in fomc_dates]
    fomc_set = set(fomc_idx)
    fomc_vals = [sub[i]["excess"] for i in fomc_idx]
    other = [c for i, c in enumerate(sub) if i not in fomc_set]
    other_vals = [c["excess"] for c in other]
    obs = statistics.fmean(fomc_vals)
    drawn = hm.random_placebo(other_vals, len(fomc_vals), reps=REPS, seed=SEED)
    # Shift circularly excluding +/-1 trading day so adjacent days are reported separately.
    shifts = [k for k in range(1, len(sub)) if k not in (1, len(sub) - 1)]
    all_ex = [c["excess"] for c in sub]
    shifted = hm.shift_placebo(all_ex, fomc_idx, shifts=shifts)
    near = {str(k): hm.shift_placebo(all_ex, fomc_idx, shifts=[k % len(sub)])[0]
            for k in NEIGHBOURS}  # fmt: skip
    parts_mean = {p: statistics.fmean(c[p] for c in other) for p in ("eve", "night", "morning")}
    line: dict[str, Any] = {
        "experiment": "placebo", "window": label, "fomc_count": len(fomc_vals),
        "other_count": len(other_vals), "fomc_mean": obs,
        "other_mean": statistics.fmean(other_vals), "other_parts": parts_mean,
        "random": hm.null_summary(obs, drawn), "shift": hm.null_summary(obs, shifted),
        "neighbours": near, "seed": SEED,
    }  # fmt: skip
    if label in ("2000-2026", "2011-2026"):
        line["values"] = [round(x * 1e4, 2) for x in drawn]
    return line


def placebo_lines(
    runs: dict[str, Run], spy_r: Sequence[float], ny_times: Sequence[datetime]
) -> list[dict[str, Any]]:
    """Overnight-controlled placebo tests against non-FOMC 5-bar windows.

    Args:
        runs: Simulated runs from :func:`all_runs`.
        spy_r: Raw hourly SPY total returns.
        ny_times: New York timestamps aligned with ``rule-net``.

    Returns:
        Placebo lines for each span in :data:`PLACEBO_SPANS`, plus an overnight-only check
        after March 2011.
    """
    net = runs["rule-net"]
    wins = hm.windows_from_mask([h.get("SPY", 0.0) > 0 for h in net.held])
    fomc_dates = {ny_times[b - 1].strftime("%Y-%m-%d") for _, b in wins}
    cands = hm.candidate_windows(ny_times, spy_r, list(net.bills))
    out = [_one_placebo(lbl, [c for c in cands if s <= c["date"] <= e], fomc_dates)
           for lbl, s, e in PLACEBO_SPANS]  # fmt: skip
    # Test the overnight+open bar alone after March 2011 to separate it from eve and morning drag.
    post = [c for c in cands if c["date"] > SPLIT]
    fomc_n = [c["night"] for c in post if c["date"] in fomc_dates]
    other_n = [c["night"] for c in post if c["date"] not in fomc_dates]
    obs_n = statistics.fmean(fomc_n)
    drawn_n = hm.random_placebo(other_n, len(fomc_n), reps=REPS, seed=SEED)
    out.append({"experiment": "placebo_night", "window": "2011-2026", "fomc_count": len(fomc_n),
                "other_count": len(other_n), "fomc_mean": obs_n,
                "other_mean": statistics.fmean(other_n),
                "random": hm.null_summary(obs_n, drawn_n), "seed": SEED})  # fmt: skip
    return out


def _mean(xs: Sequence[float]) -> float:
    """Mean of ``xs``, or 0.0 when empty.

    Args:
        xs: Numeric values to average.

    Returns:
        Arithmetic mean of ``xs``, or 0.0 if empty.
    """
    return statistics.fmean(xs) if xs else 0.0


def cost_line(runs: dict[str, Run], spy_r: Sequence[float], ann: float) -> dict[str, Any]:
    """Trading costs, per-window round-trip costs by period, and spread breakevens.

    Args:
        runs: Simulated runs from :func:`all_runs`.
        spy_r: Raw hourly SPY total returns.
        ann: Hourly periods per calendar year.

    Returns:
        One ``costs`` result line.
    """
    net, gross = runs["rule-net"], runs["rule-gross"]
    wins = hm.windows_from_mask([h.get("SPY", 0.0) > 0 for h in net.held])
    rt = [
        (
            net.times[b - 1][:10],
            (spy_r[a] - net.returns[a]) + (net.bills[b] - net.returns[b]),
            hm.window_excess(gross.returns, net.bills, a, b, include_exit=False),
        )
        for a, b in wins
        if b < len(net.returns)
    ]
    post_split = [(c, g) for d, c, g in rt if d > SPLIT]
    post_2021 = [(c, g) for d, c, g in rt if d >= "2021-01-01"]
    split_fee = max(0.0, _mean([c for c, _ in post_split]) - 1e-4)
    late_fee = max(0.0, _mean([c for c, _ in post_2021]) - 1e-4)
    return {
        "experiment": "costs", "check_share": check_speed(net), "trades": len(net.trades),
        **cm.cost_share(gross.returns, net.returns, ann=ann),
        "rt_pre_2001": _mean([c for d, c, _ in rt if d < DECIMAL_DATE]),
        "rt_post_2001": _mean([c for d, c, _ in rt if d >= DECIMAL_DATE]),
        "rt_post_2011": _mean([c for c, _ in post_split]),
        "rt_post_2021": _mean([c for c, _ in post_2021]),
        "breakeven_spread_post_2011": hm.breakeven_spread(
            _mean([g for _, g in post_split]), split_fee
        ),
        "breakeven_spread_post_2021": hm.breakeven_spread(
            _mean([g for _, g in post_2021]), late_fee
        ),
    }  # fmt: skip


def paper_trade_line(runs: dict[str, Run], ann: float) -> dict[str, Any]:
    """Fixed paper-trade lengths in years and FOMC windows across spans.

    Args:
        runs: Simulated runs from :func:`all_runs`.
        ann: Hourly periods per calendar year.

    Returns:
        One ``paper_trade`` line with hourly excess Sharpe ratios and fixed lengths.
    """
    net = runs["rule-net"]
    times, rets, bills = net.times, list(net.returns), list(net.bills)
    scale = math.sqrt(ann)
    by_span: dict[str, Any] = {}
    for label, start, end in PAPER_SPANS:
        idx = [i for i, t in enumerate(times) if start <= t[:10] <= end]
        sr = cash.excess_sharpe([rets[i] for i in idx], [bills[i] for i in idx]).value * scale
        by_span[label] = {"sharpe": sr, **hm.paper_trade_length(sr)}
    return {"experiment": "paper_trade", "ann": ann, "spans": by_span}


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write ``papers/pre-fomc-drift-hourly/results.jsonl``."""
    recorded = json.loads(RECORD.read_text())
    family = {k: json.loads((ROOT / "backtests" / f"{k}.json").read_text()) for k in FAMILY}
    lab_ = lab(recorded)
    runs, spy_r = all_runs(lab_, recorded)
    ann = years_per(list(runs["rule-net"].times))
    ny_times = [datetime.fromisoformat(t).astimezone(NY) for t in runs["rule-net"].times]
    lines = [
        *run_lines(runs, ann),
        record_line(recorded, family),
        cost_line(runs, spy_r, ann),
        *window_lines(runs, ny_times),
        *part_lines(runs, spy_r, ny_times),
        *placebo_lines(runs, spy_r, ny_times),
        paper_trade_line(runs, ann),
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
