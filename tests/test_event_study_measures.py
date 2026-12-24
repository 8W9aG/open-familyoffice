"""The hedges and the tests of the event study (#3729)."""

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_study_measures as em  # noqa: E402
from test_event_catalogue import make  # noqa: E402

from open_familyoffice.evaluation.stats.haircut import t_tail  # noqa: E402


def test_the_panel_puts_each_bar_on_the_adjusted_basis_and_leaves_holes():
    bar = {"Open": 10.0, "High": 12.0, "Low": 8.0, "Close": 10.0, "Adj Close": 5.0, "Volume": 7.0}
    bars = [{"2020-01-02": bar}, {"2020-01-02": bar, "2020-01-03": {"Open": 1.0, "Close": 2.0}}]
    panel = em.Panel.of(["A", "SPY"], bars, "SPY", 1)
    assert panel.days == (date(2020, 1, 2), date(2020, 1, 3))
    assert [a[0, 0] for a in (panel.open, panel.close, panel.high, panel.low, panel.volume)] == [
        5.0, 5.0, 6.0, 4.0, 7.0]  # fmt: skip
    assert np.isnan(panel.close[1, 0])
    assert panel.close[1, 1] == 2.0  # with no adjusted close, as it is
    assert list(panel.stocks) == [0]


def test_a_holding_runs_from_the_open_to_the_close_of_its_last_session():
    panel = make(n=5)
    held = panel.held(3)
    assert held[1, 0] == pytest.approx(panel.close[3, 0] / panel.open[1, 0] - 1)
    assert np.isnan(held[3:]).all()
    assert np.isfinite(held[2, 0])
    assert np.isnan(panel.held(9)).all()


def test_the_trailing_window_ends_before_its_row_and_needs_every_value():
    values = np.array([[1.0], [2.0], [4.0], [np.nan], [5.0], [6.0], [7.0], [9.0]])
    mean, sd = em.trailing(values, 3)
    assert np.isnan(mean[:3]).all()
    assert mean[3, 0] == pytest.approx(7 / 3)
    assert sd[3, 0] == pytest.approx(np.std([1, 2, 4], ddof=1))
    assert np.isnan(mean[4:7]).all()
    assert mean[7, 0] == pytest.approx(6.0)


def test_the_hedge_is_the_ols_fit_on_the_sessions_before_it():
    panel = make()
    fit, r = em.hedges(panel), panel.returns()
    t, window = 300, slice(300 - em.WINDOW, 300)
    x = np.column_stack([np.ones(em.WINDOW), r[window, 2], r[window, 3]])
    coef, left, *_ = np.linalg.lstsq(x, r[window, 0], rcond=None)
    assert fit.fund[t, 0] == 3  # the stock loads on the first fund
    got = [fit.constant[t, 0], fit.market[t, 0], fit.sector[t, 0]]
    assert got == pytest.approx(list(coef))
    assert fit.risk[t, 0] == pytest.approx(math.sqrt(left[0] / (em.WINDOW - 3)))
    cov = np.cov(r[window, 0], r[window, 2])
    assert fit.alone[t, 0] == pytest.approx(cov[0, 1] / cov[1, 1])
    hedged = fit.unexplained(r)
    assert hedged[t, 0] == pytest.approx(r[t, 0] - coef[1] * r[t, 2] - coef[2] * r[t, 3])


def test_a_hedge_needs_enough_sessions_and_ignores_every_later_one():
    panel = make()
    fit = em.hedges(panel)
    assert (fit.fund[: em.LEAST + 1, 0] == -1).all()  # the first session has no return
    assert fit.fund[em.LEAST + 1, 0] == 3
    assert np.isnan(fit.unexplained(panel.returns())[em.LEAST, 0])
    t = 300
    panel.close[t:] *= 1.3
    again = em.hedges(panel)
    for name in ("market", "sector", "risk", "constant", "alone"):
        assert getattr(again, name)[t, 0] == getattr(fit, name)[t, 0]


def test_a_fund_with_a_shorter_history_doesn_t_compete():
    panel = make()
    panel.close[:200, 3] = np.nan  # the best fund starts late
    fit = em.hedges(panel)
    assert fit.fund[300, 0] == 4
    assert fit.fund[200 + em.WINDOW - 220, 0] == 4


