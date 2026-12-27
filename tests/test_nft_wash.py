"""The wash-trade rules and the daily bars (#1711)."""

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.nft import wash
from open_familyoffice.nft.chain import Sale
from tests.nft_chain import ANN, APES, BOB, CAT, DAN

START = int(datetime(2022, 7, 1, tzinfo=UTC).timestamp())
DAYS = 86_400


def _sale(day, token, seller, buyer, eth=1.0):
    return Sale(START + round(day * DAYS), "opensea", APES, float(token), seller, buyer, eth)


def test_an_honest_market_has_no_reason():
    sales = [_sale(0, 1, ANN, BOB), _sale(1, 1, BOB, CAT), _sale(2, 1, CAT, DAN)]
    assert wash.reasons(sales) == [None, None, None]


def test_a_sale_to_oneself_is_flagged():
    assert wash.reasons([_sale(0, 1, ANN, ANN)]) == ["self"]


@pytest.mark.parametrize(("day", "why"), [(30, "returned"), (30.001, None)])
def test_a_token_that_comes_back_is_flagged_for_thirty_days(day, why):
    sales = [_sale(0, 1, ANN, BOB), _sale(0, 1, BOB, CAT), _sale(day, 1, CAT, ANN)]
    assert wash.reasons(sales) == [None, None, why]


def test_another_token_from_a_buyer_of_ones_own_is_honest():
    assert wash.reasons([_sale(0, 1, ANN, BOB), _sale(1, 2, BOB, ANN)]) == [None, None]


@pytest.mark.parametrize(("day", "why"), [(30, "pair"), (30.001, None)])
def test_the_third_trade_of_two_wallets_is_flagged(day, why):
    sales = [_sale(0, 1, ANN, BOB), _sale(5, 2, BOB, ANN), _sale(day, 3, ANN, BOB)]
    assert wash.reasons(sales) == [None, None, why]


@pytest.mark.parametrize(
    ("eth", "why"), [(20.0, None), (20.1, "price"), (0.2, None), (0.19, "price")]
)
def test_a_price_far_from_the_week_before_is_flagged(eth, why):
    before = [_sale(n, n, f"s{n}", f"b{n}", p) for n, p in enumerate((1.0, 2.0, 2.0, 3.0, 9.0))]
    assert wash.reasons([*before, _sale(7, 9, ANN, BOB, eth)])[-1] == why


def test_a_median_needs_five_sales_in_the_seven_days_before():
    sales = [_sale(n, n, ANN, BOB, 1.0 + n) for n in range(5)]
    late = [_sale(5, 9, ANN, BOB), _sale(8, 9, ANN, BOB)]
    assert wash.medians([*sales, *late]) == {date(2022, 7, 6): 3.0, date(2022, 7, 9): 3.0}
    assert wash.medians([*sales[1:], late[0]]) == {}


def test_a_later_sale_never_changes_a_reason():
    sales = [_sale(0, 1, ANN, BOB), _sale(1, 1, BOB, ANN), _sale(1, 1, ANN, BOB),
             _sale(2, 2, CAT, CAT), _sale(3, 2, CAT, DAN, 50.0)]  # fmt: skip
    whole = wash.reasons(sales)
    assert whole == [None, "returned", "returned", "self", None]
    assert [wash.reasons(sales[:n]) for n in range(6)] == [whole[:n] for n in range(6)]


def test_a_bar_counts_the_flagged_sales_apart():
    prices = [float(n) for n in range(11, 0, -1)]
    found = wash.bar(date(2022, 7, 1), wash.Day(prices, [5.0, 6.0], [99.0]))
    assert found.time == "2022-07-01T00:00:00+00:00"
    assert found.values == {"sales": 11.0, "volume_eth": 66.0, "wash_sales": 2.0,
                            "wash_volume_eth": 11.0, "far_sales": 1.0,
                            "far_volume_eth": 99.0, "low_eth": 2.0, "median_eth": 6.0}  # fmt: skip
    assert wash.bar(date(2022, 7, 1), wash.Day([4.0], [], [])).values["low_eth"] == 4.0


def test_each_day_has_a_bar_and_the_days_before_only_give_reasons():
    sales = [_sale(0, 1, ANN, BOB), _sale(2, 1, BOB, ANN, 2.0), _sale(4, 2, CAT, DAN, 3.0)]
    first = date(2022, 7, 1) + timedelta(1)
    bars = wash.bars(sales, first, first + timedelta(2))
    assert [b.time[:10] for b in bars] == ["2022-07-02", "2022-07-03", "2022-07-04"]
    quiet = {"sales": 0.0, "volume_eth": 0.0, "wash_sales": 0.0, "wash_volume_eth": 0.0,
             "far_sales": 0.0, "far_volume_eth": 0.0}  # fmt: skip
    assert bars[0].values == bars[2].values == quiet
    assert bars[1].values == quiet | {"wash_sales": 1.0, "wash_volume_eth": 2.0}


def test_a_sale_far_from_the_usual_price_is_not_called_a_wash_trade():
    before = [_sale(0, n, f"s{n}", f"b{n}") for n in range(5)]
    day = date(2022, 7, 2)
    [bar] = wash.bars([*before, _sale(1, 9, ANN, BOB, 11.0), _sale(1, 8, CAT, DAN)], day, day)
    assert bar.values["far_sales"] == 1.0 and bar.values["far_volume_eth"] == 11.0
    assert bar.values["wash_sales"] == 0.0 and bar.values["volume_eth"] == 1.0


def test_a_contract_that_holds_tokens_for_many_people_is_no_trader():
    [blend] = wash.SHARED
    pairs = [_sale(n, n, ANN, blend) for n in range(4)]
    assert wash.reasons(pairs) == [None] * 4
    returned = [_sale(0, 1, blend, BOB), _sale(1, 1, BOB, blend), _sale(2, 1, blend, BOB)]
    assert wash.reasons(returned) == [None, None, "returned"]  # its buyer had sold it
    assert wash.reasons([_sale(0, 1, blend, blend)]) == [None]
