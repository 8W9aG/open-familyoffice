"""Each Form 13F filer's opened and closed positions in a security (#3391)."""

# Reads data: units

import io
import zipfile
from datetime import UTC, datetime

import pytest

from open_familyoffice import tick
from open_familyoffice.data.filings import holdings
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.filers import holdings as fh
from open_familyoffice.store.store import KNOWN, Source, Store

A, B = "037833100", "594918104"  # two wanted CUSIPs
WANTED = frozenset({A, B})
SUBMISSION = "ACCESSION_NUMBER\tFILING_DATE\tSUBMISSIONTYPE\tCIK\tPERIODOFREPORT"
COVER = "ACCESSION_NUMBER\tREPORTTYPE"
INFO = "ACCESSION_NUMBER\tCUSIP\tVALUE\tSSHPRNAMT\tSSHPRNAMTTYPE\tPUTCALL"


def _zip(submissions, covers, rows, folder=""):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, header, lines in (("SUBMISSION.tsv", SUBMISSION, submissions),
                                    ("COVERPAGE.tsv", COVER, covers),
                                    ("INFOTABLE.tsv", INFO, rows)):  # fmt: skip
            archive.writestr(folder + name, "\n".join([header, *lines]) + "\n")
    return data.getvalue()


# Quarter one: filer 7 holds A; filer 8 holds A and B. Quarter two: filer 7 holds A and B (it
# opened B); filer 8 holds B (it closed A). Filer 9 files a notice, then its first report.
Q1 = _zip(
    ["a1\t14-FEB-2022\t13F-HR\t0000000007\t31-DEC-2021",
     "a2\t10-FEB-2022\t13F-HR\t0000000008\t31-DEC-2021",
     "a3\t10-FEB-2022\t13F-HR\t0000000009\t31-DEC-2021",
     "a4\t11-FEB-2022\t13F-HR/A\t0000000008\t31-DEC-2021"],
    ["a1\t13F HOLDINGS REPORT", "a2\t13F HOLDINGS REPORT", "a3\t13F NOTICE",
     "a4\t13F HOLDINGS REPORT"],
    [f"a1\t{A}\t5\t100\tSH\t", f"a2\t{A}\t1\t10\tSH\t",
     f"a2\t{B.lower()}\t2\t20\tSH\t", f"a2\t{B}\t2\t20\tPRN\t", f"a4\t{A}\t0\t0\tSH\t"],
)  # fmt: skip
Q2 = _zip(
    ["b1\t15-MAY-2023\t13F-HR\t0000000007\t31-MAR-2023",
     "b2\t12-MAY-2023\t13F-HR\t0000000008\t31-MAR-2023",
     "b3\t12-MAY-2023\t13F-HR\t0000000009\t31-MAR-2023"],
    ["b1\t13F HOLDINGS REPORT", "b2\t13F HOLDINGS REPORT", "b3\t13F HOLDINGS REPORT"],
    [f"b1\t{A}\t600\t100\tSH\t", f"b1\t{A}\t60\t10\tSH\t", f"b1\t{B}\t700\t7\tSH\t",
     f"b1\t{B}\t9\t50\tSH\tPut", f"b2\t{B}\t300\t20\tSH\t", f"b3\t{A}\t1\t1\tSH\t",
     "short"],
    folder="01JAN2023-31MAR2023_form13f/",
)  # fmt: skip


def test_a_zip_keeps_each_original_holdings_report_and_its_wanted_positions():
    got = fh.parse_zip(Q1, WANTED)
    assert [(r.filed, r.filer, r.period) for r in got] == [
        ("2022-02-10", 8, "2021-12-31"), ("2022-02-14", 7, "2021-12-31")]  # fmt: skip
    # Values before 2023-01-03 are in thousands; a principal amount is left out.
    assert got[0].positions == {A: (10.0, 1000.0), B: (20.0, 2000.0)}
    assert got[1].positions == {A: (100.0, 5000.0)}


def test_a_zip_reads_its_tables_from_a_folder_and_sums_rows_in_whole_dollars():
    got = fh.parse_zip(Q2, WANTED)
    assert [r.filer for r in got] == [8, 9, 7]
    assert got[2].positions == {A: (110.0, 660.0), B: (7.0, 700.0)}  # the put is left out
    assert fh.parse_zip(Q2, frozenset({A}))[0].positions == {}  # filer 8 holds no A


def test_a_row_that_is_not_utf_8_is_read_with_a_replacement():
    with zipfile.ZipFile(io.BytesIO(Q1)) as old:
        tables = {name: old.read(name) for name in old.namelist()}
    tables["INFOTABLE.tsv"] += b"a1\t\xff\t1\t1\tSH\t\n"
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, body in tables.items():
            archive.writestr(name, body)
    assert [r.positions for r in fh.parse_zip(data.getvalue(), WANTED)] == [
        r.positions for r in fh.parse_zip(Q1, WANTED)]  # fmt: skip


