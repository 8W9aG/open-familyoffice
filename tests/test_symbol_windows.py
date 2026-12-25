"""A source's symbol with a window of dates (#1352, #2531)."""

# Reads data: units

import re
from dataclasses import replace

import pytest

from open_familyoffice.storage.symbol_windows import clip, joined, symbols, window
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source, load


@pytest.mark.parametrize("symbol", ["DD@2019-06-03", "DD@2019-6-3..", "DD@..20190603",
                                    "DD@2019-02-30..", "DD@x..2019-06-03"])  # fmt: skip
def test_a_window_that_is_not_two_dates_is_refused(symbol):
    with pytest.raises(ValueError, match=re.escape(repr(symbol))):
        window(symbol)


def test_a_window_splits_at_its_first_two_dots():
    with pytest.raises(ValueError, match=re.escape("'2019-06-03..' is not a date")):
        window("DD@..2019-06-03..")


def test_a_symbol_with_no_window_has_every_date():
    assert window("CELG") == ("CELG", "", "9999-12-31")
    assert window("DD@..") == ("DD", "", "9999-12-31")


def _bars(*days):
    return [Bar(f"{d}T00:00:00+00:00", {"value": 1.0}) for d in days]


def test_a_clip_keeps_the_bars_from_the_first_date_to_the_last_both_included():
    bars = _bars("2026-06-29", "2026-06-30", "2026-07-01", "2026-07-02")
    assert clip(bars, "34088@..2026-06-30") == bars[:2]
    assert clip(bars, "2115436@2026-07-01..") == bars[2:]
    assert clip(bars, "34088@2026-06-30..2026-07-01") == bars[1:3]
    assert clip(bars, "34088") == bars


def test_xom_names_each_sec_dataset_with_two_cik_windows_the_old_company_first():
    xom = load().tickers["XOM"]
    for dataset in ("sec-edgar", "sec-xbrl", "sec-insiders"):
        assert symbols(xom, dataset) == ["34088@..2026-06-30", "2115436@2026-07-01.."], dataset
    assert symbols(xom, "sec-text") == []


def test_the_symbols_are_in_the_order_of_their_windows_not_the_registry_s():
    reg = load()
    xom = reg.tickers["XOM"]
    late_first = tuple(reversed(xom.sources))
    assert symbols(replace(xom, sources=late_first), "sec-xbrl") == [
        "34088@..2026-06-30", "2115436@2026-07-01.."]  # fmt: skip
    assert Source("sec-xbrl", "34088@..2026-06-30") in xom.sources


def test_joined_gives_one_part_itself_none_as_empty_and_two_one_after_the_other():
    old, new = _bars("2026-03-31", "2026-06-30"), _bars("2026-09-30")
    assert joined([old]) is old
    assert joined([]) == []
    assert joined([old, new]) == old + new
