"""Point-in-time repeat-sales vintages and buying rules for UK homes (#4572)."""

import numpy as np
import pytest

from open_familyoffice.property import repeat_sales, rules


def test_vintages_empty_cutoffs_returns_empty_matrix():
    out = repeat_sales.vintages(
        np.array([0]), np.array([1]), np.array([0.1]), np.array([], dtype=np.int64)
    )
    assert out.shape == (0, 0) and out.dtype == np.float64


def test_vintages_fits_only_pairs_sold_by_each_cutoff():
    path = np.array([0.0, 0.1, 0.25, 0.2, 0.4])
    # Unsorted by sold; month 2 has no sale until cutoff 2.
    bought = np.array([0, 2, 0, 1, 1, 0])
    sold = np.array([4, 3, 1, 2, 3, 2])
    returns = path[sold] - path[bought]
    cutoffs = np.array([1, 2, 3, 4], dtype=np.int64)

    got = repeat_sales.vintages(bought, sold, returns, cutoffs)
    assert got.shape == (4, 5)
    # At cutoff 1: only pair (0, 1) exists -> levels [0, 0.1], later months are nan.
    assert np.log(got[0, :2]) == pytest.approx(path[:2])
    assert np.isnan(got[0, 2:]).all()
    # At cutoff 3: pairs with sold <= 3 give exact levels for months 0..3.
    assert np.log(got[2, :4]) == pytest.approx(path[:4])
    assert np.isnan(got[2, 4])

    # Strict non-lookahead: corrupting a pair sold at month 4 cannot change cutoffs <= 3.
    corrupted = returns.copy()
    corrupted[0] = 99.0  # sold == 4
    got_corrupted = repeat_sales.vintages(bought, sold, corrupted, cutoffs)
    assert np.array_equal(got[:3], got_corrupted[:3], equal_nan=True)
    assert not np.allclose(got[3], got_corrupted[3])


def test_vintages_matches_build_on_noisy_pairs():
    rng = np.random.default_rng(7)
    months = 24
    path = np.cumsum(np.concatenate([[0.0], rng.normal(0.01, 0.02, months - 1)]))
    bought = rng.integers(0, months - 1, 800)
    sold = bought + 1 + rng.integers(0, months, 800) % (months - 1 - bought)
    held = sold - bought
    noise = rng.normal(0.0, np.sqrt(0.01 + 0.003 * held))
    returns = path[sold] - path[bought] + noise
    cutoffs = np.array([15, 20, 23], dtype=np.int64)
    got = repeat_sales.vintages(bought, sold, returns, cutoffs)
    for row, cutoff in enumerate(cutoffs):
        keep = sold <= cutoff
        want = repeat_sales.build(bought[keep], sold[keep], returns[keep], int(cutoff) + 1).levels
        assert got[row, : int(cutoff) + 1] == pytest.approx(want, rel=1e-10)
        assert np.isnan(got[row, int(cutoff) + 1 :]).all()


def test_vintages_leaves_nan_when_a_month_has_no_sale():
    # Month 1 has no sale when cutoff is 2 (only pair is 0 -> 2).
    bought = np.array([0, 1, 0])
    sold = np.array([2, 3, 3])
    returns = np.array([0.2, 0.1, 0.3])
    got = repeat_sales.vintages(bought, sold, returns, np.array([0, 2, 3], dtype=np.int64))
    assert np.isnan(got[0]).all()
    assert np.isnan(got[1]).all()
    assert np.isfinite(got[2, :4]).all() and got[2, 0] == pytest.approx(1.0)


def test_vintages_leaves_nan_when_cutoff_graph_is_disconnected():
    # At cutoff 3, pairs (0, 2) and (1, 3) touch every month 0..3 but form two components.
    bought = np.array([0, 1, 0])
    sold = np.array([2, 3, 4])
    returns = np.array([0.2, 0.1, 0.4])
    got = repeat_sales.vintages(bought, sold, returns, np.array([3], dtype=np.int64))
    assert np.isnan(got[0]).all()


def test_vintages_handles_constant_holding_period():
    # Every pair held for 1 month -> var_h == 0 -> drift == 0, exact recovery.
    bought = np.array([0, 1, 2])
    sold = np.array([1, 2, 3])
    returns = np.array([0.1, 0.2, -0.05])
    got = repeat_sales.vintages(bought, sold, returns, np.array([3], dtype=np.int64))
    assert np.log(got[0]) == pytest.approx([0.0, 0.1, 0.3, 0.25])


