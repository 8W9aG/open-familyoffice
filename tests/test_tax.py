"""The tax regimes (#9): matching, holding periods, losses, wash sales, bets and contracts."""

import math
from dataclasses import replace
from datetime import UTC, date, datetime

import pytest

from open_familyoffice.costs.costs import CHECKED, EXTRACT
from open_familyoffice.costs.dividend_tax import (
    Dividend,
    gross_and_withheld,
    net_dividends,
    year_tax,
)
from open_familyoffice.costs.matching import (
    BET,
    FUTURE,
    KINDS,
    PREDICTION,
    SECURITY,
    SPREAD_BET,
    WASH_DAYS,
    Gain,
    Payoff,
    Trade,
    first_in,
    uk_matching,
)
from open_familyoffice.costs.tax import (
    REGIMES,
    Profile,
    _twelve_months,
    after_tax,
)
from open_familyoffice.fees.rules import up_to
from open_familyoffice.units import Ticker
from open_familyoffice.withholding import (
    CHINA,
    DEFAULT_SOURCES,
    IRS_TREATY_TABLE,
    REGIME_CODES,
    SWITZERLAND,
    UK_PROPERTY,
    US,
    WITHHOLDING,
    source_of,
    withheld,
)

D = date


def buy(day, units, price, costs=0.0, asset="X", kind=SECURITY):
    return Trade(asset, day, units, price, costs, kind)


def sell(day, units, price, costs=0.0, asset="X", kind=SECURITY):
    return buy(day, -units, price, costs, asset, kind)


# --- the regimes -----------------------------------------------------------------------


def test_each_regime_states_its_year_its_sources_and_how_they_were_read():
    assert set(REGIMES) == {"uk", "us", "au", "nz", "ae"}
    assert set(KINDS) == {SECURITY, FUTURE, BET, PREDICTION, SPREAD_BET}
    for code, regime in REGIMES.items():
        assert regime.code == code
        assert regime.sources and all(s.startswith("https://") for s in regime.sources)
        assert regime.sourcing in (CHECKED, EXTRACT)
    assert REGIMES["au"].sourcing == EXTRACT  # the ATO's pages refused automated reading
    assert REGIMES["uk"].profile == Profile(0.40, 0.24)
    assert REGIMES["us"].profile == Profile(0.32, 0.15)


@pytest.mark.parametrize(("code", "day", "start"), [
    ("uk", D(2026, 4, 5), D(2025, 4, 6)), ("uk", D(2026, 4, 6), D(2026, 4, 6)),
    ("au", D(2026, 6, 30), D(2025, 7, 1)), ("au", D(2026, 7, 1), D(2026, 7, 1)),
    ("nz", D(2026, 3, 31), D(2025, 4, 1)), ("nz", D(2026, 4, 1), D(2026, 4, 1)),
    ("us", D(2026, 12, 31), D(2026, 1, 1)), ("ae", D(2026, 1, 1), D(2026, 1, 1)),
])  # fmt: skip
def test_a_day_falls_in_the_tax_year_that_starts_on_or_before_it(code, day, start):
    assert REGIMES[code].year_of(day) == start


# --- first in, first out ---------------------------------------------------------------


def test_first_in_matches_the_oldest_units_and_splits_a_lot():
    trades = [buy(D(2026, 1, 1), 10, 10.0, costs=2.0), buy(D(2026, 2, 1), 10, 20.0),
              sell(D(2026, 3, 1), 15, 30.0, costs=1.5)]  # fmt: skip
    (gain,) = first_in(trades)
    assert gain.amount == pytest.approx(15 * 30 - 1.5 - (102 + 100))
    assert gain.held == 59 and gain.acquired == D(2026, 1, 1)
    (later,) = first_in([*trades, sell(D(2026, 4, 1), 5, 30.0)])[1:]
    assert later.amount == pytest.approx(150 - 100) and later.acquired == D(2026, 2, 1)


