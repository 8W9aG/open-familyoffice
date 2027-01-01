"""Tests of the market-price check of the papers on VWEHX (#2747)."""

# Reads data: papers/vwehx-cpi-easing, papers/vwehx-lending-standards
# Reads data: papers/vwehx-lending-standards-level-or-easing

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import high_yield_market_price as hy  # noqa: E402
import lending_model as lm  # noqa: E402
from test_lending import _days, _runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _series(seed: int, mean: float, n: int = 420) -> dict[str, float]:
    draws = np.random.default_rng(seed).normal(mean, 0.01, n)
    return {t[:10]: float(x) for t, x in zip(_days(n), draws, strict=True)}


def test_by_day_keys_the_returns_or_the_given_values_by_day():
    run = _runs()["rule-net"]
    got = hy.by_day(run)
    assert list(got) == [t[:10] for t in run.times] and list(got.values()) == list(run.returns)
    assert list(hy.by_day(run, list(run.bills)).values()) == list(run.bills)


def test_compare_measures_the_rule_and_the_fund_on_the_given_days_only():
    rule, hold = _series(1, 0.001), _series(2, 0.0)
    bills = dict.fromkeys(rule, 0.0001)
    days = sorted(rule)[10:]
    got = hy.compare("HYG", rule, hold, bills, days)
    assert (got["fund"], got["start"], got["end"]) == ("HYG", days[0], days[-1])
    assert got["rule"]["periods"] == got["hold"]["periods"] == 410
    excess = [rule[d] - bills[d] for d in days]
    assert got["rule"]["rho1"] == pytest.approx(lm.autocorrelation(excess))
    assert got["rule"]["excess_sharpe"] > got["hold"]["excess_sharpe"]
    assert 0 < got["gap_p"] <= 1
    assert hy.compare("HYG", hold, hold, bills, days)["gap_p"] == 1.0


def test_fall_line_compounds_the_days_of_the_fall_only():
    hold = {"2009-01-02": 0.5, "2009-01-05": -0.1, "2009-03-09": -0.1, "2009-03-10": 0.5}
    got = hy.fall_line("HYG", dict.fromkeys(hold, 0.0), hold)
    assert got["hold"] == pytest.approx(0.81 - 1) and got["rule"] == 0
    assert (got["fund"], got["start"], got["end"]) == ("HYG", *hy.FALL)


def test_split_gives_the_treasury_part_by_the_ratio_and_the_rest_to_credit():
    market, treasury = {"a": -0.03, "b": -0.02, "c": 0.5}, {"a": -0.04, "b": 0.01, "c": 0.5}
    bills = dict.fromkeys(market, 0.01)
    got = hy.split(market, treasury, bills, ["a", "b"], 0.5)
    assert got["days"] == 2 and got["ratio"] == 0.5
    assert got["excess"] == pytest.approx(-0.07)
    assert got["treasury"] == pytest.approx(-0.025)
    assert got["credit"] == pytest.approx(-0.045)


def test_check_gives_the_largest_gap_and_refuses_a_run_unlike_the_record():
    run = _runs()["rule-net"]
    rows = [[t, r, 0.0] for t, r in zip(run.times, run.returns, strict=True)]
    near = [[*rows[0][:1], rows[0][1] + 1.5e-6, 0.0], *rows[1:]]
    assert hy.check(run, {"series": near}, "u") == pytest.approx(1.5e-6)
    far = [[*rows[0][:1], rows[0][1] + 3e-6, 0.0], *rows[1:]]
    with pytest.raises(SystemExit, match="u: the run differs"):
        hy.check(run, {"series": far}, "u")
    with pytest.raises(SystemExit, match="u: the run covers other days"):
        hy.check(run, {"series": rows[1:]}, "u")


@pytest.mark.parametrize("unit", hy.UNITS)
def test_each_addendum_gives_the_recorded_results(unit):
    folder = ROOT / "papers" / unit
    lines = [json.loads(x) for x in (folder / "market_price.jsonl").read_text().splitlines()]
    text = (folder / "README.md").read_text().replace("−", "-")
    funds = {x["fund"]: x for x in lines if x["experiment"] == "fund"}
    for fund in (hy.FUND, hy.MARKET):
        for side in ("rule", "hold"):
            got = funds[fund][side]
            cells = (f"{got['a_year']:.2%}", f"{got['excess_sharpe']:.2f} $\\pm$ "
                     f"{got['excess_sharpe_se']:.2f}", f"{got['monthly_sharpe']:.2f}",
                     f"{got['rho1']:.2f}".replace("-0.00", "0.00"),
                     f"{got['max_dd']:.1%}")  # fmt: skip
            assert "| " + " | ".join(cells) + " |" in text
        assert f"(t = {funds[fund]['spanning']['alpha_t']:.2f})" in text
    for x in lines:
        if x["experiment"] == "split":
            row = (f"{x['ratio']:.1f}", *(f"{100 * x[k]:.1f}" for k in
                                          ("excess", "treasury", "credit")))  # fmt: skip
            assert " | ".join(row) in text
