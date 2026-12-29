"""Insider trades from SEC EDGAR's quarterly Form 3, 4 and 5 data sets (#566)."""

import io
import json
import urllib.error
import zipfile
from datetime import UTC, datetime

import pytest

from open_familyoffice.data.filings import insiders, spinoffs
from open_familyoffice.data.markets import fetchers, insider_owners
from open_familyoffice.storage import edgar_pages, trade_prices
from open_familyoffice.storage.insider_trades import Filing, Trade, pack, unpack
from open_familyoffice.storage.symbol_windows import windowed
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Source

SUBMISSION = ["ACCESSION_NUMBER\tFILING_DATE\tDOCUMENT_TYPE\tISSUERCIK\tAFF10B5ONE\tREMARKS",
              "a1\t12-AUG-2025\t4\t0000320193\t1\t\"an open quote",  # a planned sale, officers
              "a2\t12-AUG-2025\t4\t0000320193\tfalse",  # a purchase by a director, same day
              "a3\t29-AUG-2025\t4/A\t0000320193\t",  # an amendment: a grant, not counted
              "a4\t29-AUG-2025\t3\t0000320193\t0",  # a Form 3: not read
              "a5\t01-SEP-2025\t4\t0000789019\ttrue"]  # another issuer  # fmt: skip
OWNERS = ["ACCESSION_NUMBER\tRPTOWNERCIK\tRPTOWNER_RELATIONSHIP",
          "a1\t1\tOfficer", "a1\t2\tOfficer",  # two officers: the role counts once
          "a2\t3\tDirector,TenPercentOwner", "a3\t4\tOther", "a4\t5\tDirector",
          "a5\t6\tDirector"]  # fmt: skip
TRADES = ["ACCESSION_NUMBER\tTRANS_CODE\tTRANS_ACQUIRED_DISP_CD\tEQUITY_SWAP_INVOLVED"
          "\tTRANS_SHARES\tTRANS_PRICEPERSHARE\tTRANS_DATE"
          "\tSHRS_OWND_FOLWNG_TRANS\tDIRECT_INDIRECT_OWNERSHIP\tSECURITY_TITLE",
          "a1\tS\tD\t0\t100.0\t10.0\t11-AUG-2025\t60\tD",
          "a1\tS\tD\tfalse\t50\t\t11-AUG-2025\t10\tI",
          "a2\tP\tA\t0\t20\t5.5\t12-AUG-2025\t \tD",
          "a3\tA\tA\t0\t1000\t0\t12-AUG-2025\t\tD",
          "a4\tP\tA\t0\t999\t1\t\t\tD",
          "a5\tP\tA\t\t7\tx\t29-AUG-2025\t7\tD"]  # fmt: skip


def _zip(submission=SUBMISSION, owners=OWNERS, trades=TRADES):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, lines in (("SUBMISSION.tsv", submission), ("REPORTINGOWNER.tsv", owners),
                            ("NONDERIV_TRANS.tsv", trades)):  # fmt: skip
            archive.writestr(name, ("\n".join(lines) + "\n").encode() + b"\xff\n")  # a bad byte
    return data.getvalue()


def _days(data):
    """Each issuer's bars of one zip, by day, without their known time."""
    return {cik: {b.time[:10]: {k: v for k, v in b.values.items() if k != KNOWN}
                  for b in insiders.bars(found)}
            for cik, found in insiders.filings(data).items()}  # fmt: skip


def test_a_quarter_sums_each_issuer_s_form_4s_by_day():
    got = _days(_zip())
    assert set(got) == {320193, 789019}
    apple = got[320193]
    assert set(apple) == {"2025-08-12", "2025-08-29"}  # the Form 3 makes no day
    assert apple["2025-08-12"] == dict.fromkeys(insiders.FIELDS, 0.0) | {
        "sells": 150.0, "sell_value": 1000.0, "buys": 20.0, "buy_value": 110.0, "filings": 2.0,
        "officer": 1.0, "director": 1.0, "ten_percent": 1.0, "planned": 1.0}  # fmt: skip
    assert apple["2025-08-29"] == dict.fromkeys(insiders.FIELDS, 0.0) | {
        "filings": 1.0, "amendments": 1.0}  # fmt: skip
    assert got[789019]["2025-09-01"]["buys"] == 7.0
    assert got[789019]["2025-09-01"]["buy_value"] == 0.0  # no price, no value
    assert got[789019]["2025-09-01"]["planned"] == 1.0  # "true" as well as "1"
    assert got[789019]["2025-09-01"]["director"] == 1.0  # read after a Form 3's owner row


def test_a_quarter_before_2023_has_no_10b5_1_column():
    old = ["\t".join(c for i, c in enumerate(line.split("\t")) if i != 4) for line in SUBMISSION]
    got = _days(_zip(submission=old))
    assert got[320193]["2025-08-12"]["buys"] == 20.0
    assert got[320193]["2025-08-12"]["planned"] == 0.0
    assert got[789019]["2025-09-01"]["planned"] == 0.0