def test_first_in_keeps_assets_apart_and_orders_buys_before_sells_on_a_day():
    trades = [sell(D(2026, 1, 1), 1, 5.0, asset="B"), buy(D(2026, 1, 1), 1, 4.0, asset="B"),
              buy(D(2026, 1, 1), 1, 1.0, asset="A")]  # fmt: skip
    (gain,) = first_in(trades)
    assert (gain.asset, gain.amount, gain.held) == ("B", 1.0, 0)


def test_a_sell_beyond_the_units_held_is_refused():
    with pytest.raises(ValueError, match="exceeds the units held"):
        first_in([buy(D(2026, 1, 1), 1, 1.0), sell(D(2026, 1, 2), 2, 1.0)])
    with pytest.raises(ValueError, match="exceeds the units held"):
        uk_matching([buy(D(2026, 1, 1), 1, 1.0), sell(D(2026, 1, 2), 2, 1.0)])


@pytest.mark.parametrize("bad", [
    buy(D(2026, 1, 1), 1, 1.0, kind=BET), buy(D(2026, 1, 1), math.nan, 1.0),
    buy(D(2026, 1, 1), 1, math.inf), buy(D(2026, 1, 1), 1, 1.0, costs=math.nan),
    buy(D(2026, 1, 1), 1, -1.0), buy(D(2026, 1, 1), 1, 1.0, costs=-1.0),
    buy(D(2026, 1, 1), 0, 1.0),
])  # fmt: skip
def test_a_malformed_trade_is_refused(bad):
    with pytest.raises(ValueError, match="trade"):
        first_in([bad])


@pytest.mark.parametrize("name", ["quantity", "price", "costs"])
def test_a_non_finite_number_is_named(name):
    values = {"quantity": 1.0, "price": 1.0, "costs": 0.0} | {name: math.nan}
    with pytest.raises(ValueError, match=f"trade's {name} is not"):
        first_in([buy(D(2026, 1, 1), values["quantity"], values["price"], values["costs"])])


def test_a_free_trade_at_a_price_of_zero_is_allowed():
    (gain,) = first_in([buy(D(2026, 1, 1), 1, 0.0), sell(D(2026, 1, 2), 1, 0.0)])
    assert gain.amount == 0.0


# --- the US wash-sale rule -------------------------------------------------------------


def test_a_loss_with_a_buy_back_within_30_days_is_deferred_into_the_new_units():
    trades = [buy(D(2026, 1, 5), 100, 10.0), sell(D(2026, 3, 1), 100, 8.0),
              buy(D(2026, 3, 20), 100, 9.0), sell(D(2026, 12, 1), 100, 12.0)]  # fmt: skip
    first, second = first_in(trades, wash=True)
    assert (first.amount, first.deferred, first.result) == (0.0, 200.0, -200.0)
    assert second.amount == pytest.approx(1200 - 900 - 200)
    assert second.inherited == pytest.approx(200.0) and second.result == pytest.approx(300.0)
    assert second.acquired == D(2026, 1, 24)  # the 55 days held before move it back
    assert [g.deferred for g in first_in(trades)] == [0.0, 0.0]  # no rule, no deferral


def test_a_buy_within_30_days_before_the_loss_also_washes_it():
    trades = [buy(D(2026, 1, 1), 10, 10.0), buy(D(2026, 1, 20), 10, 9.0),
              sell(D(2026, 2, 1), 10, 8.0)]  # fmt: skip
    (gain,) = first_in(trades, wash=True)
    assert gain.deferred == pytest.approx(20.0) and gain.amount == pytest.approx(0.0)


def test_the_window_is_30_days_on_each_side():
    for gap, washed in ((WASH_DAYS, True), (WASH_DAYS + 1, False)):
        trades = [
            buy(D(2026, 1, 1), 1, 10.0),
            sell(D(2026, 3, 1), 1, 8.0),
            buy(D(2026, 3, 1).fromordinal(D(2026, 3, 1).toordinal() + gap), 1, 9.0),
        ]
        assert bool(first_in(trades, wash=True)[0].deferred) is washed


def test_a_gain_is_never_washed():
    trades = [buy(D(2026, 1, 1), 1, 10.0), sell(D(2026, 1, 10), 1, 12.0),
              buy(D(2026, 1, 15), 1, 11.0)]  # fmt: skip
    assert first_in(trades, wash=True)[0].deferred == 0.0


