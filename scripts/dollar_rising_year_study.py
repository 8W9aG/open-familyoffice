"""Run the experiments of the paper on ``crypto-dollar-rising-year`` (#2962).

Each run uses the harness's own market, simulation and costs, on the closes of the shared
local store that ``scripts/backtest.py`` reads. The rule's net run must match the recorded
backtest (``backtests/crypto-dollar-rising-year.json``) on each day, or the study stops.
The other runs hold the rule's own quarterly BTC+ETH book at other sizes or gates, so only
the sizing or gate differs. No run is recorded, so the study adds no trial to the family.
The results go to ``papers/crypto-dollar-rising-year/results.jsonl``:

    uv run python scripts/dollar_rising_year_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import dollar_half_model as dm  # noqa: E402
import dollar_rising_half_study as dh  # noqa: E402
import dollar_year_model as ym  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.benchmarks import buy_and_hold, one_over_n  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import (  # noqa: E402
    Market,
    Run,
    Settings,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.pullcache import CACHE  # noqa: E402
from open_familyoffice.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "crypto-dollar-rising-year"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = CACHE / "shared"  # the shared local store holding both coins and the dollar index
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
PERIODS = (("2015-2019", "2015-01-01", "2019-12-31"), ("2020-2026", "2020-01-01", "2026-12-31"))
BLOCK = 30  # bootstrap block length, in days
REPLICATES = 5000  # bootstrap replicates
DRAWS = 2000  # placebo random gates and permutation orders
SEED = 0  # seed for bootstrap and permutation; placebo uses SEED + 1
WINDOWS = (63, 126, 189, 252, 378, 504)  # diagnostic slower windows paired with 63d (not trials)
FAMILY = ym.FAMILY
CHAIN = ("rule", "control", "full", "btc")
NAMES = (
    "rule",
    "control",
    "full",
    "parent",
    "half",
    "year-only",
    "inverted",
    "equal-daily",
    "btc",
)


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """The unit, its market, its recorded run and each quarter's dollar states.

    Attributes:
        unit: The registered ``crypto-dollar-rising-year`` strategy.
        registry: The loaded strategy registry.
        data: The point-in-time series records from the local store.
        settings: The venue and tax regime of the recorded run.
        m: The market, with spreads and fees.
        rule: The rule's net run.
        plan: Each quarter's full-size book and dollar state (:func:`ym.build_plan`).
    """

    unit: units.Strategy
    registry: units.Registry
    data: dict[Any, Any]
    settings: Settings
    m: Market
    rule: Run
    plan: list[dict[str, Any]]

    @property
    def both_rose(self) -> list[bool]:
        """For each decision, True when the dollar rose over both 63 and 252 daily values."""
        return [row["both_rose"] for row in self.plan]

    def run(self, policy: dm.Policy, *, daily: bool = False, gross: bool = False) -> Run:
        """Simulate a policy on the unit's capital.

        Args:
            policy: The policy.
            daily: True to act each day rather than each quarter.
            gross: True to strip spreads and fees.

        Returns:
            The simulated run.
        """
        venue = self.settings.venue
        market, model = (dh.bare(self.m), dh.free(venue)) if gross else (self.m, venue)
        horizon = None if daily else self.unit.horizon
        return simulate(market, policy, model, self.settings.capital, horizon)

    def sized(self, sizes: list[float], *, gross: bool = False) -> Run:
        """Simulate the rule's own quarterly book at the given per-quarter sizes.

        Args:
            sizes: One size for each decision.
            gross: True to strip spreads and fees.

        Returns:
            The simulated run.
        """
        return self.run(dm.fixed(dm.sized(self.plan, sizes)), gross=gross)


def _capture(
    registry: units.Registry,
    unit: units.Strategy,
    data: dict[Any, Any],
    m: Market,
    settings: Settings,
) -> tuple[dict[str, dict[str, float]], Run]:  # pragma: no cover (harness)
    """Simulate a unit on ``m`` and record its target weights at each decision.

    Args:
        registry: The strategy registry.
        unit: The strategy to simulate.
        data: The loaded records.
        m: The shared market.
        settings: Evaluation settings.

    Returns:
        ``(targets_by_iso_time, run)``.
    """
    policy = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    seen: dict[str, dict[str, float]] = {}

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """Record target weights at ``now``."""
        targets = policy(now, drifted)
        seen[now.isoformat()] = dict(targets)
        return targets

    run = simulate(m, spy, settings.venue, settings.capital, unit.horizon)
    return seen, run


def lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the unit and market as of its recorded run and verify exact replication.

    Args:
        recorded: The recorded backtest JSON.

    Returns:
        The initialized :class:`Lab`.

    Raises:
        SystemExit: The replicated net run differs from the record beyond :data:`TOLERANCE`.
    """
    registry = units.load()
    unit = registry.strategies[UNIT]
    parent = registry.strategies["crypto-dollar-falling"]
    half = registry.strategies["crypto-dollar-rising-half"]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(STORE), [unit, parent, half])
    at = datetime.fromisoformat(recorded["run"])
    m = strategy_market(registry, data, unit, at, settings)
    seen_rule, rule = _capture(registry, unit, data, m, settings)
    worst = max(abs(a - b[1]) for a, b in zip(rule.returns, recorded["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's run differs from the recorded backtest by {worst:.2e}")
    seen_parent, _ = _capture(registry, parent, data, m, settings)
    seen_half, _ = _capture(registry, half, data, m, settings)
    year_when = unit.rule["when"]["or"]["of"][1]
    year_only = replace(unit, rule={**unit.rule, "when": year_when})
    seen_year, _ = _capture(registry, year_only, data, m, settings)
    plan = ym.build_plan(seen_half, seen_rule, seen_parent, seen_year)
    return Lab(unit, registry, data, settings, m, rule, plan)


def all_runs(lab_: Lab) -> dict[str, Run]:  # pragma: no cover (harness)
    """Run the rule, exposure-matched control, family peers, diagnostics and benchmarks.

    Args:
        lab_: The initialized lab.

    Returns:
        Each simulated run keyed by name, plus gross runs for cost-share measurement.

    Raises:
        SystemExit: The resized book disagrees with the rule, or any run's days differ.
    """
    n = len(lab_.plan)
    size = dh.exposure(lab_.rule)
    own = [row["size"] for row in lab_.plan]
    parent_sizes = ym.binary_sizes([not r["q_fell"] for r in lab_.plan])
    half_sizes = [1.0 if r["q_fell"] else 0.5 for r in lab_.plan]
    year_only_sizes = ym.binary_sizes([not r["y_fell"] for r in lab_.plan])
    inverted_sizes = ym.binary_sizes([not r["both_rose"] for r in lab_.plan])
    tickers = list(lab_.unit.tickers)
    runs = {
        "rule": lab_.rule,
        "control": lab_.sized([size] * n),
        "full": lab_.sized([1.0] * n),
        "parent": lab_.sized(parent_sizes),
        "half": lab_.sized(half_sizes),
        "year-only": lab_.sized(year_only_sizes),
        "inverted": lab_.sized(inverted_sizes),
        "equal-daily": lab_.run(one_over_n(tickers, lab_.m), daily=True),
        "btc": lab_.run(buy_and_hold(["BTC-USD"], lab_.m), daily=True),
        "rule-gross": lab_.sized(own, gross=True),
        "control-gross": lab_.sized([size] * n, gross=True),
        "full-gross": lab_.sized([1.0] * n, gross=True),
        "parent-gross": lab_.sized(parent_sizes, gross=True),
    }
    again = lab_.sized(own)
    worst = max(abs(a - b) for a, b in zip(again.returns, lab_.rule.returns, strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's book at its own sizes differs from the rule by {worst:.2e}")
    for name, run in runs.items():
        if run.times != lab_.rule.times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def family_lines(root: Path = ROOT) -> list[dict[str, Any]]:
    """Summary of each member of the ``crypto-dollar-falling`` family from its record."""
    return ym.family_lines(root)


def record_line(recorded: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, checks, metrics, in-market stats and factor fits.

    Args:
        recorded: The recorded backtest JSON.

    Returns:
        One ``record`` line. Bad-tick warnings are counted rather than listed.
    """
    line = dh.record_line(recorded)
    met = recorded["metrics"]
    line["metrics"]["exposure null p-value"] = met["exposure null p-value"]
    line["metrics"]["exposure null percentile"] = met["exposure null percentile"]
    line["metrics"]["in-market periods"] = met["in-market periods"]
    line["metrics"]["in-market return"] = met["in-market return"]
    line["metrics"]["in-market psr"] = met["in-market psr"]
    line["in_market"] = recorded.get("in_market", {})
    return line


def run_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Risk metrics for every run over the full span and each half of the record.

    Args:
        runs: Simulated runs (:func:`all_runs`).
        bills: Daily bill returns.

    Returns:
        One ``run`` line per ``(name, span)``.
    """
    times = runs["rule"].times
    out = [
        dh.risk_line(k, list(runs[k].returns), bills, span="all", exposure=dh.exposure(runs[k]))
        for k in NAMES
    ]
    for label, start, end in PERIODS:
        idx = [i for i, t in enumerate(times) if start <= t[:10] <= end]
        for name in NAMES:
            r = list(runs[name].returns)
            out.append(dh.risk_line(name, [r[i] for i in idx], [bills[i] for i in idx], span=label))
    return out


def _split_lines(
    plan: list[dict[str, Any]], full: list[float], rose: list[bool], labels: list[str]
) -> list[dict[str, Any]]:
    """Two-state quarterly split lines for the full span and each half."""
    orders = dm.shuffles(rose, DRAWS, SEED)
    out: list[dict[str, Any]] = [
        {
            "experiment": "split",
            "span": "all",
            **dm.split(full, rose),
            "permutation_p": dm.permutation_p(full, rose, orders),
            "shift_p": dm.permutation_p(full, rose, dm.rolled(rose)),
            "jackknife": dm.jackknife(full, rose, labels),
            "draws": DRAWS,
            "seed": SEED,
        }
    ]
    for label, start, end in PERIODS:
        idx = [i for i, row in enumerate(plan) if start <= row["at"][:10] <= end]
        vs, rs = [full[i] for i in idx], [rose[i] for i in idx]
        out.append(
            {
                "experiment": "split",
                "span": label,
                **dm.split(vs, rs),
                "permutation_p": dm.permutation_p(vs, rs, dm.shuffles(rs, DRAWS, SEED)),
                "draws": DRAWS,
                "seed": SEED,
            }
        )
    return out


def quarter_lines(lab_: Lab, runs: dict[str, Run]) -> list[dict[str, Any]]:
    """Two-state and four-state quarterly splits and per-quarter return records.

    Args:
        lab_: The lab.
        runs: Simulated runs (:func:`all_runs`).

    Returns:
        ``split`` lines, one ``four_states`` line, and one ``quarter`` line per decision.
    """
    times = [t.isoformat() for t in lab_.m.times]
    spans = dm.segments(times, [row["at"] for row in lab_.plan])
    keep = ("rule", "control", "full", "parent", "half", "year-only", "btc")
    by_run = {k: dm.period_returns(list(runs[k].returns), spans) for k in keep}
    rose, full = lab_.both_rose, by_run["full"]
    labels = [mm.quarter_starts([row["at"]])[0][0] for row in lab_.plan]
    out = _split_lines(lab_.plan, full, rose, labels)
    out.append(
        {
            "experiment": "four_states",
            **ym.four_state_summary(full, [r["state"] for r in lab_.plan]),
        }
    )
    for i, (row, (a, b)) in enumerate(zip(lab_.plan, spans, strict=True)):
        out.append(
            {
                "experiment": "quarter",
                "quarter": labels[i],
                "start": row["at"][:10],
                "days": b - a,
                "q_fell": row["q_fell"],
                "y_fell": row["y_fell"],
                "both_rose": row["both_rose"],
                "state": row["state"],
                "size": row["size"],
                "coins": sorted(row["full"]),
                "returns": {k: v[i] for k, v in by_run.items()},
            }
        )
    return out


def gap_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Log-wealth attribution and block-bootstrap Sharpe ratio differences.

    Args:
        runs: Simulated runs (:func:`all_runs`).
        bills: Daily bill returns.

    Returns:
        The ``attribution`` line followed by one ``bootstrap`` line per comparison.
    """
    returns = {k: list(v.returns) for k, v in runs.items()}
    out: list[dict[str, Any]] = [
        {
            "experiment": "attribution",
            "chain": list(CHAIN),
            "steps": mm.attribution(returns, CHAIN),
            "total_log_gap": mm.log_gap(returns["rule"], returns["btc"]),
        }
    ]
    excess = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in returns.items()}
    others = ("control", "full", "parent", "half", "year-only", "inverted", "equal-daily", "btc")
    for other in others:
        got = mm.sharpe_gap(
            excess["rule"], excess[other], block=BLOCK, replicates=REPLICATES, seed=SEED
        )
        out.append(
            {
                "experiment": "bootstrap",
                "against": other,
                "block": BLOCK,
                "replicates": REPLICATES,
                "seed": SEED,
                "log_gap": mm.log_gap(returns["rule"], returns[other]),
                **got,
            }
        )
    return out


def placebo_line(lab_: Lab, runs: dict[str, Run], bills: list[float]) -> dict[str, Any]:
    """Compare the rule with random and shifted gates having the same bill-quarter count.

    Args:
        lab_: The lab.
        runs: Simulated runs (:func:`all_runs`).
        bills: Daily bill returns.

    Returns:
        One ``placebo`` line with 2,000 random gates and 44 circularly shifted gates.
    """
    control = list(runs["control"].returns)
    rule_sr = cm.risk(list(runs["rule"].returns), bills, dd_se=False)["excess_sharpe"]
    rule_gap = mm.log_gap(list(runs["rule"].returns), control)
    bar = Progress("random gates", DRAWS)  # (#1120)
    sharpes, gaps = [], []
    for order in dm.shuffles(lab_.both_rose, DRAWS, SEED + 1):
        run = lab_.sized(ym.binary_sizes(order))
        sharpes.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
        gaps.append(mm.log_gap(list(run.returns), control))
        bar.step()
    shifted = []
    for order in dm.rolled(lab_.both_rose):
        run = lab_.sized(ym.binary_sizes(order))
        shifted.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
    return {
        "experiment": "placebo",
        "draws": DRAWS,
        "seed": SEED + 1,
        "closed_quarters": sum(lab_.both_rose),
        "sharpe": rule_sr,
        "log_gap": rule_gap,
        "sharpes": dm.rank_share(rule_sr, sharpes),
        "gaps": dm.rank_share(rule_gap, gaps),
        "shifted": dm.rank_share(rule_sr, shifted),
        "shifted_values": [round(s, 5) for s in shifted],
        "values": [[round(s, 5), round(g, 5)] for s, g in zip(sharpes, gaps, strict=True)],
    }


def window_lines(lab_: Lab, bills: list[float]) -> list[dict[str, Any]]:  # pragma: no cover
    """Diagnostic sweep over the slower dollar window paired with 63 days (not trials).

    Each window ``W`` sets ``return(63) < 0 or return(W) < 0`` and pairs it with a constant
    exposure-matched flat book at the gated run's own mean gross exposure.

    Args:
        lab_: The lab.
        bills: Daily bill returns.

    Returns:
        One ``window`` line per window in :data:`WINDOWS`.
    """
    out: list[dict[str, Any]] = []
    n = len(lab_.plan)
    for w in WINDOWS:
        if w == 63:
            sizes = ym.binary_sizes([not r["q_fell"] for r in lab_.plan])
            gated = lab_.sized(sizes)
            held_q = sum(r["q_fell"] for r in lab_.plan)
        else:
            alt = replace(lab_.unit, parameters={**lab_.unit.parameters, "year": w})
            seen, gated = _capture(lab_.registry, alt, lab_.data, lab_.m, lab_.settings)
            held_q = sum(sum(v.values()) > 0 for v in seen.values())
        mean = dh.exposure(gated)
        flat = lab_.sized([mean] * n)
        g = cm.risk(list(gated.returns), bills, dd_se=False)
        f = cm.risk(list(flat.returns), bills, dd_se=False)
        out.append(
            {
                "experiment": "window",
                "window": w,
                "held_quarters": held_q,
                "exposure": mean,
                "excess_sharpe": g["excess_sharpe"],
                "flat_sharpe": f["excess_sharpe"],
                "a_year": g["a_year"],
                "flat_a_year": f["a_year"],
                "max_dd": g["max_dd"],
                "flat_max_dd": f["max_dd"],
                "log_gap": mm.log_gap(list(gated.returns), list(flat.returns)),
                "registered": w == 252,
            }
        )
    return out


def summary_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Cost shares, weekly curves, and paper-trading lengths.

    Args:
        runs: Simulated runs (:func:`all_runs`).
        bills: Daily bill returns.

    Returns:
        ``costs`` lines, one ``curves`` line, and ``paper_trade`` lines.
    """
    out: list[dict[str, Any]] = []
    for name in ("rule", "control", "full", "parent"):
        shares = cm.cost_share(list(runs[f"{name}-gross"].returns), list(runs[name].returns))
        out.append({"experiment": "costs", "name": name, **shares, "turnover": runs[name].turnover})
    times = runs["rule"].times
    out.append({"experiment": "curves", **{k: cm.weekly(times, runs[k].returns) for k in NAMES}})
    rule = cm.risk(list(runs["rule"].returns), bills, dd_se=False)["excess_sharpe"]
    control = cm.risk(list(runs["control"].returns), bills, dd_se=False)["excess_sharpe"]
    full = cm.risk(list(runs["full"].returns), bills, dd_se=False)["excess_sharpe"]
    for span, sharpe in (
        ("rule", rule),
        ("rule over control", rule - control),
        ("rule over full", rule - full),
    ):
        out.append(
            {
                "experiment": "paper_trade",
                "span": span,
                "sharpe": sharpe,
                "years": cm.paper_trade_years(sharpe) if sharpe > 0 else None,
            }
        )
    return out


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write ``papers/crypto-dollar-rising-year/results.jsonl``."""
    recorded = json.loads(RECORD.read_text())
    print("running the rule and checking it against the record", file=sys.stderr, flush=True)
    lab_ = lab(recorded)
    print("running the control, family peers and benchmarks", file=sys.stderr, flush=True)
    runs = all_runs(lab_)
    bills = list(runs["rule"].bills)
    lines = [
        record_line(recorded),
        *family_lines(),
        *run_lines(runs, bills),
        *quarter_lines(lab_, runs),
        *gap_lines(runs, bills),
        *window_lines(lab_, bills),
        *summary_lines(runs, bills),
        placebo_line(lab_, runs, bills),
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (script entrypoint)
    main()