def test_vintages_clamps_negative_drift_to_zero():
    # Short pairs have large errors and long pairs have zero error, so raw slope is negative.
    bought = np.array([0, 0, 1, 1, 0, 0])
    sold = np.array([1, 1, 2, 2, 2, 2])
    returns = np.array([0.5, -0.3, 0.5, -0.3, 0.2, 0.2])
    got = repeat_sales.vintages(bought, sold, returns, np.array([2], dtype=np.int64))
    want = repeat_sales.build(bought, sold, returns, 3).levels
    assert got[0] == pytest.approx(want, rel=1e-10)


def test_yield_spread_respects_lags_threshold_and_non_lookahead():
    months = 10
    rent = np.full((2, months), 500.0)  # 6,000/yr -> 6.0% yield
    average = np.full((2, months), 100_000.0)
    mortgage = np.full(months, 0.03)  # + 0.006 margin = 3.6% -> spread = 2.4%

    # Cell 1 has lower rent (450/mo -> 5.4% yield -> spread = 1.8% < 2.0%).
    rent[1, :] = 450.0
    # Missing mortgage at t=5 affects t=6 (RATE_LAG=1).
    # Missing rent at t=5 affects t=7 (RENT_LAG=2).
    # Missing average at t=4 affects t=8 (SALES_LAG=4).
    mortgage[5] = np.nan
    rent[0, 5] = np.nan
    average[1, 4] = np.nan

    pick, eligible = rules.yield_spread(rent, average, mortgage)
    assert pick.dtype == np.bool_ and eligible.dtype == np.bool_
    assert not eligible[:4].any()
    assert eligible[4] and eligible[5] and eligible[9]
    assert not eligible[6] and not eligible[7] and not eligible[8]
    assert pick[0, 4] and not pick[1, 4]
    assert not pick[:, 6:9].any()

    # Exact equality boundary (>=) using exact binary fractions (1/16 - 1/32 = 1/32).
    exact_rent = np.full((1, 6), 100_000.0 * 0.0625 / 12.0)
    exact_avg = np.full((1, 6), 100_000.0)
    exact_mort = np.full(6, 0.03125)
    pick_eq, _ = rules.yield_spread(
        exact_rent, exact_avg, exact_mort, margin=0.0, threshold=0.03125
    )
    assert pick_eq[0, 4]
    pick_gt, _ = rules.yield_spread(
        exact_rent, exact_avg, exact_mort, margin=0.001, threshold=0.03125
    )
    assert not pick_gt[0, 4]

    # Mutating future data after t - lag cannot alter month 4.
    rent2, avg2, mort2 = rent.copy(), average.copy(), mortgage.copy()
    rent2[:, 3:] = 10_000.0
    avg2[:, 1:] = 1.0
    mort2[4:] = 0.50
    pick2, elig2 = rules.yield_spread(rent2, avg2, mort2)
    assert elig2[4] == eligible[4] and np.array_equal(pick2[:, 4], pick[:, 4])


def test_regional_fall_uses_point_in_time_vintages_and_repeats_per_region():
    months = 20
    # 2 regions, 2 types each -> 4 cells.
    vint = np.ones((2, months, months))
    # For t=16 -> k=12, lookback=12 -> compares k=12 vs k-12=0.
    vint[0, 12, 12] = 0.95  # region 0 fell (< 1.0)
    vint[1, 12, 12] = 1.00  # region 1 flat (not < 1.0)
    # For t=17 -> k=13, missing previous level -> ineligible.
    vint[0, 13, 1] = np.nan
    # For t=18 -> k=14, missing current level -> ineligible.
    vint[1, 14, 14] = np.nan

    pick, eligible = rules.regional_fall(vint, cells_per_region=2, lookback=12)
    assert pick.dtype == np.bool_ and eligible.dtype == np.bool_
    assert pick.shape == (4, months)
    assert not eligible[:16].any()
    assert eligible[16] and not eligible[17] and not eligible[18] and eligible[19]
    assert pick[:, 16].tolist() == [True, True, False, False]

    # Mutating future vintages (k > 12) cannot change t=16.
    vint2 = vint.copy()
    vint2[:, 13:, :] = 0.1
    pick2, elig2 = rules.regional_fall(vint2, cells_per_region=2, lookback=12)
    assert elig2[16] == eligible[16] and np.array_equal(pick2[:, 16], pick[:, 16])


def test_reits_up_uses_lagged_price_return_and_strict_inequality():
    close = np.full(18, 100.0)
    # t=13 -> now=close[12], prev=close[0].
    close[12] = 105.0  # up
    close[13] = 100.0  # flat (not >)
    close[14] = 95.0  # down
    close[15] = np.nan  # missing now -> t=16 ineligible
    close[4] = np.nan  # missing prev -> t=17 ineligible

    pick, eligible = rules.reits_up(close, cells=3, lookback=12)
    assert pick.dtype == np.bool_ and eligible.dtype == np.bool_
    assert pick.shape == (3, 18)
    assert not eligible[:13].any()
    assert eligible[13] and eligible[14] and eligible[15] and not eligible[16] and not eligible[17]
    assert pick[:, 13].all()
    assert not pick[:, 14].any()
    assert not pick[:, 15].any()

    # Mutating future close at index >= 13 cannot change t=13.
    close2 = close.copy()
    close2[13:] = 1.0
    pick2, elig2 = rules.reits_up(close2, cells=3, lookback=12)
    assert elig2[13] == eligible[13] and np.array_equal(pick2[:, 13], pick[:, 13])