def test_the_quarters_run_across_years():
    assert insiders.quarters((2025, 3), (2026, 2)) == [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]
    assert insiders.quarters((2026, 1), (2026, 1)) == [(2026, 1)]


def _sec(url, asked=None, body=None):
    """An SEC with one zip for each quarter, and an issuer with no list of filings."""
    if not url.endswith(".zip"):
        raise _error(404)
    if asked is not None:
        asked.append(url)
    return body or _zip()


def _error(code):
    return urllib.error.HTTPError("https://www.sec.gov/x", code, "no", None, None)  # type: ignore[arg-type]


def test_a_quarter_is_read_once_and_an_unpublished_one_is_empty(monkeypatch):
    monkeypatch.setattr(insiders, "_read", {})
    asked = []

    def get(url):
        asked.append(url)
        if "2025q4" in url:
            raise _error(404)
        return _zip()

    assert insiders.quarter(get, (2025, 3))[320193]
    assert insiders.quarter(get, (2025, 3))  # from the process's cache
    assert insiders.quarter(get, (2025, 4)) is None
    assert insiders.quarter(get, (2025, 4)) is None
    assert asked == [insiders.URL.format(year=2025, quarter=3),
                     insiders.URL.format(year=2025, quarter=4)]  # fmt: skip

    def broken(url):
        raise _error(503)

    with pytest.raises(urllib.error.HTTPError):
        insiders.quarter(broken, (2026, 1))
    assert (2026, 1) not in insiders._read  # an outage is tried again


class _Now(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2025, 9, 15, tzinfo=UTC)


def test_the_fetch_gives_an_issuer_s_days_from_a_week_before_the_last(monkeypatch):
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(insiders, "datetime", _Now)
    asked = []

    def get(url):
        return _sec(url, asked)

    bars = insiders.fetch("320193", "daily", "2025-07-10T00:00:00+00:00", get)
    assert asked == [insiders.URL.format(year=2025, quarter=3)]
    assert [b.time for b in bars] == ["2025-08-12T00:00:00+00:00", "2025-08-29T00:00:00+00:00"]
    assert bars[0].values[KNOWN] == datetime(2025, 8, 13, tzinfo=UTC).timestamp()
    assert bars[0].values["sells"] == 150.0
    asked.clear()
    insiders.fetch("789019", "daily", "2025-07-05T00:00:00+00:00", get)  # a week back: Q2
    assert asked == [insiders.URL.format(year=2025, quarter=2)]
    assert insiders.fetch("1", "daily", "2025-08-01T00:00:00+00:00", get) == []


def test_a_windowed_cik_keeps_the_days_in_its_window(monkeypatch):
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(insiders, "datetime", _Now)
    last = "2025-07-10T00:00:00+00:00"
    fetch = windowed(insiders.fetch)  # as fetchers.FETCHERS reads it, with the SEC's contact
    bars = fetch("320193@2025-08-13..", "daily", last, get=_sec)
    assert [b.time for b in bars] == ["2025-08-29T00:00:00+00:00"]
    bars = fetch("320193@..2025-08-12", "daily", last, get=_sec)
    assert [b.time for b in bars] == ["2025-08-12T00:00:00+00:00"]
    with pytest.raises(ValueError, match="'AAPL' is not a CIK"):
        fetch("AAPL@..2025-08-12", "daily", last, get=_sec)
    with pytest.raises(ValueError, match="the window is not FROM..TO"):
        fetch("320193@2025-08-13", "daily", last, get=lambda url: pytest.fail("a request"))


class _October(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2025, 10, 1, tzinfo=UTC)


def test_the_fetch_reads_to_the_quarter_of_today(monkeypatch):
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(insiders, "datetime", _October)
    asked = []
    insiders.fetch("320193", "daily", "2025-09-20T00:00:00+00:00", lambda u: _sec(u, asked))
    assert asked == [insiders.URL.format(year=2025, quarter=q) for q in (3, 4)]


def test_a_first_fetch_starts_in_2006_and_the_symbol_is_a_cik(monkeypatch):
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(insiders, "datetime", _Now)
    asked = []
    insiders.fetch("320193", "daily", None, lambda url: _sec(url, asked))
    assert asked[0] == insiders.URL.format(year=2006, quarter=1) and len(asked) == 79
    asked.clear()
    insiders.fetch("320193", "daily", "2001-01-01T00:00:00+00:00", lambda u: _sec(u, asked))
    assert len(asked) == 0  # every quarter from 2006 is read already
    with pytest.raises(ValueError, match="is not a CIK"):
        insiders.fetch("AAPL", "daily", None, lambda url: b"")


def test_the_registry_reads_through_the_sec_s_paced_contact(monkeypatch):
    fetcher = fetchers.FETCHERS["sec-insiders"]
    assert fetcher.__wrapped__.func is insiders.fetch  # a CIK can have a window (#2531)
    monkeypatch.setattr(spinoffs.time, "sleep", lambda s: None)
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    monkeypatch.setattr(insiders, "_read", {})
    with pytest.raises(fetchers.FetchSkipped, match="SEC_USER_AGENT"):
        fetcher("320193", "daily", None)


