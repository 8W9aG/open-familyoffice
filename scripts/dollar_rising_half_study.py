"""Run the experiments of the paper on the strategy ``crypto-dollar-rising-half`` (#2344).

Each run uses the harness's own market, simulation and costs, on the closes of the shared
local store that ``scripts/backtest.py`` reads. The rule's net run must match the recorded
backtest (``backtests/crypto-dollar-rising-half.json``) on each day, or the study stops. The
other runs hold the rule's own book at other sizes, so only the size of each quarter differs.
No run is recorded, so the study adds no trial to the family. The results go to
``papers/crypto-dollar-rising-half/results.jsonl``:

    uv run python scripts/dollar_rising_half_study.py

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
import mayer_multiple_model as mm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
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
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "crypto-dollar-rising-half"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = CACHE / "shared"  # the shared local store, which holds both coins and the dollar index
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
HALF = 0.5  # the rule's size after the dollar rose
SIZES = (0.0, 0.25, 0.5, 0.75, 1.0)  # the size sweep's sizes after a rise: a diagnostic
PERIODS = (("2015-2019", "2015-01-01", "2019-12-31"), ("2020-2026", "2020-01-01", "2026-12-31"))
BLOCK = 30  # the bootstrap's block, in days
REPLICATES = 5000  # the bootstrap's replicates
DRAWS = 2000  # the placebo's random gates, and the permutation test's orders
SEED = 0  # the seed of every random draw
# The attribution's chain, from the rule to bitcoin: each step changes one thing.
CHAIN = ("rule", "control", "full", "btc")
NAMES = ("rule", "control", "full", "parent", "inverted", "equal-daily", "btc")


def free(model: CostModel) -> CostModel:
    """The venue's cost model with no fee.

    Args:
        model: The venue's model.

    Returns:
        The same model, with every fill free.
    """
    return replace(model, fee=lambda _price, _quantity, _maker: 0.0)


def bare(m: Market) -> Market:
    """The market with no spread and no venue fee of its own on any ticker.

    Args:
        m: The market.

    Returns:
        The same market, with every spread 0 and every fill on the run's model.
    """
    return replace(m, spreads={t: {} for t in m.spreads}, fees={})


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """The unit, its market, and the rule's decisions, to run other sizes on.

    Attributes:
        unit: The registered unit.
        settings: The venue and the tax regime of its recorded run.
        m: Its market, with the spreads and the fees.
        rule: The rule's net run.
        plan: The rule's decisions (``dm.plan_of``).
    """

    unit: units.Strategy
    settings: Settings
    m: Market
    rule: Run
    plan: list[dict[str, Any]]

    @property
    def rose(self) -> list[bool]:
        """For each decision, whether the dollar rose: the rule held a half size."""
        return [row["size"] < 1.0 for row in self.plan]

    def run(self, policy: dm.Policy, *, daily: bool = False, gross: bool = False) -> Run:
        """Simulate a policy on the unit's capital.

        Args:
            policy: The policy.
            daily: True to act each day, not each quarter.
            gross: True for no spread and no fee.

        Returns:
            The run.
        """
        venue = self.settings.venue
        market, model = (bare(self.m), free(venue)) if gross else (self.m, venue)
        horizon = None if daily else self.unit.horizon
        return simulate(market, policy, model, self.settings.capital, horizon)

    def sized(self, sizes: list[float], *, gross: bool = False) -> Run:
        """The rule's own book at the given sizes.

        Args:
            sizes: One size for each decision.
            gross: True for no spread and no fee.

        Returns:
            The run.
        """
        return self.run(dm.fixed(dm.sized(self.plan, sizes)), gross=gross)


def lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the unit and its market, as of its recorded run, and run the rule once.

    Args:
        recorded: The recorded backtest.

    Returns:
        The lab.

    Raises:
        SystemExit: The rule's net run differs from the record.
    """
    # The recorded run's venue, tax regime and time, so the market is the record's.
    registry = units.load()
    unit = registry.strategies[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(STORE), [unit])
    at = datetime.fromisoformat(recorded["run"])
    m = strategy_market(registry, data, unit, at, settings)
    policy = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    # The spy keeps each quarter's targets, which the other runs resize (dm.plan_of).
    seen: dict[str, dict[str, float]] = {}

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The rule's targets, kept by time.

        Args:
            now: The time.
            drifted: The weights drifted to it.

        Returns:
            The rule's targets.
        """
        targets = policy(now, drifted)
        seen[now.isoformat()] = dict(targets)
        return targets

    rule = simulate(m, spy, settings.venue, settings.capital, unit.horizon)
    # The study stops when its run is not the recorded backtest.
    worst = max(abs(a - b[1]) for a, b in zip(rule.returns, recorded["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's run differs from the recorded backtest by {worst:.2e}")
    return Lab(unit, settings, m, rule, dm.plan_of(seen))


def exposure(run: Run) -> float:
    """The run's mean gross exposure: the mean of the summed absolute weights, each day.

    Args:
        run: The run.

    Returns:
        The mean.
    """
    return sum(sum(abs(w) for w in h.values()) for h in run.held) / len(run.held)


def all_runs(lab_: Lab) -> dict[str, Run]:  # pragma: no cover (harness)
    """The rule, the control, the full-size book, the other gates and the benchmarks.

    The control holds the rule's book at a constant size: the rule's own mean gross exposure.
    So the control and the rule hold the same coins at the same mean size, and only the gate
    differs.

    Args:
        lab_: The lab.

    Returns:
        Each run by its name, net of costs, and the rule, the control and the full-size book
        before costs.

    Raises:
        SystemExit: A sized run of the rule's own sizes differs from the rule, or a run's days
            differ.
    """
    n, rose, tickers = len(lab_.plan), lab_.rose, list(lab_.unit.tickers)
    size = exposure(lab_.rule)
    own = [row["size"] for row in lab_.plan]
    runs = {"rule": lab_.rule, "control": lab_.sized([size] * n), "full": lab_.sized([1.0] * n),
            "parent": lab_.sized(dm.gate_sizes(rose, 0.0)),
            "inverted": lab_.sized([HALF if not r else 1.0 for r in rose]),
            "equal-daily": lab_.run(one_over_n(tickers, lab_.m), daily=True),
            "btc": lab_.run(buy_and_hold(["BTC-USD"], lab_.m), daily=True),
            "rule-gross": lab_.sized(own, gross=True),
            "control-gross": lab_.sized([size] * n, gross=True),
            "full-gross": lab_.sized([1.0] * n, gross=True)}  # fmt: skip
    again = lab_.sized(own)
    worst = max(abs(a - b) for a, b in zip(again.returns, lab_.rule.returns, strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's book at its own sizes differs from the rule by {worst:.2e}")
    for name, run in runs.items():
        if run.times != lab_.rule.times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def risk_line(name: str, returns: list[float], bills: list[float], **extra: Any) -> dict:
    """One run's yearly return, volatility, Sharpe ratio and drawdown.

    Args:
        name: The run's name.
        returns: Its daily returns.
        bills: The daily bill returns on the same days.
        **extra: More keys for the line.

    Returns:
        The line.
    """
    got = cm.risk(returns, bills, dd_se=False)
    keep = ("periods", "total", "a_year", "volatility", "sharpe", "excess_sharpe",
            "excess_sharpe_se", "sortino", "max_dd", "cvar")  # fmt: skip
    return {"experiment": "run", "name": name, **extra, **{k: got[k] for k in keep}}


def run_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Each run's measures over the whole record and over each period.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        A line for each run and span.
    """
    times = runs["rule"].times
    out = [risk_line(k, list(runs[k].returns), bills, span="all", exposure=exposure(runs[k]))
           for k in NAMES]  # fmt: skip
    for label, start, end in PERIODS:
        idx = [i for i, t in enumerate(times) if start <= t[:10] <= end]
        for name in NAMES:
            r = list(runs[name].returns)
            out.append(risk_line(name, [r[i] for i in idx], [bills[i] for i in idx],
                                 span=label))  # fmt: skip
    return out