def test_a_smaller_buy_back_defers_its_share_of_the_loss_and_replaces_only_once():
    trades = [buy(D(2026, 1, 1), 10, 10.0), sell(D(2026, 2, 1), 10, 8.0),
              buy(D(2026, 2, 10), 4, 8.0), sell(D(2026, 2, 12), 1, 7.0)]  # fmt: skip
    first, second = first_in(trades, wash=True)
    assert first.deferred == pytest.approx(8.0)  # 4 of the 10 units: 40% of 20
    assert second.inherited == pytest.approx(2.0)  # one of the four replacement units
    assert second.deferred == 0.0  # the other three replaced the first loss already


def test_the_units_sold_never_replace_their_own_loss():
    trades = [buy(D(2026, 1, 1), 10, 10.0), sell(D(2026, 1, 10), 10, 8.0)]
    assert first_in(trades, wash=True)[0].deferred == 0.0


# --- the UK's matching -----------------------------------------------------------------


def test_uk_matches_the_same_day_then_the_next_30_days_then_the_pool():
    trades = [buy(D(2026, 1, 1), 10, 10.0), buy(D(2026, 1, 2), 10, 20.0),
              sell(D(2026, 2, 1), 12, 15.0), buy(D(2026, 2, 1), 2, 14.0, costs=1.0),
              buy(D(2026, 2, 20), 4, 16.0)]  # fmt: skip
    (gain,) = uk_matching(trades)
    same_day, next_days, pool = 2 * 14 + 1, 4 * 16, 6 * 15.0  # the pool's average is 15
    assert gain.amount == pytest.approx(12 * 15 - same_day - next_days - pool)
    assert (gain.held, gain.acquired) == (None, None)


def test_uk_buys_after_30_days_join_the_pool():
    trades = [buy(D(2026, 1, 1), 10, 10.0), sell(D(2026, 2, 1), 5, 8.0),
              buy(D(2026, 3, 4), 5, 9.0), sell(D(2026, 4, 1), 10, 9.0)]  # fmt: skip
    first, second = uk_matching(trades)
    assert first.amount == pytest.approx(5 * 8 - 5 * 10)
    assert second.amount == pytest.approx(90 - (50 + 45))  # the pool: 5 at 10 and 5 at 9


def test_uk_a_buy_back_matches_one_sell_only():
    trades = [buy(D(2026, 1, 1), 10, 10.0), sell(D(2026, 2, 1), 5, 8.0),
              sell(D(2026, 2, 2), 5, 8.0), buy(D(2026, 2, 5), 5, 9.0)]  # fmt: skip
    first, second = uk_matching(trades)
    assert first.amount == pytest.approx(40 - 45)  # the buy back
    assert second.amount == pytest.approx(40 - 50)  # the pool


# --- the US ----------------------------------------------------------------------------


def _year(code, gains=(), payoffs=(), profile=None, carried=0.0):
    regime = REGIMES[code]
    return regime.tax(list(gains), list(payoffs), profile or regime.profile, carried)


JUNE = D(2026, 6, 1)  # the day of the gains that the regime tests make


def g(amount, held=10, kind=SECURITY, acquired=None):
    return Gain("X", JUNE, amount, held, acquired or JUNE, kind)


def test_us_short_term_is_income_and_long_term_has_its_own_rate():
    tax, out, _ = _year("us", [g(1000), g(2000, held=366)])
    assert tax == pytest.approx(1000 * 0.32 + 2000 * 0.15) and out == 0.0
    assert _year("us", [g(1000, held=365)])[0] == pytest.approx(320.0)  # a year is short


def test_us_one_side_loss_offsets_the_other_side_gain():
    assert _year("us", [g(1000), g(-400, held=400)])[0] == pytest.approx(600 * 0.32)
    assert _year("us", [g(-400), g(1000, held=400)])[0] == pytest.approx(600 * 0.15)