def test_an_oversized_table_in_a_quarter_zip_is_refused(monkeypatch):
    monkeypatch.setattr(insiders, "MAX_TABLE", 10)
    with pytest.raises(ValueError, match=r"SUBMISSION\.tsv.*over 10 bytes"):
        insiders.filings(_zip())


def _form4_xml(
    cik: str,
    doc_type: str = "4",
    planned: str | None = None,
    owners: tuple[tuple[str, ...], ...] = (),
    trades: tuple[tuple[str, ...], ...] = (),
) -> bytes:
    """Build a Form 4 XML document matching EDGAR's ownershipDocument schema."""
    aff = f"<aff10b5One>{planned}</aff10b5One>" if planned is not None else ""
    owner_xml = "".join(
        "<reportingOwner><reportingOwnerRelationship>"
        + "".join(f"<{tag}>1</{tag}>" for tag in roles)
        + "</reportingOwnerRelationship></reportingOwner>"
        for roles in owners
    )
    tx_parts = []
    for row in trades:
        code, shares, price = row[:3]
        direction = row[3] if len(row) > 3 else insiders.DIRECTIONS.get(code, "A")
        swap = row[4] if len(row) > 4 else "0"
        tx_parts.append(
            "<nonDerivativeTransaction><transactionDate><value>2025-08-11</value></transactionDate>"
            f"<transactionCoding><transactionCode>{code}</transactionCode>"
            f"<equitySwapInvolved>{swap}</equitySwapInvolved></transactionCoding>"
            "<transactionAmounts>"
            f"<transactionShares><value>{shares}</value></transactionShares>"
            + (
                f"<transactionPricePerShare><value>{price}</value></transactionPricePerShare>"
                if price
                else ""
            )
            + f"<transactionAcquiredDisposedCode><value>{direction}</value>"
            "</transactionAcquiredDisposedCode>"
            "</transactionAmounts></nonDerivativeTransaction>"
        )
    tx_xml = "".join(tx_parts)
    return (
        f"<?xml version='1.0'?><ownershipDocument>"
        f"<documentType>{doc_type}</documentType>"
        f"<issuer><issuerCik>{cik}</issuerCik></issuer>{aff}{owner_xml}"
        f"<nonDerivativeTable>{tx_xml}</nonDerivativeTable></ownershipDocument>"
    ).encode()


def _submissions(rows: list[tuple[str, str, str, str, str]], files: list[dict[str, str]] = ()):
    """Build an EDGAR submissions JSON payload from (form, date, accepted, acc, doc) rows."""
    cols = ("form", "filingDate", "acceptanceDateTime", "accessionNumber", "primaryDocument")
    recent = {k: [r[i] for r in rows] for i, k in enumerate(cols)}
    recent |= {"reportDate": ["" for _ in rows], "items": ["" for _ in rows]}
    return json.dumps({"filings": {"recent": recent, "files": list(files)}}).encode()


def test_form4_xml_agrees_with_quarterly_zip_on_the_same_quarter():
    # XML counterparts of SUBMISSION / OWNERS / TRADES for Apple (320193) in 2025q3.
    # Also includes a Form 4 for another issuer (789019) to skip.
    xmls = {
        "a1": _form4_xml(
            "0000320193",
            "4",
            "1",
            owners=(("isOfficer",), ("isOfficer",)),
            trades=(("S", "100.0", "10.0"), ("S", "50", "")),
        ),
        "a2": _form4_xml(
            "0000320193",
            "4",
            "false",
            owners=(("isDirector", "isTenPercentOwner"),),
            trades=(("P", "20", "5.5"),),
        ),
        "a3": _form4_xml("0000320193", "4/A", None, owners=((),), trades=(("A", "1000", "0"),)),
        "a5": _form4_xml(
            "0000789019", "4", "true", owners=(("isDirector",),), trades=(("P", "7", "x"),)
        ),
    }
    rows = [
        (
            "4",
            "2025-08-12",
            "2025-08-12T20:10:00.000Z",
            "0000000000-25-000001",
            "xslF345X06/a1.xml",
        ),
        (
            "4",
            "2025-08-12",
            "2025-08-12T21:30:00.000Z",
            "0000000000-25-000002",
            "xslF345X06/a2.xml",
        ),
        ("4/A", "2025-08-29", "2025-08-29T19:00:00.000Z", "0000000000-25-000003", "a3.xml"),
        ("3", "2025-08-29", "2025-08-29T18:00:00.000Z", "0000000000-25-000004", "a4.xml"),
        ("4", "2025-09-01", "2025-09-01T18:00:00.000Z", "0000000000-25-000005", "a5.xml"),
    ]
    pages = {
        spinoffs.SUBMISSIONS_URL.format(name="CIK0000320193.json"): _submissions(rows),
        spinoffs.FILING_URL.format(cik=320193, folder="000000000025000001", name="a1.xml"): xmls[
            "a1"
        ],
        spinoffs.FILING_URL.format(cik=320193, folder="000000000025000002", name="a2.xml"): xmls[
            "a2"
        ],
        spinoffs.FILING_URL.format(cik=320193, folder="000000000025000003", name="a3.xml"): xmls[
            "a3"
        ],
        spinoffs.FILING_URL.format(cik=320193, folder="000000000025000005", name="a5.xml"): xmls[
            "a5"
        ],
    }
    bars = insiders.bars(
        insiders.from_filings(320193, {(2025, 3)}, lambda u: pages[u], "2025-07-01")
    )
    from_zip = _days(_zip())[320193]
    assert len(bars) == len(from_zip) == 2
    for bar in bars:
        day = bar.time[:10]
        fields = {k: v for k, v in bar.values.items() if k != KNOWN}
        assert fields == from_zip[day]
    # 2025-08-12 has two filings: KNOWN is the later acceptance time (21:30 UTC).
    assert bars[0].values[KNOWN] == datetime(2025, 8, 12, 21, 30, tzinfo=UTC).timestamp()
    assert bars[1].values[KNOWN] == datetime(2025, 8, 29, 19, 0, tzinfo=UTC).timestamp()


