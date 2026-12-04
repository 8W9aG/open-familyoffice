"""Run the experiments of the paper on the strategy ``crypto-vol-managed`` (#1852).

Each run goes through the harness's own market, policy and simulation, on the bars that
``scripts/backtest.py crypto-vol-managed`` pulled into its local store. The net run must
match the recorded backtest (``backtests/crypto-vol-managed.json``) day by day, so the
gross runs and the benchmarks are of the same rule and the same days. The results go to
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
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.benchmarks import buy_and_hold, listed, one_over_n  # noqa: E402
from open_familyoffice.costs import VENUES, CostModel  # noqa: E402
from open_familyoffice.harness import (  # noqa: E402
    CAPITAL,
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
UNIT = "crypto-vol-managed"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
WINDOWS = (30, 60, 90, 180, 365)  # the grid's trailing windows, in days
TARGETS = (0.3, 0.4, 0.5, 0.6, 0.8)  # the grid's volatility targets
# The crypto cycles of the strategy's thesis, each from its first to its last day.
CYCLES = (("2016-2017", "2016-01-02", "2017-12-31"), ("2018-2019", "2018-01-01", "2019-12-31"),
          ("2020-2021", "2020-01-01", "2021-12-31"), ("2022-2023", "2022-01-01", "2023-12-31"),
          ("2024-2026", "2024-01-01", "2026-12-31"))  # fmt: skip
HALVES = (("2016-2020", "2016-01-02", "2020-12-31"), ("2021-2026", "2021-01-01", "2026-12-31"))
SPLIT = "2015-12-31"  # Moreira and Muir's sample end, which the unit's source names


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


def scaled(tickers: list[str], m: Market, gross: float) -> Callable[[datetime, dict], dict]:
    """Equal shares of the listed tickers, summing to ``gross``, with the rest in bills.

    Args:
        tickers: The universe.
        m: The market.
        gross: The constant gross exposure.

    Returns:
        The policy.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        held = listed(tickers, m, now)
        return dict.fromkeys(held, gross / len(held))

    return policy


def times_gross(policy: Callable[[datetime, dict], dict],
                gross: float) -> Callable[[datetime, dict], dict]:  # fmt: skip
    """The policy's weights times ``gross``, with the rest in bills.

    Args:
        policy: The policy.
        gross: The multiplier.

    Returns:
        The scaled policy.
    """

    def scaled_policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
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
    """The harness's own trading-speed share (``harness_checks.speed``), for comparison.

    Args:
        run: The net run.

    Returns:
        The total cost in currency over the capital, over the summed returns before costs.
    """
    cost = run.costs / CAPITAL
    return cost / (math.fsum(run.returns) + cost)


