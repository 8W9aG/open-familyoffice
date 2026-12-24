"""Run the experiments of the paper on the strategy ``vwehx-lending-standards`` (#1855).

Each run uses the harness's own market, policy and simulation. It reads the bars that
``scripts/backtest.py vwehx-lending-standards`` pulled into its local store. The net run must
match the recorded backtest (``backtests/vwehx-lending-standards.json``) on each day. So the
gross run and the nulls use the same rule and the same days. The results go to
``papers/vwehx-lending-standards/results.jsonl``:

    uv run python scripts/backtest.py vwehx-lending-standards
    uv run python scripts/lending_experiments.py
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import lending_model as lm  # noqa: E402
from cryptovol_experiments import (  # noqa: E402
    check_speed,
    exposure,
    free,
    own_fees_off,
    scaled,
    unspread,
)

from open_familyoffice import units  # noqa: E402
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
UNIT = "vwehx-lending-standards"
FIRST = "hyg-lending-standards"  # the first trial of the family, on HYG from 2007
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
FUND = "VWEHX"
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SPAN_LAGS = 10  # the Newey–West lags of the spanning regression: ⌊4(T/100)^(2/9)⌋ at T = 9,108
MONTH = 21  # the trading days of a block for the Sharpe ratio from monthly returns
REPS = 10_000  # the random orders of the permutation null
SEED = 0  # their seed
SPLIT = "2006-12-31"  # the end of the year that Lown and Morgan (2006) were published
CRISIS = ("2007-07-01", "2009-12-31")  # the financial crisis, which the thesis leaves out
# The credit cycles of the unit's thesis, each from its first to its last day.
CYCLES = (("1990-1992", "1990-10-02", "1992-12-31"), ("1998-2002", "1998-01-01", "2002-12-31"),
          ("2007-2009", "2007-01-01", "2009-12-31"), ("2020", "2020-01-01", "2020-12-31"),
          ("2022-2023", "2022-01-01", "2023-12-31"))  # fmt: skip
# The spans for the Sharpe ratios: before and after the source, and from 2010.
SPANS = (("1990-2006", "1990-10-02", SPLIT), ("2007-2026", "2007-01-01", "2026-12-31"),
         ("2010-2026", "2010-01-01", "2026-12-31"))  # fmt: skip
NAMES = ("rule-net", "hold", "matched", "late-net")  # the runs that each span reports
Policy = Callable[[datetime, dict[str, float]], dict[str, float]]


def years_per(times: list[str]) -> float:
    """The periods in a year: the number of periods over the calendar years they span.

    The harness's summary annualises the same way (``labels.summary``).

    Args:
        times: The end of each period.

    Returns:
        The periods a year.
    """
    first, last = datetime.fromisoformat(times[0]), datetime.fromisoformat(times[-1])
    return len(times) / ((last - first).days / 365.25)


def late(policy: Policy) -> Policy:
    """The policy, one decision late: each call returns the targets of the call before.

    The first call holds bills. The rule reads each survey before 2010 from an estimated
    release date. A decision one quarter late shows how much the result rests on that date.

    Args:
        policy: The policy, which the harness calls once a quarter.

    Returns:
        The late policy.
    """
    before: list[dict[str, float]] = [{}]

    def lagged(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The targets of the call before this one.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        before.append(policy(now, drifted))
        return before.pop(0)

    return lagged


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

    def run(self, pol: Policy, market: Market | None = None, *, gross: bool = False,
            horizon: str | None = "unit") -> Run:  # fmt: skip
        """Simulate a policy on the unit's capital.

        Args:
            pol: The policy.
            market: The market, or None for the unit's.
            gross: Whether to run with no fee.
            horizon: When it acts: "unit" for the unit's horizon, or None for every day.

        Returns:
            The run.
        """
        model = free(self.settings.venue) if gross else self.settings.venue
        when = self.unit.horizon if horizon == "unit" else horizon
        return simulate(market or self.m, pol, model, self.settings.capital, when)


def lab(recorded: dict[str, Any],  # pragma: no cover (harness and local store)
        unit_id: str = UNIT) -> Lab:  # fmt: skip
    """Load the unit and its market, as of its recorded run.

    Args:
        recorded: The recorded backtest.
        unit_id: The strategy. ``scripts/cpi_easing_experiments.py`` gives another one.

    Returns:
        The lab.
    """
    registry = units.load()
    unit = registry.strategies[unit_id]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(CACHE / unit_id), [unit])
    at = datetime.fromisoformat(recorded["run"])
    m = strategy_market(registry, data, unit, at, settings)
    return Lab(unit, settings, m, strategy_policy(registry, unit, data, targets_for(unit),
                                                  settings.feed))  # fmt: skip


def all_runs(lab_: Lab,  # pragma: no cover (harness and local store)
             recorded: dict[str, Any],
             fund: str = FUND) -> tuple[dict[str, Run], list[str]]:  # fmt: skip
    """The rule net and gross, the fund held, the fund at the rule's mean exposure, and late.

    Args:
        lab_: The lab.
        recorded: The recorded backtest, which the net run must match.
        fund: The one ticker that the rule holds.

    Returns:
        Each run by its name, and the day of each of the rule's decisions.

    Raises:
        SystemExit: The net run differs from the record, or a run's days differ.
    """
    decided: list[str] = []

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The unit's targets, with the day of the decision kept.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        decided.append(now.isoformat()[:10])
        return lab_.policy(now, drifted)

    m = lab_.m
    runs = {"rule-net": lab_.run(spy),
            "rule-gross": lab_.run(lab_.policy, own_fees_off(unspread(m)), gross=True),
            "hold": lab_.run(buy_and_hold([fund], m), horizon=None),
            "late-net": lab_.run(late(lab_.policy))}  # fmt: skip
    worst = max(abs(a - b[1]) for a, b in zip(runs["rule-net"].returns, recorded["series"],
                                              strict=True))  # fmt: skip
    if worst > TOLERANCE:
        raise SystemExit(f"the net run differs from the recorded backtest by {worst:.2e}")
    exp = exposure(runs["rule-net"])
    runs["matched"] = lab_.run(scaled([fund], m, sum(exp) / len(exp)))
    for name, run in runs.items():
        if run.times != runs["rule-net"].times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs, decided


def run_lines(runs: dict[str, Run], bills: list[float], ann: float) -> list[dict[str, Any]]:
    """Each run's measures, and the spanning regression of the rule on the fund.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.
        ann: The periods in a year.

    Returns:
        A line for each run, then one for the regression.
    """
    out = []
    times = runs["rule-net"].times
    for name, run in runs.items():
        print(f"measuring {name}", file=sys.stderr, flush=True)  # (#1120)
        ex = exposure(run)
        excess = [r - b for r, b in zip(run.returns, bills, strict=True)]
        monthly = lm.excess_sharpe(lm.blocks(run.returns, MONTH), lm.blocks(bills, MONTH),
                                   ann / MONTH)  # fmt: skip
        out.append({"experiment": "run", "name": name, "start": times[0][:10],
                    "end": times[-1][:10], **cm.risk(run.returns, bills, ann=ann),
                    "mean_gross": sum(ex) / len(ex), "turnover": run.turnover,
                    "rho1": lm.autocorrelation(excess),
                    "rho1_monthly": lm.autocorrelation(lm.blocks(excess, MONTH)),
                    "monthly_sharpe": monthly})  # fmt: skip
    excess = {k: [r - b for r, b in zip(v.returns, bills, strict=True)] for k, v in runs.items()}
    got = cm.spanning(excess["rule-net"], excess["hold"], lags=SPAN_LAGS, ann=ann)
    out.append({"experiment": "spanning", "managed": "rule-net", "base": "hold", **got})
    return out


def record_line(recorded: dict[str, Any], first: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, its checks and its split, and the first trial's.

    Args:
        recorded: The recorded backtest.
        first: The first trial's recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    oos = recorded["out of sample"]
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": recorded["verdict"],
            "dsr": recorded["metrics"]["dsr"], "trials": 2, "run": recorded["run"][:10],
            "fingerprint": recorded["fingerprint"], "split": oos["split"],
            "before": oos["before"], "after": oos["after"],
            "sharpe": recorded["strategy, net"]["sharpe"],
            "hold_sharpe": recorded["buy and hold"]["sharpe"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks),
            "first": {"unit": FIRST, "verdict": first["verdict"], "start": first["start"][:10],
                      "end": first["end"][:10], "net": first["strategy, net"],
                      "hold": first["buy and hold"]}}  # fmt: skip


def cost_line(runs: dict[str, Run], ann: float) -> dict[str, Any]:
    """The costs' share of the result.

    Args:
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.

    Returns:
        The line.
    """
    gross, net = runs["rule-gross"].returns, runs["rule-net"].returns
    trades = len(runs["rule-net"].trades)
    return {"experiment": "costs", "check_share": check_speed(runs["rule-net"]),
            "trades": trades, **cm.cost_share(gross, net, ann=ann)}  # fmt: skip


def timing_lines(runs: dict[str, Run], decided: list[str], ann: float) -> list[dict[str, Any]]:
    """The quarters by state, and the rule's place among the timing nulls.

    Both nulls run before costs, so they set the rule's gross run against them.

    Args:
        runs: The runs (:func:`all_runs`).
        decided: The day of each of the rule's decisions.
        ann: The periods in a year.

    Returns:
        The quarters' line, then a line for each null.

    Raises:
        SystemExit: The timed returns don't rebuild the gross run.
    """
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    asset = list(runs["hold"].returns)
    segs = lm.segments(times, decided)
    states = [bool(runs["rule-net"].held[start]) for start, _ in segs]
    gross = lm.timed(asset, bills, segs, states)
    rule = lm.excess_sharpe(runs["rule-gross"].returns, bills, ann)
    if abs(lm.excess_sharpe(gross, bills, ann) - rule) > 0.01:
        raise SystemExit("the timed returns don't rebuild the rule's gross run")
    rows = lm.segment_rows(times, asset, bills, segs, states)
    print("running the timing nulls", file=sys.stderr, flush=True)  # (#1120)
    shifts = lm.shift_null(asset, bills, segs, states, ann)
    perms = lm.permutation_null(asset, bills, segs, states, ann, reps=REPS, seed=SEED)
    return [{"experiment": "quarters", "rows": rows, **lm.split_by_state(rows)},
            {"experiment": "null", "null": "shift", "rule": rule,
             **lm.null_summary(rule, shifts), "values": [round(x, 4) for x in shifts]},
            {"experiment": "null", "null": "permutation", "rule": rule, "seed": SEED,
             **lm.null_summary(rule, perms)}]  # fmt: skip


Window = tuple[str, str, str]  # a label, the first day and the last day


def window_lines(runs: dict[str, Run], ann: float, cycles: Sequence[Window] = CYCLES,
                 spans: Sequence[Window] = SPANS,
                 left_out: Sequence[Window] = (("without the crisis", *CRISIS),),
                 names: Sequence[str] = NAMES) -> list[dict[str, Any]]:  # fmt: skip
    """The cycles' returns and drawdowns, and the spans' Sharpe ratios.

    Args:
        runs: The runs (:func:`all_runs`).
        ann: The periods in a year.
        cycles: The windows that give each run's return and drawdown.
        spans: The windows that give each run's Sharpe ratio over bills.
        left_out: The windows that the whole span leaves out, one line each.
        names: The runs that each line reports.

    Returns:
        A line for each cycle, each span, and each window left out of the whole span.
    """
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    out: list[dict[str, Any]] = []
    # The cycles give each run's return and drawdown, since a crisis is a fall, not a ratio.
    for label, start, end in cycles:
        row: dict[str, Any] = {"experiment": "cycle", "window": label}
        for name in names:
            row[name] = cm.window_return(times, runs[name].returns, start, end)
        out.append(row)
    # The spans give Sharpe ratios over bills, on the bills of the same days.
    for label, start, end in spans:
        row = {"experiment": "span", "window": label}
        b = lm.inside(times, bills, start, end)
        for name in names:
            r = lm.inside(times, runs[name].returns, start, end)
            row[name] = {"excess_sharpe": lm.excess_sharpe(r, b, ann), "days": len(r)}
        out.append(row)
    # The whole span with one window left out, such as the thesis's test without the crisis.
    for label, start, end in left_out:
        row = {"experiment": "span", "window": label, "left_out": [start, end]}
        b = lm.outside(times, bills, start, end)
        for name in names:
            r = lm.outside(times, runs[name].returns, start, end)
            row[name] = {"excess_sharpe": lm.excess_sharpe(r, b, ann), "days": len(r)}
        out.append(row)
    return out


CURVES = ("rule-net", "hold", "matched")  # the runs that the wealth figure draws


def curve_line(runs: dict[str, Run], decided: list[str], every: int = 5,
               keys: Sequence[str] = CURVES) -> dict[str, Any]:  # fmt: skip
    """The wealth and drawdown of each run in ``keys``, and the rule's states.

    Args:
        runs: The runs (:func:`all_runs`).
        decided: The day of each of the rule's decisions.
        every: The step between the points of each path, in trading days.
        keys: The runs to give a path. The rule's states come from ``rule-net``.

    Returns:
        The line. ``states`` gives each decision's first day and whether it holds the fund.
    """
    times = runs["rule-net"].times
    segs = lm.segments(times, decided)
    states = [[times[s][:10], bool(runs["rule-net"].held[s])] for s, _ in segs]
    paths = {k: cm.weekly(times, runs[k].returns, every=every)
             for k in keys}  # fmt: skip
    return {"experiment": "curves", "states": states, **paths}


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    first = json.loads((ROOT / "backtests" / f"{FIRST}.json").read_text())
    lab_ = lab(recorded)
    print("running the rule, the fund and the nulls", file=sys.stderr, flush=True)  # (#1120)
    runs, decided = all_runs(lab_, recorded)
    bills = list(runs["rule-net"].bills)
    ann = years_per(list(runs["rule-net"].times))
    lines = [*run_lines(runs, bills, ann), record_line(recorded, first), cost_line(runs, ann),
             *timing_lines(runs, decided, ann), *window_lines(runs, ann)]  # fmt: skip
    rule = next(x for x in lines if x.get("name") == "rule-net")
    sharpe = rule["excess_sharpe"]
    lines.append({"experiment": "paper_trade", "sharpe": sharpe, "ann": ann,
                  "years": cm.paper_trade_years(sharpe),
                  "years_half": cm.paper_trade_years(sharpe / 2),
                  "monthly_sharpe": rule["monthly_sharpe"],
                  "years_monthly": cm.paper_trade_years(rule["monthly_sharpe"])})  # fmt: skip
    lines.append(curve_line(runs, decided))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
