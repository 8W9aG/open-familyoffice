"""New Zealand's FIF rules (#253), against IR461's own examples."""

from datetime import date

import pytest

from open_familyoffice.costs import nz_fif
from open_familyoffice.costs.nz_fif import (
    FDR,
    THRESHOLD,
    Holding,
    after_fif,
    fif_income,
    quick_sale,
)
from open_familyoffice.costs.tax import REGIMES, Profile


def test_the_quick_sale_adjustment_is_ir461s_example():
    # Peak 15,000: the differential is min(5,000, 2,000). Average cost $154,000 / 7,000 = $22.
    moves = [(5_000, 110_000), (-4_000, 100_000), (2_000, 44_000)]
    assert quick_sale(10_000, moves) == pytest.approx(2_200)


def test_the_quick_sale_adjustment_is_the_gain_when_that_is_lower():
    # Bought 1,000 at $10, sold at $10.40: a gain of $400, under 5% × 1,000 × $10 = $500.
    assert quick_sale(0, [(1_000, 10_000), (-1_000, 10_400)]) == pytest.approx(400)


def test_a_sell_of_shares_held_from_the_start_is_not_a_quick_sale():
    # The sell comes before any buy, so no units of it follow this year's acquisitions.
    assert quick_sale(1_000, [(-500, 20_000), (500, 5_000)]) == 0.0


def test_only_the_part_of_a_sell_that_earlier_buys_cover_counts():
    # 300 bought at $10, then 500 sold for $6,000: only 300 are quick, for 300 × $12 − $3,000.
    moves = [(300, 3_000), (-500, 6_000), (-100, 1_200)]
    assert quick_sale(1_000, moves) == pytest.approx(min(FDR * 300 * 10, 600.0))
    # A second sell finds the earlier buys used up.
    assert quick_sale(1_000, [(300, 3_000), (-300, 6_000), (-100, 99_999)]) == pytest.approx(150)


def test_a_quick_sale_at_a_loss_adds_nothing():
    assert quick_sale(0, [(1_000, 10_000), (-1_000, 9_000)]) == 0.0


def test_no_buys_means_no_quick_sale():
    assert quick_sale(1_000, []) == 0.0
    assert quick_sale(1_000, [(-200, 3_000)]) == 0.0


@pytest.mark.parametrize("moves", [[(0, 10.0)], [(10, -1.0)], [(10, float("nan"))],
                                   [(float("inf"), 1.0)], [(-2_000, 1.0)]])  # fmt: skip
def test_quick_sale_refuses_bad_moves(moves):
    with pytest.raises(ValueError, match="^a move needs units and a finite amount|^the sell of"):
        quick_sale(1_000, moves)


def test_quick_sale_names_the_sell_that_is_too_big():
    with pytest.raises(ValueError, match="^the sell of 2000 units is more than is held$"):
        quick_sale(1_000, [(-2_000, 1.0)])
    with pytest.raises(ValueError, match="^a move needs units and a finite amount not below 0: 0$"):
        quick_sale(1_000, [(0, 1.0)])


def test_a_buy_of_one_unit_is_a_buy():
    # Peak amount 5% × 1 × $10 = $0.50, under the gain of $10.
    assert quick_sale(0, [(1, 10.0), (-1, 20.0)]) == pytest.approx(0.5)


def test_each_sell_uses_up_the_earlier_buys_in_turn():
    # 300 bought at $10, then sells of 200, 200 and 100 at $10.10. The first sell is all quick
    # (+$20), the second only for the 100 left (+$10), the third not at all. The peak amount,
    # 5% × 300 × $10 = $150, is above the gain of $30.
    moves = [(300, 3_000), (-200, 2_020), (-200, 2_020), (-100, 1_010)]
    assert quick_sale(1_000, moves) == pytest.approx(30.0)


def _bill_murphy():
    """IR461's example: three companies, $100,000 each at the start, no trades."""
    return [Holding("A", 100_000, 102_000), Holding("B", 100_000, 110_000),
            Holding("C", 100_000, 80_000)]  # fmt: skip


def test_a_cv_loss_is_reduced_to_zero_and_beats_fdr():
    # FDR is $15,000, CV is −$8,000, so the individual returns 0.
    assert fif_income(_bill_murphy(), 300_000) == (0.0, "CV")


def test_fdr_is_five_percent_of_opening_value_plus_the_quick_sales():
    holdings = [Holding("A", 200_000, 260_000, quick_sale=2_200)]
    assert fif_income(holdings, 254_000) == (pytest.approx(12_200), "FDR")


def test_cv_counts_gains_and_costs():
    # (closing 105,000 + gains 3,000) − (opening 100,000 + costs 6,000) = 2,000, under FDR's 5,000.
    holdings = [Holding("A", 100_000, 105_000, costs=6_000, gains=3_000)]
    assert fif_income(holdings, 106_000) == (pytest.approx(2_000), "CV")


def test_a_tie_between_the_methods_is_fdr():
    assert fif_income([Holding("A", 100_000, 105_000)], 100_000) == (pytest.approx(5_000), "FDR")


def test_the_threshold_exempts_a_portfolio_that_never_cost_more_than_it():
    holdings = [Holding("A", 40_000, 60_000)]
    assert fif_income(holdings, THRESHOLD) == (0.0, "exempt")
    # One dollar over, and the whole portfolio is under the rules: the first $50,000 too.
    assert fif_income(holdings, THRESHOLD + 1) == (pytest.approx(2_000), "FDR")


def test_asx_exempt_shares_are_left_out():
    holdings = [Holding("BHP", 500_000, 900_000, asx_exempt=True), Holding("A", 100_000, 90_000)]
    assert fif_income(holdings, 600_000) == (0.0, "CV")


@pytest.mark.parametrize("field", ["opening", "closing", "costs", "gains", "quick_sale"])
def test_fif_income_refuses_bad_values(field):
    with pytest.raises(ValueError, match="finite"):
        fif_income([Holding("A", **{"opening": 1.0, "closing": 1.0, field: -1.0})], 60_000)
    with pytest.raises(ValueError, match="^FIF values must be finite and not below 0$"):
        fif_income([Holding("A", **{"opening": 1.0, "closing": 1.0, field: float("nan")})], 60_000)


def test_fif_income_refuses_a_bad_peak_cost():
    for bad in (-1.0, float("inf")):
        with pytest.raises(ValueError, match="finite"):
            fif_income([], bad)


def test_after_fif_taxes_the_income_at_the_marginal_rate():
    holdings = [Holding("A", 200_000, 260_000, quick_sale=2_200)]
    result = after_fif(holdings, 254_000, date(2026, 6, 1))
    assert result.regime == "nz"
    assert result.year == date(2026, 4, 1)
    assert result.pretax == pytest.approx(60_000)
    with_gains = [Holding("A", 200_000, 260_000, costs=1_000, gains=3_000)]
    assert after_fif(with_gains, 254_000, date(2026, 6, 1)).pretax == pytest.approx(62_000)
    assert result.tax == pytest.approx(12_200 * REGIMES["nz"].profile.income)
    assert result.carried == 0.0
    assert result.notes[0] == f"FIF income by FDR (IR461, April 2026: {nz_fif.SOURCE})."
    assert "foreign tax credits" in result.notes[1]
    assert after_fif(holdings, 254_000, date(2026, 6, 1), profile=Profile(0.39)).tax == (
        pytest.approx(12_200 * 0.39)
    )


def test_the_constants_are_ir461s():
    assert (FDR, THRESHOLD) == (0.05, 50_000.0)
    assert nz_fif.SOURCE.endswith("ir461.pdf")