def test_a_holdings_table_over_the_cap_is_an_error(monkeypatch):
    monkeypatch.setattr(fh.holdings, "MAX_TABLE", 10)
    with pytest.raises(ValueError, match="INFOTABLE.tsv"):
        fh.parse_zip(Q1, WANTED)


def test_a_missing_table_is_an_error():
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        archive.writestr("x/OTHER.tsv", "")
    with zipfile.ZipFile(io.BytesIO(data.getvalue())) as archive, \
            pytest.raises(KeyError, match="no INFOTABLE.tsv"):  # fmt: skip
        fh._member(archive, "INFOTABLE.tsv")


@pytest.mark.parametrize(("period", "after"), [
    ("2023-12-31", "2024-03-31"), ("2024-03-31", "2024-06-30"), ("2024-06-30", "2024-09-30"),
    ("2024-09-30", "2024-12-31"),
])  # fmt: skip
def test_the_next_quarter(period, after):
    assert fh._next_quarter(period) == after


def _report(filed, filer, period, **positions):
    return fh.Report(filed, filed, period, filer, positions)


def test_a_filer_s_opened_and_closed_positions_need_the_quarter_before():
    built = fh.Built()
    fh.replay(built, [
        _report("2023-02-01", 7, "2022-12-31", a=(1.0, 50.0)),  # first: nothing to compare
        _report("2023-05-01", 7, "2023-03-31", b=(3.0, 30.0)),  # opened b, closed a
        _report("2023-05-02", 7, "2023-03-31", a=(1.0, 1.0)),  # a second report: left out
        _report("2023-05-03", 7, "2022-12-31"),  # an older quarter: left out
        _report("2023-11-01", 7, "2023-09-30"),  # a quarter was missed: no rows
        _report("2024-02-01", 7, "2023-12-31", b=(2.0, 0.0), c=(0.0, 0.0)),  # opened b, at $0
        _report("2024-05-01", 7, "2024-03-31", b=(4.0, 8.0), c=(1.0, 1.0)),  # held b, opened c
    ])  # fmt: skip
    assert built.rows == {
        "a": [("2023-05-01", 7, -1.0, 1.0, 50.0)],  # one share is held
        "b": [("2023-05-01", 7, 1.0, 3.0, 30.0), ("2024-02-01", 7, 1.0, 2.0, 0.0)],
        "c": [("2024-05-01", 7, 1.0, 1.0, 1.0)],
    }
    assert built.last[7] == ("2024-03-31", {"b": (4.0, 8.0), "c": (1.0, 1.0)})


def test_the_bars_of_a_day_are_a_microsecond_apart_by_filer():
    got = fh.bars([("2023-05-01", 9, 1.0, 3.0, 30.0), ("2023-05-01", 7, -1.0, 5.0, 50.0),
                   ("2023-05-02", 8, 1.0, 1.0, 1.0)])  # fmt: skip
    assert [b.time for b in got] == ["2023-05-01T00:00:00+00:00",
                                     "2023-05-01T00:00:00.000001+00:00",
                                     "2023-05-02T00:00:00+00:00"]  # fmt: skip
    assert got[0].values == {fh.FILER: 7.0, fh.SIGN: -1.0, fh.SHARES: 5.0, fh.VALUE: 50.0,
                             KNOWN: datetime(2023, 5, 2, tzinfo=UTC).timestamp()}  # fmt: skip
    assert got[1].values[fh.FILER] == 9.0


CATALOG = [("2021-12-31", "https://sec.gov/q0.zip"), ("2022-03-31", "https://sec.gov/q1.zip"),
           ("2023-03-31", "https://sec.gov/q2.zip")]  # fmt: skip


def _get(asked):
    def get(url):
        asked.append(url)
        return {"https://sec.gov/q1.zip": Q1, "https://sec.gov/q2.zip": Q2}[url]

    return get


def test_a_pull_builds_once_and_keeps_the_bars_after_the_last(monkeypatch):
    monkeypatch.setattr(holdings, "_catalog_cache", CATALOG[1:])
    monkeypatch.setattr(fh, "_built", {})
    asked: list[str] = []
    get = _get(asked)
    # Q1's quarter is 2021-12-31 and Q2's is 2023-03-31: they don't follow, so no rows.
    assert fh.fetch(A, "weekly", None, get, wanted=lambda: frozenset()) == []
    assert asked == ["https://sec.gov/q1.zip", "https://sec.gov/q2.zip"]
    fh.fetch(B, "weekly", None, get, wanted=lambda: frozenset({A}))
    assert len(asked) == 4  # another set of CUSIPs is another build
    fh.fetch(A, "weekly", None, get, wanted=lambda: frozenset({B}))
    assert len(asked) == 4  # the same set: no zip read again


QUARTERS = [("2022-12-31", "https://sec.gov/c.zip"), ("2023-03-31", "https://sec.gov/d.zip"),
            ("2023-06-30", "https://sec.gov/e.zip")]  # fmt: skip


