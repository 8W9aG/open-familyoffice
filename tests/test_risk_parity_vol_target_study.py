"""Tests of the study behind the paper on ``futures-risk-parity-commodities-vol-target`` (#2929)."""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import hyg_ief_checks as checks  # noqa: E402
import risk_parity_vol_target_rolls as rolls  # noqa: E402
import risk_parity_vol_target_study as study  # noqa: E402

from open_familyoffice.costs.contracts import MONTH_CODES, Contract, LastDay  # noqa: E402
from open_familyoffice.evaluation.stats.metrics import sharpe_ratio  # noqa: E402

# A future that rolls on the first bar of each month, as the registry rolls the metals.
MONTHLY = Contract(
    100, tuple(MONTH_CODES), "each month", "provider", "ratio", LastDay(-1, "end", 0)
)


@dataclass(frozen=True)
class _Ticker:
    """A ticker with a contract, as ``units.Ticker`` has one."""

    contract: Contract


def _weekdays(first: date, last: date) -> list[date]:
    """Each weekday from ``first`` to ``last``.

    Args:
        first: The first day.
        last: The last day.
    """
    days = (first + timedelta(days=k) for k in range((last - first).days + 1))
    return [d for d in days if d.weekday() < 5]


def _tickers() -> dict[str, _Ticker]:
    """The six futures and one other ticker, each with the monthly contract."""
    return {t: _Ticker(MONTHLY) for t in (*rolls.OTHERS, *rolls.METALS, "SPY")}


def test_unadjusted_keeps_the_roll_rule_so_the_costs_stay_on_the_same_bars():
    out = rolls.unadjusted(MONTHLY)
    assert out.adjustment == "none"
    assert out.last_trading_day == MONTHLY.last_trading_day


def test_variants_change_only_the_futures_that_each_run_names():
    tickers = _tickers()
    runs = rolls.variants(tickers)
    assert list(runs) == ["stored", "raw", "raw metals", "raw bonds and indices",
                          *rolls.METAL_RULES]  # fmt: skip
    assert all(runs["stored"][t] is tickers[t] for t in tickers)
    for name, raw in (("raw", (*rolls.METALS, *rolls.OTHERS)), ("raw metals", rolls.METALS),
                      ("raw bonds and indices", rolls.OTHERS)):  # fmt: skip
        changed = {t for t in tickers if runs[name][t] is not tickers[t]}
        assert changed == set(raw)
        assert all(runs[name][t].contract.adjustment == "none" for t in raw)
    for name, rule in rolls.METAL_RULES.items():
        changed = {t for t in tickers if runs[name][t] is not tickers[t]}
        assert changed == set(rolls.METALS)
        assert all(runs[name][t].contract.last_trading_day == rule for t in rolls.METALS)
        assert all(runs[name][t].contract.adjustment == "ratio" for t in rolls.METALS)


def _lines(days: list[date], opens: dict[date, float | None]) -> list[dict]:
    """Stored lines at a close of 100, with the open given on some days.

    Args:
        days: The days.
        opens: Each day's open, where it is not 100.
    """
    return [{"time": datetime(d.year, d.month, d.day, 5, tzinfo=UTC).isoformat(),
             "values": {"Open": opens.get(d, 100.0), "Close": 100.0}} for d in days]  # fmt: skip


def test_roll_gaps_read_each_roll_bars_open_over_the_last_close():
    days = _weekdays(date(2024, 1, 2), date(2024, 5, 31))
    # The series starts in January, so its first roll is on the first bar of March, after
    # February's last bar. May's last bar can still move, so June's roll is not yet known.
    opens = {date(2024, 3, 1): 98.0, date(2024, 4, 1): None, date(2024, 5, 1): 103.0}
    gaps = rolls.roll_gaps(_lines(days, opens), MONTHLY)
    assert [t.date() for t, _ in gaps] == [date(2024, 3, 1), date(2024, 5, 1)]
    assert np.allclose([g for _, g in gaps], [math.log(0.98), math.log(1.03)])