def test_us_a_net_loss_offsets_3000_of_income_and_carries_the_rest():
    tax, out, _ = _year("us", [g(-5000), g(-1000, held=400)])
    assert tax == pytest.approx(-3000 * 0.32) and out == pytest.approx(3000.0)
    tax, out, _ = _year("us", [g(-1000)])
    assert tax == pytest.approx(-320.0) and out == 0.0


def test_us_losses_carried_in_come_off_short_term_gains():
    assert _year("us", [g(1000)], carried=400.0)[0] == pytest.approx(600 * 0.32)


def test_us_futures_are_60_percent_long_term_and_40_short():
    tax, _, _ = _year("us", [g(1000, held=5, kind=FUTURE)])
    assert tax == pytest.approx(400 * 0.32 + 600 * 0.15)


def test_us_gambling_losses_deduct_90_percent_up_to_the_winnings_when_itemized():
    bets = [Payoff(D(2026, 5, 1), 1000.0), Payoff(D(2026, 5, 2), -500.0, PREDICTION)]
    assert _year("us", payoffs=bets)[0] == pytest.approx((1000 - 450) * 0.32)
    big = [Payoff(D(2026, 5, 1), 1000.0), Payoff(D(2026, 5, 2), -5000.0)]
    assert _year("us", payoffs=big)[0] == pytest.approx(0.0)  # capped at the winnings
    plain = Profile(0.32, 0.15, itemizes=False)
    assert _year("us", payoffs=bets, profile=plain)[0] == pytest.approx(320.0)


def test_us_notes_the_wash_sale_and_the_cautious_reading():
    _, _, notes = _year("us", [Gain("X", D(2026, 6, 1), 0.0, 5, D(2026, 6, 1), deferred=1.0)])
    assert any("wash sale" in n for n in notes) and any("gambling" in n for n in notes)
    assert not any("wash sale" in n for n in _year("us", [g(1.0)])[2])


def test_us_without_a_gains_rate_taxes_long_term_as_income():
    assert _year("us", [g(1000, held=400)], profile=Profile(0.3))[0] == pytest.approx(300.0)


# --- the UK ----------------------------------------------------------------------------


def test_uk_taxes_gains_over_the_exemption_at_the_gains_rate():
    tax, out, _ = _year("uk", [g(10_000), g(-2000)])
    assert tax == pytest.approx((8000 - 3000) * 0.24) and out == 0.0
    assert _year("uk", [g(2000)])[0] == 0.0


def test_uk_carried_losses_come_off_only_down_to_the_exemption():
    tax, out, _ = _year("uk", [g(5000)], carried=4000.0)
    assert tax == 0.0 and out == pytest.approx(2000.0)
    tax, out, _ = _year("uk", [g(5000)], carried=1000.0)
    assert tax == pytest.approx(1000 * 0.24) and out == 0.0


def test_uk_a_net_loss_adds_to_the_losses_carried():
    tax, out, _ = _year("uk", [g(-700)], carried=100.0)
    assert tax == 0.0 and out == pytest.approx(800.0)


def test_uk_bets_and_spread_bets_are_exempt_and_contracts_are_not():
    payoffs = [Payoff(D(2026, 6, 1), 50_000.0), Payoff(D(2026, 6, 2), 6000.0, PREDICTION)]
    tax, _, notes = _year("uk", [g(9000, kind=SPREAD_BET)], payoffs)
    assert tax == pytest.approx((6000 - 3000) * 0.24)
    assert notes == (
        "Bets and spread bets are exempt.",
        "Prediction-market contracts are taxed as chargeable gains: HMRC has no guidance.",
    )


def test_uk_without_a_gains_rate_uses_the_income_rate():
    assert _year("uk", [g(4000)], profile=Profile(0.2))[0] == pytest.approx(200.0)


# --- Australia -------------------------------------------------------------------------


def test_au_halves_gains_held_at_least_12_months_after_the_losses():
    held = g(4000, acquired=D(2025, 5, 1))  # sold 2026-06-01, over a year
    tax, out, _ = _year("au", [held, g(1000), g(-1500)])
    # The loss goes first against the gain with no discount, then the rest is halved.
    assert tax == pytest.approx(0.5 * (4000 - 500) * 0.39) and out == 0.0