def test_likeness_is_the_mean_residual_correlation_of_the_day_s_stocks():
    panel = make(stocks=3)
    fit, r = em.hedges(panel), panel.returns()
    t, window = 300, slice(300 - em.WINDOW, 300)
    left = []
    for n in range(3):
        fund = fit.fund[t, n]
        left.append(r[window, n] - fit.constant[t, n] - fit.market[t, n] * r[window, 3]
                    - fit.sector[t, n] * r[window, fund])  # fmt: skip
    corr = np.corrcoef(left)
    total, pairs = em.likeness(r, fit, t, [0, 1, 2])
    assert pairs == 3
    assert total == pytest.approx(corr[0, 1] + corr[0, 2] + corr[1, 2])
    assert em.likeness(r, fit, t, [0]) == (0.0, 0)


def test_the_clustered_error_sums_the_day_before_it_squares():
    values, entries = np.array([1.0, 3.0, 5.0, -1.0]), np.array([4, 4, 6, 7])
    got = em.clustered(values, entries, 1)
    scores = [-1 + 1, 3, -3]  # less the mean of 2, by day
    se = math.sqrt(sum(s * s for s in scores) * 3 / 2) / 4
    assert got["mean"] == 2.0
    assert got["se"] == pytest.approx(se)
    assert got["t"] == pytest.approx(2 / se)
    assert got["p"] == pytest.approx(t_tail(2 / se, 2))
    assert got["high"] - 2.0 == pytest.approx(2.0 - got["low"])
    assert (got["high"] - 2.0) / se == pytest.approx(4.302653, abs=1e-4)  # t at 2 degrees


def test_a_longer_holding_adds_the_sessions_that_it_shares():
    values, entries = np.array([1.0, 2.0, 6.0]), np.array([0, 1, 3])
    u = values - 3.0
    total = (u**2).sum() + 2 * (2 / 3) * u[0] * u[1] + 2 * (1 / 3) * u[1] * u[2]
    got = em.clustered(values, entries, 3)
    assert got["se"] == pytest.approx(math.sqrt(total * 3 / 2) / 3)


def test_equal_values_give_no_test():
    same, entries = np.ones(4), np.arange(4)
    assert em.clustered(same, entries, 1)["p"] == 1.0
    assert em.standardised(same, entries, 0.1) == {"t": 0.0, "p": 1.0}


def test_the_adjustment_is_kolari_and_pynnonen_s_on_one_day():
    scaled = np.array([0.5, 1.0, 2.0, 0.1, 1.4])
    plain = scaled.mean() / (scaled.std(ddof=1) / math.sqrt(5))
    r, n = 0.2, 5
    one = np.array([3, 3, 3, 3, 4])  # four on one day: the mean of n_d - 1 is 12/5
    got = em.standardised(scaled, one, r)
    assert got["t"] == pytest.approx(plain * math.sqrt((1 - r) / (1 + 12 / n * r)))
    assert em.standardised(scaled, one, -0.3)["t"] == pytest.approx(plain)
    assert em.standardised(scaled, np.arange(5), 0.0)["t"] == pytest.approx(plain)


def test_the_larger_p_value_counts():
    rng = np.random.default_rng(3)
    values, entries = rng.normal(0.3, 1, 80), np.repeat(np.arange(40), 2)
    got = em.tested(values, values, entries, 1, 0.9)
    first, second = em.clustered(values, entries, 1), em.standardised(values, entries, 0.9)
    assert got["p"] == max(first["p"], second["p"]) == second["p"]
    assert (got["events"], got["days"]) == (80, 40)
    assert got["hit"] == (values > 0).mean()


def test_the_tests_hold_their_size_when_a_day_s_events_move_together():
    rng, rejected = np.random.default_rng(11), 0
    entries = np.repeat(np.arange(60), 5)
    for _ in range(300):
        common = np.repeat(rng.normal(0, 0.5, 60), 5)
        values = common + rng.normal(0, 1, 300)
        rejected += em.tested(values, values, entries, 1, 0.2)["p"] < 0.05
    assert rejected / 300 < 0.08
