"""Tests of the measures and helpers of the paper on ``crypto-vol-managed`` (#1852)."""

from __future__ import annotations

import math
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import CAPITAL, Market, Run  # noqa: E402


def _days(n, start="2020-01-01"):
    day = datetime.fromisoformat(start).replace(tzinfo=UTC).toordinal()
    return [datetime.fromordinal(day + i).replace(tzinfo=UTC).isoformat() for i in range(n)]


def test_risk_measures_a_known_series():
    returns = [0.01, -0.02, 0.03, -0.01] * 50
    got = cm.risk(returns, [0.0] * len(returns), dd_se=False)
    assert got["periods"] == 200
    assert got["total"] == pytest.approx(math.prod(1 + r for r in returns) - 1)
    assert got["a_year"] == pytest.approx((1 + got["total"]) ** (365 / 200) - 1)
    mean, sd = np.mean(returns), np.std(returns, ddof=1)
    assert got["sharpe"] == pytest.approx(mean / sd * math.sqrt(365))
    assert got["excess_sharpe"] == pytest.approx(got["sharpe"])
    assert got["volatility"] == pytest.approx(sd * math.sqrt(365))
    assert got["max_dd_se"] == 0.0
    assert got["calmar"] == pytest.approx(got["a_year"] / got["max_dd"])
    assert got["cvar"] == pytest.approx(-0.02)


def test_risk_bootstraps_the_drawdown():
    rng = np.random.default_rng(1)
    returns = list(rng.normal(0.001, 0.02, 400))
    got = cm.risk(returns, [0.0001] * 400)
    assert got["max_dd_se"] > 0
    assert got["excess_sharpe"] < got["sharpe"]


def test_quarters_split_days_by_calendar_quarter():
    times = ["2020-03-30", "2020-03-31", "2020-04-01", "2020-06-30", "2020-07-01"]
    assert cm.quarters(times) == [("2020Q1", 0, 2), ("2020Q2", 2, 4), ("2020Q3", 4, 5)]
    assert cm.quarters(["2021-12-31", "2022-01-01"]) == [("2021Q4", 0, 1), ("2022Q1", 1, 2)]


def test_trailing_vol_reads_only_days_before_the_end():
    returns = [0.0, 0.0, 0.01, -0.01, 0.5]
    assert cm.trailing_vol(returns, 2, 3) is None
    want = np.std([0.0, 0.01, -0.01], ddof=1) * math.sqrt(365)
    assert cm.trailing_vol(returns, 4, 3) == pytest.approx(want)


def test_quarter_rows_skip_quarters_without_history_or_days():
    times = _days(200)
    rng = np.random.default_rng(0)
    book = list(rng.normal(0, 0.03, 200))
    exposure = [0.5 + i / 1000 for i in range(200)]
    rows = cm.quarter_rows(times, book, exposure, 90)
    starts = {label: start for label, start, _ in cm.quarters(times)}
    assert [r["quarter"] for r in rows] == ["2020Q2", "2020Q3"]
    q2 = rows[0]
    s = starts["2020Q2"]
    assert q2["prior_vol"] == pytest.approx(cm.trailing_vol(book, s, 90))
    assert q2["exposure"] == exposure[s]
    stop = starts["2020Q3"]
    assert q2["next_return"] == pytest.approx(math.prod(1 + r for r in book[s:stop]) - 1)
    assert q2["next_vol"] == pytest.approx(np.std(book[s:stop], ddof=1) * math.sqrt(365))
    # A last quarter with one day has no volatility, so it is left out.
    one = cm.quarter_rows(_days(92, "2020-01-01"), [0.01] * 92, [1.0] * 92, 90)
    assert one == []


def test_tertiles_sort_by_trailing_volatility_and_give_extras_to_the_lower_groups():
    rows = [{"prior_vol": v, "next_vol": v + 0.1, "next_return": r, "exposure": e}
            for v, r, e in [(0.9, -0.2, 0.4), (0.1, 0.1, 1.0), (0.5, 0.3, 0.8), (0.3, -0.1, 0.9),
                            (0.7, 0.2, 0.6), (0.2, 0.4, 1.0), (0.8, 0.5, 0.5)]]  # fmt: skip
    got = cm.tertiles(rows)
    assert [t["quarters"] for t in got] == [3, 2, 2]
    assert [t["tertile"] for t in got] == [1, 2, 3]
    low = got[0]
    assert (low["low"], low["high"]) == (0.1, 0.3)
    assert low["prior_vol"] == pytest.approx(0.2)
    assert low["next_vol"] == pytest.approx(0.3)
    assert low["next_return"] == pytest.approx(0.4 / 3)
    assert low["median_return"] == pytest.approx(0.1)
    assert low["hit_rate"] == pytest.approx(2 / 3)
    assert low["exposure"] == pytest.approx(29 / 30)
    sd = np.std([0.1, 0.4, -0.1], ddof=1)
    assert low["quarter_sharpe"] == pytest.approx((0.4 / 3) / sd)
    assert got[2]["high"] == 0.9


def test_tertiles_of_a_constant_group_have_no_sharpe_ratio():
    rows = [{"prior_vol": v, "next_vol": 0.5, "next_return": 0.1, "exposure": 1.0}
            for v in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6)]  # fmt: skip
    assert all(math.isnan(t["quarter_sharpe"]) for t in cm.tertiles(rows))