def test_evaluate_compares_selected_and_blended_against_baseline():
    # 2 cells, 4 start months, 1-year hold so yearly return = max(multiple, 0) - 1.
    multiples = np.array(
        [
            [1.20, 1.10, 0.80, -0.50],  # cell 0
            [1.00, 1.30, 1.00, 1.00],  # cell 1
        ]
    )
    cash = np.array([1.02, 1.02, 1.05, 1.02])
    weights = np.array([0.75, 0.25])
    # Eligible months: 1, 2, 3 (month 0 excluded).
    eligible = np.array([False, True, True, True])
    # Month 1: buy cell 1 only (mult 1.30).
    # Month 2: buy nothing -> cash (mult 1.05).
    # Month 3: buy cell 0 only (mult -0.50 -> yearly -1.0).
    pick = np.array(
        [
            [True, False, False, True],
            [True, True, False, False],
        ]
    )

    got = rules.evaluate(multiples, cash, weights, pick, eligible, years=1)
    # Baseline multiples on months 1, 2, 3: 1.15, 0.85, and -0.125.
    # Their yearly returns are 0.15, -0.15, and -1.0.
    base_y = np.array([0.15, -0.15, -1.0])
    # Blended multiples on months 1, 2, 3: 1.30, 1.05, -0.50 -> y = [0.30, 0.05, -1.0]
    blended_y = np.array([0.30, 0.05, -1.0])
    # Selected (active months 1, 3): y = [0.30, -1.0]; base on active: [0.15, -1.0]
    sel_y = np.array([0.30, -1.0])
    base_act_y = np.array([0.15, -1.0])

    assert got["eligible_months"] == 3 and got["active_months"] == 2
    assert got["active_share"] == pytest.approx(2 / 3)
    assert got["mean_cells"] == pytest.approx((1 + 0 + 1) / 3)
    assert got["baseline_mean"] == pytest.approx(base_y.mean())
    assert got["baseline_min"] == pytest.approx(-1.0)
    assert got["baseline_median"] == pytest.approx(-0.15)
    assert got["blended_mean"] == pytest.approx(blended_y.mean())
    assert got["blended_min"] == pytest.approx(-1.0)
    assert got["blended_median"] == pytest.approx(0.05)
    assert got["blended_diff"] == pytest.approx(blended_y.mean() - base_y.mean())
    # Blended > baseline on months 1 (1.30>1.15) and 2 (1.05>0.85), not month 3 (-0.50<-0.125).
    assert got["blended_beats_baseline"] == pytest.approx(2 / 3)
    assert got["cash_mean"] == pytest.approx(np.array([0.02, 0.05, 0.02]).mean())
    assert got["selected_mean"] == pytest.approx(sel_y.mean())
    assert got["selected_min"] == pytest.approx(-1.0)
    assert got["selected_median"] == pytest.approx(-0.35)
    assert got["baseline_on_active_mean"] == pytest.approx(base_act_y.mean())
    assert got["selected_diff"] == pytest.approx(sel_y.mean() - base_y.mean())
    assert got["selection_diff"] == pytest.approx(sel_y.mean() - base_act_y.mean())
    assert got["timing_diff"] == pytest.approx(base_act_y.mean() - base_y.mean())


def test_evaluate_handles_zero_active_months_and_rejects_no_eligible():
    multiples = np.ones((2, 3)) * 1.1
    cash = np.ones(3) * 1.03
    weights = np.array([0.5, 0.5])
    pick = np.zeros((2, 3), dtype=np.bool_)

    with pytest.raises(ValueError, match="^no eligible month to evaluate$"):
        rules.evaluate(multiples, cash, weights, pick, np.zeros(3, dtype=np.bool_), years=1)

    got = rules.evaluate(multiples, cash, weights, pick, np.ones(3, dtype=np.bool_), years=1)
    assert got["active_months"] == 0 and got["active_share"] == 0.0
    assert got["blended_mean"] == pytest.approx(0.03)
    for key in (
        "selected_mean",
        "selected_min",
        "selected_median",
        "baseline_on_active_mean",
        "selected_diff",
        "selection_diff",
        "timing_diff",
    ):
        assert got[key] is None
