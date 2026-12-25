"""Each Form 13F filer's opened, closed, increased, cut and amended positions (#3411)."""

import io
import zipfile
from datetime import UTC, datetime

import pytest

from open_familyoffice import tick
from open_familyoffice.data.filings import holdings
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.filers import holdings as fh
from open_familyoffice.data.markets.filers import sizes as fs
from open_familyoffice.store.store import KNOWN, Source, Store
from tests.test_filer_holdings import WANTED, A, B, _zip

COVER = ("ACCESSION_NUMBER", "REPORTTYPE", "AMENDMENTTYPE")


def _report(filed, filer, period, total, amended=False, **positions):
    return fh.Report(filed, filed, period, filer, positions, amended, total)


@pytest.mark.parametrize(("old", "new", "before", "after", "want"), [
    ((0.0, 0.0), (5.0, 50.0), 100.0, 200.0, (1.0, fs.OPENED, (5.0, 50.0), 0.25)),
    ((5.0, 50.0), (0.0, 0.0), 100.0, 200.0, (-1.0, fs.OPENED, (5.0, 50.0), 0.5)),
    # A share from 0.1 to 0.2 doubled; from 0.1 to 0.05 halved.
    ((1.0, 10.0), (1.0, 40.0), 100.0, 200.0, (1.0, fs.RESIZED, (1.0, 40.0), 0.2)),
    ((1.0, 10.0), (1.0, 10.0), 100.0, 200.0, (-1.0, fs.RESIZED, (1.0, 10.0), 0.1)),
    ((1.0, 10.0), (4.0, 39.0), 100.0, 200.0, None),  # 0.195: short of double
    ((1.0, 10.0), (1.0, 11.0), 100.0, 200.0, None),  # 0.055: short of half
    ((1.0, 10.0), (1.0, 0.0), 100.0, 0.0, (-1.0, fs.RESIZED, (1.0, 10.0), 0.1)),  # no dollars
    ((1.0, 0.0), (1.0, 40.0), 100.0, 200.0, None),  # held at no dollars before
    ((1.0, 10.0), (1.0, 40.0), 0.0, 200.0, None),  # a report with no dollars before
    ((0.0, 0.0), (0.0, 5.0), 100.0, 200.0, None),  # held in neither report
    ((0.0, 10.0), (0.0, 40.0), 100.0, 200.0, None),  # dollars but no shares in either
    ((0.0, 0.0), (5.0, 0.0), 100.0, 200.0, (1.0, fs.OPENED, (5.0, 0.0), 0.0)),  # at no dollars
])  # fmt: skip
def test_an_event_reads_the_share_of_the_portfolio(old, new, before, after, want):
    assert fs._event(old, new, before, after) == want


def test_a_stock_split_that_keeps_the_share_is_no_event():
    # Four times the shares at a quarter of the price: the share is the same.
    assert fs._event((10.0, 100.0), (40.0, 110.0), 1000.0, 1000.0) is None


def test_the_quarters_give_each_kind_of_event_and_amendments_open_positions():
    built = fs.Built()
    fs.replay(built, [
        _report("2023-02-01", 7, "2022-12-31", 100.0, a=(1.0, 10.0), b=(2.0, 20.0)),
        # a doubled its share (0.1 to 0.2), b halved (0.2 to 0.1), c opened.
        _report("2023-05-01", 7, "2023-03-31", 200.0, a=(1.0, 40.0), b=(2.0, 20.0),
                c=(3.0, 50.0)),
        # An amendment of the quarter: d is new; a is held already; e has no shares.
        _report("2023-05-20", 7, "2023-03-31", 50.0, True, a=(1.0, 1.0), d=(4.0, 25.0),
                e=(0.0, 5.0)),
        # The next quarter holds d, which the amendment opened: no event for it.
        _report("2023-08-01", 7, "2023-06-30", 250.0, a=(1.0, 50.0), b=(2.0, 25.0),
                c=(3.0, 50.0), d=(4.0, 25.0)),
        _report("2023-08-02", 8, "2023-06-30", 10.0, True, a=(1.0, 1.0)),  # no original
        _report("2023-08-03", 7, "2023-03-31", 9.0, a=(9.0, 9.0)),  # an older quarter
    ])  # fmt: skip
    assert built.rows == {
        "a": [("2023-05-01", 7, 1.0, fs.RESIZED, 1.0, 40.0, 0.2)],
        "b": [("2023-05-01", 7, -1.0, fs.RESIZED, 2.0, 20.0, 0.2)],
        "c": [("2023-05-01", 7, 1.0, fs.OPENED, 3.0, 50.0, 0.25)],
        "d": [("2023-05-20", 7, 1.0, fs.AMENDED, 4.0, 25.0, 0.1)],  # 25 / (200 + 50)
    }
    assert built.last == {7: "2023-06-30"}
    held, total = built.quarters[7]["2023-03-31"]
    assert set(held) == {"a", "b", "c", "d"} and total == 250.0
    assert 8 not in built.quarters