def test_unpublished_quarter_uses_filings_and_published_zip_takes_their_place(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(insiders, "datetime", _Now)
    xml_buy = _form4_xml(
        "0000320193", "4", "false", owners=(("isDirector",),), trades=(("P", "20", "5.5"),)
    )
    xml_old = _form4_xml(
        "0000320193", "4", "1", owners=(("isOfficer",),), trades=(("S", "100", "10.0"),)
    )
    recent_rows = [
        (
            "4",
            "2025-08-12",
            "2025-08-12T21:30:00.000Z",
            "0000000000-25-000002",
            "xslF345X06/a2.xml",
        ),
        ("4", "2025-08-12", "", "0000000000-25-000099", ""),  # blank doc skipped
        ("4", "2025-08-15", "", "0000000000-25-000006", "bad.xml"),  # malformed XML skipped
        ("4", "2025-08-20", "", "0000000000-25-000007", "no_acc.xml"),  # blank accepted -> next day
    ]
    archive_rows = [
        ("4", "2025-08-12", "2025-08-12T20:10:00.000Z", "0000000000-25-000001", "a1.xml"),
        ("4", "2025-06-01", "2025-06-01T20:00:00.000Z", "0000000000-25-000000", "q2.xml"),
    ]
    archive_cols = (
        "form",
        "filingDate",
        "acceptanceDateTime",
        "accessionNumber",
        "primaryDocument",
    )
    archive_json = json.dumps(
        {k: [r[i] for r in archive_rows] for i, k in enumerate(archive_cols)}
        | {"reportDate": ["", ""], "items": ["", ""]}
    ).encode()
    files = [
        {"name": "CIK0000320193-submissions-001.json", "filingTo": "2025-08-12"},
        {
            "name": "CIK0000320193-submissions-002.json",
            "filingTo": "2024-12-31",
        },  # too old: skipped
    ]
    xml_no_acc = _form4_xml("0000320193", "4", None, owners=(("isOfficer",),), trades=())
    pages = {
        spinoffs.SUBMISSIONS_URL.format(name="CIK0000320193.json"): _submissions(
            recent_rows, files
        ),
        spinoffs.SUBMISSIONS_URL.format(name="CIK0000320193-submissions-001.json"): archive_json,
        spinoffs.FILING_URL.format(cik=320193, folder="000000000025000002", name="a2.xml"): xml_buy,
        spinoffs.FILING_URL.format(cik=320193, folder="000000000025000001", name="a1.xml"): xml_old,
        spinoffs.FILING_URL.format(
            cik=320193, folder="000000000025000006", name="bad.xml"
        ): b"<broken",
        spinoffs.FILING_URL.format(
            cik=320193, folder="000000000025000007", name="no_acc.xml"
        ): xml_no_acc,
    }
    asked: list[str] = []

    def get_unpublished(url: str) -> bytes:
        asked.append(url)
        if url.endswith(".zip"):
            raise _error(404)
        return pages[url]

    bars = insiders.fetch("320193", "daily", "2025-07-10T00:00:00+00:00", get_unpublished)
    assert [b.time for b in bars] == ["2025-08-12T00:00:00+00:00", "2025-08-20T00:00:00+00:00"]
    assert bars[0].values["buys"] == 20.0 and bars[0].values["sells"] == 100.0
    assert bars[0].values[KNOWN] == datetime(2025, 8, 12, 21, 30, tzinfo=UTC).timestamp()
    # Blank acceptanceDateTime falls back to 00:00 UTC the next day.
    assert bars[1].values[KNOWN] == datetime(2025, 8, 21, tzinfo=UTC).timestamp()
    assert not any("submissions-002" in u for u in asked)  # old archive page skipped

    # Overlap cutoff skips filings older than last - 7 days on subsequent hourly pulls,
    # while keeping filings on the exact cutoff date (2025-08-20).
    asked.clear()
    recent_only = insiders.fetch("320193", "daily", "2025-08-27T00:00:00+00:00", get_unpublished)
    assert [b.time for b in recent_only] == ["2025-08-20T00:00:00+00:00"]
    assert not any("a1.xml" in u or "a2.xml" in u for u in asked)

    # Once the quarterly zip is published, its bars replace the XML bars cleanly in the Store.
    store = Store(tmp_path)
    src = Source("sec-insiders", "320193")
    store.record(src, bars[:1], datetime(2025, 8, 12, 22, tzinfo=UTC))
    monkeypatch.setattr(insiders, "_read", {})
    asked.clear()
    published = insiders.fetch(
        "320193", "daily", "2025-07-10T00:00:00+00:00", lambda u: _sec(u, asked)
    )
    assert asked == [insiders.URL.format(year=2025, quarter=3)]  # no EDGAR XML fetched
    store.record(src, published, datetime(2025, 11, 1, tzinfo=UTC))
    seen_after = store.as_of(src, datetime(2025, 8, 13, 0, tzinfo=UTC))
    assert seen_after[0].values["sells"] == 150.0  # quarterly zip bar took the XML bar's place


def test_parse_xml_and_pages_edge_cases():
    assert insiders.parse_filing(b"<not-xml") is None
    assert insiders.parse_filing(_form4_xml("0000320193", doc_type="3")) is None
    assert insiders.parse_filing(_form4_xml("not-digits", doc_type="4")) is None
    parsed = insiders.parse_filing(_form4_xml("0000320193", "4", "True"))
    assert parsed is not None and parsed[1].fields[insiders.PLANNED] == 1.0
    assert edgar_pages.quarter_of("2025-11-10") == (2025, 4)
    no_files = json.dumps(
        {
            "filings": {
                "recent": {
                    "form": [],
                    "filingDate": [],
                    "acceptanceDateTime": [],
                    "accessionNumber": [],
                    "primaryDocument": [],
                }
            }
        }
    ).encode()
    assert insiders.from_filings(320193, {(2025, 3)}, lambda _u: no_files, "2025-07-01") == []
    # Skip an archive page ending in Q2 (2025-06-30) when only Q3 is missing.
    q2_file = [{"name": "CIK0000320193-submissions-q2.json", "filingTo": "2025-06-30"}]
    asked: list[str] = []
    sub_url = spinoffs.SUBMISSIONS_URL.format(name="CIK0000320193.json")
    assert (
        insiders.from_filings(
            320193,
            {(2025, 3)},
            lambda u: asked.append(u) or _submissions([], q2_file),
            "2025-07-01",
        )
        == []
    )
    assert asked == [sub_url]
    assert (
        insiders.from_filings(
            999, {(2025, 3)}, lambda _u: (_ for _ in ()).throw(_error(404)), "2025-07-01"
        )
        == []
    )
    with pytest.raises(urllib.error.HTTPError):
        insiders.from_filings(
            999, {(2025, 3)}, lambda _u: (_ for _ in ()).throw(_error(503)), "2025-07-01"
        )


ACQUIRED = "1.01,2.01,3.01,5.01,9.01"  # the items of a target's 8-K at the closing


def test_a_takeover_closes_on_the_report_date_of_the_target_s_8_k():
    page = {
        "form": ["8-K", "8-K", "8-K/A", "8-K", "8-K"],
        "reportDate": ["2017-11-17", "2018-01-02", "2017-11-17", "", "2019-05-01"],
        "items": [ACQUIRED, "2.01,5.01,9.01", ACQUIRED, ACQUIRED, "2.01, 3.01, 5.01"],
    }  # the second is a spin-off, with no delisting
    assert edgar_pages.closings([page, page]) == ["2017-11-17", "2019-05-01"] * 2


# One issuer's filings over a published quarter (Q2) and an unpublished one (Q3).
LATE = [
    # accession, form, filing date, owner, code, shares, trade date, shares owned after
    ("0000000000-25-000001", "4", "2025-06-26", "7", "S", "100", "2025-06-25", "900"),
    ("0000000000-25-000002", "4", "2025-07-01", "7", "P", "30", "2025-07-01", "930"),
    ("0000000000-25-000003", "4/A", "2025-09-10", "7", "S", "100", "2025-06-25", "850"),
    ("0000000000-25-000004", "4/A", "2025-09-11", "7", "P", "30", "2025-07-01", "880"),
    ("0000000000-25-000005", "4", "2025-09-11", "7", "S", "880", "2025-09-11", "0"),
]


def _late(url):
    """The SEC with :data:`LATE`, and a takeover of the issuer that closes on 2025-09-11."""
    if url.endswith("2025q2_form345.zip"):
        accession, form, _, owner, code, shares, _, after = LATE[0]
        return _zip(
            ["ACCESSION_NUMBER\tFILING_DATE\tDOCUMENT_TYPE\tISSUERCIK",
             f"{accession}\t26-JUN-2025\t{form}\t320193"],
            [OWNERS[0], f"{accession}\t{owner}\tDirector"],
            [TRADES[0], f"{accession}\t{code}\t{insiders.DIRECTIONS[code]}\t0"
                        f"\t{shares}\t10\t25-JUN-2025\t{after}\tD"])  # fmt: skip
    if url.endswith("2025q3_form345.zip"):
        raise _error(404)
    if url.endswith(".zip"):
        return _zip(SUBMISSION[:1], OWNERS[:1], TRADES[:1])
    if "submissions" in url:
        page = json.loads(_submissions([(r[1], r[2], "", r[0], "x.xml") for r in LATE]
                                       + [("8-K", "2025-09-11", "", "k", "k.xml")]))  # fmt: skip
        page["filings"]["recent"]["reportDate"][-1] = "2025-09-11"
        page["filings"]["recent"]["items"][-1] = ACQUIRED
        return json.dumps(page).encode()
    _, form, _, owner, code, shares, day, after = next(
        r for r in LATE if r[0].replace("-", "") in url
    )
    return (
        f"<ownershipDocument><documentType>{form}</documentType><issuer><issuerCik>320193"
        "</issuerCik></issuer><reportingOwner><reportingOwnerId><rptOwnerCik>000000000"
        f"{owner}</rptOwnerCik></reportingOwnerId></reportingOwner><nonDerivativeTable>"
        "<nonDerivativeTransaction><transactionDate><value>"
        f"{day}-05:00</value></transactionDate><transactionCoding><transactionCode>{code}"
        "</transactionCode></transactionCoding><transactionAmounts><transactionShares><value>"
        f"{shares}</value></transactionShares><transactionPricePerShare><value>10</value>"
        "</transactionPricePerShare><transactionAcquiredDisposedCode><value>"
        f"{insiders.DIRECTIONS[code]}</value></transactionAcquiredDisposedCode>"
        "</transactionAmounts><postTransactionAmounts>"
        f"<sharesOwnedFollowingTransaction><value>{after}</value>"
        "</sharesOwnedFollowingTransaction></postTransactionAmounts><ownershipNature>"
        "<directOrIndirectOwnership><value>D</value></directOrIndirectOwnership>"
        "</ownershipNature></nonDerivativeTransaction></nonDerivativeTable></ownershipDocument>"
    ).encode()


def test_a_later_pull_reads_back_far_enough_to_count_each_trade_once(monkeypatch):
    monkeypatch.setattr(insiders, "datetime", _Now)
    monkeypatch.setattr(insiders, "_read", {})
    full = insiders.fetch("320193", "daily", None, _late)
    assert [(b.time[:10], b.values["buys"], b.values["sells"]) for b in full] == [
        ("2025-06-26", 0.0, 100.0), ("2025-07-01", 30.0, 0.0),
        ("2025-09-10", 0.0, 0.0),  # the 4/A restates a sale of the quarter before
        ("2025-09-11", 0.0, 0.0),  # a 4/A, and the sale to the company's buyer
    ]  # fmt: skip
    assert [b.values["filings"] for b in full] == [1.0, 1.0, 1.0, 2.0]  # filings still count
    monkeypatch.setattr(insiders, "_read", {})
    asked = []
    later = insiders.fetch("320193", "daily", "2025-09-15T00:00:00+00:00",
                           lambda u: asked.append(u) or _late(u))  # fmt: skip
    assert later == full[2:]
    assert len(asked) == len(set(asked))  # each document is read once
    assert [u for u in asked if u.endswith(".zip")] == [
        insiders.URL.format(year=2025, quarter=q) for q in (3, 2)]  # fmt: skip


def test_the_tables_and_the_xml_give_the_same_trade():
    [(cik, [table])] = insiders.filings(_late("2025q2_form345.zip")).items()
    folder = LATE[0][0].replace("-", "")
    parsed = insiders.parse_filing(_late(folder), LATE[0][0], "2025-06-26", table.known)
    assert cik == 320193 and table.owners == (7,)
    assert parsed[1].trades == table.trades
    assert parsed[1].owners == table.owners
    assert table.trades[0].direct and table.trades[0].after == 900.0


def test_a_table_s_empty_cells_and_an_owner_with_no_cik_are_read_as_none():
    data = _zip(SUBMISSION[:2], [OWNERS[0], "a1\tnone\tOfficer", "a1\t 9\tOther"],
                [TRADES[0], "a1\tS\tD\t0\t5\t2\t\t\tI",
                 "a1\tS\tD\t0\t5\t2\t11-AUG-2025\t0\t"])  # fmt: skip
    [filing] = insiders.filings(data)[320193]
    assert filing.owners == (9,) and not filing.large
    assert filing.trades == (
        ("S", "", 5.0, 2.0, None, False, ""),
        ("S", "2025-08-11", 5.0, 2.0, 0.0, True, ""),
    )


def test_an_indirect_holding_of_a_ten_percent_holder_reads_the_same_in_the_xml_and_when_packed():
    data = (
        b"<ownershipDocument><documentType>4</documentType><issuer><issuerCik>1</issuerCik></issuer>"
        b"<reportingOwner><reportingOwnerId><rptOwnerCik>9</rptOwnerCik></reportingOwnerId>"
        b"<reportingOwnerRelationship><isTenPercentOwner>1</isTenPercentOwner>"
        b"</reportingOwnerRelationship></reportingOwner><nonDerivativeTable>"
        b"<nonDerivativeTransaction>"
        b"<securityTitle><value>Series A Preferred</value></securityTitle>"
        b"<transactionDate><value>2025-08-11</value></transactionDate>"
        b"<transactionCoding><transactionCode>S</transactionCode></transactionCoding>"
        b"<transactionAmounts><transactionShares><value>5</value></transactionShares>"
        b"<transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode>"
        b"</transactionAmounts><ownershipNature><directOrIndirectOwnership><value>I</value>"
        b"</directOrIndirectOwnership></ownershipNature></nonDerivativeTransaction>"
        b"</nonDerivativeTable></ownershipDocument>"
    )
    cik, filing = insiders.parse_filing(data, "a", "2025-08-12", 3.0)
    fields = dict.fromkeys(insiders.FIELDS, 0.0) | {"filings": 1.0, "ten_percent": 1.0}
    trade = Trade("S", "2025-08-11", 5.0, 0.0, None, False, "Series A Preferred")
    assert (cik, filing) == (
        1, Filing("a", "2025-08-12", 3.0, "4", (9,), True, fields, (trade,),
                  (("ten_percent",),)))  # fmt: skip
    assert filing.large is True and unpack(pack([filing])) == [filing]


def test_a_filing_with_no_ten_percent_holder_in_the_xml_is_not_large():
    _, filing = insiders.parse_filing(_form4_xml("1", owners=(("isOfficer",),)))
    assert filing.large is False and filing.fields["officer"] == 1.0


def test_a_day_sums_its_filings_in_the_order_of_the_file_and_each_once():
    def filing(accession, filed, shares):
        trade = Trade("P", filed, shares, 0.0, 1.0, True)
        fields = dict.fromkeys(insiders.FIELDS, 0.0) | {"filings": 1.0}
        return Filing(accession, filed, 0.0, "4", (1,), False, fields, (trade,))

    rows = [filing("c", "2025-08-12", 0.1), filing("b", "2025-08-12", 0.2),
            filing("a", "2025-08-12", 0.3), filing("d", "2025-08-11", 1.0)]  # fmt: skip
    first, second = insiders.bars([*rows, rows[0]])
    assert (first.time[:10], second.time[:10]) == ("2025-08-11", "2025-08-12")
    assert second.values["buys"] == 0.1 + 0.2 + 0.3 != 0.3 + 0.2 + 0.1
    assert second.values["filings"] == 3.0


def test_non_decimal_digit_ciks_are_refused():
    # "²".isdigit() is True, but int("²") raises ValueError; .isdecimal() rejects it.
    with pytest.raises(ValueError, match="not a CIK"):
        insiders.fetch("²", "daily", None, lambda _: b"")
    data = _zip(SUBMISSION[:2], [OWNERS[0], "a1\t²\tOfficer", "a1\t9\tDirector"],
                [TRADES[0], "a1\tP\tA\t0\t5\t2\t11-AUG-2025\t5\tD"])  # fmt: skip
    [filing] = insiders.filings(data)[320193]
    assert filing.owners == (9,)
    bad_issuer = (
        "<ownershipDocument><documentType>4</documentType>"
        "<issuer><issuerCik>²</issuerCik></issuer></ownershipDocument>"
    ).encode()
    assert insiders.parse_filing(bad_issuer) is None
    bad_owner = (
        "<ownershipDocument><documentType>4</documentType>"
        "<issuer><issuerCik>1</issuerCik></issuer>"
        "<reportingOwner><reportingOwnerId><rptOwnerCik>²</rptOwnerCik></reportingOwnerId>"
        "</reportingOwner></ownershipDocument>"
    ).encode()
    assert insiders.parse_filing(bad_owner)[1].owners == ()


def _closes_at_ten(monkeypatch):
    """Make the store's close 10 on every day, and give the roots that were asked for."""
    asked = []

    def closes(root, cik):
        asked.append((root, cik))
        return lambda day: [10.0]

    monkeypatch.setattr(trade_prices, "closes", closes)
    return asked


@pytest.mark.parametrize("dataset", [insiders, insider_owners])
def test_both_datasets_correct_a_price_in_the_wrong_unit(monkeypatch, tmp_path, dataset):
    monkeypatch.setattr(insiders, "datetime", _Now)
    zipped = _zip(SUBMISSION[:2], OWNERS[:2],
                  [TRADES[0], "a1\tS\tD\t0\t5\t10010\t11-AUG-2025\t60\tD\tCommon Stock",
                   "a1\tS\tD\t0\t5\t10.5\t11-AUG-2025\t55\tD\tCommon Stock"])  # fmt: skip

    def pull(root):
        monkeypatch.setattr(insiders, "_read", {})
        [bar] = dataset.fetch("320193", "daily", "2025-08-15T00:00:00+00:00",
                              lambda u: _sec(u, body=zipped), root=root)  # fmt: skip
        return bar.values["sells"], bar.values["sell_value"]

    assert pull(None) == (10.0, 50102.5)  # with no store, as filed
    asked = _closes_at_ten(monkeypatch)
    assert pull(tmp_path) == (10.0, pytest.approx(102.55))
    assert asked == [(tmp_path, "320193")]


def test_a_filing_in_xml_is_corrected_and_so_is_an_earlier_one_that_it_repeats(monkeypatch):
    monkeypatch.setattr(insiders, "datetime", _Now)
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(trade_prices, "closes", lambda root, cik: lambda day: [0.01])
    found = insiders.read("320193", "2025-09-15T00:00:00+00:00", _late)
    assert {t.price for f in [*found.filings, *found.older] for t in f.trades} == {0.01}
    assert found.closings == ["2025-09-11"] and found.older
    # No filing is read into both lists.
    assert not {f.accession for f in found.older} & {f.accession for f in found.filings}


def test_the_tick_gives_both_form_4_datasets_the_store():
    assert {"sec-insiders", insider_owners.DATASET} <= fetchers.ROOTED


@pytest.mark.parametrize(("accession", "document", "what"), [
    ("../x", "a.xml", "accession: '../x'"),
    ("0000000000-25-000001", "a b.xml", "document: 'a b.xml'"),
])  # fmt: skip
def test_a_bad_name_of_a_filing_is_refused(accession, document, what):
    page = _submissions([("4", "2025-10-02", "", accession, document)])
    with pytest.raises(ValueError, match=f"unexpected SEC {what}"):
        insiders.from_filings(320193, {(2025, 4)}, lambda _: page, "2025-10-01")


def test_the_table_gives_the_title_of_the_security():
    data = _zip(SUBMISSION[:2], OWNERS[:2],
                [TRADES[0], "a1\tS\tD\t0\t5\t2\t\t\tD\tPreferred Stock"])  # fmt: skip
    [filing] = insiders.filings(data)[320193]
    assert filing.trades[0].title == "Preferred Stock"


def test_the_filings_read_run_from_the_first_day_to_the_day_before_the_last():
    days = ("2025-10-01", "2025-10-02", "2025-10-03", "2025-10-04")
    page = _submissions([("4", d, "", f"0000000000-25-00000{i}", "a.xml")
                         for i, d in enumerate(days)])  # fmt: skip
    form = _form4_xml("0000320193", "4", owners=((),), trades=(("P", "1", "1"),))
    found = insiders.from_filings(320193, {(2025, 4)},
                                  lambda u: page if "submissions" in u else form,
                                  "2025-10-02", "2025-10-04")  # fmt: skip
    assert [f.filed for f in found] == ["2025-10-02", "2025-10-03"]


def test_mismatched_directions_and_equity_swaps_are_not_counted():
    # Quarterly TSV: P+D, S+A, blank direction, and equitySwapInvolved (1 or True) are skipped.
    rows = [
        TRADES[0],
        "a1\tP\tD\t0\t7371008\t817\t11-AUG-2025\t0\tI\tClass A Common Stock",
        "a1\tS\tA\t0\t500\t10\t11-AUG-2025\t500\tD\tCommon Stock",
        "a1\tP\t\t0\t100\t10\t11-AUG-2025\t100\tD\tCommon Stock",
        "a1\tP\tA\t1\t4500000000\t0.001\t11-AUG-2025\t4500000000\tI\tCommon Stock",
        "a1\tS\tD\tTrue\t200\t10\t11-AUG-2025\t0\tD\tCommon Stock",
        "a1\tP\tA\t0\t25\t10\t11-AUG-2025\t25\tD\tCommon Stock",
    ]
    [filing] = insiders.filings(_zip(SUBMISSION[:2], OWNERS[:2], rows))[320193]
    assert [(t.code, t.shares) for t in filing.trades] == [("P", 25.0)]

    # Individual XML follows the same rules.
    xml = _form4_xml(
        "0000320193",
        "4",
        owners=(("isTenPercentOwner",),),
        trades=(
            ("P", "7371008", "817", "D", "0"),
            ("S", "500", "10", "A", "0"),
            ("P", "100", "10", "", "0"),
            ("P", "4500000000", "0.001", "A", "1"),
            ("S", "200", "10", "D", "True"),
            ("P", "25", "10", "A", "0"),
            ("S", "10", "12", "D", "false"),
        ),
    )
    _, parsed = insiders.parse_filing(xml, "a1", "2025-08-12", 1.0)
    assert [(t.code, t.shares) for t in parsed.trades] == [("P", 25.0), ("S", 10.0)]


def test_glued_other_suffix_keeps_the_owner_s_roles():
    owners = [
        OWNERS[0],
        "a1\t1\tTenPercentOwnerOther",
        "a1\t2\tDirector,OfficerOther",
        "a1\t3\tOther",
    ]
    [filing] = insiders.filings(_zip(SUBMISSION[:2], owners, [TRADES[0]]))[320193]
    assert filing.owners == (1, 2, 3)
    assert filing.roles == (("ten_percent",), ("director", "officer"), ())
    assert filing.large is True
    assert filing.fields["ten_percent"] == 1.0
    assert filing.fields["director"] == 1.0
    assert filing.fields["officer"] == 1.0