def test_au_unused_losses_carry_and_never_offset_income():
    tax, out, _ = _year("au", [g(1000), g(-3000)], carried=500.0)
    assert tax == 0.0 and out == pytest.approx(2500.0)


def test_au_12_months_does_not_count_the_day_bought_or_the_day_sold():
    def kept(bought, sold):
        return _twelve_months(Gain("X", sold, 1.0, 0, bought))

    assert not kept(D(2025, 7, 1), D(2026, 7, 1))
    assert kept(D(2025, 7, 1), D(2026, 7, 2))
    assert not kept(D(2024, 2, 29), D(2025, 3, 1))
    assert kept(D(2024, 2, 29), D(2025, 3, 2))
    assert not _twelve_months(Gain("X", D(2026, 1, 1), 1.0, None, None))


def test_au_bets_are_exempt_and_contracts_are_income():
    payoffs = [Payoff(D(2026, 6, 1), 9000.0), Payoff(D(2026, 6, 2), -100.0, PREDICTION)]
    tax, _, notes = _year("au", [g(1000)], payoffs)
    assert tax == pytest.approx((1000 - 100) * 0.39)
    assert any("Part IVA" in n for n in notes)


# --- New Zealand and the UAE -----------------------------------------------------------


def test_nz_taxes_every_gain_as_income_and_a_loss_offsets_income():
    tax, out, _ = _year("nz", [g(1000, held=900), g(-200)], [Payoff(D(2026, 6, 1), 50.0)])
    assert tax == pytest.approx(800 * 0.33) and out == 0.0
    tax, _, notes = _year("nz", [g(-1000)], [Payoff(D(2026, 6, 1), 100.0, PREDICTION)],
                          carried=100.0)  # fmt: skip
    assert tax == pytest.approx(-1000 * 0.33)
    assert notes == (
        "A buy-and-hold portfolio of foreign shares over NZD 50,000 is under the FIF "
        "rules instead: open_familyoffice.costs.nz_fif computes them.",
        "Prediction-market results are taken as income: Inland Revenue has no guidance.",
        "A net loss is taken to offset other income, which Inland Revenue's pages don't state.",
    )


def test_the_uae_charges_no_tax():
    tax, out, notes = _year("ae", [g(1e6)], [Payoff(D(2026, 1, 1), 1e6)], carried=5.0)
    assert (tax, out) == (0.0, 0.0) and "Corporate Tax" in notes[0]


# --- after_tax -------------------------------------------------------------------------


def test_after_tax_counts_only_the_year_and_gives_the_result_after_tax():
    trades = [buy(D(2026, 1, 5), 100, 10.0), sell(D(2026, 3, 1), 100, 8.0),
              buy(D(2026, 3, 20), 100, 9.0), sell(D(2026, 12, 1), 100, 12.0)]  # fmt: skip
    payoffs = [Payoff(D(2026, 6, 1), 10.0), Payoff(D(2025, 6, 1), 99.0)]
    us = after_tax("us", trades, payoffs, D(2026, 6, 1))
    assert (us.regime, us.year) == ("us", D(2026, 1, 1))
    assert us.pretax == pytest.approx(100.0 + 10.0)  # the wash sale's loss counts as lost
    assert us.tax == pytest.approx((100 + 10) * 0.32)
    assert us.after_tax == pytest.approx(us.pretax - us.tax)
    uk = after_tax(REGIMES["uk"], trades, payoffs, D(2026, 6, 1))
    assert uk.year == D(2026, 4, 6) and uk.pretax == pytest.approx(200.0 + 10.0)


def test_after_tax_uses_a_given_profile_and_carried_losses():
    trades = [buy(D(2026, 1, 5), 1, 10.0), sell(D(2026, 2, 1), 1, 1010.0)]
    result = after_tax("nz", trades, [], D(2026, 2, 1), profile=Profile(0.1), carried=500.0)
    assert result.tax == pytest.approx(50.0) and result.carried == 0.0


