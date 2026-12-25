"""Institutional holdings from SEC EDGAR Form 13F data sets (#909)."""

import io
import zipfile
from datetime import UTC, datetime

import pytest

from open_familyoffice import tick
from open_familyoffice.data.filings import holdings
from open_familyoffice.data.markets import fetchers
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source

SUB_HEAD = "ACCESSION_NUMBER\tFILING_DATE\tSUBMISSIONTYPE\tCIK\tPERIODOFREPORT\n"
COV_HEAD = "ACCESSION_NUMBER\tREPORTCALENDARORQUARTER\tISAMENDMENT\tAMENDMENTNO\tAMENDMENTTYPE\n"
INFO_HEAD = (
    "ACCESSION_NUMBER\tINFOTABLE_SK\tNAMEOFISSUER\tTITLEOFCLASS\tCUSIP\tFIGI\tVALUE\t"
    "SSHPRNAMT\tSSHPRNAMTTYPE\tPUTCALL\tINVESTMENTDISCRETION\n"
)
OLD_PREFIX = "/files/structureddata/data/form-13f-data-sets"
NEW_PREFIX = "/files/datastandardsinnovation/data/form-13f-data-sets"


@pytest.fixture(autouse=True)
def fresh_cache():
    holdings.clear()
    yield
    holdings.clear()


def _zip(subs: list[str], covers: list[str], infos: list[str], folder: str = "") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{folder}SUBMISSION.tsv", SUB_HEAD + "".join(subs))
        zf.writestr(f"{folder}COVERPAGE.tsv", COV_HEAD + "".join(covers))
        zf.writestr(f"{folder}INFOTABLE.tsv", INFO_HEAD + "".join(infos))
    return buf.getvalue()


def test_parse_zip_reads_tables_in_a_folder_as_at_the_top():
    # The SEC zip of 2025-06 to 2025-08 holds its tables in a folder (#3410).
    tables = (
        ["a1\t10-FEB-2024\t13F-HR\t100\t31-DEC-2023\n"],
        ["a1\t31-DEC-2023\tN\t\t\n"],
        ["a1\t1\t3M\tCOM\t88579Y101\t\t100\t10\tSH\t\tSOLE\n"],
    )
    top = holdings.parse_zip(_zip(*tables), "88579Y101")
    nested = holdings.parse_zip(_zip(*tables, folder="01JUN2025-31AUG2025_form13f/"), "88579Y101")
    assert nested == top
    assert [e.holding for e in nested] == [(10.0, 100.0, 0.0, 0.0)]


def test_zip_table_matches_the_whole_file_name_and_refuses_a_missing_table():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("OLD_INFOTABLE.tsv", "x")
        zf.writestr("dir/INFOTABLE.tsv", "y")
    with zipfile.ZipFile(io.BytesIO(buf.getvalue())) as archive:
        assert holdings.zip_table(archive, "INFOTABLE.tsv").filename == "dir/INFOTABLE.tsv"
        with pytest.raises(KeyError, match="no SUBMISSION.tsv in the zip"):
            holdings.zip_table(archive, "SUBMISSION.tsv")


