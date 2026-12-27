"""What EIA's weekly reports printed first, and what EIA changed later (#1502)."""

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.data.macro.energy import revisions
from open_familyoffice.store.records import known_lines, latest_values
from open_familyoffice.store.store import KNOWN

W = [date(2026, 3, 13) + timedelta(days=7 * n) for n in range(6)]  # to 17 April 2026
ONE = (
    "The reported revision caused the stocks for March 27, 2026 to change from 1,865 Bcf to "
    "1,861 Bcf. As a result, the implied net change changed from 36 Bcf to 32 Bcf."
)
BLOCK = (
    "Working gas stocks were revised to reflect resubmissions of data for the 33-week period from "
    "March 20, 2026 to April 10, 2026."
)
MOVED = "Reclassifications from working gas to base gas resulted in decreased working gas stocks."


def _out(weeks):
    """Each week's report, six days after its week."""
    return {w: datetime(w.year, w.month, w.day, 14, 30, tzinfo=UTC) + timedelta(days=6)
            for w in weeks}  # fmt: skip


class _Sheet:
    def __init__(self, rows):
        self.rows, self.nrows = rows, len(rows)

    def row_values(self, n):
        return self.rows[n]


def _book(monkeypatch, rows, datemode=0):
    class Book:
        def sheet_by_name(self, name):
            assert name == "original_data"
            return _Sheet(rows)

    book = Book()
    book.datemode = datemode
    monkeypatch.setattr(
        revisions.xlrd, "open_workbook", lambda file_contents: {b"xls": book}[file_contents]
    )


HEADER = ["Week ending", "Source", "Salt", "Total Lower 48", "Explanation"]


@pytest.mark.parametrize(("datemode", "serial"), [(0, 42174.0), (1, 40712.0)])
def test_the_workbook_gives_each_week_s_first_value_and_note(monkeypatch, datemode, serial):
    rows = [
        [1.0, "", "", "", ""],  # a number above the header is no week
        ["1.  Beginning in November 2015", "", "", "", ""],
        HEADER,
        [serial, "EIA-912", 295.0, 2506.0, ""],
        ["", "", "", "", ""],
        [serial + 7, "EIA-912", 292.0, 2579.0, MOVED],
    ]
    _book(monkeypatch, rows, datemode)
    assert revisions.first_values(b"xls") == {
        date(2015, 6, 19): (2506.0, ""), date(2015, 6, 26): (2579.0, MOVED),
    }  # fmt: skip


def test_a_workbook_with_no_week_is_refused(monkeypatch):
    _book(monkeypatch, [HEADER])
    with pytest.raises(ValueError, match=r"^https://ir.eia.gov/ngs/revisions.xls gives no week$"):
        revisions.first_values(b"xls")


def test_a_revised_week_changes_with_the_next_report():
    first = {W[0]: (10.0, ""), W[1]: (12.0, ONE), W[2]: (15.0, MOVED)}
    latest = {W[0]: 10.0, W[1]: 11.0, W[2]: 15.0, W[3]: 20.0}
    assert revisions.gas_revisions(first, latest) == {W[1]: [(W[1], 12.0), (W[2], 11.0)]}


@pytest.mark.parametrize("span", [
    "from March 20, 2026 to April 10, 2026",
    "from March 20, 2026, to April 10, 2026",
    "covering March 20, 2026, through April 10, 2026",
])  # fmt: skip
@pytest.mark.parametrize("noted", [1, 4])  # EIA puts the note on the first week or on the last
def test_a_revised_block_changes_after_its_last_week(noted, span):
    note = f"EIA revised estimates for the weeks {span}, in part."
    first = {w: (10.0 * n, note if n == noted else "") for n, w in enumerate(W[:5])}
    latest = {w: 10.0 * n - 1 for n, w in enumerate(W)} | {W[2]: 20.0}
    assert revisions.gas_revisions(first, latest) == {
        W[0]: [(W[0], 0.0)],  # before the block: nothing says when it changed
        W[1]: [(W[1], 10.0), (W[5], 9.0)],
        W[3]: [(W[3], 30.0), (W[5], 29.0)],
        W[4]: [(W[4], 40.0), (W[5], 39.0)],
    }


def test_a_week_revised_twice_has_the_value_in_between():
    first = {W[1]: (1829.0, ""), W[2]: (1865.0, ONE), W[4]: (1970.0, BLOCK)}
    latest = {W[1]: 1818.0, W[2]: 1851.0, W[4]: 1960.0}
    assert revisions.gas_revisions(first, latest) == {
        W[1]: [(W[1], 1829.0), (W[5], 1818.0)],
        W[2]: [(W[2], 1865.0), (W[3], 1861.0), (W[5], 1851.0)],
        W[4]: [(W[4], 1970.0), (W[5], 1960.0)],
    }


def test_a_week_that_the_table_does_not_have_is_left_out():
    assert revisions.gas_revisions({W[0]: (1.0, ONE)}, {}) == {}


def test_two_notes_with_no_value_in_between_give_the_last_one():
    first = {W[1]: (5.0, "A revision."), W[2]: (6.0, BLOCK)}
    assert revisions.gas_revisions(first, {W[1]: 4.0, W[2]: 6.0}) == {
        W[1]: [(W[1], 5.0), (W[5], 4.0)]
    }


def test_the_total_of_three_regions_comes_before_that_of_five():
    old, last, new = date(2009, 12, 25), date(2015, 10, 30), date(2015, 11, 6)
    five = date(2015, 11, 7)  # stands for the second report of that week
    got = revisions.gas({old: 1.0, last: 2.0, new: 3.0}, {last: 4.0, new: 5.0, W[1]: 6.0},
                        {last: (4.0, ""), new: (5.0, ""), W[1]: (7.0, ONE)})  # fmt: skip
    assert got == {
        old: [(old, 1.0)],
        last: [(last, 2.0), (five, 4.0)],
        new: [(new, 3.0), (five, 5.0)],
        W[1]: [(W[1], 7.0), (W[2], 6.0)],
    }