@pytest.mark.parametrize(("kwargs", "match"), [
    ({"regime": "fr"}, "no tax regime"), ({"regime": 3}, "no tax regime"),
    ({"carried": -1.0}, "carried"), ({"carried": math.nan}, "carried"),
    ({"payoffs": [Payoff(D(2026, 1, 1), 1.0, SECURITY)]}, "payoff"),
    ({"payoffs": [Payoff(D(2026, 1, 1), math.inf)]}, "payoff"),
])  # fmt: skip
def test_after_tax_refuses_bad_input(kwargs, match):
    args = {"regime": "us", "trades": [], "payoffs": [], "year": D(2026, 1, 1)} | kwargs
    carried = args.pop("carried", 0.0)
    with pytest.raises(ValueError, match=match):
        after_tax(args["regime"], args["trades"], args["payoffs"], args["year"],
                  carried=carried)  # fmt: skip


def test_a_lot_with_no_units_left_to_replace_a_loss_is_passed_over():
    trades = [
        buy(D(2026, 1, 1), 10, 10.0),
        buy(D(2026, 1, 20), 10, 9.0),
        sell(D(2026, 2, 1), 10, 8.0),  # washed into the 20 January units
        buy(D(2026, 2, 3), 5, 7.0),
        sell(D(2026, 2, 5), 10, 7.0),  # the 1 January lot is empty, so 3 February replaces
    ]
    first, second = first_in(trades, wash=True)
    assert first.deferred == pytest.approx(20.0)
    assert second.inherited == pytest.approx(20.0)
    assert second.deferred == pytest.approx(-(70 - 110) * 5 / 10)  # five of the ten units


def test_fractional_units_buy_before_they_sell_on_one_day():
    (gain,) = first_in([sell(D(2026, 1, 1), 0.5, 4.0), buy(D(2026, 1, 1), 0.5, 2.0)])
    assert gain.amount == pytest.approx(1.0)


def test_a_lot_sold_twice_after_a_wash_sale_passes_on_its_loss_in_shares():
    trades = [
        buy(D(2026, 1, 1), 10, 10.0),
        sell(D(2026, 1, 10), 10, 8.0),  # 20 lost, deferred into the 15 January units
        buy(D(2026, 1, 15), 10, 9.0),
        sell(D(2026, 5, 1), 4, 12.0),
        sell(D(2026, 6, 1), 6, 12.0),
    ]
    _, first, second = first_in(trades, wash=True)
    assert first.inherited == pytest.approx(8.0) and second.inherited == pytest.approx(12.0)
    assert second.amount == pytest.approx(72 - 54 - 12)


def test_a_fully_replaced_lot_is_skipped_for_a_later_one():
    trades = [
        buy(D(2026, 1, 1), 10, 10.0),
        buy(D(2026, 1, 10), 10, 10.0),
        sell(D(2026, 1, 15), 10, 8.0),  # washed into the 10 January units
        buy(D(2026, 1, 20), 10, 10.0),
        sell(D(2026, 1, 25), 10, 7.0),  # 1 January is empty, so 20 January replaces
    ]
    first, second = first_in(trades, wash=True)
    assert first.deferred == pytest.approx(20.0)
    assert second.deferred == pytest.approx(50.0)


def test_uk_matches_fractional_units_and_takes_the_sell_costs_off():
    trades = [
        buy(D(2026, 1, 1), 2, 10.0),
        sell(D(2026, 2, 1), 0.5, 12.0, costs=1.0),
        buy(D(2026, 2, 3), 0.5, 11.0),
    ]
    (gain,) = uk_matching(trades)
    assert gain.amount == pytest.approx(6 - 1 - 5.5)


def test_us_a_small_short_term_gain_against_a_long_term_loss_is_short_term():
    assert _year("us", [g(1.5), g(-1.0, held=400)])[0] == pytest.approx(0.5 * 0.32)
    assert _year("us", [g(0.0), g(10.0, held=400)])[0] == pytest.approx(1.5)


def test_up_to_treats_a_difference_under_a_billionth_of_a_step_as_noise():
    assert up_to(1.7500000000006, 0.01) == pytest.approx(1.75)


