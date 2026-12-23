"""Each Form 4 trade counted once, over filings that repeat it (#3904)."""

import pytest

from open_familyoffice.storage import insider_trades as it
from open_familyoffice.storage.insider_trades import Filing, Trade

SALE = Trade("S", "2025-03-12", 100.0, 16.0, 900.0, False)


def _filing(accession, *trades, filed="2025-03-14", form="4", owners=(1,), large=False):
    return Filing(accession, filed, 0.0, form, owners, large, {}, trades)


def _kept(*filings, closings=()):
    return {f.accession: kept for f, kept in it.counted(filings, closings)}


def test_a_group_s_second_form_repeats_the_trade():
    got = _kept(_filing("b", SALE, owners=(11,)), _filing("a", SALE, owners=(1, 2)))
    assert got == {"a": [SALE], "b": []}  # the lower accession number is the first report


@pytest.mark.parametrize("change", [
    {"code": "P"}, {"day": "2025-03-13"}, {"shares": 101.0}, {"price": 16.01}, {"after": 800.0},
    {"after": None},
])  # fmt: skip
def test_a_form_4_with_any_other_field_is_another_trade(change):
    other = SALE._replace(**change)
    assert _kept(_filing("a", SALE), _filing("b", other)) == {"a": [SALE], "b": [other]}


def test_two_people_who_hold_directly_made_two_equal_trades():
    mine = SALE._replace(direct=True)
    assert _kept(_filing("a", mine), _filing("b", mine, owners=(2,)))["b"] == [mine]
    # One owner in common, a holder of over 10%, or an indirect holding: one trade.
    assert _kept(_filing("a", mine), _filing("b", mine, owners=(2, 1)))["b"] == []
    assert _kept(_filing("a", mine, large=True), _filing("b", mine, owners=(2,)))["b"] == []
    assert _kept(_filing("a", mine), _filing("b", mine, owners=(2,), large=True))["b"] == []
    assert _kept(_filing("a", mine), _filing("b", SALE, owners=(2,)))["b"] == []
    assert _kept(_filing("a", SALE), _filing("b", mine, owners=(2,)))["b"] == []


def test_the_indirect_holding_must_be_of_the_same_trade():
    mine = SALE._replace(direct=True)
    other = SALE._replace(shares=5.0)  # indirect, but another trade
    assert _kept(_filing("a", mine, other), _filing("b", mine, owners=(2,)))["b"] == [mine]


def test_equal_rows_in_one_filing_are_as_many_trades():
    assert _kept(_filing("a", SALE, SALE)) == {"a": [SALE, SALE]}
    assert _kept(_filing("a", SALE, SALE), _filing("b", SALE, SALE, SALE))["b"] == [SALE]
    assert _kept(_filing("a", SALE), _filing("b", SALE), _filing("c", SALE, SALE))["c"] == [SALE]


@pytest.mark.parametrize(("change", "repeat"), [
    ({"after": 5.0}, True), ({"price": 17.0, "after": 5.0}, True),
    ({"shares": 7.0, "after": 5.0}, True), ({"shares": 7.0, "price": 17.0}, False),
    ({"code": "P", "after": 5.0}, False), ({"day": "2025-03-11", "after": 5.0}, False),
])  # fmt: skip
def test_an_amendment_corrects_one_field_of_its_owner_s_trade(change, repeat):
    fixed = SALE._replace(**change)
    late = _filing("b", fixed, filed="2025-06-16", form="4/A")
    assert _kept(_filing("a", SALE), late)["b"] == ([] if repeat else [fixed])


def test_an_amendment_of_another_owner_repeats_only_an_unchanged_trade():
    fixed = SALE._replace(after=5.0)
    assert _kept(_filing("a", SALE), _filing("b", fixed, form="4/A", owners=(2,)))["b"] == [fixed]
    assert _kept(_filing("a", SALE), _filing("b", SALE, form="4/A", owners=(2,)))["b"] == []


def test_an_amendment_that_adds_a_lot_at_the_same_price_adds_only_that_lot():
    second, third = SALE._replace(shares=200.0, after=700.0), SALE._replace(shares=5.0, after=695.0)
    late = _filing("b", SALE, second, third, form="4/A")
    assert _kept(_filing("a", SALE, second), late)["b"] == [third]


def test_an_amendment_comes_after_the_original_of_its_day():
    # Another filing agent's number sorts first, but the 4/A is still the later report.
    assert _kept(_filing("0", SALE, form="4/A"), _filing("9", SALE)) == {"9": [SALE], "0": []}


def test_a_report_counts_from_the_trade_date_and_for_a_year():
    late = _filing("b", SALE, filed="2026-03-15", form="4/A")
    assert _kept(_filing("a", SALE, filed="2025-03-14"), late)["b"] == []  # 366 days
    assert _kept(_filing("a", SALE, filed="2025-03-13"), late)["b"] == [SALE]  # 367 days
    assert _kept(_filing("a", SALE, filed="2025-03-12"), _filing("b", SALE))["b"] == []
    assert _kept(_filing("a", SALE, filed="2025-03-11"), _filing("b", SALE))["b"] == [SALE]


def test_a_repeat_of_a_repeat_is_a_repeat():
    middle = _filing("b", SALE, filed="2025-12-01", form="4/A")
    last = _filing("c", SALE, filed="2026-06-01", form="4/A")  # over a year after the first
    assert _kept(_filing("a", SALE), middle, last) == {"a": [SALE], "b": [], "c": []}


def test_the_first_day_to_read_is_the_trade_date_within_a_year():
    assert it.earliest([_filing("a", SALE), _filing("b", SALE._replace(day="2025-03-13"))]) == (
        "2025-03-12"
    )
    assert it.earliest([_filing("a", SALE._replace(day="0013-03-12"))]) == "2024-03-13"
    assert it.earliest([_filing("a", SALE._replace(day=""))]) == "2024-03-13"
    assert it.earliest([_filing("a")]) is None


def test_a_sale_in_the_week_from_a_closing_is_the_takeover_s():
    def kept(day, code="S"):
        trade = SALE._replace(day=day, code=code)
        return _kept(_filing("a", trade, filed="2025-04-30"), closings=["2025-03-12"])["a"]

    assert kept("2025-03-12") == kept("2025-03-19") == []
    assert kept("2025-03-11") and kept("2025-03-20")
    assert kept("2025-03-12", code="P")  # a purchase stays