def test_rank_correlation_handles_ties_and_order():
    assert cm.rank_correlation([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert cm.rank_correlation([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    # Ties take their mean rank: [1, 2, 2, 3] ranks as [0, 1.5, 1.5, 3].
    got = cm.rank_correlation([1, 2, 2, 3], [1, 2, 3, 4])
    assert got == pytest.approx(np.corrcoef([0, 1.5, 1.5, 3], [0, 1, 2, 3])[0, 1])


def test_spanning_recovers_a_known_alpha_and_beta():
    rng = np.random.default_rng(3)
    base = rng.normal(0.0005, 0.03, 4000)
    managed = 0.0002 + 0.7 * base + rng.normal(0, 0.002, 4000)
    got = cm.spanning(list(managed), list(base), lags=5)
    assert got["beta"] == pytest.approx(0.7, abs=0.01)
    assert got["alpha"] == pytest.approx(0.0002 * 365, abs=0.03)
    assert got["alpha_t"] == pytest.approx(got["alpha"] / got["alpha_se"])
    assert 0.98 < got["r2"] < 1
    # More lags give a different error on autocorrelated residuals.
    auto = managed + np.convolve(rng.normal(0, 0.002, 4000), np.ones(5), "same")
    assert cm.spanning(list(auto), list(base), 0)["alpha_se"] != cm.spanning(
        list(auto), list(base), 10)["alpha_se"]  # fmt: skip


def test_window_return_keeps_the_days_inside_the_window():
    times = ["2020-01-01T00:00:00", "2020-06-01T00:00:00", "2021-01-01T00:00:00"]
    got = cm.window_return(times, [0.1, -0.5, 0.2], "2020-01-01", "2020-12-31")
    assert got == {"total": pytest.approx(1.1 * 0.5 - 1), "max_dd": pytest.approx(0.5),
                   "days": 2}  # fmt: skip
    empty = cm.window_return(times, [0.1, -0.5, 0.2], "2019-01-01", "2019-12-31")
    assert empty == {"total": 0.0, "max_dd": 0.0, "days": 0}


def test_cost_share_compares_gross_and_net_per_period():
    gross = [0.02, -0.01, 0.03, 0.0, 0.01] * 20
    net = [g - 0.001 for g in gross]
    got = cm.cost_share(gross, net)
    assert got["return_share"] == pytest.approx(0.1 / sum(gross))
    assert got["cost_a_year"] == pytest.approx(0.001 * 365)
    sg = np.mean(gross) / np.std(gross, ddof=1)
    sn = np.mean(net) / np.std(net, ddof=1)
    assert got["sharpe_share"] == pytest.approx((sg - sn) / sg)


def test_paper_trade_years_follow_the_fixed_length():
    assert cm.paper_trade_years(1.0) == pytest.approx(6.18, abs=0.01)
    assert cm.paper_trade_years(0.5) == pytest.approx(4 * cm.paper_trade_years(1.0))


def test_weekly_samples_every_step_and_the_last_day():
    times = _days(10)
    got = cm.weekly(times, [0.1, -0.5] + [0.0] * 7 + [1.0], every=4)
    assert [r[0] for r in got] == [t[:10] for t in (times[0], times[4], times[8], times[9])]
    assert got[0][1:] == [1.1, 0.0]
    assert got[1][1:] == [0.55, -0.5]
    assert got[-1][1:] == [1.1, 0.0]


def _market():
    times = tuple(_days(3))
    return Market(times=times, closes={"A": [1.0, 1.1, 1.2]}, dividends={},
                  spreads={"A": {"2020-01": 0.01}}, volumes={}, cash={},
                  fees={"A": "coinbase-advanced-us"})  # fmt: skip


def test_free_unspread_and_own_fees_off_take_away_each_cost():
    model = ce.free(VENUES["ibkr-us-stocks"])
    assert model.fee(100.0, 10.0, False) == 0.0
    assert model.venue == "ibkr-us-stocks"
    m = _market()
    assert ce.unspread(m).spreads == {"A": {}}
    assert ce.unspread(m).fees == m.fees
    assert ce.own_fees_off(m).fees == {}
    assert ce.own_fees_off(m).spreads == m.spreads


def test_scaled_and_times_gross_share_the_exposure():
    m = Market(times=tuple(_days(2)), closes={"A": [1.0, 1.0], "B": [1.0, 1.0]}, dividends={},
               spreads={}, volumes={}, cash={})  # fmt: skip
    now = datetime(2020, 1, 1, tzinfo=UTC)
    assert ce.scaled(["A", "B"], m, 0.8)(now, {}) == {"A": 0.4, "B": 0.4}
    doubled = ce.times_gross(lambda _now, _d: {"A": 0.5, "B": 0.25}, 0.5)
    assert doubled(now, {}) == {"A": 0.25, "B": 0.125}


def test_variant_changes_only_the_copy():
    unit = units.load().strategies[ce.UNIT]
    book = ce.variant(unit, window=30, target=None)
    assert "target_volatility" not in book.rule["sizing"]
    assert book.parameters["vol_window"] == 30
    assert "target_volatility" in unit.rule["sizing"]
    assert unit.parameters["vol_window"] == 90
    other = ce.variant(unit, window=180, target=0.3)
    assert other.parameters == {**unit.parameters, "vol_window": 180, "target_vol": 0.3}
    assert other.rule == unit.rule


def test_exposure_and_check_speed_read_the_run():
    run = Run(times=("a", "b"), returns=(0.1, 0.2), turnover=0.0, costs=0.05 * CAPITAL,
              trades=(), short=False, held=({"A": 0.5, "B": -0.25}, {}))  # fmt: skip
    assert ce.exposure(run) == [0.75, 0]
    assert ce.check_speed(run) == pytest.approx(0.05 / 0.35)
