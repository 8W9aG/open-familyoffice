"""A sell that drifts past the units held by rounding still closes them (#1383).

The tests name ``open_familyoffice.costs.matching``.
"""

from datetime import date, timedelta

import pytest

from open_familyoffice.costs.matching import SECURITY, Trade, first_in, uk_matching

START = date(2020, 1, 1)


def _trade(day, units, price):
    """A trade of ``units`` (negative for a sell) of one security, with no costs."""
    return Trade("X", day, units, price, 0.0, SECURITY)


def _drifted():
    """A thousand buys of 100.123456789 units, and a sell of their sum taken the other way.

    Summed in date order, as the pool and the lots add them, the buys come to 1.5e-9 units
    less than the sell. That is the drift of many fractional fills, which the fixed 1e-9
    tolerance used to refuse.
    """
    units = [100.123456789] * 1000
    held = sum(units)
    sold = 0.0
    for u in reversed(units):
        sold += u
    assert sold - held > 1e-9  # the drift is over the old tolerance
    buys = [_trade(START + timedelta(days=i), u, 1.0) for i, u in enumerate(units)]
    return buys, sold


@pytest.mark.parametrize("rule", [first_in, uk_matching])
def test_a_sell_that_drifts_past_the_units_held_closes_them(rule):
    buys, sold = _drifted()
    (gain,) = rule([*buys, _trade(date(2024, 1, 1), -sold, 2.0)])
    assert gain.amount == pytest.approx(sold)  # each unit, bought at 1.0, sells at 2.0
    # A real oversell, of a millionth of the position, is still refused.
    with pytest.raises(ValueError, match="exceeds the units held"):
        rule([*buys, _trade(date(2024, 1, 1), -sold * (1 + 1e-6), 2.0)])


@pytest.mark.parametrize("rule", [first_in, uk_matching])
def test_after_a_drifted_sell_nothing_is_left_to_sell(rule):
    buys, sold = _drifted()
    trades = [*buys, _trade(date(2024, 1, 1), -sold, 2.0), _trade(date(2024, 2, 1), -1e-3, 2.0)]
    with pytest.raises(
        ValueError, match="^a sell of 0.001 X exceeds the units held on 2024-02-01$"
    ):
        rule(trades)


@pytest.mark.parametrize("rule", [first_in, uk_matching])
def test_a_small_position_keeps_a_tolerance_of_one_unit_s_share(rule):
    buy = _trade(START, 1e-3, 1.0)
    (gain,) = rule([buy, _trade(date(2021, 1, 1), -(1e-3 + 5e-10), 2.0)])  # under 1e-9 of 1 unit
    assert gain.amount == pytest.approx(1e-3)
    with pytest.raises(ValueError, match="exceeds the units held"):
        rule([buy, _trade(date(2021, 1, 1), -(1e-3 + 2e-9), 2.0)])


def test_a_sell_across_two_lots_inherits_the_losses_deferred_into_both():
    # Sell 2 at a loss of 5 each, then buy 1 back on each of two days: each lot takes 5.
    trades = [_trade(START, 2, 10.0), _trade(date(2020, 1, 10), -2, 5.0),
              _trade(date(2020, 1, 15), 1, 5.0), _trade(date(2020, 1, 20), 1, 5.0),
              _trade(date(2020, 3, 1), -2, 6.0)]  # fmt: skip
    loss, later = first_in(trades, wash=True)
    assert loss.deferred == pytest.approx(10.0)
    assert later.inherited == pytest.approx(10.0)  # from both lots, not the last one only


def test_the_rest_of_a_lot_partly_sold_is_not_its_own_replacement():
    # The loss-making sell takes half of one lot, bought 5 days before it. Its other half
    # is the same purchase, so no loss is deferred into it.
    trades = [_trade(date(2020, 1, 5), 2, 10.0), _trade(date(2020, 1, 10), -1, 5.0)]
    (gain,) = first_in(trades, wash=True)
    assert gain.deferred == 0.0 and gain.amount == pytest.approx(-5.0)


def test_a_large_sell_that_the_30_day_rule_mostly_matches_closes_the_pool():
    # A pair priced near 0.006, such as JPYUSD, trades millions of units. The same-day
    # rule takes almost all of a sell, and the rest is 3e-8 units over a pool of 6e-9.
    # That is drift of the sums, about 1e-15 of the sell, so the sell closes the pool.
    day = date(2026, 12, 10)
    big = 6_727_941.416653972
    parts = [3237.1918400211403, -5617.515723856972, -1145.9495832709, -1256.7357277798221,
             -3202.131663095056]  # fmt: skip
    trades = [_trade(day, big, 0.006184), *(_trade(day, u, 0.00619) for u in parts)]
    held = big + sum(parts)
    trades.append(_trade(day, -(held + 3e-8), 0.006189))
    gains = uk_matching(trades)
    assert len(gains) == 5
    # A real oversell, of a millionth of the sell, is still refused.
    trades[-1] = _trade(day, -held * (1 + 1e-6), 0.006189)
    with pytest.raises(ValueError, match="exceeds the units held"):
        uk_matching(trades)
