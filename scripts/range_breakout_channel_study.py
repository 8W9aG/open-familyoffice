"""Run all experiments for the paper on ``crypto-range-breakout-channel`` (#2963).

Each run uses the harness market, costs, and UK tax engine.
Prices come from the shared local store used by ``scripts/backtest.py``.
The net run must match the recorded backtest within ``1e-6`` on every day.
Otherwise the study aborts.
No run writes to the trial ledger, so this script adds no trials to the family.

    uv run python scripts/range_breakout_channel_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import dollar_half_model as dm  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402
import range_breakout_channel_diagnostics as diag  # noqa: E402
import range_breakout_channel_model as rbm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import cash  # noqa: E402
from open_familyoffice.costs.costs import VENUES, CostModel  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold, one_over_n  # noqa: E402
from open_familyoffice.evaluation.harness import (  # noqa: E402
    Market,
    Run,
    Settings,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.evaluation.harness_checks import _after_tax  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "crypto-range-breakout-channel"
PARENT = "crypto-range-breakout"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
PARENT_RECORD = ROOT / "backtests" / f"{PARENT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = CACHE / "shared"
TOLERANCE = 1e-6
BLOCK = 30
REPLICATES = 5000
SEED = 0
NAMES = (
    "rule", "control-qtr", "control-daily", "bh", "equal-daily",
    "btc", "parent", "no-cap", "no-drift", "inverted",
)  # fmt: skip
COMPARATORS = (
    "control-qtr", "control-daily", "control-blend", "bh", "equal-daily",
    "btc", "parent", "no-cap", "no-drift", "inverted",
)  # fmt: skip


def free(model: CostModel) -> CostModel:
    """Return ``model`` with every fill fee set to zero.

    Args:
        model: Base venue cost model.

    Returns:
        Zero-fee copy of ``model``.
    """
    return replace(model, fee=lambda _price, _quantity, _maker: 0.0)


def bare(m: Market) -> Market:
    """Return ``m`` with zero spread and no ticker-specific venue fees.

    Args:
        m: Base market object.

    Returns:
        Frictionless copy of ``m``.
    """
    return replace(m, spreads={t: {} for t in m.spreads}, fees={})


def time_in_market(run: Run) -> float:
    """Share of days on which at least one ticker has a non-zero weight.

    Args:
        run: Simulated run.

    Returns:
        Fraction of bars with positive exposure.
    """
    return sum(1 for h in run.held if any(abs(w) > 1e-12 for w in h.values())) / len(run.held)


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """Loaded strategy, market, closes, signals, and verified baseline run."""

    unit: units.Strategy
    settings: Settings
    m: Market
    rule: Run
    times: list[str]
    all_closes: dict[str, tuple[list[str], list[float]]]
    rule_signals: dict[str, list[bool]]
    defined_mask: dict[str, list[bool]]
    parent_signals: dict[str, list[bool]]

    def run(
        self,
        policy: rbm.Policy,
        *,
        gross: bool = False,
        market: Market | None = None,
        venue: CostModel | None = None,
    ) -> Run:
        """Simulate ``policy`` on the loaded market.

        Args:
            policy: Target-weight policy function.
            gross: Strip all spreads and venue fees when ``True``.
            market: Optional market override.
            venue: Optional cost model override.

        Returns:
            Simulated run.
        """
        use_venue = self.settings.venue if venue is None else venue
        use_m = self.m if market is None else market
        if gross:
            use_m, use_venue = bare(use_m), free(use_venue)
        return simulate(use_m, policy, use_venue, self.settings.capital, self.unit.horizon)


def _extract_series(
    data: Any,
    tickers: Sequence[str],
    at: datetime,
) -> dict[str, tuple[list[str], list[float]]]:  # pragma: no cover
    """Extract sorted daily close histories known at ``at`` from the loaded store records.

    Args:
        data: Store record mapping keyed by data source.
        tickers: Tickers to extract.
        at: Point-in-time cutoff timestamp.

    Returns:
        Mapping from ticker to ``(timestamps, closes)``.
    """
    by_sym = {src.symbol: rows for src, rows in data.items() if src.symbol in tickers}
    at_iso = at.isoformat()
    out: dict[str, tuple[list[str], list[float]]] = {}
    for t in tickers:
        latest: dict[str, tuple[str, float]] = {}
        for row in by_sym[t]:
            seen, ts = row.get("seen_at", ""), row["time"]
            close = row.get("values", {}).get("Close")
            if close is None or ts > at_iso or (seen and seen > at_iso):
                continue
            prev = latest.get(ts)
            if prev is None or seen >= prev[0]:
                latest[ts] = (seen, float(close))
        ordered = sorted(latest.items())
        out[t] = ([k for k, _ in ordered], [v[1] for _, v in ordered])
    return out


def _verify_targets(
    seen: Mapping[str, Mapping[str, float]], rebuilt: Mapping[str, Mapping[str, float]]
) -> None:  # pragma: no cover
    """Abort if the pure channel signal differs from the harness grammar on any bar.

    Args:
        seen: Targets recorded by the harness grammar spy.
        rebuilt: Targets constructed from ``rbm.channel_signal``.
    """
    for t, got in seen.items():
        want = rebuilt[t]
        if set(got) != set(want) or any(abs(got[k] - want[k]) > 1e-9 for k in got):
            raise SystemExit(f"signal mismatch at {t}: harness={got} rebuilt={want}")


def load_lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the market as of the recorded run, verify exact replication, and align signals.

    Args:
        recorded: Parsed JSON from ``backtests/crypto-range-breakout-channel.json``.

    Returns:
        Verified :class:`Lab` instance.
    """
    registry = units.load()
    unit = registry.strategies[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    # Replay the exact recorded timestamp so spreads, revisions, and fills match the record.
    data = records(registry, Store(STORE), [unit])
    at = datetime.fromisoformat(recorded["run"])
    m = strategy_market(registry, data, unit, at, settings)
    policy = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    seen: dict[str, dict[str, float]] = {}

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """Record grammar targets by timestamp.

        Args:
            now: Decision timestamp.
            drifted: Drifted weights at ``now``.

        Returns:
            Target weights dict.
        """
        targets = policy(now, drifted)
        seen[now.isoformat()] = dict(targets)
        return targets

    rule = simulate(m, spy, settings.venue, settings.capital, unit.horizon)
    worst = max(abs(a - b[1]) for a, b in zip(rule.returns, recorded["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"replication error {worst:.2e} exceeds {TOLERANCE:.0e}")
    times = [t.isoformat() for t in m.times[:-1]]
    all_closes = _extract_series(data, unit.tickers, at)
    rule_sig, def_mask, par_sig = {}, {}, {}
    for t in unit.tickers:
        ts, cs = all_closes[t]
        rule_sig[t], def_mask[t] = diag.align_signal(ts, rbm.channel_signal(cs, 60, 15), times)
        par_sig[t], _ = diag.align_signal(ts, rbm.parent_signal(cs, 60, 10), times)
    _verify_targets(seen, rbm.weights_from_signals(times, rule_sig, cap=0.5))
    return Lab(unit, settings, m, rule, times, all_closes, rule_sig, def_mask, par_sig)


def all_runs(lab: Lab) -> dict[str, Run]:  # pragma: no cover (harness)
    """Simulate the rule, controls, benchmarks, parent, ablations, and gross twins.

    Args:
        lab: Loaded study lab.

    Returns:
        Mapping of run names to simulated runs.
    """
    tickers, mean_exp = list(lab.unit.tickers), diag.exposure(lab.rule)
    w_rule = rbm.weights_from_signals(lab.times, lab.rule_signals, cap=0.5)
    # Pair net and gross twins on the exact same timestamps so cost drag is apples-to-apples.
    w_nocap = rbm.weights_from_signals(lab.times, lab.rule_signals, cap=None)
    w_inv = rbm.weights_from_signals(lab.times, lab.rule_signals, cap=0.5, invert=True)
    w_parent = rbm.weights_from_signals(lab.times, lab.parent_signals, cap=None)
    policies: dict[str, rbm.Policy] = {
        "control-qtr": rbm.scaled_quarterly_equal(tickers, mean_exp, lab.m),
        "control-daily": rbm.scaled_daily_equal(tickers, mean_exp, lab.m),
        "bh": buy_and_hold(tickers, lab.m),
        "equal-daily": one_over_n(tickers, lab.m),
        "btc": buy_and_hold(["BTC-USD"], lab.m),
        "parent": dm.fixed(w_parent),
        "no-cap": dm.fixed(w_nocap),
        "no-drift": rbm.no_drift_policy(lab.times, lab.rule_signals, cap=0.5),
        "inverted": dm.fixed(w_inv),
    }
    runs: dict[str, Run] = {"rule": lab.rule, **{k: lab.run(p) for k, p in policies.items()}}
    runs["rule-gross"] = lab.run(dm.fixed(w_rule), gross=True)
    for k in ("control-qtr", "control-daily", "bh", "parent", "no-cap", "no-drift"):
        runs[f"{k}-gross"] = lab.run(policies[k], gross=True)
    for name, run in runs.items():
        if run.times != lab.rule.times:
            raise SystemExit(f"{name} runs on different days than rule")
    return runs


def record_line(recorded: dict[str, Any], parent_rec: dict[str, Any]) -> dict[str, Any]:
    """Snapshot of recorded backtests for both members of family crypto-range-breakout.

    Args:
        recorded: Recorded JSON for ``crypto-range-breakout-channel``.
        parent_rec: Recorded JSON for ``crypto-range-breakout``.

    Returns:
        Single ``record`` summary dictionary.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    p_checks = [c for c in parent_rec["checks"] if c["name"] != "bad tick"]
    return {
        "experiment": "record", "verdict": recorded["verdict"], "run": recorded["run"][:10],
        "start": recorded["start"][:10], "end": recorded["end"][:10],
        "periods": recorded["periods"], "fingerprint": recorded["fingerprint"],
        "family": recorded["family"], "net": recorded["strategy, net"],
        "bh": recorded["buy and hold"], "one_over_n": recorded["1/N"],
        "metrics": recorded["metrics"], "factors": recorded.get("factors", {}),
        "in_market": recorded.get("in_market", {}),
        "out_of_sample": recorded.get("out of sample", {}),
        "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
        "bad_ticks": len(recorded["checks"]) - len(checks),
        "parent_verdict": parent_rec["verdict"], "parent_periods": parent_rec["periods"],
        "parent_net": parent_rec["strategy, net"],
        "parent_metrics": {
            k: parent_rec["metrics"][k]
            for k in ("dsr", "turnover", "mean gross exposure", "time in market", "costs")
        },
        "parent_checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in p_checks],
    }  # fmt: skip


def _risk_entry(
    name: str,
    returns: Sequence[float],
    bills: Sequence[float],
    after_tax_returns: Sequence[float],
    **extra: Any,
) -> dict[str, Any]:
    """Build one ``run`` line with pre-tax and UK after-tax excess Sharpe ratios.

    Args:
        name: Run identifier.
        returns: Daily pre-tax net returns.
        bills: Daily Treasury bill returns.
        after_tax_returns: Daily UK after-tax net returns.
        **extra: Extra metadata fields for the row.

    Returns:
        Single ``run`` result dictionary.
    """
    got = cm.risk(returns, bills, dd_se=False)
    keep = ("periods", "total", "a_year", "volatility", "sharpe", "excess_sharpe",
            "excess_sharpe_se", "sortino", "max_dd", "cvar")  # fmt: skip
    at_d = cash.excess_sharpe(after_tax_returns, bills).value
    return {
        "experiment": "run", "name": name, **extra, **{k: got[k] for k in keep},
        "after_tax_sharpe": at_d * math.sqrt(rbm.ANN), "after_tax_daily_sharpe": at_d,
    }  # fmt: skip


def run_lines(
    lab: Lab, runs: Mapping[str, Run], bills: Sequence[float]
) -> list[dict[str, Any]]:  # pragma: no cover
    """Compute risk metrics for all runs across full sample, pre-source, and post-source.

    Args:
        lab: Loaded study lab.
        runs: Mapping of named simulated runs.
        bills: Daily Treasury bill returns.

    Returns:
        List of ``run`` result rows.
    """
    at_map = {k: _after_tax(runs[k], lab.settings, runs[k].short) for k in NAMES}
    run_times, mean_exp = runs["rule"].times, diag.exposure(runs["rule"])
    blend_r = rbm.scale_with_bills(list(runs["bh"].returns), bills, mean_exp)
    rule_vol = statistics.stdev(runs["rule"].returns) * math.sqrt(rbm.ANN)
    vol_fac, vol_r = rbm.scale_to_volatility(list(runs["bh"].returns), bills, rule_vol)
    out = [
        _risk_entry(k, list(runs[k].returns), bills, at_map[k], span="all",
                    exposure=diag.exposure(runs[k]), time_in_market=time_in_market(runs[k]),
                    turnover=runs[k].turnover)
        for k in NAMES
    ]  # fmt: skip
    out.append(_risk_entry("control-blend", blend_r, bills, blend_r, span="all", exposure=mean_exp,
                           time_in_market=1.0, turnover=0.0))  # fmt: skip
    out.append(_risk_entry("control-vol", vol_r, bills, vol_r, span="all", exposure=vol_fac,
                           time_in_market=1.0, turnover=0.0))  # fmt: skip
    for label, start, end in diag.SPANS:
        idx = [i for i, t in enumerate(run_times) if start <= t[:10] <= end]
        bs = [bills[i] for i in idx]
        for k in NAMES:
            exps = diag.daily_exposures(runs[k])
            out.append(_risk_entry(k, [runs[k].returns[i] for i in idx], bs,
                                   [at_map[k][i] for i in idx], span=label,
                                   exposure=statistics.fmean(exps[i] for i in idx)))  # fmt: skip
        sub_b = [blend_r[i] for i in idx]
        out.append(_risk_entry("control-blend", sub_b, bs, sub_b, span=label, exposure=mean_exp))
    return out


def _boot_row(
    a: Sequence[float],
    b: Sequence[float],
    *,
    span: str,
    tax: str,
    against: str,
    log_gap: float | None = None,
) -> dict[str, Any]:
    """One circular-block bootstrap comparison line.

    Args:
        a: First daily excess return series.
        b: Second daily excess return series.
        span: Sample span label.
        tax: Tax basis label (``pre-tax`` or ``uk-after-tax``).
        against: Comparator run name.
        log_gap: Optional cumulative log-wealth gap.

    Returns:
        Single ``bootstrap`` result dictionary.
    """
    got = mm.sharpe_gap(a, b, block=BLOCK, replicates=REPLICATES, seed=SEED)
    row: dict[str, Any] = {
        "experiment": "bootstrap", "span": span, "tax": tax, "against": against,
        "block": BLOCK, "replicates": REPLICATES, "seed": SEED, **got,
    }  # fmt: skip
    if log_gap is not None:
        row["log_gap"] = log_gap
    return row


def bootstrap_and_attribution(
    lab: Lab,
    runs: Mapping[str, Run],
    bills: Sequence[float],
) -> list[dict[str, Any]]:  # pragma: no cover (harness)
    """Paired circular-block bootstrap Sharpe gaps and log-wealth attribution chains.

    Args:
        lab: Loaded study lab.
        runs: Mapping of named simulated runs.
        bills: Daily Treasury bill returns.

    Returns:
        List of ``attribution`` and ``bootstrap`` result rows.
    """
    run_times = runs["rule"].times
    rets = {k: list(runs[k].returns) for k in NAMES}
    rets["control-blend"] = rbm.scale_with_bills(
        list(runs["bh"].returns), bills, diag.exposure(runs["rule"])
    )
    ex = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in rets.items()}
    at_ex = {
        k: [r - b for r, b in zip(_after_tax(runs[k], lab.settings, runs[k].short), bills,
                                  strict=True)]
        for k in ("rule", "control-qtr", "bh", "parent")
    }  # fmt: skip
    out: list[dict[str, Any]] = [
        {"experiment": "attribution", "name": "rule-to-btc",
         "chain": ["rule", "control-qtr", "bh", "btc"],
         "steps": mm.attribution(rets, ["rule", "control-qtr", "bh", "btc"]),
         "total_log_gap": mm.log_gap(rets["rule"], rets["btc"])},
        {"experiment": "attribution", "name": "parent-to-no-drift",
         "chain": ["no-drift", "rule", "no-cap", "parent"],
         "steps": mm.attribution(rets, ["no-drift", "rule", "no-cap", "parent"]),
         "total_log_gap": mm.log_gap(rets["no-drift"], rets["parent"])},
    ]  # fmt: skip
    for other in COMPARATORS:
        out.append(_boot_row(ex["rule"], ex[other], span="all", tax="pre-tax", against=other,
                             log_gap=mm.log_gap(rets["rule"], rets[other])))  # fmt: skip
    for other in ("control-qtr", "bh", "parent"):
        out.append(_boot_row(at_ex["rule"], at_ex[other], span="all", tax="uk-after-tax",
                             against=other))  # fmt: skip
    for label, start, end in diag.SPANS:
        idx = [i for i, t in enumerate(run_times) if start <= t[:10] <= end]
        for other in ("control-qtr", "bh", "parent"):
            out.append(_boot_row([ex["rule"][i] for i in idx], [ex[other][i] for i in idx],
                                 span=label, tax="pre-tax", against=other))  # fmt: skip
    return out


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write ``papers/crypto-range-breakout-channel/results.jsonl``."""
    recorded = json.loads(RECORD.read_text())
    parent_rec = json.loads(PARENT_RECORD.read_text())
    # Keep every run out of the trial ledger so study diagnostics add no trials to the family.
    print("replicating crypto-range-breakout-channel...", file=sys.stderr, flush=True)
    lab = load_lab(recorded)
    print("running controls, benchmarks, parent, and ablations...", file=sys.stderr, flush=True)
    runs = all_runs(lab)
    bills = list(runs["rule"].bills)
    lines = [
        record_line(recorded, parent_rec),
        *run_lines(lab, runs, bills),
        *bootstrap_and_attribution(lab, runs, bills),
        *diag.cost_lines(runs, bills),
        *diag.coin_lines(lab, bills),
        *diag.year_and_regime_lines(runs, bills),
        *diag.grid_and_fee_lines(lab, bills),
        *diag.curves_and_paper_trade(lab, runs, bills),
        diag.placebo_line(lab, runs, bills),
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr, flush=True)


if __name__ == "__main__":  # pragma: no cover
    main()