def test_scan_infotable_codec_empty_table_and_unknown_accession():
    sub = "a1\t10-FEB-2024\t13F-HR\t100\t31-DEC-2023\n"
    cover = "a1\t31-DEC-2023\tN\t\t\n"

    def zip_with(info_body: str, info_codec: int = zipfile.ZIP_DEFLATED) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("SUBMISSION.tsv", SUB_HEAD + sub)
            zf.writestr("COVERPAGE.tsv", COV_HEAD + cover)
            zf.writestr("INFOTABLE.tsv", info_body, compress_type=info_codec)
        return buf.getvalue()

    # A codec that ignores bounded reads is refused, with the table's name.
    lzma = zip_with(INFO_HEAD, zipfile.ZIP_LZMA)
    with pytest.raises(ValueError, match=r"^INFOTABLE\.tsv: unsupported zip compression 14$"):
        holdings.parse_zip(lzma, "88579Y101")

    # An empty table has no header line to index.
    with pytest.raises(IndexError):
        holdings.parse_zip(zip_with(""), "88579Y101")

    # The scan skips each bad row and goes on. The bad rows are: another CUSIP; too few columns;
    # the CUSIP in another column; an unknown accession.
    rows = (
        "a1\t0\tApple\tCOM\t037833100\t\t9\t9\tSH\t\tSOLE\n"
        "a1\t88579Y101\n"
        "a1\t1\t88579Y101 INC\tCOM\t037833100\t\t7\t7\tSH\t\tSOLE\n"
        "zz\t1\t3M\tCOM\t88579Y101\t\t5\t5\tSH\t\tSOLE\n"
        "a1\t2\t3M\tCOM\t88579Y101\t\t100\t10\tSH\t\tSOLE\n"
    )
    events = holdings.parse_zip(zip_with(INFO_HEAD + rows), "88579Y101")
    assert [(e.accession, e.holding) for e in events] == [("a1", (10.0, 100.0, 0.0, 0.0))]


def test_cusip_and_date_and_number_and_window_end_validation():
    assert holdings._cusip(" 037833100 ") == "037833100"
    assert holdings._cusip("88579y101") == "88579Y101"
    for bad in ("", "03783310", "0378331000", "037833-00", "03783310é"):
        with pytest.raises(ValueError, match="9-character CUSIP"):
            holdings._cusip(bad)

    assert holdings._iso_date("31-DEC-2023") == "2023-12-31"
    assert holdings._iso_date("29-feb-2024") == "2024-02-29"
    for bad in ("", "2023-12-31", "31-XXX-2023", "AA-DEC-2023", "31-FEB-2023"):
        assert holdings._iso_date(bad) is None

    assert holdings._number(" 42.5 ") == 42.5
    assert holdings._number("") == 0.0
    assert holdings._number("N/A") == 0.0

    assert holdings._window_end(f"{OLD_PREFIX}/2013q2_form13f.zip") == "2013-06-30"
    assert holdings._window_end(f"{OLD_PREFIX}/2023q4_form13f.zip") == "2023-12-31"
    assert holdings._window_end(f"{NEW_PREFIX}/01jun2026-31aug2026_form13f.zip") == "2026-08-31"
    assert holdings._window_end("/files/other_form13f.zip") is None


def test_catalog_discovers_deduplicates_orders_caches_and_enforces_size_cap(monkeypatch):
    p_old = f"{OLD_PREFIX}/2013q2_form13f.zip"
    p_new = f"{NEW_PREFIX}/01jun2026-31aug2026_form13f.zip"
    p_bad = f"{OLD_PREFIX}/badname_form13f.zip"
    html = (
        f'<a href="{p_new}">a</a><a href="{p_old}">b</a>'
        f'<a href="{p_old}">d</a><a href="{p_bad}">x</a>'
    ).encode()
    calls = []
    monkeypatch.setattr(holdings, "MAX_INDEX", len(html))
    first = holdings.catalog(lambda u: calls.append(u) or html)
    second = holdings.catalog(lambda u: calls.append(u) or html)
    assert (
        first
        == second
        == [
            ("2013-06-30", f"{holdings.SEC_ROOT}{p_old}"),
            ("2026-08-31", f"{holdings.SEC_ROOT}{p_new}"),
        ]
    )
    assert calls == [holdings.INDEX_URL]

    holdings.clear()
    monkeypatch.setattr(holdings, "MAX_INDEX", len(html) - 1)
    with pytest.raises(ValueError, match="exceeds"):
        holdings.catalog(lambda _u: html)


