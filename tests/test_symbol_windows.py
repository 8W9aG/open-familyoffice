"""A source's symbol with a window of dates (#1352, #2531)."""

# Reads data: units

import re
from dataclasses import replace

import pytest

from open_familyoffice.storage.symbol_windows import (
    clip,
    first_filing,
    joined,
    split,
    symbols,
    window,
    windowed,
)
from open_familyoffice.store.store import KNOWN, Bar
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


def test_mrk_reads_old_merck_before_the_merger_and_never_schering_plough():
    # CIK 310158 was Schering-Plough until it bought Merck on 2009-11-03 (#4329).
    mrk = load().tickers["MRK"]
    for dataset in ("sec-edgar", "sec-text", "sec-insiders"):
        assert symbols(mrk, dataset) == ["64978@..2009-11-02", "310158@2009-11-03.."], dataset
    # Merck filed its own 2007 and 2008 again after the merger (#4333).
    assert symbols(mrk, "sec-xbrl") == ["64978@..2009-11-02", "310158@filed-2009-11-03.."]


def test_a_windowed_fetcher_gets_the_window_s_first_date_only_when_it_asks_for_it():
    asked = []

    def fetch(symbol, horizon, last, **kwargs):
        asked.append((symbol, horizon, last, kwargs))
        return _bars("2026-06-30", "2026-07-01")

    plain, since = windowed(fetch), windowed(fetch, since=True)
    assert plain("7@2026-07-01..", "daily", "x", root="r") == _bars("2026-07-01")
    assert since("7@2026-07-01..", "daily", "x", root="r") == _bars("2026-07-01")
    assert since("7@..2026-06-30.revenue", "daily", None) == _bars("2026-06-30")
    assert since("7", "daily", None) == _bars("2026-06-30", "2026-07-01")
    assert asked == [("7", "daily", "x", {"root": "r"}),
                     ("7", "daily", "x", {"root": "r", "since": "2026-07-01"}),
                     ("7.revenue", "daily", None, {"since": ""}),
                     ("7", "daily", None, {})]  # fmt: skip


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


@pytest.mark.parametrize("symbol", ["7@filed-..", "7@filed-2009-11-03..2010-01-01",
                                    "7@filed-..2010-01-01"])  # fmt: skip
def test_a_window_by_filing_date_has_a_first_date_and_no_last_one(symbol):
    for read in (window, first_filing):
        with pytest.raises(ValueError, match=re.escape(
                f"{symbol!r}: a window by filing date is filed-DATE..")):  # fmt: skip
            read(symbol)


def test_a_window_by_filing_date_refuses_a_date_that_does_not_exist():
    with pytest.raises(ValueError, match=re.escape("'2009-02-30' is not a date")):
        window("7@filed-2009-02-30..")


def test_a_window_by_filing_date_limits_the_filings_and_keeps_every_bar():
    symbol = "310158@filed-2009-11-03.."
    assert window(symbol) == ("310158", "", "9999-12-31")
    assert first_filing(symbol) == "2009-11-03"
    assert split(symbol + ".revenue") == ("310158.revenue", symbol)
    bars = _bars("2007-12-31", "2010-12-31")
    assert clip(bars, symbol) == bars
    assert [first_filing(s) for s in ("7", "7@..2009-11-02", "7@2009-11-03..2010-01-01")] == [
        "", "", "2009-11-03"]  # fmt: skip


def test_a_windowed_fetcher_reads_a_window_by_filing_date_only_with_a_first_filing():
    asked = []

    def fetch(symbol, horizon, last, **kwargs):
        asked.append((symbol, kwargs))
        return _bars("2007-12-31", "2010-12-31")

    symbol = "7@filed-2009-11-03...revenue"
    assert windowed(fetch, since=True)(symbol, "daily", None) == _bars("2007-12-31", "2010-12-31")
    assert asked == [("7.revenue", {"since": "2009-11-03"})]
    with pytest.raises(ValueError, match=re.escape(
            f"{symbol!r}: this dataset has no window by filing date")):  # fmt: skip
        windowed(fetch)(symbol, "daily", None)
    assert len(asked) == 1  # refused before any request


def test_only_a_dataset_that_leaves_out_early_filings_has_a_window_by_filing_date():
    found = {s.dataset for t in load().tickers.values() for s in t.sources
             if "@filed-" in s.symbol}  # fmt: skip
    assert found == {"sec-xbrl"}


def _known(day, value, known=None):
    return Bar(day, {"value": value} if known is None else {"value": value, KNOWN: known})


def test_joined_puts_parts_whose_periods_overlap_in_one_time_order():
    old = [_known("2008", 2.0, 5.0), _known("2009", 3.0, 6.0)]
    new = [_known("2007", 1.0, 7.0), _known("2010", 4.0, 8.0)]
    assert joined([old, new]) == [new[0], *old, new[1]]


def test_joined_keeps_the_value_known_last_but_the_first_of_two_equal_ones():
    early, late = _known("2008", 1.0, 5.0), _known("2008", 2.0, 6.0)
    assert joined([[early], [late]]) == joined([[late], [early]]) == [late]
    again = _known("2008", 1.0, 6.0)
    assert joined([[early], [again]]) == joined([[again], [early]]) == [early]
    # In a tie, the later part's. A bar with no known time counts as known first.
    tie = _known("2008", 3.0, 5.0)
    assert joined([[early], [tie]]) == [tie] and joined([[tie], [early]]) == [early]
    plain = _known("2008", 9.0)
    assert joined([[early], [plain]]) == joined([[plain], [early]]) == [early]
    assert joined([[plain], [_known("2008", 1.0, 0.5)]]) == [_known("2008", 1.0, 0.5)]
    assert joined([[_known("2008", 1.0, 0.5)], [plain]]) == [_known("2008", 1.0, 0.5)]
    assert joined([[_known("2008", 9.0, 5.0)], [plain]]) == [plain]