def test_small_amounts_count_like_large_ones():
    assert _year("au", [g(0.5)])[0] == pytest.approx(0.5 * 0.39)
    trades = [buy(D(2026, 1, 1), 1, 10.0), sell(D(2026, 1, 10), 1, 10.5),
              buy(D(2026, 1, 15), 1, 10.0)]  # fmt: skip
    assert first_in(trades, wash=True)[0].deferred == 0.0  # a gain of 0.5 is not washed


def test_uk_a_buy_on_the_30th_day_after_still_matches():
    trades = [buy(D(2026, 1, 1), 1, 10.0), sell(D(2026, 2, 1), 1, 8.0),
              buy(D(2026, 3, 3), 1, 9.0)]  # fmt: skip
    assert uk_matching(trades)[0].amount == pytest.approx(8 - 9)


def test_the_uk_error_names_the_units_sold():
    with pytest.raises(ValueError, match="a sell of 2 X exceeds"):
        uk_matching([buy(D(2026, 1, 1), 1, 1.0), sell(D(2026, 1, 2), 2, 1.0)])


T = datetime(2026, 3, 2, tzinfo=UTC)


RATES = [("uk", 0.85), ("us", 1.0), ("au", 0.85), ("nz", 0.85), ("ae", 0.70)]


@pytest.mark.parametrize(("regime", "kept"), RATES)
def test_us_dividends_are_net_of_each_regimes_withholding(regime, kept):
    net = net_dividends({"AAA": {T: 2.0}, "EUR": {T: 3.0}}, {"AAA": US, "EUR": ""}, regime)
    assert net == {"AAA": {T: pytest.approx(2.0 * kept)}, "EUR": {T: 3.0}}  # EUR stays gross


@pytest.mark.parametrize("regime", sorted(REGIMES))
def test_a_swiss_resident_ticker_bears_the_treaty_rate_under_each_regime(regime):
    # 35% is withheld, and each treaty's portfolio rate, 15%, is left after the refund.
    net = net_dividends({"VGNT": {T: 1.0}}, {"VGNT": SWITZERLAND}, regime)
    assert net == {"VGNT": {T: pytest.approx(0.85)}}
    gross, tax = gross_and_withheld(Dividend("VGNT", D(2026, 9, 4), 85.0, SWITZERLAND), regime)
    assert (gross, tax) == (pytest.approx(100.0), pytest.approx(15.0))


def test_a_swiss_dividend_s_credit_is_capped_at_the_tax_due():
    paid = [Dividend("VGNT", D(2026, 9, 4), 850.0, SWITZERLAND)]  # 1,000 gross, 150 borne
    assert year_tax("uk", paid) == pytest.approx(500 * 0.3575 - 150)
    assert year_tax("uk", paid, Profile(0.20, 0.18)) == pytest.approx(0.0)  # 50 due, < 150
    assert year_tax("us", paid) == pytest.approx(0.0)  # 15% at the gains rate, all credited
    assert year_tax("ae", paid) == 0.0


def test_the_withholding_rates_are_each_country_s_law_and_treaties():
    us, ch = WITHHOLDING[US], WITHHOLDING[SWITZERLAND]
    assert (us.statutory, us.refund) == (0.30, False)
    assert us.borne == {"uk": 0.15, "us": 0.0, "au": 0.15, "nz": 0.15, "ae": 0.30}
    assert (ch.statutory, ch.refund) == (0.35, True)
    assert ch.borne == dict.fromkeys(("uk", "us", "au", "nz", "ae"), 0.15)
    assert ch.law == "https://www.fedlex.admin.ch/eli/cc/1966/371_385_384/de"
    assert ch.treaties["uk"] == "https://www.fedlex.admin.ch/eli/cc/1978/1465_1465_1465/de"
    assert all(w.country == c for c, w in WITHHOLDING.items())
    assert all(set(w.borne) == set(w.treaties) == set(REGIMES) for w in WITHHOLDING.values())
    assert IRS_TREATY_TABLE == "https://www.irs.gov/pub/irs-lbi/tax-treaty-table-1.pdf"
    assert DEFAULT_SOURCES == {"USD": US, "CNY": CHINA}
    assert tuple(REGIMES) == REGIME_CODES  # the same codes, in the same order


