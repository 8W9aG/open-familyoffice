"""The cost models per venue (#9)."""

import math

import pytest

from open_familyoffice.costs import CHECKED, EXTRACT, SOURCINGS, VENUES, CostModel, percent, up_to


def test_every_venue_names_its_source_and_how_it_was_read():
    assert set(SOURCINGS) == {CHECKED, EXTRACT}
    for venue, model in VENUES.items():
        assert model.venue == venue
        assert model.sourcing in SOURCINGS
        assert model.source.startswith(("https://", "docs/"))
        assert model.read == ("2026-11-30" if venue == "ibkr-us-futures" else "2026-11-27")


def test_ibkr_fixed_charges_a_share_rate_with_a_floor_and_a_cap():
    ibkr = VENUES["ibkr-us-stocks"]
    assert ibkr.fee(50.0, 1000, False) == pytest.approx(5.0)  # 0.005 a share
    assert ibkr.fee(50.0, 100, False) == 1.0  # the USD 1.00 floor
    assert ibkr.fee(0.5, 100, True) == pytest.approx(0.5)  # 1% of the value caps the floor
    assert ibkr.fee(0.1, 10_000, False) == pytest.approx(10.0)  # 1% of the value caps the rate
    assert ibkr.days_in_year == 360


def test_kalshi_rounds_its_fee_up_to_the_cent():
    kalshi = VENUES["kalshi"]
    assert kalshi.fee(0.5, 100, False) == pytest.approx(1.75)  # exactly 1.75, not 1.76
    assert kalshi.fee(0.05, 100, False) == pytest.approx(0.34)  # 0.3325 rounds up
    assert kalshi.fee(0.5, 100, True) == pytest.approx(0.44)  # 0.4375 at the maker rate
    assert kalshi.fee(0.5, 1, False) == pytest.approx(0.02)  # 0.0175 rounds up to 2 cents


def test_up_to_ignores_floating_point_noise_but_not_a_real_excess():
    assert up_to(1.7500000000000002, 0.01) == pytest.approx(1.75)
    assert up_to(1.751, 0.01) == pytest.approx(1.76)
    assert up_to(0.0, 0.01) == 0.0


def test_polymarket_charges_takers_by_category_and_makers_nothing():
    assert VENUES["polymarket-sports"].fee(0.5, 100, False) == pytest.approx(1.25)
    assert VENUES["polymarket-economics"].fee(0.5, 100, False) == pytest.approx(0.25)
    assert VENUES["polymarket-geopolitics"].fee(0.5, 100, False) == 0.0
    assert VENUES["polymarket-sports"].fee(0.5, 100, True) == 0.0
    assert VENUES["polymarket-sports"].fee(0.3, 1, False) == 0.0105  # 5 decimal places


def test_polymarket_us_rounds_half_to_even_and_pays_makers_nothing():
    us = VENUES["polymarket-us"]
    assert us.fee(0.5, 100, False) == pytest.approx(2.75)
    assert us.fee(0.5, 1, False) == 0.03  # 0.0275 rounds to 0.03
    assert us.fee(0.5, 100, True) == 0.0


def test_percent_fees_differ_for_makers_and_takers():
    us = VENUES["coinbase-advanced-us"]
    assert us.fee(100.0, 2, True) == pytest.approx(1.0)
    assert us.fee(100.0, 2, False) == pytest.approx(1.8)
    uk = VENUES["coinbase-advanced-uk"]
    assert uk.fee(100.0, 2, True) == pytest.approx(0.5)
    assert uk.fee(100.0, 2, False) == pytest.approx(1.0)
    assert percent(0.1, 0.2)(10.0, 1, False) == pytest.approx(2.0)


def test_betfair_takes_its_commission_on_net_winnings_only():
    betfair = VENUES["betfair-exchange"]
    assert betfair.fee(2.0, 10, False) == 0.0
    assert betfair.settle(400.0) == pytest.approx(20.0)
    assert betfair.settle(-50.0) == 0.0
    assert VENUES["bookmaker"].settle(400.0) == 0.0
    assert VENUES["bookmaker"].fee(2.0, 10, False) == 0.0


def test_a_taker_pays_half_the_spread_and_the_impact_and_a_maker_only_the_fee():
    model = CostModel("test", percent(0.001, 0.002), "https://example.org", "2026-11-27",
                      CHECKED)  # fmt: skip
    taker = model.charge(100.0, 10, spread=0.2, impact=0.001)
    assert taker == pytest.approx(2.0 + 10 * 0.1 + 10 * 0.1)
    assert model.charge(100.0, 10, maker=True, spread=0.2, impact=0.001) == pytest.approx(1.0)
    assert model.charge(100.0, 10) == pytest.approx(2.0)


def test_a_round_trip_charges_both_legs_with_their_own_spreads():
    model = CostModel("test", percent(0.0, 0.01), "https://example.org", "2026-11-27", CHECKED)
    cost = model.round_trip(100.0, 110.0, 10, spreads=(0.2, 0.4))
    assert cost == pytest.approx(10.0 + 1.0 + 11.0 + 2.0)
    assert model.round_trip(100.0, 110.0, 10, maker=True) == 0.0


@pytest.mark.parametrize("field", ["price", "quantity", "spread", "impact"])
@pytest.mark.parametrize("value", [-1.0, math.nan, math.inf])
def test_a_negative_or_non_finite_input_is_refused(field, value):
    model = VENUES["kalshi"]
    args = {"price": 0.5, "quantity": 10.0, "spread": 0.0, "impact": 0.0} | {field: value}
    with pytest.raises(ValueError, match=field):
        model.charge(args["price"], args["quantity"], spread=args["spread"],
                     impact=args["impact"])  # fmt: skip


def test_zero_is_a_valid_input():
    assert VENUES["polymarket-geopolitics"].charge(0.0, 0.0) == 0.0


def test_carry_charges_a_yearly_rate_over_the_days_held():
    ibkr = VENUES["ibkr-us-stocks"]
    assert ibkr.carry(36_000.0, 10, 0.05) == pytest.approx(50.0)  # 360 days a year
    assert VENUES["kalshi"].carry(36_500.0, 10, 0.15) == pytest.approx(150.0)  # 365