def test_a_filer_keeps_only_its_last_quarters():
    built = fs.Built()
    periods = ["2022-03-31", "2022-06-30", "2022-09-30", "2022-12-31", "2023-03-31",
               "2023-06-30", "2023-09-30"]  # fmt: skip
    fs.replay(built, [_report(f"{p[:4]}-12-01", 7, p, 1.0) for p in periods])
    assert sorted(built.quarters[7]) == periods[-fs.KEEP :]
    # An amendment of a quarter that is no longer kept gives no bars.
    fs.replay(built, [_report("2024-01-01", 7, periods[0], 1.0, True, a=(1.0, 1.0))])
    assert built.rows == {}


def test_a_missed_quarter_gives_no_events_but_is_kept():
    built = fs.Built()
    fs.replay(built, [_report("2023-02-01", 7, "2022-12-31", 1.0, a=(1.0, 1.0)),
                      _report("2023-08-01", 7, "2023-06-30", 1.0, b=(1.0, 1.0))])  # fmt: skip
    assert built.rows == {} and set(built.quarters[7]) == {"2022-12-31", "2023-06-30"}


def test_the_bars_of_a_day_are_a_microsecond_apart_by_filer():
    got = fs.bars([("2023-05-01", 9, 1.0, fs.RESIZED, 3.0, 30.0, 0.5),
                   ("2023-05-01", 7, -1.0, fs.OPENED, 5.0, 50.0, 0.25)])  # fmt: skip
    assert [b.time for b in got] == ["2023-05-01T00:00:00+00:00",
                                     "2023-05-01T00:00:00.000001+00:00"]  # fmt: skip
    assert got[0].values == {fs.FILER: 7.0, fs.SIGN: -1.0, fs.KIND: fs.OPENED, fs.SHARES: 5.0,
                             fs.VALUE: 50.0, fs.WEIGHT: 0.25,
                             KNOWN: datetime(2023, 5, 2, tzinfo=UTC).timestamp()}  # fmt: skip
    assert got[1].values[fs.KIND] == fs.RESIZED


def _sized_zip(submissions, covers, rows):
    """A zip whose cover page has the amendment's type."""
    raw = _zip(submissions, [], rows)
    with zipfile.ZipFile(io.BytesIO(raw)) as old:
        tables = {name: old.read(name) for name in old.namelist()}
    tables["COVERPAGE.tsv"] = ("\n".join(["\t".join(COVER), *covers]) + "\n").encode()
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, body in tables.items():
            archive.writestr(name, body)
    return data.getvalue()


ZIPS = {
    "https://sec.gov/c.zip": _sized_zip(
        ["c1\t10-NOV-2023\t13F-HR\t0000000007\t30-SEP-2023"],
        ["c1\t13F HOLDINGS REPORT\t"],
        [f"c1\t{A}\t10\t1\tSH\t", "c1\tOTHER0000\t90\t1\tSH\t"]),
    "https://sec.gov/d.zip": _sized_zip(
        ["d1\t10-FEB-2024\t13F-HR\t0000000007\t31-DEC-2023",
         "d2\t20-FEB-2024\t13F-HR/A\t0000000007\t31-DEC-2023",
         "d3\t21-FEB-2024\t13F-HR/A\t0000000007\t31-DEC-2023"],
        ["d1\t13F HOLDINGS REPORT\t", "d2\t13F HOLDINGS REPORT\tNEW HOLDINGS",
         "d3\t13F HOLDINGS REPORT\tRESTATEMENT"],
        [f"d1\t{A}\t30\t1\tSH\t", "d1\tOTHER0000\t70\t1\tSH\t", f"d2\t{B}\t25\t5\tSH\t",
         f"d3\t{B}\t99\t9\tSH\t"]),
}  # fmt: skip
CATALOG = [("2023-12-31", "https://sec.gov/c.zip"), ("2024-03-31", "https://sec.gov/d.zip")]


