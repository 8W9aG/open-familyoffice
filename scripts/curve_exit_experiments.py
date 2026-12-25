"""Run the experiments of the paper on the strategy ``vwehx-curve-inversion-exit`` (#2570).

Each run uses the harness's own market, policy and simulation, as in
``scripts/lending_experiments.py``, whose runs, nulls and cost measures this script uses. It
reads the bars that ``scripts/backtest.py`` pulled into the units' local stores. The net run
must match the recorded backtest (``backtests/vwehx-curve-inversion-exit.json``) on each day.
The check on HYG reads HYG's bars from the store of ``hyg-lending-standards``. The results go
to ``papers/vwehx-curve-inversion-exit/results.jsonl``:

    uv run python scripts/backtest.py vwehx-curve-inversion-exit
    uv run python scripts/backtest.py hyg-lending-standards
    uv run python scripts/curve_exit_experiments.py
"""

from __future__ import annotations

import dataclasses
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, cast

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import curve_exit_model as xm  # noqa: E402
import lending_experiments as le  # noqa: E402
import lending_model as lm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold  # noqa: E402
from open_familyoffice.evaluation.harness import (  # noqa: E402
    Run,
    Settings,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "vwehx-curve-inversion-exit"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
SPREAD = units.Source("fred", "T10Y3M")
WINDOW = 252  # the values of the spread that the rule reads (its parameter ``window``)
OTHER = "HYG"  # the exchange-traded fund of the check on stale prices
OTHER_STORE = "hyg-lending-standards"  # the unit whose store holds its bars
AT_ZERO = -0.005  # a ``zero`` that lets a value of exactly 0.00 count as not inverted
SPLIT = "1998-12-31"  # the end of the year that Estrella and Mishkin (1998) were published
# The NBER recessions in the span, each from its peak month to its trough month.
RECESSIONS = (("1990-1991", "1990-07-01", "1991-03-31"),
              ("2001", "2001-03-01", "2001-11-30"),
              ("2007-2009", "2007-12-01", "2009-06-30"),
              ("2020", "2020-02-01", "2020-04-30"))  # fmt: skip
# The spans for the Sharpe ratios: before the source, after it, and HYG's span. The last
# span starts at the end of the last recession in which an exit gained.
SPANS = (("1983-1998", "1983-01-01", SPLIT), ("1999-2026", "1999-01-01", "2026-12-31"),
         ("2007-2026", "2007-07-03", "2026-12-31"),
         ("2009-2026", "2009-07-01", "2026-12-31"))  # fmt: skip
NAMES = ("rule-net", "hold", "matched", "late-net")  # the runs that each window reports
EVERY = 5  # keep one value of the spread in this many, for the figure


class _Both:  # pragma: no cover (local store)
    """A store that reads one ticker's bars from another unit's store, and the rest from one.

    Attributes:
        main: The store of most series.
        other: The store of the one ticker.
        symbol: That ticker's symbol.
    """

    def __init__(self, main: Store, other: Store, symbol: str) -> None:
        """Keep the two stores.

        Args:
            main: The store of most series.
            other: The store of the one ticker.
            symbol: That ticker's symbol.
        """
        self.main, self.other, self.symbol = main, other, symbol

    def records(self, source: units.Source, horizon: str = units.DAILY) -> list[dict[str, Any]]:
        """The lines of a series, from the store that holds it.

        Args:
            source: The series.
            horizon: The bars.

        Returns:
            The lines.
        """
        store = self.other if source.symbol == self.symbol else self.main
        return store.records(source, horizon)


def lab_for(registry: units.Registry, unit: units.Strategy, store: Store,
            at: datetime) -> le.Lab:  # pragma: no cover (harness and local store)  # fmt: skip
    """A unit's lab, on the given store, as of the recorded run.

    Args:
        registry: The registry.
        unit: The unit, or a variant of it.
        store: The store of its series.
        at: The recorded run's time.

    Returns:
        The lab.
    """
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, store, [unit])
    m = strategy_market(registry, data, unit, at, settings)
    return le.Lab(unit, settings, m, strategy_policy(registry, unit, data, targets_for(unit),
                                                     settings.feed))  # fmt: skip


