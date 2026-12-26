"""A Form 4 trade's price, corrected when it is filed in the wrong unit (#4145)."""

# Reads data: units

from datetime import UTC, datetime

import pytest

from open_familyoffice.storage import trade_prices as tp
from open_familyoffice.storage.insider_trades import Filing, Trade
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

SALE = Trade("S", "2023-08-28", 37160.0, 554101.0, 100275779.0, True, "Common Stock")


@pytest.mark.parametrize(("shares", "price", "close", "want"), [
    (37160.0, 554101.0, 554.32, 554.101),  # Lilly, 2023: 1,000 times
    (10000.0, 682827.0, 67.5, 68.2827),  # Salesforce, 2008: 10,000 times
    (1665.0, 1432.0, 14.39, 14.32),  # Seagate, 2011: 100 times
    (7.0, 28778.56, 2910.0, 2877.856),  # Alphabet, 2021: 10 times
    (40e6, 525.6e6, 13.12, 13.14),  # AMD, 2017: the trade's total
    (1000.0, 554.0, 554.32, 554.0),  # right as filed
    (1.0, 407984.0, 269.6, 407984.0),  # Berkshire's class A against its class B: 1,513 times
    (10.0, 91900.0, 3043.0, 91900.0),  # the same before the split of 2010: 30 times
    (51.0, 59.27, 7.37, 59.27),  # GE, filed on the basis of a later reverse split
    (1000.0, 5.5, 554.32, 5.5),  # too low: left as filed
    (1000.0, 0.0, 554.32, 0.0),  # no price
])  # fmt: skip
def test_a_price_is_corrected_only_when_a_known_slip_explains_it(shares, price, close, want):
    trade = SALE._replace(shares=shares, price=price)
    got = tp.corrected(trade, lambda day: [close])
    assert got.price == pytest.approx(want, rel=1e-12)
    assert got == trade._replace(price=got.price)  # nothing else changes


@pytest.mark.parametrize(
    ("ratio", "slip"),
    [(1000 * 1.19, True), (1000 * 1.21, False), (1000 / 1.19, True), (1000 / 1.21, False)],
)
def test_a_corrected_price_is_within_a_fifth_of_the_close(ratio, slip):
    got = tp.corrected(SALE._replace(price=100 * ratio), lambda day: [100.0])
    assert (got.price != 100 * ratio) is slip


@pytest.mark.parametrize("price", [120.0, 100.0 / 1.2])
def test_a_price_exactly_a_fifth_from_the_close_is_near_it(price):
    assert tp._near(price, 100.0)


def test_only_a_block_of_100_shares_can_have_its_total_as_its_price():
    def price(shares):
        filed = SALE._replace(shares=shares, price=shares * 13.0)
        return tp.corrected(filed, lambda day: [13.0]).price

    assert price(100.0) == price(500.0) == 13.0
    assert price(50.0) == 650.0


@pytest.mark.parametrize("title", ["Preferred Stock, Series I", "5.95% Fixed Rate Noncumulative"])
def test_a_trade_in_preferred_stock_stays_as_filed(title):
    trade = SALE._replace(price=1000.0, title=title)
    assert tp.corrected(trade, lambda day: [10.0]) is trade


def test_a_price_near_either_share_class_is_right_and_no_close_changes_nothing():
    trade = SALE._replace(price=100.0)
    assert tp.corrected(trade, lambda day: [10.0, 101.0]) is not None
    assert tp.corrected(trade, lambda day: [10.0, 101.0]).price == 100.0
    assert tp.corrected(trade, lambda day: [10.0]).price == 10.0
    assert tp.corrected(SALE, tp.unknown) is SALE


def test_the_close_is_that_of_the_trade_date_and_every_trade_of_a_filing_is_read():
    asked = []
    filing = Filing("a", "2023-08-29", 0.0, "4", (1,), True, {},
                    (SALE, SALE._replace(day="2023-08-25", price=555.54)))  # fmt: skip
    [got] = tp.in_dollars([filing], lambda day: asked.append(day) or [554.32])
    assert asked == ["2023-08-28", "2023-08-25"]
    assert got == filing._replace(
        trades=(SALE._replace(price=554.101), filing.trades[1]))  # fmt: skip