def record_line(recorded: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, its numbers, its checks and its factor fits.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    met = recorded["metrics"]
    keep = ("costs", "turnover", "mean gross exposure", "time in market", "capital efficiency",
            "dsr", "beta, benchmark", "beta, market", "beta, market down", "beta, market up",
            "excess over competitor", "excess over exposure-matched buy and hold")  # fmt: skip
    return {"experiment": "record", "verdict": recorded["verdict"], "run": recorded["run"][:10],
            "start": recorded["start"][:10], "end": recorded["end"][:10],
            "periods": recorded["periods"], "fingerprint": recorded["fingerprint"],
            "family": recorded["family"], "net": recorded["strategy, net"],
            "btc": recorded["buy and hold"], "one over n": recorded["1/N"],
            "metrics": {k: met[k] for k in keep}, "factors": recorded.get("factors", {}),
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def quarter_lines(lab_: Lab, runs: dict[str, Run]) -> list[dict[str, Any]]:
    """Each quarter's gate and each run's return, and the gap between the gate's two states.

    Args:
        lab_: The lab.
        runs: The runs (:func:`all_runs`).

    Returns:
        A ``split`` line for the whole record and for each period, then one ``quarter`` line
        for each decision.
    """
    times = [t.isoformat() for t in lab_.m.times]
    spans = dm.segments(times, [row["at"] for row in lab_.plan])
    by_run = {k: dm.period_returns(list(runs[k].returns), spans) for k in CHAIN + ("parent",)}
    rose, full = lab_.rose, by_run["full"]
    orders = dm.shuffles(rose, DRAWS, SEED)
    labels = [mm.quarter_starts([row["at"]])[0][0] for row in lab_.plan]
    out: list[dict[str, Any]] = [{"experiment": "split", "span": "all", **dm.split(full, rose),
                                  "permutation_p": dm.permutation_p(full, rose, orders),
                                  "shift_p": dm.permutation_p(full, rose, dm.rolled(rose)),
                                  "jackknife": dm.jackknife(full, rose, labels),
                                  "draws": DRAWS, "seed": SEED}]  # fmt: skip
    for label, start, end in PERIODS:
        keep = [i for i, row in enumerate(lab_.plan) if start <= row["at"][:10] <= end]
        vs, rs = [full[i] for i in keep], [rose[i] for i in keep]
        out.append({"experiment": "split", "span": label, **dm.split(vs, rs),
                    "permutation_p": dm.permutation_p(vs, rs, dm.shuffles(rs, DRAWS, SEED)),
                    "draws": DRAWS, "seed": SEED})  # fmt: skip
    for i, (row, (a, b)) in enumerate(zip(lab_.plan, spans, strict=True)):
        out.append({"experiment": "quarter", "quarter": labels[i], "start": row["at"][:10],
                    "days": b - a, "rose": rose[i], "size": row["size"],
                    "coins": sorted(row["full"]),
                    "returns": {k: v[i] for k, v in by_run.items()}})  # fmt: skip
    return out


def gap_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """The attribution of the rule's log wealth over bitcoin, and the bootstrap gaps.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        The ``attribution`` line, then one ``bootstrap`` line for each comparison.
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
    for other in ("control", "full", "parent", "inverted", "equal-daily", "btc"):
        got = mm.sharpe_gap(excess["rule"], excess[other], block=BLOCK, replicates=REPLICATES,
                            seed=SEED)  # fmt: skip
        out.append({"experiment": "bootstrap", "against": other, "block": BLOCK,
                    "replicates": REPLICATES, "seed": SEED,
                    "log_gap": mm.log_gap(returns["rule"], returns[other]), **got})  # fmt: skip
    return out


def placebo_line(lab_: Lab, runs: dict[str, Run], bills: list[float]) -> dict[str, Any]:
    """The rule against random gates with the same count of half-size quarters.

    Args:
        lab_: The lab.
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        The ``placebo`` line: where the rule's Sharpe ratio and log wealth over the control sit
        among the random gates', and each gate's two values. It also gives where the Sharpe
        ratio sits among the gates shifted in time (``dm.rolled``), which keep the runs.
    """
    control = list(runs["control"].returns)
    rule_sr = cm.risk(list(runs["rule"].returns), bills, dd_se=False)["excess_sharpe"]
    rule_gap = mm.log_gap(list(runs["rule"].returns), control)
    bar = Progress("random gates", DRAWS)  # (#1120)
    sharpes, gaps = [], []
    for order in dm.shuffles(lab_.rose, DRAWS, SEED + 1):
        run = lab_.sized(dm.gate_sizes(order, HALF))
        sharpes.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
        gaps.append(mm.log_gap(list(run.returns), control))
        bar.step()
    shifted = []
    for order in dm.rolled(lab_.rose):
        run = lab_.sized(dm.gate_sizes(order, HALF))
        shifted.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
    return {
        "experiment": "placebo",
        "draws": DRAWS,
        "seed": SEED + 1,
        "sharpe": rule_sr,
        "log_gap": rule_gap,
        "sharpes": dm.rank_share(rule_sr, sharpes),
        "gaps": dm.rank_share(rule_gap, gaps),
        "shifted": dm.rank_share(rule_sr, shifted),
        "shifted_values": [round(s, 5) for s in shifted],
        "values": [[round(s, 5), round(g, 5)] for s, g in zip(sharpes, gaps, strict=True)],
    }


def size_lines(lab_: Lab, bills: list[float]) -> list[dict[str, Any]]:  # pragma: no cover
    """The rule with other sizes after a rise: a diagnostic, not trials.

    Each gated run is set beside a constant-size run at the gated run's own mean exposure.

    Args:
        lab_: The lab.
        bills: The daily bill returns.

    Returns:
        A ``size`` line for each size.
    """
    out, n = [], len(lab_.plan)
    for low in SIZES:
        gated = lab_.sized(dm.gate_sizes(lab_.rose, low))
        mean = exposure(gated)
        flat = lab_.sized([mean] * n)
        g = cm.risk(list(gated.returns), bills, dd_se=False)
        f = cm.risk(list(flat.returns), bills, dd_se=False)
        out.append({"experiment": "size", "low": low, "exposure": mean,
                    "excess_sharpe": g["excess_sharpe"], "flat_sharpe": f["excess_sharpe"],
                    "a_year": g["a_year"], "flat_a_year": f["a_year"], "max_dd": g["max_dd"],
                    "flat_max_dd": f["max_dd"],
                    "log_gap": mm.log_gap(list(gated.returns), list(flat.returns)),
                    "registered": low == HALF})  # fmt: skip
    return out


def summary_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """The costs' share of each sized run's result, the curves, and the paper trade's length.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        The ``costs`` lines, the ``curves`` line and the ``paper_trade`` lines.
    """
    out: list[dict[str, Any]] = []
    for name in ("rule", "control", "full"):
        shares = cm.cost_share(list(runs[f"{name}-gross"].returns), list(runs[name].returns))
        out.append({"experiment": "costs", "name": name, **shares,
                    "turnover": runs[name].turnover})  # fmt: skip
    times = runs["rule"].times
    out.append({"experiment": "curves",
                **{k: cm.weekly(times, runs[k].returns) for k in NAMES}})  # fmt: skip
    rule = cm.risk(list(runs["rule"].returns), bills, dd_se=False)["excess_sharpe"]
    control = cm.risk(list(runs["control"].returns), bills, dd_se=False)["excess_sharpe"]
    for span, sharpe in (("rule", rule), ("rule over control", rule - control)):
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
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    print("running the rule and checking it against the record", file=sys.stderr, flush=True)
    lab_ = lab(recorded)
    print("running the control, the other gates and the benchmarks", file=sys.stderr, flush=True)
    runs = all_runs(lab_)
    bills = list(runs["rule"].bills)
    lines = [record_line(recorded), *run_lines(runs, bills), *quarter_lines(lab_, runs),
             *gap_lines(runs, bills), *size_lines(lab_, bills), *summary_lines(runs, bills),
             placebo_line(lab_, runs, bills)]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