def test_download_cache_evicts_oldest_beyond_limit():
    seen = []

    def get(url):
        seen.append(url)
        return url.encode()

    urls = [f"https://sec.gov/{i}.zip" for i in range(holdings.MAX_CACHED_ZIPS + 1)]
    for u in urls:
        assert holdings._download(get, u) == u.encode()
    assert len(holdings._zips) == holdings.MAX_CACHED_ZIPS
    assert urls[0] not in holdings._zips
    # Hitting a cached URL does not re-download.
    assert holdings._download(get, urls[-1]) == urls[-1].encode()
    assert len(seen) == holdings.MAX_CACHED_ZIPS + 1


def test_vintages_amendments_restatements_confidential_additions_and_unit_scaling(tmp_path):
    # Pre-2023 zip (VALUE in thousands) + post-2023 zip (whole USD) + later amendment zip.
    z_pre = _zip(
        [
            "acc-pre\t15-NOV-2022\t13F-HR\t0000000100\t30-SEP-2022\n",
            # Q4 2022 filed on exact DOLLAR_CUTOFF (03-JAN-2023): VALUE is whole USD, not thousands!
            "acc-q4-22\t03-JAN-2023\t13F-HR\t0000000100\t31-DEC-2022\n",
            "acc-nt\t15-NOV-2022\t13F-NT\t0000000200\t30-SEP-2022\n",  # notice only: ignored
            "acc-bad\tBAD-DATE\t13F-HR\t0000000300\t30-SEP-2022\n",  # malformed date: ignored
            "acc-trunc\t15-NOV-2022\t13F-HR\t0000000400\n",  # truncated row missing period
        ],
        ["acc-pre\t30-SEP-2022\tN\t\t\n", "acc-q4-22\t31-DEC-2022\tN\t\t\n"],
        [
            # Truncated rows (including len == need == 9) BEFORE valid rows.
            "short\t037833100\n",
            "acc-pre\t0\tAPPLE\tCOM\t037833100\t\t10\t10\tSH\n",
            # Two sub-manager rows for same manager: must aggregate to 1 manager.
            "acc-pre\t1\tAPPLE\tCOM\t037833100\t\t100\t500\tSH\t\tSOLE\n",
            "acc-pre\t2\tAPPLE\tCOM\t037833100\t\t50\t250\tSH\t\tDFND\n",
            # Bond PRN row: ignored for equity shares/value.
            "acc-pre\t3\tAPPLE\tNOTE\t037833100\t\t999\t999\tPRN\t\tSOLE\n",
            # Multiple option rows: must sum puts and calls across rows.
            "acc-pre\t4\tAPPLE\tCOM\t037833100\t\t10\t120\tSH\tPut\tSOLE\n",
            "acc-pre\t5\tAPPLE\tCOM\t037833100\t\t10\t80\tSH\tPut\tSOLE\n",
            "acc-pre\t6\tAPPLE\tCOM\t037833100\t\t20\t100\tSH\tCall\tSOLE\n",
            "acc-pre\t7\tAPPLE\tCOM\t037833100\t\t20\t200\tSH\tCall\tSOLE\n",
            # Post-cutoff filing for pre-cutoff quarter (1 share tests managers > 0.0 vs > 1.0).
            "acc-q4-22\t8\tAPPLE\tCOM\t037833100\t\t150\t1\tSH\t\tSOLE\n",
            # Different CUSIP and unknown accession: ignored.
            "acc-pre\t9\tOTHER\tCOM\t594918104\t\t500\t1000\tSH\t\tSOLE\n",
            "acc-nt\t10\tAPPLE\tCOM\t037833100\t\t10\t10\tSH\t\tSOLE\n",
        ],
    )
    z_q4 = _zip(
        [
            "acc-1\t10-FEB-2024\t13F-HR\t0000000100\t31-DEC-2023\n",
            "acc-2\t14-FEB-2024\t13F-HR\t0000000200\t31-DEC-2023\n",
            # Manager 3 files on a quiet day (16-FEB-2024) with no AAPL yet: must emit no bar.
            "acc-3\t16-FEB-2024\t13F-HR\t0000000300\t31-DEC-2023\n",
            # Same-day restatement pair: acc-1a then acc-1a2 (order by accession number).
            "acc-1a2\t20-FEB-2024\t13F-HR/A\t0000000100\t31-DEC-2023\n",
            "acc-1a1\t20-FEB-2024\t13F-HR/A\t0000000100\t31-DEC-2023\n",
            # Duplicate identical restatement on 21-FEB-2024: no change, emits no new bar.
            "acc-1b\t21-FEB-2024\t13F-HR/A\t0000000100\t31-DEC-2023\n",
        ],
        [
            "acc-1\t31-DEC-2023\tN\t\t\n",
            "acc-2\t31-DEC-2023\tN\t\t\n",
            "acc-3\t31-DEC-2023\tN\t\t\n",
            "acc-1a1\t31-DEC-2023\tY\t1\tRESTATEMENT\n",
            "acc-1a2\t31-DEC-2023\tY\t2\tRESTATEMENT\n",
            "acc-1b\t31-DEC-2023\tY\t3\tRESTATEMENT\n",
        ],
        [
            "acc-1\t1\tAPPLE\tCOM\t037833100\t\t190000\t1000\tSH\t\tSOLE\n",
            "acc-2\t2\tAPPLE\tCOM\t037833100\t\t95000\t500\tSH\t\tSOLE\n",
            "acc-1a1\t3\tAPPLE\tCOM\t037833100\t\t200000\t1100\tSH\t\tSOLE\n",
            "acc-1a2\t4\tAPPLE\tCOM\t037833100\t\t228000\t1200\tSH\t\tSOLE\n",
            "acc-1b\t5\tAPPLE\tCOM\t037833100\t\t228000\t1200\tSH\t\tSOLE\n",
        ],
    )
    z_amend = _zip(
        [
            # Manager 2 files RESTATEMENT on 10-MAR-2024 omitting AAPL -> removes Manager 2.
            "acc-2a\t10-MAR-2024\t13F-HR/A\t0000000200\t31-DEC-2023\n",
            # Manager 3 files NEW HOLDINGS on 20-MAY-2024 disclosing confidential 300 shares.
            "acc-3a\t20-MAY-2024\t13F-HR/A\t0000000300\t31-DEC-2023\n",
            # Manager 3 files empty NEW HOLDINGS (0 shares) on 21-MAY-2024 -> no change.
            "acc-3b\t21-MAY-2024\t13F-HR/A\t0000000300\t31-DEC-2023\n",
            # Manager 3 files NEW HOLDINGS for another stock only on 22-MAY-2024 -> skipped.
            "acc-3c\t22-MAY-2024\t13F-HR/A\t0000000300\t31-DEC-2023\n",
        ],
        [
            "acc-2a\t31-DEC-2023\tY\t1\tRESTATEMENT\n",
            "acc-3a\t31-DEC-2023\tY\t1\tNEW HOLDINGS\n",
            "acc-3b\t31-DEC-2023\tY\t2\tNEW HOLDINGS\n",
            "acc-3c\t31-DEC-2023\tY\t3\tNEW HOLDINGS\n",
        ],
        [
            "acc-3a\t1\tAPPLE\tCOM\t037833100\t\t57000\t300\tSH\t\tSOLE\n",
            "acc-3a\t2\tAPPLE\tCOM\t037833100\t\t1000\t50\tSH\tPut\tSOLE\n",
            "acc-3a\t3\tAPPLE\tCOM\t037833100\t\t1500\t75\tSH\tCall\tSOLE\n",
            "acc-3b\t4\tAPPLE\tCOM\t037833100\t\t0\t0\tSH\t\tSOLE\n",
        ],
    )
    p1 = f"{OLD_PREFIX}/2022q4_form13f.zip"
    p2 = f"{OLD_PREFIX}/01jan2024-29feb2024_form13f.zip"
    p3 = f"{OLD_PREFIX}/01mar2024-31may2024_form13f.zip"
    index_html = f'<a href="{p1}">1</a><a href="{p2}">2</a><a href="{p3}">3</a>'.encode()
    files = {
        holdings.INDEX_URL: index_html,
        f"{holdings.SEC_ROOT}{p1}": z_pre,
        f"{holdings.SEC_ROOT}{p2}": z_q4,
        f"{holdings.SEC_ROOT}{p3}": z_amend,
    }
    bars = holdings.fetch("037833100", "quarterly", None, files.__getitem__)
    assert len(bars) == 7

    # Pre-2023 bar: 1 manager (from 2 rows), 750 shares, $150,000 (150 * 1000), 200 puts, 300 calls.
    assert bars[0].time == "2022-09-30T00:00:00+00:00"
    assert bars[0].values == {
        "managers": 1.0,
        "shares": 750.0,
        "value": 150_000.0,
        "puts": 200.0,
        "calls": 300.0,
        "amendments": 0.0,
        KNOWN: datetime(2022, 11, 16, tzinfo=UTC).timestamp(),
    }
    # Q4 2022 filed 2023-02-14 (>= DOLLAR_CUTOFF): whole USD (150, not 150_000) and 1 share counts.
    assert bars[1].time == "2022-12-31T00:00:00+00:00"
    assert bars[1].values["managers"] == 1.0 and bars[1].values["value"] == 150.0

    # Q4 2023 vintages in Store.as_of across original, 2nd manager, restatements, confidential add.
    store, src = Store(tmp_path), Source("sec-13f", "037833100")
    new, rev = store.record(src, bars, datetime(2024, 6, 1, tzinfo=UTC))
    assert (new, rev) == (3, 4)

    # Before 2024-02-11: Q4 2023 not known yet (only Q3 2022 and Q4 2022).
    as_feb10 = store.as_of(src, datetime(2024, 2, 10, 23, 59, tzinfo=UTC))
    assert [b.time for b in as_feb10] == ["2022-09-30T00:00:00+00:00", "2022-12-31T00:00:00+00:00"]

    # On 2024-02-11: Manager 1 only (1000 shares, $190,000).
    as_feb11 = store.as_of(src, datetime(2024, 2, 11, tzinfo=UTC))
    assert as_feb11[-1].values["managers"] == 1.0 and as_feb11[-1].values["shares"] == 1000.0

    # On 2024-02-15: Manager 1 + Manager 2 (2 managers, 1500 shares, $285,000, 0 amendments).
    as_feb15 = store.as_of(src, datetime(2024, 2, 15, tzinfo=UTC))
    assert as_feb15[-1].values["managers"] == 2.0 and as_feb15[-1].values["shares"] == 1500.0
    assert as_feb15[-1].values["amendments"] == 0.0

    # On 2024-02-21: Manager 1's two same-day restatements end at 1200 shares -> 1700, 2 amends.
    as_feb21 = store.as_of(src, datetime(2024, 2, 21, tzinfo=UTC))
    assert as_feb21[-1].values["shares"] == 1700.0 and as_feb21[-1].values["amendments"] == 2.0

    # On 2024-03-11: Manager 2's restatement omitted AAPL -> 1 manager, 1200 shares, 3 amendments.
    as_mar11 = store.as_of(src, datetime(2024, 3, 11, tzinfo=UTC))
    assert as_mar11[-1].values["managers"] == 1.0 and as_mar11[-1].values["shares"] == 1200.0
    assert as_mar11[-1].values["amendments"] == 3.0

    # On 2024-05-21: Manager 3's NEW HOLDINGS adds 300 shares, 50 puts, 75 calls -> 4 amends.
    as_may21 = store.as_of(src, datetime(2024, 5, 21, tzinfo=UTC))
    assert as_may21[-1].values["managers"] == 2.0 and as_may21[-1].values["shares"] == 1500.0
    assert as_may21[-1].values["value"] == 285_000.0 and as_may21[-1].values["amendments"] == 4.0
    assert as_may21[-1].values["puts"] == 50.0 and as_may21[-1].values["calls"] == 75.0

    # Incremental pull skips old 2022q4 zip and older periods before last - OVERLAP.
    asked = []
    inc = holdings.fetch(
        "037833100", "quarterly", "2024-01-15T00:00:00+00:00", lambda u: asked.append(u) or files[u]
    )
    assert not any("2022q4" in u for u in asked)
    assert inc and all(b.time == "2023-12-31T00:00:00+00:00" for b in inc)