def test_an_unknown_regime_has_no_withholding():
    with pytest.raises(ValueError, match=r"^no withholding for regime 'xx': one of \['ae', "):
        net_dividends({}, {}, "xx")


def test_a_country_with_no_rates_is_refused_and_no_country_is_gross():
    with pytest.raises(
        ValueError,
        match=r"^no withholding rates for dividends from 'JP': "
        r"one of \['CH', 'CN', 'GB property income', 'US'\]$",
    ):
        withheld("JP", "uk")
    assert withheld("", "uk") == 0.0


def test_a_ticker_s_source_is_its_own_else_its_currency_s_default():
    usd = Ticker("A", "A", "equities", "X", True, "USD", ())
    assert source_of(usd) == US
    assert source_of(replace(usd, dividend_source=SWITZERLAND)) == SWITZERLAND
    assert source_of(replace(usd, currency="GBP")) == ""


def test_each_regime_cites_the_withholding_table():
    for code, r in REGIMES.items():
        reit = WITHHOLDING[UK_PROPERTY]
        cited = (IRS_TREATY_TABLE, WITHHOLDING[SWITZERLAND].law,
                 WITHHOLDING[SWITZERLAND].treaties[code], WITHHOLDING[CHINA].law,
                 WITHHOLDING[CHINA].treaties[code], reit.law,
                 *([] if code == "uk" else [reit.treaties[code]]))  # fmt: skip
        assert r.sources[-len(cited) :] == cited


def test_yearly_tax_taxes_payoffs_across_years_with_carry_forward_and_validates():
    from open_familyoffice.costs.tax import yearly_tax

    assert yearly_tax("uk", [], payoffs=()) == {}
    assert yearly_tax("nowhere", [], payoffs=()) == {}
    payoffs = [
        Payoff(D(2025, 5, 1), -4000.0, PREDICTION),
        Payoff(D(2026, 6, 1), 10000.0, PREDICTION),
    ]
    assert yearly_tax("uk", [], payoffs=payoffs) == {
        D(2025, 4, 6): pytest.approx(0.0),
        D(2026, 4, 6): pytest.approx((10000.0 - 4000.0 - 3000.0) * 0.24),
    }
    us_payoffs = [
        Payoff(D(2026, 2, 1), 1000.0, PREDICTION),
        Payoff(D(2026, 3, 1), -500.0, PREDICTION),
    ]
    assert yearly_tax("us", [], payoffs=us_payoffs) == {
        D(2026, 1, 1): pytest.approx((1000.0 - 0.9 * 500.0) * 0.32),
    }
    assert yearly_tax("au", [], payoffs=[Payoff(D(2026, 8, 1), 1000.0, PREDICTION)]) == {
        D(2026, 7, 1): pytest.approx(390.0),
    }
    assert yearly_tax("nz", [], payoffs=[Payoff(D(2026, 5, 1), 1000.0, PREDICTION)]) == {
        D(2026, 4, 1): pytest.approx(330.0),
    }
    assert yearly_tax("ae", [], payoffs=payoffs) == {
        D(2025, 1, 1): 0.0,
        D(2026, 1, 1): 0.0,
    }
    # A capital loss on a trade offsets a prediction-market gain in the same UK tax year.
    trades = [buy(D(2026, 5, 1), 100, 20.0), sell(D(2026, 5, 2), 100, 10.0)]  # -1000 loss
    assert yearly_tax("uk", trades, payoffs=[Payoff(D(2026, 6, 1), 5000.0, PREDICTION)]) == {
        D(2026, 4, 6): pytest.approx((5000.0 - 1000.0 - 3000.0) * 0.24),
    }
    for bad in (Payoff(D(2026, 1, 1), 1.0, SECURITY), Payoff(D(2026, 1, 1), math.inf)):
        with pytest.raises(ValueError, match="payoff"):
            yearly_tax("uk", [], payoffs=[bad])