def record_line(recorded: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, its checks, its split and its factor alpha.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    oos = recorded["out of sample"]
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": recorded["verdict"],
            "dsr": recorded["metrics"]["dsr"], "trials": 1, "run": recorded["run"][:10],
            "fingerprint": recorded["fingerprint"], "split": oos["split"],
            "before": oos["before"], "after": oos["after"],
            "start": recorded["start"][:10], "end": recorded["end"][:10],
            "net": recorded["strategy, net"], "hold": recorded["buy and hold"],
            "factors": recorded.get("factors"),
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def spread_series(store: Store) -> tuple[list[str], list[float]]:  # pragma: no cover (store)
    """The spread's daily values by their own dates.

    Args:
        store: The unit's store.

    Returns:
        The days and the values, in order, one value a day (the last line of a day wins).
    """
    by_day: dict[str, float] = {}
    for line in store.records(SPREAD):
        value = line["values"].get("value")
        if value is not None:
            by_day[line["time"][:10]] = float(value)
    days = sorted(by_day)
    return days, [by_day[d] for d in days]


def exit_lines(runs: dict[str, Run], decided: list[str], spread: tuple[list[str], list[float]],
               ann: float) -> list[dict[str, Any]]:  # fmt: skip
    """Each exit's returns and trigger, the sign test, and the ratios without each exit.

    Args:
        runs: The runs (``lending_experiments.all_runs``).
        decided: The day of each of the rule's decisions.
        spread: The spread's days and values.
        ann: The periods in a year.

    Returns:
        The exits' line, then a line for the ratios with one exit filled in.
    """
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    asset = list(runs["hold"].returns)
    segs = lm.segments(times, decided)
    states = [bool(runs["rule-net"].held[start]) for start, _ in segs]
    rows = xm.exit_rows(times, asset, bills, segs, states)
    for row in rows:
        row["trigger"] = xm.trigger(*spread, row["first"], WINDOW)
    wins = sum(r["gain"] > 0 for r in rows)
    gross = lm.excess_sharpe(lm.timed(asset, bills, segs, states), bills, ann)
    without = []
    for span, row in zip(xm.exits(states), rows, strict=True):
        filled = lm.timed(asset, bills, segs, xm.held_through(states, span))
        without.append({"first": row["first"], "excess_sharpe": lm.excess_sharpe(filled, bills,
                                                                                ann)})  # fmt: skip
    return [{"experiment": "exits", "rows": rows, "count": len(rows), "wins": wins,
             "sign_p": xm.sign_p(wins, len(rows))},
            {"experiment": "without", "gross": gross, "rows": without}]  # fmt: skip


def window_lines(runs: dict[str, Run], ann: float) -> list[dict[str, Any]]:
    """The recessions' returns and drawdowns, and the spans' Sharpe ratios.

    Args:
        runs: The runs (``lending_experiments.all_runs``).
        ann: The periods in a year.

    Returns:
        A line for each recession and each span.
    """
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    out: list[dict[str, Any]] = []
    for label, start, end in RECESSIONS:
        row: dict[str, Any] = {"experiment": "recession", "window": label, "from": start,
                               "to": end}  # fmt: skip
        for name in NAMES:
            row[name] = cm.window_return(times, runs[name].returns, start, end)
        out.append(row)
    for label, start, end in SPANS:
        row = {"experiment": "span", "window": label}
        b = lm.inside(times, bills, start, end)
        for name in NAMES:
            r = lm.inside(times, runs[name].returns, start, end)
            row[name] = {"excess_sharpe": lm.excess_sharpe(r, b, ann), "days": len(r)}
        out.append(row)
    return out


def measures(name: str, run: Run, ann: float, **extra: Any) -> dict[str, Any]:
    """A run's measures over bills, from daily and from monthly returns.

    Args:
        name: The run's name.
        run: The run.
        ann: The periods in a year.
        **extra: More fields for the line.

    Returns:
        The line.
    """
    bills = list(run.bills)
    excess = [r - b for r, b in zip(run.returns, bills, strict=True)]
    return {"experiment": "variant", "name": name, "start": run.times[0][:10],
            "end": run.times[-1][:10], **cm.risk(run.returns, bills, ann=ann),
            "monthly_sharpe": lm.excess_sharpe(lm.blocks(run.returns, le.MONTH),
                                               lm.blocks(bills, le.MONTH), ann / le.MONTH),
            "rho1": lm.autocorrelation(excess), "trades": len(run.trades), **extra}  # fmt: skip


def variant_lines(registry: units.Registry, lab_: le.Lab, store: Store,
                  at: datetime) -> list[dict[str, Any]]:  # pragma: no cover (harness)  # fmt: skip
    """The rule with a spread of exactly zero counted as not inverted, and the rule on HYG.

    Neither is a trial of the verdict: each checks one named weakness of the one trial.

    Args:
        registry: The registry.
        lab_: The unit's lab.
        store: The unit's store.
        at: The recorded run's time.

    Returns:
        A line for each run.
    """
    unit = lab_.unit
    at_zero = dataclasses.replace(unit, parameters={**unit.parameters, "zero": AT_ZERO})
    zero_lab = lab_for(registry, at_zero, store, at)
    run = lab_.run(zero_lab.policy)
    out = [measures("at-zero-net", run, le.years_per(list(run.times)), zero=AT_ZERO)]
    other = dataclasses.replace(unit, tickers=(OTHER,), benchmark=OTHER)
    both = cast(Store, _Both(store, Store(CACHE / OTHER_STORE), OTHER))
    other_lab = lab_for(registry, other, both, at)
    print(f"running the rule on {OTHER}", file=sys.stderr, flush=True)  # (#1120)
    for name, r in ((f"{OTHER.lower()}-net", other_lab.run(other_lab.policy)),
                    (f"{OTHER.lower()}-hold", other_lab.run(buy_and_hold([OTHER], other_lab.m),
                                                            horizon=None))):  # fmt: skip
        out.append(measures(name, r, le.years_per(list(r.times)), ticker=OTHER))
    return out


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    registry = units.load()
    store = Store(CACHE / UNIT)
    at = datetime.fromisoformat(recorded["run"])
    lab_ = lab_for(registry, registry.strategies[UNIT], store, at)
    print("running the rule, the fund and the nulls", file=sys.stderr, flush=True)  # (#1120)
    runs, decided = le.all_runs(lab_, recorded)
    bills = list(runs["rule-net"].bills)
    ann = le.years_per(list(runs["rule-net"].times))
    spread = spread_series(store)
    lines = [*le.run_lines(runs, bills, ann), record_line(recorded),
             le.cost_line(runs, ann), *le.timing_lines(runs, decided, ann),
             *exit_lines(runs, decided, spread, ann), *window_lines(runs, ann),
             *variant_lines(registry, lab_, store, at)]  # fmt: skip
    rule = next(x for x in lines if x.get("name") == "rule-net")
    sharpe = rule["excess_sharpe"]
    lines.append({"experiment": "paper_trade", "sharpe": sharpe, "ann": ann,
                  "years": cm.paper_trade_years(sharpe),
                  "years_half": cm.paper_trade_years(sharpe / 2),
                  "monthly_sharpe": rule["monthly_sharpe"],
                  "years_monthly": cm.paper_trade_years(rule["monthly_sharpe"])})  # fmt: skip
    curves = le.curve_line(runs, decided)
    curves["spread"] = xm.thin(*spread, EVERY)
    lines.append(curves)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