def _quarters():
    """Three reports of filers 7 and 8 in quarters that follow each other."""
    first = _zip(["c1\t10-NOV-2022\t13F-HR\t0000000008\t30-SEP-2022",
                  "c2\t11-NOV-2022\t13F-HR\t0000000007\t30-SEP-2022"],
                 ["c1\t13F HOLDINGS REPORT", "c2\t13F HOLDINGS REPORT"],
                 [f"c1\t{A}\t1\t10\tSH\t", f"c2\t{B}\t2\t5\tSH\t"])  # fmt: skip
    second = _zip(["d1\t10-FEB-2023\t13F-HR\t0000000008\t31-DEC-2022",
                   "d2\t10-FEB-2023\t13F-HR\t0000000007\t31-DEC-2022"],
                  ["d1\t13F HOLDINGS REPORT", "d2\t13F HOLDINGS REPORT"],
                  [f"d1\t{B}\t3\t3\tSH\t", f"d2\t{A}\t4\t4\tSH\t",
                   f"d2\t{B}\t2\t5\tSH\t"])  # fmt: skip
    third = _zip(["e1\t10-MAY-2023\t13F-HR\t0000000008\t31-MAR-2023"],
                 ["e1\t13F HOLDINGS REPORT"], [f"e1\t{A}\t6\t6\tSH\t"])  # fmt: skip
    return {"https://sec.gov/c.zip": first, "https://sec.gov/d.zip": second,
            "https://sec.gov/e.zip": third}  # fmt: skip


def test_a_pull_gives_each_opened_and_closed_position_and_only_those_after_the_last(monkeypatch):
    zips = _quarters()
    monkeypatch.setattr(holdings, "_catalog_cache", QUARTERS)
    monkeypatch.setattr(fh, "_built", {})
    asked: list[str] = []

    def get(url):
        asked.append(url)
        return zips[url]

    whole = fh.fetch(A, "weekly", None, get, wanted=lambda: WANTED)
    # Filer 8 closed A on 2023-02-10, then opened it on 2023-05-10; filer 7 opened it then too.
    assert [(b.time[:10], b.values[fh.FILER], b.values[fh.SIGN]) for b in whole] == [
        ("2023-02-10", 7.0, 1.0), ("2023-02-10", 8.0, -1.0), ("2023-05-10", 8.0, 1.0)]  # fmt: skip
    assert whole[1].values[fh.SHARES] == 10.0 and whole[1].values[fh.VALUE] == 1000.0
    assert len(asked) == 3
    later = fh.fetch(A, "weekly", whole[1].time, get, wanted=lambda: WANTED)
    assert later == whole[2:]
    assert fh.fetch(A, "weekly", whole[0].time, get, wanted=lambda: WANTED) == whole[1:]


def test_a_pull_after_the_first_reads_the_zips_from_the_overlap_on(monkeypatch):
    zips = _quarters()
    monkeypatch.setattr(holdings, "_catalog_cache", QUARTERS)
    monkeypatch.setattr(fh, "_built", {})
    asked: list[str] = []

    def get(url):
        asked.append(url)
        return zips[url]

    # 200 days before 2023-07-20 is 2023-01-01: the first zip's window ends before it.
    assert fh.fetch(A, "weekly", "2023-07-20T00:00:00+00:00", get, wanted=lambda: WANTED) == []
    assert asked == ["https://sec.gov/d.zip", "https://sec.gov/e.zip"]
    assert list(fh._built) == [(WANTED, "2023-03-31")]
    fh.fetch(A, "weekly", "2023-07-25T00:00:00+00:00", get, wanted=lambda: WANTED)
    assert len(asked) == 2  # its since falls in the same zip: the same build
    monkeypatch.setattr(holdings, "_catalog_cache", [])
    assert fh.fetch(A, "weekly", None, get, wanted=lambda: WANTED) == []


def test_registered_reads_each_cusip_that_a_ticker_names_once(monkeypatch):
    monkeypatch.setattr(fh, "_registered", {})
    found = fh.registered()
    assert A in found and "02079K305" in found and "38259P508" in found
    assert fh.registered("sec-13f-filer-sizes") == found  # the same CUSIPs (#3411)
    assert fh.registered("no-such-dataset") == frozenset()
    monkeypatch.setattr(fh, "_registered", {fh.DATASET: frozenset({"x"})})
    assert fh.registered() == frozenset({"x"})


def test_the_tick_clears_the_bars_built_and_the_fetcher_is_registered(tmp_path):
    fetcher = fetchers.FETCHERS[fh.DATASET]
    assert fetcher.func is fh.fetch and fetcher.keywords == {"get": fetchers._sec_paced}
    fh._built[(frozenset(), "")] = fh.Built()
    fh._registered[fh.DATASET] = frozenset()
    src = Source(fh.DATASET, A)
    tick.pull(Store(tmp_path), {fh.DATASET: lambda _s, _h, _l: []}, {(src, "daily"): "weekly"},
              datetime(2024, 2, 15, tzinfo=UTC))  # fmt: skip
    assert fh._built == {} and fh._registered == {}