def test_a_zip_sums_each_report_s_dollars_and_keeps_new_holdings_amendments():
    got = fh.parse_zip(ZIPS["https://sec.gov/d.zip"], WANTED)
    assert [(r.accession, r.amended, r.total) for r in got] == [
        ("d1", False, 100.0), ("d2", True, 25.0)]  # fmt: skip
    assert got[1].positions == {B: (5.0, 25.0)}
    built = fh.Built()
    fh.replay(built, got)
    assert built.last[7] == ("2023-12-31", {A: (1.0, 30.0)})  # sec-13f-filers skips it


def test_a_pull_gives_each_kind_and_only_the_bars_after_the_last(monkeypatch):
    monkeypatch.setattr(holdings, "_catalog_cache", CATALOG)
    monkeypatch.setattr(fs, "_built", {})
    asked: list[str] = []

    def get(url):
        asked.append(url)
        return ZIPS[url]

    a = fs.fetch(A, "weekly", None, get, wanted=lambda: WANTED)
    assert [(b.time[:10], b.values[fs.KIND], b.values[fs.WEIGHT]) for b in a] == [
        ("2024-02-10", fs.RESIZED, 0.3)]  # 0.1 to 0.3  # fmt: skip
    b = fs.fetch(B, "weekly", None, get, wanted=lambda: WANTED)
    assert [(b.time[:10], b.values[fs.KIND], b.values[fs.WEIGHT]) for b in b] == [
        ("2024-02-20", fs.AMENDED, 0.2)]  # 25 / (100 + 25)  # fmt: skip
    assert len(asked) == 2  # one build for both CUSIPs
    assert fs.fetch(A, "weekly", a[0].time, get, wanted=lambda: WANTED) == []
    assert fs.fetch(A, "weekly", "2024-02-09T00:00:00+00:00", get, wanted=lambda: WANTED) == a
    monkeypatch.setattr(holdings, "_catalog_cache", [])
    assert fs.fetch(A, "weekly", None, get, wanted=lambda: WANTED) == []


def test_registered_reads_this_dataset_s_cusips(monkeypatch):
    monkeypatch.setattr(fh, "_registered", {fs.DATASET: frozenset({"x"})})
    assert fs._registered() == frozenset({"x"})


def test_the_tick_clears_the_bars_built_and_the_fetcher_is_registered(tmp_path):
    fetcher = fetchers.FETCHERS[fs.DATASET]
    assert fetcher.func is fs.fetch and fetcher.keywords == {"get": fetchers._sec_paced}
    fs._built[(frozenset(), "")] = fs.Built()
    src = Source(fs.DATASET, A)
    tick.pull(Store(tmp_path), {fs.DATASET: lambda _s, _h, _l: []}, {(src, "daily"): "weekly"},
              datetime(2024, 2, 15, tzinfo=UTC))  # fmt: skip
    assert fs._built == {}


def test_a_position_that_the_next_report_lacks_is_closed():
    built = fs.Built()
    fs.replay(built, [_report("2023-02-01", 7, "2022-12-31", 100.0, a=(1.0, 10.0)),
                      _report("2023-05-01", 7, "2023-03-31", 100.0)])  # fmt: skip
    assert built.rows == {"a": [("2023-05-01", 7, -1.0, fs.OPENED, 1.0, 10.0, 0.1)]}


def test_the_holdings_table_s_codec_is_checked_by_its_name(monkeypatch):
    seen = []
    monkeypatch.setattr(fh.web, "check_zip_member", lambda info, what: seen.append(what))
    fh.parse_zip(ZIPS["https://sec.gov/c.zip"], WANTED)
    assert "INFOTABLE.tsv" in seen


def test_a_cusip_with_letters_is_read_in_capitals():
    raw = _sized_zip(["g1\t10-NOV-2023\t13F-HR\t0000000007\t30-SEP-2023"],
                     ["g1\t13F HOLDINGS REPORT\t"], ["g1\t38259p508\t10\t1\tSH\t"])  # fmt: skip
    assert fh.parse_zip(raw, frozenset({"38259P508"}))[0].positions == {"38259P508": (1.0, 10.0)}