def _line(day, seen, **values):
    names = {"split": tp.SPLIT, "close": tp.CLOSE}
    return {"time": f"{day}T04:00:00+00:00", "seen_at": f"{seen}T01:00:00+00:00",
            "values": {names[k]: v for k, v in values.items()}}  # fmt: skip


def test_the_stored_closes_are_put_back_on_the_basis_of_their_own_day():
    lines = [
        _line("2024-06-05", "2024-06-06", close=1220.0),  # stored before the split, as it traded
        _line("2024-06-06", "2024-07-01", close=121.0),  # stored after it, divided by it
        _line("2024-06-10", "2024-07-01", close=122.0, split=10.0),  # the split's own day
        _line("2024-06-11", "2024-07-01", close=0.0),  # no close
        _line("2024-06-13", "2024-07-01"),  # nor here
        _line("2024-06-12", "2024-07-01", close=99.0),
        _line("2024-06-12", "2024-07-02", close=123.0),  # a revision
    ]
    assert tp.as_traded(lines) == (["2024-06-05", "2024-06-06", "2024-06-10", "2024-06-12"],
                                   [1220.0, 1210.0, 122.0, 123.0])  # fmt: skip


def test_a_close_of_a_dollar_or_less_is_a_close():
    lines = [
        _line("2009-03-05", "2009-03-06", close=1.0),
        _line("2009-03-06", "2009-03-07", close=0.35),
    ]
    assert tp.as_traded(lines) == (["2009-03-05", "2009-03-06"], [1.0, 0.35])


def test_a_close_stored_on_the_day_of_a_split_is_on_the_basis_after_it():
    lines = [_line("2024-06-07", "2024-06-10", close=121.0),
             _line("2024-06-10", "2024-06-10", close=122.0, split=10.0)]  # fmt: skip
    assert tp.as_traded(lines)[1] == [1210.0, 122.0]


def test_a_close_from_the_store_is_the_last_one_in_the_week_before_the_trade(tmp_path, monkeypatch):
    first, second = Source("yahoo-finance", "AAA"), Source("spinco-prices", "9")
    monkeypatch.setattr(tp, "_sources", lambda: {"9": [("yahoo-finance", "AAA"),
                                                       ("spinco-prices", "9")]})  # fmt: skip
    store, now = Store(tmp_path), datetime(2025, 1, 1, tzinfo=UTC)
    store.record(first, [Bar("2024-03-01T05:00:00+00:00", {"Close": 10.0}),
                         Bar("2024-03-04T05:00:00+00:00", {"Close": 11.0})], now)  # fmt: skip
    store.record(second, [Bar("2024-03-04T05:00:00+00:00", {"Close": 70.0})], now)
    on = tp.closes(tmp_path, "9")
    assert on("2024-03-04") == [11.0, 70.0]
    assert on("2024-03-03") == [10.0]  # a Sunday: Friday's
    assert on("2024-03-11") == [11.0, 70.0]
    assert on("2024-03-12") == []  # over a week
    assert on("2024-02-29") == []  # before the first close
    assert on("") == on("0025-07-25") == on("0001-01-01") == []  # typos
    assert on("20240304") == on("2024-W10-1") == []  # other forms of a day with a close (#4372)
    assert tp.closes(tmp_path, "8")("2024-03-04") == []  # not in the registry
    assert tp.closes(None, "9") is tp.unknown


def test_the_registry_gives_an_issuer_each_of_its_price_series():
    found = tp._sources()
    assert found["59478"] == [("yahoo-finance", "LLY")]
    assert ("yahoo-finance", "GOOG") in found["1652044"]  # a CIK with a window, two classes
    assert ("yahoo-finance", "GOOGL") in found["1652044"]
    assert {d for series in found.values() for d, _ in series} <= set(tp.PRICES)
    assert all(found.values())  # every company with insider trades has a price series
