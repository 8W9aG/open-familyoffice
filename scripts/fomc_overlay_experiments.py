"""Run the experiments of the paper on the strategy ``pre-fomc-drift-overlay`` (#1856).

Each run uses the harness's own market, policy and simulation. It reads the bars that
``scripts/backtest.py pre-fomc-drift-overlay`` pulled into its local store. The net run must
match the recorded backtest (``backtests/pre-fomc-drift-overlay.json``) on each day. So the
other runs use the same rule and the same days. The results go to
``papers/pre-fomc-drift-overlay/results.jsonl``:

    uv run python scripts/backtest.py pre-fomc-drift-overlay
    uv run python scripts/fomc_overlay_experiments.py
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
import fomc_overlay_model as fm  # noqa: E402
from cryptovol_experiments import check_speed, exposure, free, own_fees_off, scaled, unspread  # noqa: E402
from lending_experiments import Policy, years_per  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold  # noqa: E402
from open_familyoffice.evaluation.harness import (  # noqa: E402
    CAPITAL,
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
UNIT = "pre-fomc-drift-overlay"
FAMILY = ("pre-fomc-drift", "pre-fomc-drift-levered", "fomc-cycle-even-weeks")  # earlier trials
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
BASE, EXTRA = "SPY", "IVV"  # the fund held on every day, and the fund held on the eves
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SPAN_LAGS = 9  # the Newey–West lags: ⌊4(T/100)^(2/9)⌋ at T = 8,261
REPS = 10_000  # the random draws of the placebo days
SEED = 0  # their seed
SPLIT = "2011-03-31"  # the end of Lucca and Moench's (2015) sample, which the unit's spec names
IVV_START = "2000-05-22"  # IVV's first return in the run; the rule holds no extra unit before
# The spans for the decomposition and the Sharpe ratios.
SPANS = (("1994-2000", "1994-01-01", "2000-05-21"), ("2000-2011", IVV_START, SPLIT),
         ("2011-2026", "2011-04-01", "2026-12-31"), ("2011-2015", "2011-04-01", "2015-12-31"),
         ("2016-2020", "2016-01-01", "2020-12-31"), ("2021-2026", "2021-01-01", "2026-12-31"),
         ("all", "1994-01-01", "2026-12-31"))  # fmt: skip
# The spans of the eves' own numbers: from IVV's start, and the spans above. Then the years
# before the crisis, the crisis, and the years since 2016.
EVE_SPANS = (("2000-2026", IVV_START, "2026-12-31"), *SPANS[1:6],
             ("2000-2007", IVV_START, "2007-12-31"), ("2008-2010", "2008-01-01", "2010-12-31"),
             ("2016-2026", "2016-01-01", "2026-12-31"))  # fmt: skip
LARGEST = 6  # the eves with the largest net addition that the results list
NAMES = ("rule-net", "spy1-net", "hold")  # the runs that each span reports
NEIGHBOURS = (-1, 1)  # the shifts of the eves that the paper reports by name: the day before, after


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """The unit, its market and its policy, to run variants on.

    Attributes:
        unit: The registered unit.
        settings: The venue and the tax regime of its recorded run.
        m: Its market, with the spreads and the fees.
        policy: The harness's policy of the unit.
    """

    unit: units.Strategy
    settings: Settings
    m: Market
    policy: Policy

    def run(self, pol: Policy, *, gross: bool = False, horizon: str | None = "unit") -> Run:
        """Simulate a policy on the unit's capital.

        Args:
            pol: The policy.
            gross: Whether to run with no fee and no spread.
            horizon: When it acts: "unit" for the unit's horizon, or None for every day.

        Returns:
            The run.
        """
        model = free(self.settings.venue) if gross else self.settings.venue
        m = own_fees_off(unspread(self.m)) if gross else self.m
        when = self.unit.horizon if horizon == "unit" else horizon
        return simulate(m, pol, model, self.settings.capital, when)


def lab(recorded: dict[str, Any]) -> Lab:  # pragma: no cover (harness and local store)
    """Load the unit and its market, as of its recorded run.

    Args:
        recorded: The recorded backtest.

    Returns:
        The lab.
    """
    registry = units.load()
    unit = registry.strategies[UNIT]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(CACHE / UNIT), [unit])
    m = strategy_market(registry, data, unit, datetime.fromisoformat(recorded["run"]), settings)
    return Lab(unit, settings, m, strategy_policy(registry, unit, data, targets_for(unit),
                                                  settings.feed))  # fmt: skip


def all_runs(lab_: Lab, recorded: dict[str, Any]) -> dict[str, Run]:  # pragma: no cover
    """The rule net and gross, SPY held, SPY at a weight of 1 net and gross, and IVV at 1.

    Args:
        lab_: The lab.
        recorded: The recorded backtest, which the net run must match.

    Returns:
        Each run by its name.

    Raises:
        SystemExit: The net run differs from the record, or a run's days differ.
    """
    m, runs = lab_.m, {}
    for name, pol, gross in (("rule-net", lab_.policy, False), ("rule-gross", lab_.policy, True),
                             ("spy1-net", scaled([BASE], m, 1.0), False),
                             ("spy1-gross", scaled([BASE], m, 1.0), True),
                             ("ivv1-gross", scaled([EXTRA], m, 1.0), True)):  # fmt: skip
        print(f"running {name}", file=sys.stderr, flush=True)  # (#1120)
        runs[name] = lab_.run(pol, gross=gross)
    print("running hold", file=sys.stderr, flush=True)
    runs["hold"] = lab_.run(buy_and_hold([BASE], m), horizon=None)
    worst = max(abs(a - b[1]) for a, b in zip(runs["rule-net"].returns, recorded["series"],
                                              strict=True))  # fmt: skip
    if worst > TOLERANCE:
        raise SystemExit(f"the net run differs from the recorded backtest by {worst:.2e}")
    for name, run in runs.items():
        if run.times != runs["rule-net"].times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def eves(run: Run) -> list[bool]:
    """The days on which the run holds the extra unit.

    Args:
        run: The rule's run.

    Returns:
        One flag for each day.
    """
    return [h.get(EXTRA, 0.0) > 0 for h in run.held]


def run_lines(runs: dict[str, Run], ann: float) -> list[dict[str, Any]]:
    """Each run's measures, and the regressions of the rule on SPY held and on SPY at 1.

    Args:
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.

    Returns:
        A line for each run that the paper reports, then one for each regression.
    """
    out = []
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    for name in ("rule-net", "rule-gross", "spy1-net", "hold"):
        print(f"measuring {name}", file=sys.stderr, flush=True)  # (#1120)
        run, ex = runs[name], exposure(runs[name])
        out.append({"experiment": "run", "name": name, "start": times[0][:10],
                    "end": times[-1][:10], **cm.risk(run.returns, bills, ann=ann),
                    "mean_gross": sum(ex) / len(ex), "turnover": run.turnover,
                    "financing": run.financing / CAPITAL})  # fmt: skip
    excess = {k: [r - b for r, b in zip(v.returns, bills, strict=True)] for k, v in runs.items()}
    for base in ("hold", "spy1-net"):
        got = cm.spanning(excess["rule-net"], excess[base], lags=SPAN_LAGS, ann=ann)
        out.append({"experiment": "spanning", "managed": "rule-net", "base": base, **got})
    return out


def record_line(recorded: dict[str, Any], family: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The recorded backtest's verdict, its checks and its split, and the earlier trials'.

    Args:
        recorded: The recorded backtest.
        family: The earlier trials' recorded backtests, by unit.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": recorded["verdict"],
            "dsr": recorded["metrics"]["dsr"], "trials": 1 + len(family),
            "run": recorded["run"][:10], "fingerprint": recorded["fingerprint"],
            "periods": recorded["periods"], "out_of_sample": recorded["out of sample"],
            "net": recorded["strategy, net"], "benchmark": recorded["buy and hold"],
            "metrics": recorded["metrics"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks),
            "family": [{"unit": k, "verdict": v["verdict"], "net": v["strategy, net"]}
                       for k, v in family.items()]}  # fmt: skip


def decomposition_lines(runs: dict[str, Run], ann: float) -> list[dict[str, Any]]:
    """The excess over SPY held, split into the eves' part and the benchmark's drift.

    The rule less SPY at 1 is what the eves add. SPY at 1 less SPY held ("exposure") is what full
    exposure adds against a buy and hold whose dividends stay in cash.

    Args:
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.

    Returns:
        A line for each span, with each part as a yearly rate and each run's Sharpe ratio.
    """
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    r = {k: runs[k].returns for k in NAMES}
    mask = eves(runs["rule-net"])
    out = []
    for label, start, end in SPANS:
        cut = {k: fm.inside(times, v, start, end) for k, v in r.items()}
        b = fm.inside(times, bills, start, end)
        gap = {
            "eves": [x - y for x, y in zip(cut["rule-net"], cut["spy1-net"], strict=True)],
            "exposure": [x - y for x, y in zip(cut["spy1-net"], cut["hold"], strict=True)],
            "excess": [x - y for x, y in zip(cut["rule-net"], cut["hold"], strict=True)],
        }
        out.append({"experiment": "span", "window": label, "start": start, "end": end,
                    "days": len(b), "eves": sum(fm.inside(times, mask, start, end)),
                    **{f"{k}_a_year": fm.a_year(v, ann) for k, v in gap.items()},
                    "sharpe": {k: fm.excess_sharpe(v, b, ann)
                               for k, v in cut.items()}})  # fmt: skip
    return out


def eve_lines(runs: dict[str, Run], ann: float) -> list[dict[str, Any]]:
    """SPY's return on the eves against other days, and the extra unit's drift, by span.

    Args:
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.

    Returns:
        A line for each span from IVV's start, and a line of each eve's own numbers.
    """
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    mask = eves(runs["rule-net"])
    spy = list(runs["spy1-gross"].returns)
    extra = extra_of(runs)
    net_gap = [a - b for a, b in zip(runs["rule-net"].returns, runs["spy1-net"].returns,
                                     strict=True)]  # fmt: skip
    out: list[dict[str, Any]] = []
    for label, start, end in EVE_SPANS:
        m = fm.inside(times, mask, start, end)
        on = [x for x, k in zip(fm.inside(times, extra, start, end), m, strict=True) if k]
        net = [x for x, k in zip(fm.inside(times, net_gap, start, end), m, strict=True) if k]
        out.append({"experiment": "eves", "window": label,
                    "spy": fm.day_stats(fm.inside(times, spy, start, end), m),
                    "extra_mean": sum(on) / len(on), "net_mean": sum(net) / len(net),
                    "net_sum": sum(net),
                    "eves_a_year": len(on) / len(m) * ann})  # fmt: skip
    rows = [
        [t[:10], round(s, 6), round(e, 6), round(g, 6)]
        for t, s, e, g, k in zip(times, spy, extra, net_gap, mask, strict=True)
        if k
    ]
    largest = sorted(rows, key=lambda r: -r[3])[:LARGEST]
    out.append({"experiment": "eve_days", "rows": rows, "largest": largest,
                "bills": sum(bills) / len(bills)})  # fmt: skip
    return out


def extra_of(runs: dict[str, Run]) -> list[float]:
    """IVV's daily return over the bill rate and the margin spread, before costs.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        One return for each day.
    """
    venue = VENUES["ibkr-us-stocks"]
    run = runs["rule-net"]
    return fm.extra_returns(run.times, runs["ivv1-gross"].returns, run.bills,
                            venue.margin_spread, venue.days_in_year)  # fmt: skip


def null_lines(runs: dict[str, Run], ann: float) -> list[dict[str, Any]]:
    """The rule before costs against the extra unit on shifted and on random days.

    The nulls run from IVV's start, the first day that the rule can hold the extra unit.

    Args:
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.

    Returns:
        A line for each null, then one for the named neighbours.

    Raises:
        SystemExit: The rebuilt returns don't match the rule's gross run.
    """
    times = runs["rule-net"].times
    first = next(i for i, t in enumerate(times) if t[:10] >= IVV_START)
    base = list(runs["spy1-gross"].returns)[first:]
    extra = extra_of(runs)[first:]
    bills = list(runs["rule-net"].bills)[first:]
    mask = eves(runs["rule-net"])[first:]
    gross = list(runs["rule-gross"].returns)[first:]
    worst = max(abs(a - b) for a, b in zip(fm.overlay(base, extra, mask), gross, strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the rebuilt returns differ from the gross run by {worst:.2e}")
    rule = fm.excess_sharpe(gross, bills, ann)
    if (
        abs(fm.Book(base, extra, bills, ann).sharpe([i for i, k in enumerate(mask) if k]) - rule)
        > 1e-6
    ):
        raise SystemExit("the fast Sharpe ratio differs from the rebuilt one")
    print("running the placebo nulls", file=sys.stderr, flush=True)  # (#1120)
    n = len(mask)
    shifts = [k for k in range(1, n) if k not in (1, n - 1)]
    book = fm.Book(base, extra, bills, ann)
    shifted = fm.shift_null(book, mask, shifts=shifts)
    drawn = fm.random_null(book, mask, reps=REPS, seed=SEED)
    near = {str(k): fm.shift_null(book, mask, shifts=[k % n])[0] for k in NEIGHBOURS}
    return [{"experiment": "null", "null": "shift", "rule": rule, "start": times[first][:10],
             **fm.null_summary(rule, shifted)},
            {"experiment": "null", "null": "random", "rule": rule, "seed": SEED,
             **fm.null_summary(rule, drawn), "values": [round(x, 4) for x in drawn]},
            {"experiment": "neighbours", "rule": rule, "base": fm.excess_sharpe(base, bills, ann),
             "shifts": near, "worst": worst}]  # fmt: skip


def cost_line(runs: dict[str, Run], ann: float) -> dict[str, Any]:
    """The costs' share of the result, the trades and the financing.

    Args:
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.

    Returns:
        The line.
    """
    gross, net = runs["rule-gross"].returns, runs["rule-net"].returns
    return {"experiment": "costs", "check_share": check_speed(runs["rule-net"]),
            "trades": len(runs["rule-net"].trades),
            "financing": runs["rule-net"].financing / CAPITAL,
            **cm.cost_share(gross, net, ann=ann)}  # fmt: skip


def paper_trade_line(lines: list[dict[str, Any]], runs: dict[str, Run],
                     ann: float) -> dict[str, Any]:  # fmt: skip
    """The years of paper trade that the rule's own Sharpe ratio and its edge over SPY need.

    The edge is the rule's daily return less SPY at 1, net; its ratio is an information
    ratio. Each span from IVV's start gives one.

    Args:
        lines: The results so far.
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.

    Returns:
        The line.
    """
    times = runs["rule-net"].times
    gap = [a - b for a, b in zip(runs["rule-net"].returns, runs["spy1-net"].returns,
                                 strict=True)]  # fmt: skip
    rule = next(x for x in lines if x.get("name") == "rule-net")["excess_sharpe"]
    edge = {}
    for label, start, end in (("2000-2026", IVV_START, "2026-12-31"), SPANS[1], SPANS[2]):
        g = fm.inside(times, gap, start, end)
        ir = fm.excess_sharpe(g, [0.0] * len(g), ann)
        edge[label] = {"ir": ir, "years": cm.paper_trade_years(ir) if ir > 0 else None}
    return {"experiment": "paper_trade", "ann": ann, "sharpe": rule,
            "years": cm.paper_trade_years(rule), "edge": edge}  # fmt: skip


def curve_line(runs: dict[str, Run]) -> dict[str, Any]:
    """The weekly wealth and drawdown of the rule, SPY at 1 and SPY held.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line.
    """
    times = runs["rule-net"].times
    return {"experiment": "curves",
            **{k: cm.weekly(times, runs[k].returns, every=5) for k in NAMES}}  # fmt: skip


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    family = {k: json.loads((ROOT / "backtests" / f"{k}.json").read_text()) for k in FAMILY}
    lab_ = lab(recorded)
    runs = all_runs(lab_, recorded)
    ann = years_per(list(runs["rule-net"].times))
    lines = [*run_lines(runs, ann), record_line(recorded, family), cost_line(runs, ann),
             *decomposition_lines(runs, ann), *eve_lines(runs, ann),
             *null_lines(runs, ann)]  # fmt: skip
    lines.append(paper_trade_line(lines, runs, ann))
    lines.append(curve_line(runs))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
