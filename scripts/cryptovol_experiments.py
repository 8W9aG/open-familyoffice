"""Run the experiments of the paper on the strategy ``crypto-vol-managed`` (#1852).

Each run uses the harness's own market, policy and simulation. It reads the bars that
``scripts/backtest.py crypto-vol-managed`` pulled into its local store. The net run must
match the recorded backtest (``backtests/crypto-vol-managed.json``) on each day. So the
gross runs and the nulls use the same rule and the same days. The results go to
``papers/crypto-vol-managed/results.jsonl``:

    uv run python scripts/backtest.py crypto-vol-managed
    uv run python scripts/cryptovol_experiments.py
"""

from __future__ import annotations

import copy
import json
import math
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import cryptovol_variance_model as vm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES, CostModel  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold, listed, one_over_n  # noqa: E402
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
UNIT = "crypto-vol-managed"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
WINDOWS = (30, 60, 90, 180, 365)  # the grid's trailing windows, in days
TARGETS = (0.3, 0.4, 0.5, 0.6, 0.8)  # the grid's volatility targets
SPAN_LAGS = 10  # the Newey–West lags of the spanning regressions
# The crypto cycles of the strategy's thesis, each from its first to its last day.
CYCLES = (("2016-2017", "2016-01-02", "2017-12-31"), ("2018-2019", "2018-01-01", "2019-12-31"),
          ("2020-2021", "2020-01-01", "2021-12-31"), ("2022-2023", "2022-01-01", "2023-12-31"),
          ("2024-2026", "2024-01-01", "2026-12-31"))  # fmt: skip
HALVES = (("2016-2020", "2016-01-02", "2020-12-31"), ("2021-2026", "2021-01-01", "2026-12-31"))
SPLIT = "2015-12-31"  # Moreira and Muir's sample end, which the unit's source names
# The spanning regressions: the managed run, then the null it is regressed on.
SPANS = (("rule-gross", "book-gross"), ("rule-net", "book-net"), ("rule-net", "equal-net"))
Policy = Callable[[datetime, dict[str, float]], dict[str, float]]


def free(model: CostModel) -> CostModel:
    """The venue's cost model with no fee.

    Args:
        model: The venue's model.

    Returns:
        The same model, with every fill free.
    """
    return replace(model, fee=lambda _price, _quantity, _maker: 0.0)


def unspread(m: Market) -> Market:
    """The market with no spread on any ticker.

    Args:
        m: The market.

    Returns:
        The same market, with every spread 0.
    """
    return replace(m, spreads={t: {} for t in m.spreads})


def own_fees_off(m: Market) -> Market:
    """The market with no ticker on its own fee venue, so every fill pays the run's model.

    BTC-USD and ETH-USD pay Coinbase's fee (``Market.fees``), whatever model the run is given.

    Args:
        m: The market.

    Returns:
        The same market, with no venue of its own for any ticker.
    """
    return replace(m, fees={})