def main() -> None:  # pragma: no cover (harness and local store)  # long-function: one script
    """Run every experiment and write the results."""
    registry = units.load()
    unit = registry.strategies[UNIT]
    recorded = json.loads(RECORD.read_text())
    at = datetime.fromisoformat(recorded["run"])
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    data = records(registry, Store(CACHE / UNIT), [unit])
    m = strategy_market(registry, data, unit, at, settings)
    bare = own_fees_off(unspread(m))  # no spread and, with ``nofee``, no fee
    nofee = free(settings.venue)
    tickers = list(unit.tickers)
    window = int(unit.parameters["vol_window"])

    def run_unit(u: units.Strategy, market: Market, model: CostModel) -> Run:
        pol = strategy_policy(registry, u, data, targets_for(u), settings.feed)
        return simulate(market, pol, model, settings.capital, u.horizon)

    def run_policy(pol: Callable, market: Market, model: CostModel, horizon: str | None) -> Run:
        return simulate(market, pol, model, settings.capital, horizon)

    print("running the rule, its book and the benchmarks", file=sys.stderr, flush=True)
    net = run_unit(unit, m, settings.venue)
    gross = run_unit(unit, bare, nofee)
    fees_only = run_unit(unit, unspread(m), settings.venue)
    spreads_only = run_unit(unit, own_fees_off(m), nofee)
    worst = max(abs(a - b[1]) for a, b in zip(net.returns, recorded["series"], strict=True))
    if worst > TOLERANCE:
        raise SystemExit(f"the net run differs from the recorded backtest by {worst:.2e}")
    book_unit = variant(unit, window=window, target=None)
    book_net, book_gross = run_unit(book_unit, m, settings.venue), run_unit(book_unit, bare, nofee)
    ew_net = run_policy(one_over_n(tickers, m), m, settings.venue, unit.horizon)
    ew_gross = run_policy(one_over_n(tickers, m), bare, nofee, unit.horizon)
    btc = run_policy(buy_and_hold(["BTC-USD"], m), m, settings.venue, None)
    exp = exposure(net)
    g = sum(exp) / len(exp)
    ew_matched = run_policy(scaled(tickers, m, g), m, settings.venue, unit.horizon)
    pol = strategy_policy(registry, book_unit, data, targets_for(book_unit), settings.feed)
    book_matched = run_policy(times_gross(pol, g), m, settings.venue, unit.horizon)
    bills = list(net.bills)
    times = list(net.times)
    lines: list[dict[str, Any]] = []

    runs = {"rule-net": net, "rule-gross": gross, "book-net": book_net, "book-gross": book_gross,
            "equal-net": ew_net, "equal-gross": ew_gross, "btc-hold": btc,
            "equal-matched": ew_matched, "book-matched": book_matched}  # fmt: skip
    for name, run in runs.items():
        if list(run.times) != times:
            raise SystemExit(f"{name} runs on other days than the rule")
        print(f"measuring {name}", file=sys.stderr, flush=True)
        ex = exposure(run)
        lines.append({"experiment": "run", "name": name, "start": times[0][:10],
                      "end": times[-1][:10], **cm.risk(run.returns, bills),
                      "mean_gross": sum(ex) / len(ex), "turnover": run.turnover})  # fmt: skip

    lines.append({"experiment": "record", "verdict": recorded["verdict"],
                  "dsr": recorded["metrics"]["dsr"], "trials": 1,
                  "run": recorded["run"][:10], "fingerprint": recorded["fingerprint"],
                  "split": SPLIT, "after_periods": recorded["out of sample"]["after"]["periods"],
                  "after_sharpe": recorded["out of sample"]["after"]["sharpe"],
                  "checks": [{"name": c["name"], "passed": c["passed"], "reason": c["reason"]}
                             for c in recorded["checks"] if c["name"] != "bad tick"],
                  "bad_ticks": sum(1 for c in recorded["checks"] if c["name"] == "bad tick")})  # fmt: skip

    excess = {k: [r - b for r, b in zip(v.returns, bills, strict=True)] for k, v in runs.items()}
    for managed, base in (("rule-gross", "book-gross"), ("rule-net", "book-net"),
                          ("rule-net", "equal-net")):  # fmt: skip
        lines.append({"experiment": "spanning", "managed": managed, "base": base,
                      **cm.spanning(excess[managed], excess[base], lags=10)})  # fmt: skip

    lines.append({"experiment": "costs", "check_share": check_speed(net),
                  "capital_multiple": math.prod(1 + r for r in net.returns),
                  "costs_over_capital": net.costs / CAPITAL,
                  **cm.cost_share(gross.returns, net.returns),
                  "fees_share": cm.cost_share(gross.returns, fees_only.returns)["return_share"],
                  "spreads_share": cm.cost_share(gross.returns, spreads_only.returns)["return_share"],
                  "fee_venues": dict(m.fees),
                  "median_spread": {t: sorted(v.values())[len(v) // 2] for t, v in m.spreads.items()}})  # fmt: skip

    rows = cm.quarter_rows(times, book_gross.returns, exp, window)
    lines.append({"experiment": "quarters", "rows": rows,
                  "rank_prior_next_vol": cm.rank_correlation([r["prior_vol"] for r in rows],
                                                             [r["next_vol"] for r in rows]),
                  "rank_prior_next_return": cm.rank_correlation([r["prior_vol"] for r in rows],
                                                                [r["next_return"] for r in rows])})  # fmt: skip
    lines.extend({"experiment": "tertile", **t} for t in cm.tertiles(rows))

    for kind, spans in (("cycle", CYCLES), ("half", HALVES)):
        for label, start, end in spans:
            row: dict[str, Any] = {"experiment": kind, "window": label}
            for name in ("rule-net", "equal-net", "btc-hold"):
                row[name] = cm.window_return(times, runs[name].returns, start, end)
            row["bills"] = cm.window_return(times, bills, start, end)
            if kind == "half":
                for name in ("rule-net", "equal-net"):
                    sub = [(r, b) for t, r, b in zip(times, runs[name].returns, bills, strict=True)
                           if start <= t[:10] <= end]  # fmt: skip
                    row[name]["excess_sharpe"] = cm.risk([r for r, _ in sub], [b for _, b in sub],
                                                         dd_se=False)["excess_sharpe"]  # fmt: skip
            lines.append(row)

    print("running the parameter grid", file=sys.stderr, flush=True)
    for w in WINDOWS:
        for target in TARGETS:
            run = run_unit(variant(unit, window=w, target=target), m, settings.venue)
            ex = exposure(run)
            got = cm.risk(run.returns, list(run.bills), dd_se=False)
            lines.append({"experiment": "grid", "window": w, "target": target,
                          "excess_sharpe": got["excess_sharpe"], "a_year": got["a_year"],
                          "volatility": got["volatility"], "max_dd": got["max_dd"],
                          "mean_gross": sum(ex) / len(ex),
                          "registered": w == window and target == unit.parameters["target_vol"]})  # fmt: skip

    rule = next(x for x in lines if x.get("name") == "rule-net")
    lines.append({"experiment": "paper_trade", "sharpe": rule["excess_sharpe"],
                  "years": cm.paper_trade_years(rule["excess_sharpe"]),
                  "years_half": cm.paper_trade_years(rule["excess_sharpe"] / 2)})  # fmt: skip

    lines.append({"experiment": "curves",
                  "rule-net": cm.weekly(times, net.returns),
                  "equal-net": cm.weekly(times, ew_net.returns),
                  "btc-hold": cm.weekly(times, btc.returns),
                  "exposure": [[t[:10], round(e, 4)] for i, (t, e) in enumerate(zip(times, exp))
                               if i % 7 == 0]})  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