def test_gap_lines_sum_each_futures_gaps_and_give_them_by_year():
    gaps = {"ZN": [(datetime(2020, 3, 1), -0.02), (datetime(2020, 6, 1), -0.01),
                   (datetime(2021, 3, 1), 0.01)], "GC": []}  # fmt: skip
    zn, gc = rolls.gap_lines(gaps, 2.0)
    assert (zn["ticker"], zn["rolls"]) == ("ZN", 3)
    assert math.isclose(zn["sum"], -0.02) and math.isclose(zn["a year"], -0.01)
    assert math.isclose(zn["mean"], -0.02 / 3) and math.isclose(zn["below zero"], 2 / 3)
    assert np.allclose([zn["years"][2020], zn["years"][2021]], [-0.03, 0.01])
    assert gc == {"kind": "gap", "ticker": "GC", "rolls": 0, "sum": 0, "a year": 0.0, "mean": 0.0,
                  "below zero": 0.0, "years": {}}  # fmt: skip


def test_scaled_buy_and_hold_has_its_own_sharpe_ratio_and_the_rules_volatility():
    rng = np.random.default_rng(1)
    bills = np.full(500, 0.0001)
    bench, rule = rng.normal(0.0004, 0.008, 500), rng.normal(0.0005, 0.012, 500)
    out = study.scaled(bench, bills, rule)
    assert math.isclose(np.std(out - bills, ddof=1), np.std(rule - bills, ddof=1))
    assert math.isclose(sharpe_ratio(list(out - bills)), sharpe_ratio(list(bench - bills)))


def test_part_flags_the_days_in_its_years():
    days = [date(2010, 12, 31), date(2011, 1, 3), date(2019, 12, 31), date(2020, 1, 2)]
    assert study.part(days, 2011, 2019).tolist() == [False, True, True, False]


def test_excess_lines_give_the_mean_its_t_and_a_year_in_each_span():
    days = _weekdays(date(2009, 1, 1), date(2012, 12, 31))
    n = len(days)
    rng = np.random.default_rng(2)
    bench = rng.normal(0.0, 0.01, n)
    gap = rng.normal(0.0001, 0.001, n)
    series = {"rule": bench + gap, "buy and hold": bench, "scaled": bench + 0.0001}
    lines = study.excess_lines(series, days)
    assert [(x["span"], x["against"]) for x in lines] == [
        (s, a) for s, _, _ in study.SPANS for a in ("buy and hold", "scaled")
    ]
    every = lines[0]
    assert math.isclose(every["mean"], gap.mean())
    assert math.isclose(every["t"], gap.mean() / (gap.std(ddof=1) / math.sqrt(n)))
    assert math.isclose(every["a year"], 252 * gap.mean())
    later = next(x for x in lines if x["span"] == "2011-2026" and x["against"] == "buy and hold")
    assert math.isclose(later["mean"], gap[study.part(days, 2011, 2026)].mean())


def _check(name: str, passed: bool, reason: str = "") -> dict:
    """A record's check.

    Args:
        name: Its name.
        passed: Whether it passed.
        reason: Its reason.
    """
    return {"name": name, "passed": passed, "reason": reason}


def _record(excess: str = "0.000024") -> dict:
    """A small record of the rule from 2001 to 2026.

    Args:
        excess: The mean excess a period in the reason of the check of the excess.
    """
    days = _weekdays(date(2001, 9, 5), date(2026, 12, 11))
    n = len(days)
    rng = np.random.default_rng(4)
    bench = rng.normal(0.0002, 0.006, n)
    rule = 1.2 * bench + rng.normal(0.00005, 0.002, n)
    side = {"periods": 1, "sharpe": 0.9, "benchmark sharpe": 0.7, "mean excess": 0.0}
    run = {"sharpe": 0.7, "a year": 0.088, "volatility": 0.1, "max drawdown": -0.3}
    return {
        "run": "2026-12-13T00:00:00+00:00", "periods": n, "verdict": "paper trade",
        "series": [[f"{d.isoformat()}T04:00:00+00:00", r, b]
                   for d, r, b in zip(days, rule, bench, strict=True)],
        "bills": [0.0001] * n, "trades": [[0, n - 1]],
        "strategy, net": run, "buy and hold": run | {"sharpe": 0.58},
        "metrics": {"dsr": 0.998, "costs": 2.0, "turnover": 0.003, "mean gross exposure": 1.6,
                    "beta, market": 0.27, "in-market excess over benchmark": 0.00009,
                    "exposure null p-value": 0.98, "ljung-box p": 0.15},
        "factors": {"FF5 + momentum": {"alpha": [0.045, 0.017], "loadings": {}, "r2": 0.29,
                                       "periods": 6324}},
        "out of sample": {"split": "2010-12-31", "before": side, "after": side | {"sharpe": 0.7}},
        "checks": [_check("deflated Sharpe ratio", True, "DSR 0.998 against the level 0.95, "
                          "over 7 trial(s)"), _check("StepM", True),
                   _check("excess after costs and tax", excess[0] != "-",
                          f"its mean excess over the benchmark is {excess} a period"),
                   _check("tail exponent", False),
                   _check("trading speed", True, "its costs take 19% of its Sharpe ratio")],
    }  # fmt: skip


