"""The cost models per venue (#9)."""

import math
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.costs import (
    ALWAYS,
    CHECKED,
    EXTRACT,
    FX_VENUE,
    IBKR_FX_MINIMUM,
    IBKR_FX_RATE,
    NEVER,
    SOURCINGS,
    VENUES,
    CostModel,
    at_least,
    percent,
    up_to,
)

READS = {"ibkr-us-futures": "2026-11-30", FX_VENUE: "2026-12-02"}  # else 2026-11-27


def test_every_venue_names_its_source_and_how_it_was_read():
    assert set(SOURCINGS) == {CHECKED, EXTRACT}
    for venue, model in VENUES.items():
        assert model.venue == venue
        assert model.sourcing in SOURCINGS
        assert model.source.startswith(("https://", "docs/"))
        assert model.read == READS.get(venue, "2026-11-27")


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


def test_ibkr_fx_is_the_first_tier_of_the_maintainers_screenshot():
    # 0.20 basis point of the trade's value, at least USD 2.00 an order (#1189).
    assert (IBKR_FX_RATE, IBKR_FX_MINIMUM) == (0.00002, 2.00)
    fx = VENUES[FX_VENUE]
    assert (fx.venue, fx.sourcing, fx.margin_spread) == ("ibkr-fx", EXTRACT, 0.0)
    assert fx.source.endswith("commissions-spot-currencies.php")


def test_ibkr_fx_charges_a_share_of_the_value_with_a_minimum_an_order():
    fx = VENUES[FX_VENUE]
    assert fx.fee(1.08, 1_000_000, False) == pytest.approx(21.6)  # 0.2 bp of 1.08 million
    assert fx.fee(1.08, 1_000_000, True) == pytest.approx(21.6)  # a maker pays the same
    assert fx.fee(1.08, 10_000, False) == 2.0  # 0.216 is below the USD 2.00 minimum
    assert fx.fee(1.0, 100_000, False) == pytest.approx(2.0)  # exactly at the minimum
    assert fx.fee(1.0, 100_001, False) > 2.0


def test_ibkr_fx_charges_eurusd_and_usdjpy_the_same_share_of_value():
    # The same notional, quoted near 1 and near 150, pays the same fee (#1189).
    fx = VENUES[FX_VENUE]
    eurusd = fx.fee(1.08, 500_000 / 1.08, False)
    usdjpy = fx.fee(150.0, 500_000 / 150.0, False)
    assert eurusd == pytest.approx(usdjpy) == pytest.approx(10.0)


def test_at_least_takes_the_larger_of_the_rate_and_the_minimum():
    fee = at_least(0.01, 5.0)
    assert fee(10.0, 100, False) == 10.0
    assert fee(10.0, 10, True) == 5.0


START = datetime(2026, 3, 6, tzinfo=UTC)


def _dated(new_markets: bool, since: str = "2026-03-06") -> CostModel:
    return CostModel(
        "v", percent(0.0, 0.01), "https://example.com", "2026-12-10", CHECKED,
        since=since, since_source="https://example.com", new_markets=new_markets,
    )  # fmt: skip


def test_a_venue_with_no_start_date_charges_every_fill():
    assert VENUES["kalshi"].charged_from(START) == ALWAYS
    assert _dated(False, since="").charged_from(START) == ALWAYS


def test_a_start_date_by_fill_charges_from_its_midnight_utc_whenever_the_market_opened():
    model = _dated(False)
    assert model.charged_from(START - timedelta(days=400)) == START
    assert model.charged_from(START + timedelta(days=1)) == START


def test_a_start_date_for_new_markets_charges_a_market_listed_from_it_and_never_one_before():
    model = _dated(True)
    assert model.charged_from(START) == ALWAYS
    assert model.charged_from(START + timedelta(days=1)) == ALWAYS
    assert model.charged_from(START - timedelta(seconds=1)) == NEVER


def test_polymarkets_start_dates_come_from_its_changelog():
    """Crypto from 2026-03-06 for new markets; elections from Fee Structure V2 (#2507)."""
    economics, sports = VENUES["polymarket-economics"], VENUES["polymarket-sports"]
    assert (economics.since, economics.new_markets) == ("2026-03-06", True)
    assert (sports.since, sports.new_markets) == ("2026-03-30", False)
    for model in VENUES.values():
        if model.since:
            assert date.fromisoformat(model.since)
            assert model.since_source == "https://docs.polymarket.com/changelog"
        else:
            assert not model.since_source and not model.new_markets
