"""Run the experiments of the paper on the strategy ``btc-halving-cycle`` (#2960).

Each run uses the harness's own market, simulation and costs, on the closes of the shared
local store that ``scripts/backtest.py`` fills. The rule's net run must match the recorded
backtest (``backtests/btc-halving-cycle.json``) on each day, or the study stops. The other runs
hold BTC-USD at other sizes on the rule's own decision days, so only each month's size
differs. No run is recorded, so the study adds no trial. The results go to
``papers/btc-halving-cycle/results.jsonl``:

    uv run python scripts/halving_cycle_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import dollar_half_model as dm  # noqa: E402
import halving_cycle_model as hm  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402
from dollar_rising_half_study import bare, exposure, free, risk_line  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.benchmarks import buy_and_hold  # noqa: E402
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
UNIT = "btc-halving-cycle"
TICKER = "BTC-USD"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = CACHE / "shared"  # the shared local store, which holds the recorded run's bars
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SOURCE = "2019-11-28"  # the source's publication: the split of the recorded run
PERIODS = (("before", "2000-01-01", "2019-11-27"), ("after", SOURCE, "2099-12-31"))
WINDOWS = (6, 12, 18, 24, 30, 36)  # the window sweep's months: a diagnostic, not trials
BIN = 6  # the profile's bin, in months since the halving
BLOCK = 30  # the bootstrap's block, in days
REPLICATES = 5000  # the bootstrap's replicates
DRAWS = 2000  # the placebo's random gates, and the permutation test's orders
SEED = 0  # the seed of every random draw
NAMES = ("rule", "control", "inverted", "btc")


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """The unit, its market, the rule's run, its decision days and the halvings.

    Attributes:
        unit: The registered unit.
        settings: The venue and the tax regime of its recorded run.
        m: Its market, with the spreads and the fees.
        rule: The rule's net run.
        days: The rule's decision days, as ISO times, in order.
        sizes: The rule's size at each decision day.
        halvings: The halvings' block times, as ISO times.
    """

    unit: units.Strategy
    settings: Settings
    m: Market
    rule: Run
    days: list[str]
    sizes: list[float]
    halvings: list[str]

    def sized(self, sizes: list[float], *, gross: bool = False) -> Run:
        """BTC-USD at the given size on each decision day, drifting between them.

        Args:
            sizes: One size for each decision day.
            gross: True for no spread and no fee.

        Returns:
            The run.
        """
        weights = {d: {TICKER: s} for d, s in zip(self.days, sizes, strict=True)}
        venue = self.settings.venue
        market, model = (bare(self.m), free(venue)) if gross else (self.m, venue)
        return simulate(market, dm.fixed(weights), model, self.settings.capital,
                        self.unit.horizon)  # fmt: skip


def lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the unit and its market, as of its recorded run, and run the rule once.

    Args:
        recorded: The recorded backtest.

    Returns:
        The lab.

    Raises:
        SystemExit: The rule's net run differs from the record, or the window that the study
            computes differs from the rule's sizes.
    """
    registry = units.load()
    unit = registry.strategies[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")  # backtest.py's defaults
    data = records(registry, Store(STORE), [unit])
    at = datetime.fromisoformat(recorded["run"])
    m = strategy_market(registry, data, unit, at, settings)
    policy = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    seen: dict[str, float] = {}

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The rule's targets, with each decision's size kept by time.

        Args:
            now: The time.
            drifted: The weights drifted to it.

        Returns:
            The rule's targets.
        """
        targets = policy(now, drifted)
        seen[now.isoformat()] = sum(targets.values())
        return targets

    rule = simulate(m, spy, settings.venue, settings.capital, unit.horizon)
    worst = max(abs(a - b[1]) for a, b in zip(rule.returns, recorded["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's run differs from the recorded backtest by {worst:.2e}")
    halvings = sorted(line["time"] for (source, lines) in data.items()
                      if source.symbol == "market.btc_halving" for line in lines)  # fmt: skip
    days = sorted(seen)
    sizes = [seen[d] for d in days]
    hours = unit.parameters["window"]
    if hm.window_sizes(hm.in_window(days, halvings, hours)) != sizes:
        raise SystemExit("the study's window differs from the rule's sizes")
    return Lab(unit, settings, m, rule, days, sizes, halvings)


def all_runs(lab_: Lab) -> dict[str, Run]:  # pragma: no cover (harness)
    """The rule, the control, the inverted gate and bitcoin, net and before costs.

    The control holds BTC-USD at a constant size each month: the rule's own mean gross
    exposure. So the control and the rule hold the same coin at the same mean size, and only
    the timing differs.

    Args:
        lab_: The lab.

    Returns:
        Each run by its name.

    Raises:
        SystemExit: The rule at its own sizes differs from the rule, or a run's days differ.
    """
    n, size = len(lab_.days), exposure(lab_.rule)
    runs = {"rule": lab_.rule, "control": lab_.sized([size] * n),
            "inverted": lab_.sized([1.0 - s for s in lab_.sizes]),
            "btc": simulate(lab_.m, buy_and_hold([TICKER], lab_.m), lab_.settings.venue,
                            lab_.settings.capital, None),
            "rule-gross": lab_.sized(lab_.sizes, gross=True),
            "control-gross": lab_.sized([size] * n, gross=True)}  # fmt: skip
    again = lab_.sized(lab_.sizes)
    worst = max(abs(a - b) for a, b in zip(again.returns, lab_.rule.returns, strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rule at its own sizes differs from the rule by {worst:.2e}")
    for name, run in runs.items():
        if run.times != lab_.rule.times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def run_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Each run's measures over the whole record, and before and after the source.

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
                                 span=label, start=times[idx[0]][:10],
                                 end=times[idx[-1]][:10]))  # fmt: skip
    return out


def record_line(recorded: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, its numbers, its checks and its factor fits.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": recorded["verdict"], "run": recorded["run"][:10],
            "start": recorded["start"][:10], "end": recorded["end"][:10],
            "periods": recorded["periods"], "fingerprint": recorded["fingerprint"],
            "net": recorded["strategy, net"], "btc": recorded["buy and hold"],
            "metrics": recorded["metrics"], "factors": recorded.get("factors", {}),
            "out_of_sample": recorded["out of sample"], "trades": recorded["trades"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def month_lines(lab_: Lab, runs: dict[str, Run]) -> list[dict[str, Any]]:
    """Each month's window and returns, the gap between in and out, and the cycle profile.

    Args:
        lab_: The lab.
        runs: The runs (:func:`all_runs`).

    Returns:
        ``split`` lines for the whole record and each period, a ``profile`` line, ``cycle``
        lines, then one ``month`` line for each decision.
    """
    times = [t.isoformat() for t in lab_.m.times]
    spans = dm.segments(times, lab_.days)
    by_run = {k: dm.period_returns(list(runs[k].returns), spans) for k in NAMES}
    out_ = [s == 0.0 for s in lab_.sizes]  # dm.split's "rose" is the low state: out of window
    btc = by_run["btc"]
    labels = [d[:7] for d in lab_.days]
    out: list[dict[str, Any]] = [{"experiment": "split", "span": "all", **dm.split(btc, out_),
                                  "permutation_p": dm.permutation_p(
                                      btc, out_, dm.shuffles(out_, DRAWS, SEED)),
                                  "shift_p": dm.permutation_p(btc, out_, dm.rolled(out_)),
                                  "jackknife": dm.jackknife(btc, out_, labels),
                                  "draws": DRAWS, "seed": SEED}]  # fmt: skip
    for label, start, end in PERIODS:
        keep = [i for i, d in enumerate(lab_.days) if start <= d[:10] <= end]
        vs, rs = [btc[i] for i in keep], [out_[i] for i in keep]
        out.append({"experiment": "split", "span": label, **dm.split(vs, rs),
                    "permutation_p": dm.permutation_p(vs, rs, dm.shuffles(rs, DRAWS, SEED)),
                    "draws": DRAWS, "seed": SEED})  # fmt: skip
    months = [hm.months_since(d, lab_.halvings) for d in lab_.days]
    cycles = [hm.last_halving(d, lab_.halvings) for d in lab_.days]
    out.append({"experiment": "profile", "bin": BIN, "rows": hm.profile(months, btc, BIN)})
    for c in sorted(set(cycles)):
        idx = [i for i, x in enumerate(cycles) if x == c]
        row: dict[str, Any] = {"experiment": "cycle", "halving": c[:10], "months": len(idx),
                               "first": lab_.days[idx[0]][:10]}  # fmt: skip
        for part, keep in (("in", [i for i in idx if not out_[i]]),
                           ("out", [i for i in idx if out_[i]])):  # fmt: skip
            row[part] = {"months": len(keep),
                         **{k: dm.compound([by_run[k][i] for i in keep]) for k in NAMES}}
        out.append(row)
    for i, (d, (a, b)) in enumerate(zip(lab_.days, spans, strict=True)):
        out.append({"experiment": "month", "month": labels[i], "start": d[:10], "days": b - a,
                    "in_window": not out_[i], "since": months[i], "halving": cycles[i][:10],
                    "returns": {k: v[i] for k, v in by_run.items()}})  # fmt: skip
    return out


def gap_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """The bootstrap gaps of the rule's Sharpe ratio over each other run.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        One ``bootstrap`` line for each comparison.
    """
    returns = {k: list(v.returns) for k, v in runs.items()}
    excess = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in returns.items()}
    out = []
    for other in ("control", "inverted", "btc"):
        got = mm.sharpe_gap(excess["rule"], excess[other], block=BLOCK, replicates=REPLICATES,
                            seed=SEED)  # fmt: skip
        out.append({"experiment": "bootstrap", "against": other, "block": BLOCK,
                    "replicates": REPLICATES, "seed": SEED,
                    "log_gap": mm.log_gap(returns["rule"], returns[other]), **got})  # fmt: skip
    return out


def placebo_line(lab_: Lab, runs: dict[str, Run], bills: list[float]) -> dict[str, Any]:
    """The rule against random gates, and against its own window shifted in time.

    Args:
        lab_: The lab.
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        The ``placebo`` line: where the rule's Sharpe ratio and its log wealth over the control
        sit among random orders of its months in the market, and among every circular shift
        of them. A shift keeps the three 18-month spans, so it puts the window at another
        phase of the cycle.
    """
    control = list(runs["control"].returns)
    rule_sr = cm.risk(list(runs["rule"].returns), bills, dd_se=False)["excess_sharpe"]
    rule_gap = mm.log_gap(list(runs["rule"].returns), control)
    flags = [s > 0 for s in lab_.sizes]
    shifts = dm.rolled(flags)
    bar = Progress("random and shifted gates", DRAWS + len(shifts))  # (#1120)
    sharpes, gaps = [], []
    for order in dm.shuffles(flags, DRAWS, SEED + 1):
        run = lab_.sized(hm.window_sizes(order))
        sharpes.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
        gaps.append(mm.log_gap(list(run.returns), control))
        bar.step()
    shifted = []
    for order in shifts:
        run = lab_.sized(hm.window_sizes(order))
        shifted.append(cm.risk(list(run.returns), bills, dd_se=False)["excess_sharpe"])
        bar.step()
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


def window_lines(lab_: Lab, bills: list[float]) -> list[dict[str, Any]]:  # pragma: no cover
    """The rule with other windows: a diagnostic, not trials.

    Each window's run is set beside a constant-size run at that run's own mean exposure.

    Args:
        lab_: The lab.
        bills: The daily bill returns.

    Returns:
        A ``window`` line for each window.
    """
    out, n = [], len(lab_.days)
    for months in WINDOWS:
        flags = hm.in_window(lab_.days, lab_.halvings, months * hm.HOURS_PER_MONTH)
        gated = lab_.sized(hm.window_sizes(flags))
        mean = exposure(gated)
        flat = lab_.sized([mean] * n)
        g = cm.risk(list(gated.returns), bills, dd_se=False)
        f = cm.risk(list(flat.returns), bills, dd_se=False)
        out.append({"experiment": "window", "months": months, "exposure": mean,
                    "excess_sharpe": g["excess_sharpe"], "flat_sharpe": f["excess_sharpe"],
                    "a_year": g["a_year"], "flat_a_year": f["a_year"], "max_dd": g["max_dd"],
                    "flat_max_dd": f["max_dd"],
                    "log_gap": mm.log_gap(list(gated.returns), list(flat.returns)),
                    "registered": months == 18})  # fmt: skip
    return out


def summary_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """The costs' share of the rule's and the control's results, the curves, and the paper
    trade's length.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        The ``costs`` lines, the ``curves`` line and the ``paper_trade`` lines.
    """
    out: list[dict[str, Any]] = []
    for name in ("rule", "control"):
        shares = cm.cost_share(list(runs[f"{name}-gross"].returns), list(runs[name].returns))
        out.append({"experiment": "costs", "name": name, **shares,
                    "turnover": runs[name].turnover})  # fmt: skip
    times = runs["rule"].times
    out.append({"experiment": "curves",
                **{k: cm.weekly(times, runs[k].returns) for k in NAMES}})  # fmt: skip
    sr = {k: cm.risk(list(runs[k].returns), bills, dd_se=False)["excess_sharpe"]
          for k in ("rule", "control", "btc")}  # fmt: skip
    for span, sharpe in (("rule", sr["rule"]), ("rule over control", sr["rule"] - sr["control"]),
                         ("rule over btc", sr["rule"] - sr["btc"])):  # fmt: skip
        out.append({"experiment": "paper_trade", "span": span, "sharpe": sharpe,
                    "years": cm.paper_trade_years(sharpe) if sharpe > 0 else None})  # fmt: skip
    return out


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    print("running the rule and checking it against the record", file=sys.stderr, flush=True)
    lab_ = lab(recorded)
    print("running the control, the inverted gate and bitcoin", file=sys.stderr, flush=True)
    runs = all_runs(lab_)
    bills = list(runs["rule"].bills)
    lines = [record_line(recorded), *run_lines(runs, bills), *month_lines(lab_, runs),
             *gap_lines(runs, bills), *window_lines(lab_, bills), *summary_lines(runs, bills),
             placebo_line(lab_, runs, bills)]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