def test_results_hold_every_kind_with_the_paths_last(monkeypatch):
    monkeypatch.setattr(checks, "REPLICATES", 20)
    lines = study.results(_record())
    kinds = [x["kind"] for x in lines]
    for kind in ("record", "full", "period", "year", "excess", "bootstrap", "drawdown",
                 "paper trade", "path"):  # fmt: skip
        assert kind in kinds
    assert kinds.index("path") == len(kinds) - sum(k == "path" for k in kinds)
    assert lines[0]["trials"] == 7 and lines[0]["checks failed"] == ["tail exponent"]
    assert (lines[0]["factor periods"], lines[0]["ljung-box p"]) == (6324, 0.15)
    assert math.isclose(lines[0]["costs of the sharpe"], 0.19)
    assert [x["series"] for x in lines if x["kind"] == "full"] == ["rule", "buy and hold", "scaled"]
    assert {x["period"] for x in lines if x["kind"] == "period"} == {p for p, _, _ in study.PERIODS}
    spans = [s for s, _, _ in study.SPANS]
    assert [x["period"] for x in lines if x["kind"] == "bootstrap"] == spans
    years = [x for x in lines if x["kind"] == "year"]
    assert (years[0]["year"], years[-1]["year"]) == (2001, 2026)
    paths = [x for x in lines if x["kind"] == "path"]
    assert set(paths[0]) == {"kind", "month", "rule", "buy and hold"}
    assert (paths[0]["month"], paths[-1]["month"]) == ("2001-09", "2026-12")


def test_paper_trade_years_are_none_for_a_sharpe_ratio_at_or_below_zero():
    days = _weekdays(date(2001, 1, 1), date(2026, 12, 31))
    n = len(days)
    rng = np.random.default_rng(5)
    bench = rng.normal(0.003, 0.01, n)
    series = {"rule": bench - 0.001, "buy and hold": bench, "scaled": bench - 0.0005}
    lines = study.test_lines(series, np.zeros(n), days)
    trades = [x for x in lines if x["kind"] == "paper trade"]
    assert len(trades) == 3 * len(study.SPANS)
    less = [x for x in trades if x["of"] != "rule over bills"]
    assert all(x["sharpe"] < 0 and x["years"] is None for x in less)
    over = [x for x in trades if x["of"] == "rule over bills"]
    assert all(x["sharpe"] > 0 and x["years"] > 0 for x in over)
    assert [x["series"] for x in lines if x["kind"] == "drawdown"] == ["rule", "buy and hold"]


def test_family_line_lists_only_the_verdicts_checks_that_failed():
    record = _record("-0.000056")
    line = study.family_line("twin", record)
    assert (line["strategy"], line["verdict"], line["exposure"]) == ("twin", "paper trade", 1.6)
    assert line["excess after tax"] == -0.000056
    assert line["failed"] == ["excess after costs and tax"]
    assert (line["before"], line["after"], line["benchmark after"]) == (0.9, 0.7, 0.7)


def test_run_line_gives_the_runs_verdict_and_measures():
    line = study.run_line("raw", _record("-0.000007") | {"verdict": "candidate"})
    assert (line["run"], line["verdict"], line["excess after tax"]) == ("raw", "candidate", -7e-06)
    assert (line["sharpe"], line["benchmark sharpe"], line["dsr"]) == (0.7, 0.58, 0.998)
    assert (line["after"], line["benchmark after"]) == (0.7, 0.7)