def test_crude_had_the_lease_stocks_until_october_2016():
    weeks = [date(1998, 6, 26), date(1998, 7, 3), date(1999, 1, 1), date(2011, 7, 29),
             date(2016, 9, 30), date(2016, 10, 7)]  # fmt: skip
    got = revisions.crude(dict.fromkeys(weeks, 332927.0))
    then = date(2016, 10, 7)
    assert got[weeks[0]] == [(weeks[0], 332927.0)]  # before the record of the lease stocks
    assert got[weeks[1]] == [(weeks[1], 332927.0 + 16324), (then, 332927.0)]
    assert got[weeks[2]] == [(weeks[2], 332927.0 + 16100), (then, 332927.0)]
    assert got[weeks[3]] == [(weeks[3], 354975.0), (then, 332927.0)]  # as its report printed it
    assert got[weeks[4]] == [(weeks[4], 332927.0 + 30632), (then, 332927.0)]
    assert got[then] == [(then, 332927.0)]
    assert len(revisions.LEASE) == 18 * 12 + 3  # July 1998 to September 2016


def test_a_value_is_shown_from_its_own_report():
    editions = [(W[1], 5.0), (W[3], 4.0)]
    assert [revisions.shown(editions, w) for w in W[:5]] == [None, 5.0, 5.0, 4.0, 4.0]
    assert revisions.shown((), W[0]) is None


def test_a_revision_gives_a_bar_to_its_week_and_to_the_week_after():
    out = _out(W)
    editions = {
        W[0]: [(W[0], 100.0)], W[1]: [(W[1], 90.0), (W[3], 88.0)], W[2]: [(W[2], 95.0)],
        W[3]: [(W[3], 99.0)],
    }  # fmt: skip
    seen = {w: [(b.time, b.values) for b in revisions.bars(w, editions, out)] for w in editions}
    at = {w: out[w].isoformat() for w in W}
    known = {w: out[w].timestamp() for w in W}
    assert seen[W[0]] == [(at[W[0]], {"stocks": 100.0, KNOWN: known[W[0]]})]
    assert seen[W[1]] == [
        (at[W[1]], {"stocks": 90.0, "change": -10.0, KNOWN: known[W[1]]}),
        (at[W[1]], {"stocks": 88.0, "change": -12.0, KNOWN: known[W[3]]}),
    ]
    assert seen[W[2]] == [
        (at[W[2]], {"stocks": 95.0, "change": 5.0, KNOWN: known[W[2]]}),
        (at[W[2]], {"stocks": 95.0, "change": 7.0, KNOWN: known[W[3]]}),
    ]
    assert len(seen[W[3]]) == 1


def test_the_next_report_s_change_is_from_the_revised_week():
    editions = {W[1]: [(W[1], 90.0), (W[2], 88.0)], W[2]: [(W[2], 95.0)]}
    (bar,) = revisions.bars(W[2], editions, _out(W))
    assert bar.values["change"] == 7.0


def test_an_edition_with_the_same_values_gives_no_bar():
    editions = {W[1]: [(W[1], 90.0), (W[3], 90.0)]}
    assert len(revisions.bars(W[1], editions, _out(W))) == 1


def test_a_revision_of_a_report_still_to_come_is_not_kept():
    editions = {W[1]: [(W[1], 90.0), (W[3], 88.0)]}
    (bar,) = revisions.bars(W[1], editions, _out(W[:3]))
    assert bar.values["stocks"] == 90.0


def test_a_reader_sees_the_first_value_until_the_revision_came_out():
    editions, out = {W[1]: [(W[1], 90.0), (W[3], 88.0)]}, _out(W)
    lines = [{"time": b.time, "values": b.values, "seen_at": "2026-12-27T00:00:00+00:00"}
             for b in revisions.bars(W[1], editions, out)]  # fmt: skip
    at = out[W[1]].isoformat()
    before = known_lines(lines, out[W[3]] - timedelta(seconds=1))
    assert before[at]["values"]["stocks"] == 90.0
    assert known_lines(lines, out[W[3]])[at]["values"]["stocks"] == 88.0
    assert latest_values(lines)[at]["stocks"] == 88.0


def test_the_five_regions_count_from_the_second_report_of_their_week():
    before, week, after = date(2015, 10, 30), date(2015, 11, 6), date(2015, 11, 13)
    out = {before: datetime(2015, 11, 5, 15, 30, tzinfo=UTC),
           week: datetime(2015, 11, 13, 15, 30, tzinfo=UTC),
           after: datetime(2015, 11, 19, 15, 30, tzinfo=UTC)}  # fmt: skip
    editions = revisions.gas({before: 3929.0, week: 3978.0},
                             {before: 3931.0, week: 3985.0, after: 4000.0}, {})  # fmt: skip
    second = datetime(2015, 11, 16, 20, tzinfo=UTC).timestamp()  # 15:00 in New York
    assert [b.values for b in revisions.bars(before, editions, out)] == [
        {"stocks": 3929.0, KNOWN: out[before].timestamp()},
        {"stocks": 3931.0, KNOWN: second},
    ]
    assert [b.values for b in revisions.bars(week, editions, out)] == [
        {"stocks": 3978.0, "change": 49.0, KNOWN: out[week].timestamp()},
        {"stocks": 3985.0, "change": 54.0, KNOWN: second},
    ]
    assert [b.values for b in revisions.bars(after, editions, out)] == [
        {"stocks": 4000.0, "change": 15.0, KNOWN: out[after].timestamp()},
    ]