def test_infotable_byte_cap_and_old_period_skip_in_incremental_pull(monkeypatch):
    # Verify alphanumeric CUSIP matching (case-insensitive) and MAX_META / MAX_TABLE caps.
    z = _zip(
        [
            "a1\t10-FEB-2024\t13F-HR\t100\t31-DEC-2023\n",
            "\t10-FEB-2024\t13F-HR\t200\t31-DEC-2023\n",  # blank accession: skipped
        ],
        ["a1\t31-DEC-2023\tN\t\t\n"],
        ["a1\t1\t3M\tCOM\t88579y101\t\t100\t10\tSH\t\tSOLE\n"],
    )
    evs = holdings.parse_zip(z, "88579Y101")
    assert len(evs) == 1 and evs[0].holding == (10.0, 100.0, 0.0, 0.0)

    monkeypatch.setattr(holdings, "MAX_META", 10)
    with pytest.raises(ValueError, match=r"SUBMISSION\.tsv.*over 10 bytes"):
        holdings.parse_zip(z, "88579Y101")
    monkeypatch.undo()

    # Exact MAX_TABLE boundary passes, 1 byte smaller fails; spaced header needs split("\t").
    info_row = "a1\t1\t3M\tCOM\t88579y101\t\t100\t10\tSH\t\tSOLE\n"
    buf = io.BytesIO()
    space_head = INFO_HEAD.replace("NAMEOFISSUER", "NAME OF ISSUER")
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("SUBMISSION.tsv", SUB_HEAD + "a1\t10-FEB-2024\t13F-HR\t100\t31-DEC-2023\n")
        zf.writestr("COVERPAGE.tsv", COV_HEAD + "a1\t31-DEC-2023\tN\t\t\n")
        zf.writestr("INFOTABLE.tsv", space_head + info_row)
    z_exact = buf.getvalue()
    exact_size = len((space_head + info_row).encode())
    monkeypatch.setattr(holdings, "MAX_TABLE", exact_size)
    assert len(holdings.parse_zip(z_exact, "88579Y101")) == 1
    monkeypatch.setattr(holdings, "MAX_TABLE", exact_size - 1)
    with pytest.raises(ValueError, match="INFOTABLE.tsv exceeds"):
        holdings.parse_zip(z_exact, "88579Y101")

    # Verify bars_from_events skips periods < min_period and keeps exact min_period boundary.
    ev_old = holdings._Event(
        "2024-02-10", "a0", "2022-12-31", 100, False, False, (10.0, 100.0, 0.0, 0.0)
    )
    ev_new = holdings._Event(
        "2024-02-10", "a1", "2023-12-31", 100, False, False, (20.0, 200.0, 0.0, 0.0)
    )
    got = holdings.bars_from_events([ev_old, ev_new], min_period="2023-12-31")
    assert [b.time for b in got] == ["2023-12-31T00:00:00+00:00"]


def test_tick_pull_clears_holdings_cache_and_fetcher_is_registered(tmp_path):
    assert "sec-13f" in fetchers.FETCHERS
    holdings._catalog_cache = [("2024-01-01", "https://sec.gov/x.zip")]
    holdings._zips["https://sec.gov/x.zip"] = b"cached"
    store = Store(tmp_path)
    src = Source("sec-13f", "037833100")
    bar = Bar("2023-12-31T00:00:00+00:00", {"managers": 1.0})
    tick.pull(store, {"sec-13f": lambda _s, _h, _l: [bar]}, {(src, "daily"): "daily"},
              datetime(2024, 2, 15, tzinfo=UTC))  # fmt: skip
    assert holdings._catalog_cache is None and holdings._zips == {}
