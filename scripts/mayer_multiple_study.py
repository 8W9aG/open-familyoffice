"""Run the experiments of the paper on the strategy ``crypto-mayer-multiple`` (#2011).

Each run uses the harness's own market, policy and simulation, on the closes of the shared
local store that ``scripts/backtest.py`` reads. The rule's net run must match the recorded
backtest (``backtests/crypto-mayer-multiple.json``) on each day, or the study stops. No run
is recorded, so the study adds no trial to the family. The results go to
``papers/crypto-mayer-multiple/results.jsonl``:

    uv run python scripts/mayer_multiple_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402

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
UNIT = "crypto-mayer-multiple"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = CACHE / "shared"  # the shared local store, which holds both coins' daily closes
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
NO_CAP = 1e9  # a cap that no multiple reaches, so the gate never closes
CAPS = (2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.5)  # the sensitivity grid's caps
WINDOWS = (100, 150, 200, 250, 300)  # the sensitivity grid's windows, in days
PERIODS = (("2016-2017", "2016-04-01", "2017-12-31"), ("2018-2026", "2018-01-01", "2026-12-31"))
BLOCK = 30  # the bootstrap's block, in days
REPLICATES = 5000  # the bootstrap's replicates
SEED = 0  # the bootstrap's seed
# The attribution's chain, from the rule to the harness's 1/N: each step changes one thing.
CHAIN = ("rule", "no-cap", "equal-quarterly", "equal-daily")
Policy = Callable[[datetime, dict[str, float]], dict[str, float]]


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


def variant(unit: units.Strategy, *, cap: float, window: int) -> units.Strategy:
    """The unit with another cap and window.

    Args:
        unit: The registered unit.
        cap: The cap on the multiple.
        window: The mean's window, in days.

    Returns:
        The changed unit. It is never recorded, so it is not a trial.
    """
    return replace(unit, parameters={**unit.parameters, "cap": cap, "window": window})


@dataclass(frozen=True)
class Lab:  # pragma: no cover (harness and local store)
    """The registry, the unit, its stored series and its market, to run variants on.

    Attributes:
        registry: The registry.
        unit: The registered unit.
        data: Its series' stored lines.
        settings: The venue and the tax regime of its recorded run.
        m: Its market, with the spreads and the fees.
    """

    registry: units.Registry
    unit: units.Strategy
    data: Any
    settings: Settings
    m: Market

    def rule(self, u: units.Strategy, *, gross: bool = False) -> Run:
        """Simulate a version of the unit's rule.

        Args:
            u: The version.
            gross: True for no spread and no fee.

        Returns:
            The run.
        """
        pol = strategy_policy(self.registry, u, self.data, targets_for(u), self.settings.feed)
        return self.policy(pol, u.horizon, gross=gross)

    def policy(self, pol: Policy, horizon: str | None, *, gross: bool = False) -> Run:
        """Simulate a policy on the unit's capital.

        Args:
            pol: The policy.
            horizon: When it acts, or None for every day.
            gross: True for no spread and no fee.

        Returns:
            The run.
        """
        venue = self.settings.venue
        market, model = (bare(self.m), free(venue)) if gross else (self.m, venue)
        return simulate(market, pol, model, self.settings.capital, horizon)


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
    data = records(registry, Store(STORE), [unit])
    at = datetime.fromisoformat(recorded["run"])
    return Lab(registry, unit, data, settings, strategy_market(registry, data, unit, at, settings))


def all_runs(lab_: Lab, recorded: dict[str, Any]) -> dict[str, Run]:  # pragma: no cover
    """The rule, its no-cap twin and the benchmarks, net of costs, and the rule gross.

    Args:
        lab_: The lab.
        recorded: The recorded backtest, which the rule's net run must match.

    Returns:
        Each run by its name.

    Raises:
        SystemExit: The rule's net run differs from the record, or a run's days differ.
    """
    unit, m = lab_.unit, lab_.m
    tickers = list(unit.tickers)
    window = int(unit.parameters["window"])
    runs = {"rule": lab_.rule(unit), "rule-gross": lab_.rule(unit, gross=True),
            "no-cap": lab_.rule(variant(unit, cap=NO_CAP, window=window)),
            "equal-quarterly": lab_.policy(one_over_n(tickers, m), unit.horizon),
            "equal-daily": lab_.policy(one_over_n(tickers, m), None),
            "equal-quarterly-gross": lab_.policy(one_over_n(tickers, m), unit.horizon,
                                                 gross=True),
            "equal-daily-gross": lab_.policy(one_over_n(tickers, m), None, gross=True),
            "btc": lab_.policy(buy_and_hold(["BTC-USD"], m), None)}  # fmt: skip
    worst = max(abs(a - b[1]) for a, b in zip(runs["rule"].returns, recorded["series"],
                                              strict=True))  # fmt: skip
    if worst > TOLERANCE:
        raise SystemExit(f"the rule's run differs from the recorded backtest by {worst:.2e}")
    for name, run in runs.items():
        if run.times != runs["rule"].times:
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
    out = [risk_line(k, list(v.returns), bills, span="all") for k, v in runs.items()]
    for label, start, end in PERIODS:
        idx = [i for i, t in enumerate(times) if start <= t[:10] <= end]
        for name in ("rule", "no-cap", "equal-quarterly", "equal-daily", "btc"):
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
            "dsr", "beta, benchmark", "beta, market")  # fmt: skip
    return {"experiment": "record", "verdict": recorded["verdict"], "run": recorded["run"][:10],
            "start": recorded["start"][:10], "end": recorded["end"][:10],
            "periods": recorded["periods"], "fingerprint": recorded["fingerprint"],
            "trials": 1, "net": recorded["strategy, net"], "btc": recorded["buy and hold"],
            "one over n": recorded["1/N"], "metrics": {k: met[k] for k in keep},
            "factors": recorded.get("factors", {}),
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def closes_of(m: Market, tickers: list[str]) -> dict[str, dict[str, float]]:
    """Each coin's close at each of the market's times, keyed by the ISO time.

    Args:
        m: The market.
        tickers: The coins.

    Returns:
        The closes.
    """
    return {t: {d.isoformat(): v for d, v in m.closes[t].items()} for t in tickers}


def quarter_lines(runs: dict[str, Run], m: Market, unit: units.Strategy) -> list[dict]:
    """Each quarter's multiples, the coins left out, and each run's return.

    Args:
        runs: The runs (:func:`all_runs`).
        m: The market.
        unit: The registered unit.

    Returns:
        One ``quarter`` line a quarter.

    Raises:
        SystemExit: The market's times are not the runs' days with one time before them.
    """
    times = [t.isoformat() for t in m.times]
    if times[1:] != list(runs["rule"].times):
        raise SystemExit("the market's times don't line up with the runs' days")
    returns = {k: list(v.returns) for k, v in runs.items()}
    window, cap = int(unit.parameters["window"]), float(unit.parameters["cap"])
    rows = mm.quarter_rows(times, closes_of(m, list(unit.tickers)), returns, window, cap)
    quarters = [{"experiment": "quarter", **r} for r in rows]
    return [{"experiment": "gate", **mm.gate(rows)}, *quarters]


def attribution_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """The rule's excess over the harness's 1/N, split into steps, and the bootstrap gaps.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        The ``attribution`` line, then one ``bootstrap`` line for each benchmark.
    """
    returns = {k: list(v.returns) for k, v in runs.items()}
    steps = mm.attribution(returns, CHAIN)
    total = mm.log_gap(returns[CHAIN[0]], returns[CHAIN[-1]])
    # The quarterly reset's step, before costs: what is left of it is the daily book's costs.
    gross = mm.log_gap(returns["equal-quarterly-gross"], returns["equal-daily-gross"])
    out: list[dict[str, Any]] = [{"experiment": "attribution", "chain": list(CHAIN),
                                  "steps": steps, "total_log_gap": total,
                                  "reset_gross_log_gap": gross}]  # fmt: skip
    excess = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in returns.items()}
    for other in ("no-cap", "equal-quarterly", "equal-daily", "btc"):
        got = mm.sharpe_gap(excess["rule"], excess[other], block=BLOCK, replicates=REPLICATES,
                            seed=SEED)  # fmt: skip
        out.append({"experiment": "bootstrap", "against": other, "block": BLOCK,
                    "replicates": REPLICATES, "seed": SEED, **got})  # fmt: skip
    return out


def fill_lines(run: Run, m: Market, capital: float, last: str = "2018Q1") -> list[dict]:
    """The weights that the rule held over the first days of each quarter up to ``last``.

    The harness caps each fill at a share of the bar's traded volume, and trades the rest at
    the next bar (#1069). So a weight that differs from the target on a quarter's first days
    shows a fill that the cap cut.

    Args:
        run: The rule's run.
        m: The market.
        capital: The run's starting capital.
        last: The last quarter to give.

    Returns:
        One ``fills`` line a quarter: the capital at its start, and the weights held over
        each of its first four periods.
    """
    times = [t.isoformat() for t in m.times]
    out = []
    for label, start, _ in mm.quarter_starts(times[:-1]):
        if label > last:
            break
        wealth = capital * mm.compound(run.returns[:start]) + capital
        held = [{k: round(v, 4) for k, v in run.held[i].items()} for i in range(start, start + 4)]
        out.append({"experiment": "fills", "quarter": label, "capital": wealth, "held": held})
    return out


def grid_lines(lab_: Lab) -> list[dict[str, Any]]:  # pragma: no cover (harness)
    """The rule net of costs over :data:`CAPS` and :data:`WINDOWS`: a diagnostic, not trials.

    Each cell is set against the no-cap run with the same window. So both sides have the same
    warm-up, and only the cap differs.

    Args:
        lab_: The lab.

    Returns:
        A line for each pair.
    """
    print("running the sensitivity grid", file=sys.stderr, flush=True)  # (#1120)
    unit, out = lab_.unit, []
    times = [t.isoformat() for t in lab_.m.times]
    closes = closes_of(lab_.m, list(unit.tickers))
    for w in WINDOWS:
        base = lab_.rule(variant(unit, cap=NO_CAP, window=w))
        bills = list(base.bills)
        base_sr = cm.risk(base.returns, bills, dd_se=False)["excess_sharpe"]
        rows = mm.quarter_rows(times, closes, {}, w, NO_CAP)
        for cap in CAPS:
            run = lab_.rule(variant(unit, cap=cap, window=w))
            got = cm.risk(run.returns, bills, dd_se=False)
            closed = [[r["quarter"], t] for r in rows for t, v in r["multiple"].items()
                      if v is not None and v >= cap]  # fmt: skip
            mine = w == unit.parameters["window"] and cap == unit.parameters["cap"]
            out.append({"experiment": "grid", "window": w, "cap": cap,
                        "excess_sharpe": got["excess_sharpe"], "no_cap_sharpe": base_sr,
                        "log_gap": mm.log_gap(run.returns, base.returns),
                        "a_year": got["a_year"], "max_dd": got["max_dd"],
                        "closed": closed, "registered": mine})  # fmt: skip
    return out


def multiple_line(m: Market, unit: units.Strategy, every: int = 7) -> dict[str, Any]:
    """Each coin's multiple at every ``every``-th day, and its days at the cap or above.

    Args:
        m: The market.
        unit: The registered unit.
        every: The step of the figure's rows, in days.

    Returns:
        The ``multiples`` line: for each coin, [day, multiple] rows from its first full window,
        and under ``above``, its days at or above the cap in each year.
    """
    window, cap = int(unit.parameters["window"]), float(unit.parameters["cap"])
    out: dict[str, Any] = {"above": {}}
    for ticker in unit.tickers:
        series = sorted(m.closes[ticker].items())
        values = [v for _, v in series]
        daily = [(series[i][0].date().isoformat(), mm.multiple(values[: i + 1], window) or 0.0)
                 for i in range(window - 1, len(series))]  # fmt: skip
        out[ticker] = [[d, round(v, 4)] for d, v in daily[::every]]
        years: dict[str, int] = {}
        for d, v in daily:
            if v >= cap:
                years[d[:4]] = years.get(d[:4], 0) + 1
        out["above"][ticker] = years
    return {"experiment": "multiples", "window": window, "cap": cap, **out}


def curve_line(runs: dict[str, Run]) -> dict[str, Any]:
    """The weekly wealth and drawdown of the rule, its no-cap twin and the benchmarks.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The ``curves`` line.
    """
    times = runs["rule"].times
    names = ("rule", "no-cap", "equal-quarterly", "equal-daily", "btc")
    return {"experiment": "curves", **{k: cm.weekly(times, runs[k].returns) for k in names}}


def summary_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """The costs' share of the rule's result, and the paper trade's length.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        The ``costs`` line and the ``paper_trade`` line.
    """
    out: list[dict[str, Any]] = []
    for name in ("rule", "equal-quarterly", "equal-daily"):
        shares = cm.cost_share(list(runs[f"{name}-gross"].returns), list(runs[name].returns))
        out.append({"experiment": "costs", "name": name, **shares,
                    "turnover": runs[name].turnover})  # fmt: skip
    times = runs["rule"].times
    later = [i for i, t in enumerate(times) if t[:10] >= PERIODS[1][1]]
    sharpes = {
        "all": cm.risk(runs["rule"].returns, bills, dd_se=False)["excess_sharpe"],
        PERIODS[1][0]: cm.risk(
            [runs["rule"].returns[i] for i in later], [bills[i] for i in later], dd_se=False
        )["excess_sharpe"],
    }
    return out + [{"experiment": "paper_trade", "span": k, "sharpe": v,
                   "years": cm.paper_trade_years(v), "years_half": cm.paper_trade_years(v / 2)}
                  for k, v in sharpes.items()]  # fmt: skip


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    lab_ = lab(recorded)
    print("running the rule, its no-cap twin and the benchmarks", file=sys.stderr, flush=True)
    runs = all_runs(lab_, recorded)
    bills = list(runs["rule"].bills)
    lines = [record_line(recorded), *run_lines(runs, bills), *summary_lines(runs, bills),
             *attribution_lines(runs, bills), *quarter_lines(runs, lab_.m, lab_.unit),
             *fill_lines(runs["rule"], lab_.m, lab_.settings.capital),
             *grid_lines(lab_), multiple_line(lab_.m, lab_.unit), curve_line(runs)]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