def scaled(tickers: list[str], m: Market, gross: float) -> Policy:
    """Equal shares of the listed tickers, summing to ``gross``, with the rest in bills.

    Args:
        tickers: The universe.
        m: The market.
        gross: The constant gross exposure.

    Returns:
        The policy.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The equal shares at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        held = listed(tickers, m, now)
        return dict.fromkeys(held, gross / len(held))

    return policy


def times_gross(policy: Policy, gross: float) -> Policy:
    """The policy's weights times ``gross``, with the rest in bills.

    Args:
        policy: The policy.
        gross: The multiplier.

    Returns:
        The scaled policy.
    """

    def scaled_policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The policy's targets at ``now``, times ``gross``.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        return {t: w * gross for t, w in policy(now, drifted).items()}

    return scaled_policy


def variant(unit: units.Strategy, *, window: int, target: float | None) -> units.Strategy:
    """The unit with another window and target, or with no target when ``target`` is None.

    Args:
        unit: The registered unit.
        window: The trailing window, in days.
        target: The volatility target, or None for the inverse-volatility book alone.

    Returns:
        The changed unit. It is never recorded, so it is not a trial.
    """
    rule = copy.deepcopy(unit.rule)
    params = {**unit.parameters, "vol_window": window}
    if target is None:
        rule["sizing"].pop("target_volatility")
    else:
        params["target_vol"] = target
    return replace(unit, rule=rule, parameters=params)


def exposure(run: Run) -> list[float]:
    """The run's gross exposure on each day.

    Args:
        run: The run.

    Returns:
        The summed absolute weights held over each period.
    """
    return [sum(abs(w) for w in h.values()) for h in run.held]


def check_speed(run: Run) -> float:
    """The trading-speed share as the harness gave it before #1873, for comparison.

    The paper reports this measure to show the error that #1873 fixed. The harness now uses
    ``harness_checks.speed``, which sums each period's cost as a share of that period's
    capital (``Run.drags``).

    Args:
        run: The net run.

    Returns:
        The total cost in currency over the capital, over the summed returns before costs.
    """
    cost = run.costs / CAPITAL
    return cost / (math.fsum(run.returns) + cost)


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

    def rule(self, u: units.Strategy, market: Market, model: CostModel) -> Run:
        """Simulate a version of the unit's rule.

        Args:
            u: The version.
            market: The market to trade.
            model: The cost model of fills on no venue of their own.

        Returns:
            The run.
        """
        return self.policy(self.policy_of(u), market, model, u.horizon)

    def policy_of(self, u: units.Strategy) -> Policy:
        """The harness's policy of a version of the unit.

        Args:
            u: The version.

        Returns:
            The policy.
        """
        return strategy_policy(self.registry, u, self.data, targets_for(u), self.settings.feed)

    def policy(self, pol: Policy, market: Market, model: CostModel, horizon: str | None) -> Run:
        """Simulate a policy on the unit's capital.

        Args:
            pol: The policy.
            market: The market to trade.
            model: The cost model.
            horizon: When it acts, or None for every day.

        Returns:
            The run.
        """
        return simulate(market, pol, model, self.settings.capital, horizon)


def lab(recorded: dict[str, Any], name: str = UNIT) -> Lab:  # pragma: no cover (local store)
    """Load a unit and its market, as of its recorded run.

    Args:
        recorded: The recorded backtest.
        name: The unit's id, which is also the name of its local store.

    Returns:
        The lab.
    """
    registry = units.load()
    unit = registry.strategies[name]
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(CACHE / name), [unit])
    at = datetime.fromisoformat(recorded["run"])
    return Lab(registry, unit, data, settings, strategy_market(registry, data, unit, at, settings))


def all_runs(lab_: Lab, recorded: dict[str, Any]) -> dict[str, Run]:  # pragma: no cover
    """The rule net and gross, its nulls, and its runs with one cost each.

    Args:
        lab_: The lab.
        recorded: The recorded backtest, which the net run must match.

    Returns:
        Each run by its name.

    Raises:
        SystemExit: The net run differs from the record, or a run's days differ.
    """
    m, venue, unit = lab_.m, lab_.settings.venue, lab_.unit
    bare, nofee = own_fees_off(unspread(m)), free(venue)  # no spread and no fee
    tickers = list(unit.tickers)
    book = variant(unit, window=int(unit.parameters["vol_window"]), target=None)
    runs = {"rule-net": lab_.rule(unit, m, venue), "rule-gross": lab_.rule(unit, bare, nofee),
            "fees-only": lab_.rule(unit, unspread(m), venue),
            "spreads-only": lab_.rule(unit, own_fees_off(m), nofee),
            "book-net": lab_.rule(book, m, venue), "book-gross": lab_.rule(book, bare, nofee),
            "equal-net": lab_.policy(one_over_n(tickers, m), m, venue, unit.horizon),
            "equal-gross": lab_.policy(one_over_n(tickers, m), bare, nofee, unit.horizon),
            "btc-hold": lab_.policy(buy_and_hold(["BTC-USD"], m), m, venue, None)}  # fmt: skip
    worst = max(abs(a - b[1]) for a, b in zip(runs["rule-net"].returns, recorded["series"],
                                              strict=True))  # fmt: skip
    if worst > TOLERANCE:
        raise SystemExit(f"the net run differs from the recorded backtest by {worst:.2e}")
    # The exposure-matched nulls hold the rule's mean exposure at every time.
    exp = exposure(runs["rule-net"])
    g = sum(exp) / len(exp)
    runs["equal-matched"] = lab_.policy(scaled(tickers, m, g), m, venue, unit.horizon)
    runs["book-matched"] = lab_.policy(times_gross(lab_.policy_of(book), g), m, venue,
                                       unit.horizon)  # fmt: skip
    for name, run in runs.items():
        if run.times != runs["rule-net"].times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def run_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """Each run's measures, and the spanning regressions of the rule on its nulls.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        A line for each run, then one for each regression in :data:`SPANS`.
    """
    out = []
    times = runs["rule-net"].times
    for name, run in runs.items():
        if name in ("fees-only", "spreads-only"):
            continue
        print(f"measuring {name}", file=sys.stderr, flush=True)  # (#1120)
        ex = exposure(run)
        out.append({"experiment": "run", "name": name, "start": times[0][:10],
                    "end": times[-1][:10], **cm.risk(run.returns, bills),
                    "mean_gross": sum(ex) / len(ex), "turnover": run.turnover})  # fmt: skip
    excess = {k: [r - b for r, b in zip(v.returns, bills, strict=True)] for k, v in runs.items()}
    for managed, base in SPANS:
        got = cm.spanning(excess[managed], excess[base], lags=SPAN_LAGS)
        out.append({"experiment": "spanning", "managed": managed, "base": base, **got})
    return out


def record_line(recorded: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, its checks and its split at the source's date.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    after = recorded["out of sample"]["after"]
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": recorded["verdict"],
            "dsr": recorded["metrics"]["dsr"], "trials": 1, "run": recorded["run"][:10],
            "fingerprint": recorded["fingerprint"], "split": SPLIT,
            "after_periods": after["periods"], "after_sharpe": after["sharpe"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def cost_line(runs: dict[str, Run], m: Market) -> dict[str, Any]:
    """The costs' share of the result, by the check's measure and by the returns.

    Args:
        runs: The runs (:func:`all_runs`).
        m: The market, for its fee venues and its spreads.

    Returns:
        The line.
    """
    gross, net = runs["rule-gross"].returns, runs["rule-net"].returns
    fees = cm.cost_share(gross, runs["fees-only"].returns)["return_share"]
    spreads = cm.cost_share(gross, runs["spreads-only"].returns)["return_share"]
    medians = {t: sorted(v.values())[len(v) // 2] for t, v in m.spreads.items()}
    return {"experiment": "costs", "check_share": check_speed(runs["rule-net"]),
            "capital_multiple": math.prod(1 + r for r in net),
            "costs_over_capital": runs["rule-net"].costs / CAPITAL,
            **cm.cost_share(gross, net), "fees_share": fees, "spreads_share": spreads,
            "fee_venues": dict(m.fees), "median_spread": medians}  # fmt: skip


def mechanism_lines(runs: dict[str, Run], window: int) -> list[dict[str, Any]]:
    """The quarters by trailing volatility: their rows, rank correlations and thirds.

    Args:
        runs: The runs (:func:`all_runs`).
        window: The rule's trailing window, in days.

    Returns:
        The quarters' line, then one line for each third.
    """
    # The harness rebalances at the close of a quarter's first day. So a quarter's exposure
    # is the exposure held over its second day (#2506).
    rows = cm.quarter_rows(runs["rule-net"].times, runs["book-gross"].returns,
                           vm.rebalanced(exposure(runs["rule-net"])), window)  # fmt: skip
    prior = [r["prior_vol"] for r in rows]
    vol = cm.rank_correlation(prior, [r["next_vol"] for r in rows])
    ret = cm.rank_correlation(prior, [r["next_return"] for r in rows])
    return [{"experiment": "quarters", "rows": rows, "rank_prior_next_vol": vol,
             "rank_prior_next_return": ret},
            *({"experiment": "tertile", **t} for t in cm.tertiles(rows))]  # fmt: skip


def window_lines(runs: dict[str, Run], bills: list[float]) -> list[dict[str, Any]]:
    """The return and drawdown of the rule and two nulls in each cycle and each half.

    Args:
        runs: The runs (:func:`all_runs`).
        bills: The daily bill returns.

    Returns:
        A line for each window. The halves also give the Sharpe ratios over bills.
    """
    times = runs["rule-net"].times
    out = []
    for kind, spans in (("cycle", CYCLES), ("half", HALVES)):
        for label, start, end in spans:
            row: dict[str, Any] = {"experiment": kind, "window": label}
            for name in ("rule-net", "equal-net", "btc-hold"):
                row[name] = cm.window_return(times, runs[name].returns, start, end)
            row["bills"] = cm.window_return(times, bills, start, end)
            for name in ("rule-net", "equal-net") if kind == "half" else ():
                inside = [(r, b) for t, r, b in zip(times, runs[name].returns, bills, strict=True)
                          if start <= t[:10] <= end]  # fmt: skip
                got = cm.risk([r for r, _ in inside], [b for _, b in inside], dd_se=False)
                row[name]["excess_sharpe"] = got["excess_sharpe"]
            out.append(row)
    return out


def grid_lines(lab_: Lab) -> list[dict[str, Any]]:  # pragma: no cover (harness)
    """The rule net of costs over :data:`WINDOWS` and :data:`TARGETS`: a diagnostic.

    Args:
        lab_: The lab.

    Returns:
        A line for each pair.
    """
    print("running the parameter grid", file=sys.stderr, flush=True)  # (#1120)
    unit, out = lab_.unit, []
    for w in WINDOWS:
        for target in TARGETS:
            run = lab_.rule(variant(unit, window=w, target=target), lab_.m, lab_.settings.venue)
            ex = exposure(run)
            got = cm.risk(run.returns, list(run.bills), dd_se=False)
            mine = w == unit.parameters["vol_window"] and target == unit.parameters["target_vol"]
            out.append({"experiment": "grid", "window": w, "target": target,
                        "excess_sharpe": got["excess_sharpe"], "a_year": got["a_year"],
                        "volatility": got["volatility"], "max_dd": got["max_dd"],
                        "mean_gross": sum(ex) / len(ex), "registered": mine})  # fmt: skip
    return out


def curve_line(runs: dict[str, Run]) -> dict[str, Any]:
    """The weekly wealth and drawdown of the rule and two nulls, and the rule's exposure.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line.
    """
    times = runs["rule-net"].times
    exp = exposure(runs["rule-net"])
    weekly = [[t[:10], round(e, 4)] for t, e in zip(times[::7], exp[::7], strict=True)]
    paths = {k: cm.weekly(times, runs[k].returns) for k in ("rule-net", "equal-net", "btc-hold")}
    return {"experiment": "curves", "exposure": weekly, **paths}


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    lab_ = lab(recorded)
    print("running the rule, its book and the nulls", file=sys.stderr, flush=True)  # (#1120)
    runs = all_runs(lab_, recorded)
    bills = list(runs["rule-net"].bills)
    lines = [*run_lines(runs, bills), record_line(recorded), cost_line(runs, lab_.m),
             *mechanism_lines(runs, int(lab_.unit.parameters["vol_window"])),
             *window_lines(runs, bills), *grid_lines(lab_)]  # fmt: skip
    rule = next(x for x in lines if x.get("name") == "rule-net")
    sharpe = rule["excess_sharpe"]
    lines.append({"experiment": "paper_trade", "sharpe": sharpe,
                  "years": cm.paper_trade_years(sharpe),
                  "years_half": cm.paper_trade_years(sharpe / 2)})  # fmt: skip
    lines.append(curve_line(runs))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
