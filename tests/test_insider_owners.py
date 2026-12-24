"""Each insider's own Form 4 trades in an issuer (#3385)."""

import io
import json
import urllib.error
import zipfile
from datetime import UTC, datetime

import pytest

from open_familyoffice.data.filings import insiders, spinoffs
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets import insider_owners as io_
from open_familyoffice.store.store import KNOWN

SUBMISSION = ["ACCESSION_NUMBER\tFILING_DATE\tDOCUMENT_TYPE\tISSUERCIK",
              "a1\t12-AUG-2025\t4\t0000320193",  # a sale by two joint owners
              "a2\t12-AUG-2025\t4\t0000320193",  # a purchase by owner 3
              "a3\t12-AUG-2025\t4/A\t0000320193",  # owner 3 again, the same day: summed
              "a4\t29-AUG-2025\t4\t0000320193",  # a grant only: no trade, no row
              "a5\t29-AUG-2025\t3\t0000320193",  # a Form 3: not read
              "a6\t01-SEP-2025\t4\t0000789019"]  # another issuer  # fmt: skip
OWNERS = ["ACCESSION_NUMBER\tRPTOWNERCIK\tRPTOWNER_RELATIONSHIP",
          "a1\t9\tOfficer", "a1\t2\tTenPercentOwner",
          "a2\t3\tDirector,TenPercentOwner", "a3\t3\tOfficer",
          "a3\tx\tDirector",  # no CIK: left out
          "a4\t4\tDirector", "a5\t5\tDirector", "a6\t6\tDirector"]  # fmt: skip
TRADES = ["ACCESSION_NUMBER\tTRANS_CODE\tTRANS_SHARES\tTRANS_PRICEPERSHARE",
          "a1\tS\t100\t10", "a2\tP\t20\t5", "a3\tP\t10\t6", "a3\tM\t500\t1",
          "a4\tA\t1000\t0", "a5\tP\t999\t1", "a6\tP\t7\t2", "zz\tP\t1\t1"]  # fmt: skip


def _zip(submission=SUBMISSION, owners=OWNERS, trades=TRADES):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, lines in (("SUBMISSION.tsv", submission), ("REPORTINGOWNER.tsv", owners),
                            ("NONDERIV_TRANS.tsv", trades)):  # fmt: skip
            archive.writestr(name, "\n".join(lines) + "\n")
    return data.getvalue()


def _fields(**values):
    return dict.fromkeys(io_.FIELDS[1:], 0.0) | values


def _rows(found):
    return [(f, o, dict(zip(io_.FIELDS[1:], v, strict=True))) for f, o, v in found]


def test_a_quarter_keeps_each_owner_s_day_with_a_trade():
    got = io_.owners(_zip())
    assert set(got) == {320193, 789019}
    assert _rows(got[320193]) == [
        ("2025-08-12", 2, _fields(sells=100.0, sell_value=1000.0, ten_percent=1.0)),
        (
            "2025-08-12",
            3,
            _fields(buys=30.0, buy_value=160.0, officer=1.0, director=1.0, ten_percent=1.0),
        ),
        ("2025-08-12", 9, _fields(sells=100.0, sell_value=1000.0, officer=1.0)),
    ]
    assert _rows(got[789019]) == [("2025-09-01", 6, _fields(buys=7.0, buy_value=14.0,
                                                            director=1.0))]  # fmt: skip


def _error(code):
    return urllib.error.HTTPError("https://www.sec.gov/x", code, "no", None, None)  # type: ignore[arg-type]


def test_a_quarter_is_read_once_and_an_unpublished_one_is_none(monkeypatch):
    monkeypatch.setattr(io_, "_read", {})
    asked = []

    def get(url):
        asked.append(url)
        if "2025q4" in url:
            raise _error(404)
        return _zip()

    assert io_.quarter(get, (2025, 3))[320193]
    assert io_.quarter(get, (2025, 3))
    assert io_.quarter(get, (2025, 4)) is None
    assert io_.quarter(get, (2025, 4)) is None
    assert asked == [insiders.URL.format(year=2025, quarter=3),
                     insiders.URL.format(year=2025, quarter=4)]  # fmt: skip

    def broken(url):
        raise _error(503)

    with pytest.raises(urllib.error.HTTPError):
        io_.quarter(broken, (2026, 1))
    assert (2026, 1) not in io_._read
    io_.clear()
    assert io_._read == {}


def test_bars_of_one_day_are_a_microsecond_apart_in_the_order_of_owners():
    rows = [("2025-08-13", 5, _fields(buys=1.0), 3.0), ("2025-08-12", 9, _fields(sells=1.0), 2.0),
            ("2025-08-12", 2, _fields(buys=2.0), 1.0)]  # fmt: skip
    got = io_.bars(rows)
    assert [b.time for b in got] == ["2025-08-12T00:00:00+00:00",
                                     "2025-08-12T00:00:00.000001+00:00",
                                     "2025-08-13T00:00:00+00:00"]  # fmt: skip
    assert [b.values[io_.OWNER] for b in got] == [2.0, 9.0, 5.0]
    assert [b.values[KNOWN] for b in got] == [1.0, 2.0, 3.0]
    assert got[0].values["buys"] == 2.0


def _xml(cik, doc="4", owners=(), trades=()):
    owner_xml = "".join(
        "<reportingOwner>"
        + (f"<reportingOwnerId><rptOwnerCik>{o}</rptOwnerCik></reportingOwnerId>" if o else "")
        + ("<reportingOwnerRelationship>" + "".join(f"<{t}>1</{t}>" for t in roles)
           + "</reportingOwnerRelationship>" if roles is not None else "")
        + "</reportingOwner>"
        for o, roles in owners
    )  # fmt: skip
    tx = "".join(
        f"<nonDerivativeTransaction><transactionCoding><transactionCode>{c}</transactionCode>"
        f"</transactionCoding><transactionAmounts><transactionShares><value>{s}</value>"
        f"</transactionShares><transactionPricePerShare><value>{p}</value>"
        "</transactionPricePerShare></transactionAmounts></nonDerivativeTransaction>"
        for c, s, p in trades
    )
    head = f"<?xml version='1.0'?><ownershipDocument><documentType>{doc}</documentType>"
    body = f"<issuer><issuerCik>{cik}</issuerCik></issuer>{owner_xml}"
    return f"{head}{body}<nonDerivativeTable>{tx}</nonDerivativeTable></ownershipDocument>".encode()


def test_an_xml_filing_gives_each_owner_with_a_cik_its_trades_and_roles():
    data = _xml("0000320193", owners=(("0000000009", ("isOfficer",)), ("2", None), ("", ())),
                trades=(("S", "100", "10"), ("P", "5", "2")))  # fmt: skip
    assert io_.parse_xml(data) == (320193, [
        (9, _fields(buys=5.0, buy_value=10.0, sells=100.0, sell_value=1000.0, officer=1.0)),
        (2, _fields(buys=5.0, buy_value=10.0, sells=100.0, sell_value=1000.0)),
    ])  # fmt: skip
    assert io_.parse_xml(_xml("0000320193", doc="3")) is None
    assert io_.parse_xml(b"<not xml") is None


def _submissions(rows):
    cols = ("form", "filingDate", "acceptanceDateTime", "accessionNumber", "primaryDocument")
    recent = {k: [r[i] for r in rows] for i, k in enumerate(cols)}
    # An older page of filings, which ends before the missing quarter: never read.
    files = [{"name": "CIK0000320193-submissions-001.json", "filingTo": "2025-09-15"}]
    return json.dumps({"filings": {"recent": recent, "files": files}}).encode()


def _filing(accession, name):
    folder = accession.replace("-", "")
    return spinoffs.FILING_URL.format(cik=320193, folder=folder, name=name)


def _pages():
    rows = [("4", "2025-10-02", "2025-10-02T20:10:00.000Z", "0000000000-25-000001", "a.xml"),
            ("4/A", "2025-10-02", "2025-10-02T22:00:00.000Z", "0000000000-25-000002", "b.xml"),
            ("4", "2025-10-03", "", "0000000000-25-000003", "c.xml"),  # no trade: no row
            ("4", "2025-10-04", "", "0000000000-25-000004", "d.xml"),  # another issuer
            ("4", "2025-10-05", "", "0000000000-25-000005", ""),  # no document
            ("8-K", "2025-10-06", "", "0000000000-25-000006", "e.xml"),
            ("4", "2025-09-30", "", "0000000000-25-000007", "f.xml"),  # a published quarter
            ("4", "2025-10-07", "", "0000000000-25-000008", "g.xml")]  # not XML  # fmt: skip
    return {
        spinoffs.SUBMISSIONS_URL.format(name="CIK0000320193.json"): _submissions(rows),
        _filing("0000000000-25-000001", "a.xml"): _xml(
            "320193", owners=(("7", ("isDirector",)),), trades=(("P", "10", "3"),)),
        _filing("0000000000-25-000002", "b.xml"): _xml(
            "320193", doc="4/A", owners=(("7", ()),), trades=(("S", "4", "5"),)),
        _filing("0000000000-25-000003", "c.xml"): _xml(
            "320193", owners=(("8", ()),), trades=(("A", "10", "0"),)),
        _filing("0000000000-25-000004", "d.xml"): _xml(
            "789019", owners=(("8", ()),), trades=(("P", "1", "1"),)),
        _filing("0000000000-25-000008", "g.xml"): b"<broken",
    }  # fmt: skip


def test_an_unpublished_quarter_is_read_from_the_issuer_s_filings():
    pages = _pages()
    got = io_.from_filings(320193, {(2025, 4)}, lambda url: pages[url])
    late = datetime(2025, 10, 2, 22, tzinfo=UTC).timestamp()
    assert got == [("2025-10-02", 7, _fields(buys=10.0, buy_value=30.0, sells=4.0,
                                             sell_value=20.0, director=1.0), late)]  # fmt: skip
    assert io_.from_filings(320193, {(2025, 4)}, lambda url: pages[url], since="2025-10-03") == []


def test_a_day_with_a_fraction_of_a_share_traded_counts():
    assert io_._traded(_fields(buys=0.5))
    assert io_._traded(_fields(sells=0.5))
    assert not io_._traded(_fields(buy_value=9.0))


def test_a_later_pull_starts_at_the_quarter_of_a_week_before_the_last(monkeypatch):
    monkeypatch.setattr(io_, "_read", {})
    monkeypatch.setattr(io_, "datetime", _Now)
    asked = []

    def get(url):
        asked.append(url)
        return _zip(submission=SUBMISSION[:1])

    io_.fetch("320193", "daily", "2025-06-20T00:00:00+00:00", get)
    assert asked[0] == insiders.URL.format(year=2025, quarter=2)


def test_a_later_pull_reads_filings_from_a_week_before_the_last(monkeypatch):
    monkeypatch.setattr(io_, "_read", {(2025, 4): None})
    monkeypatch.setattr(io_, "datetime", _Now)
    pages = _pages()
    got = io_.fetch("320193", "daily", "2025-10-10T00:00:00+00:00", lambda url: pages[url])
    assert got == []  # the filings of 2 October are before 3 October, a week before the last


class _NewYear(datetime):
    @classmethod
    def now(cls, tz=None):
        # New Year's Day in UTC, but still the old year on a clock behind UTC.
        return datetime(2025, 12, 31, 20) if tz is None else datetime(2026, 1, 1, 1, tzinfo=tz)


def test_the_quarter_of_today_is_the_quarter_in_utc(monkeypatch):
    monkeypatch.setattr(io_, "_read", {})
    monkeypatch.setattr(io_, "datetime", _NewYear)
    asked = []

    def get(url):
        asked.append(url)
        return _zip(submission=SUBMISSION[:1])

    io_.fetch("320193", "daily", "2025-12-20T00:00:00+00:00", get)
    assert asked[-1] == insiders.URL.format(year=2026, quarter=1)


def test_a_bad_accession_number_is_refused_by_name():
    rows = [("4", "2025-10-02", "", "../x", "a.xml")]
    pages = {spinoffs.SUBMISSIONS_URL.format(name="CIK0000320193.json"): _submissions(rows)}
    with pytest.raises(ValueError, match="unexpected SEC accession: '../x'"):
        io_.from_filings(320193, {(2025, 4)}, lambda url: pages[url])


class _Now(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2025, 10, 15, tzinfo=UTC)


def test_the_fetch_reads_zips_then_filings_from_a_week_before_the_last(monkeypatch):
    monkeypatch.setattr(io_, "_read", {})
    monkeypatch.setattr(io_, "datetime", _Now)
    pages, asked = _pages(), []

    def get(url):
        asked.append(url)
        if url in pages:
            return pages[url]
        if "2025q4" in url:
            raise _error(404)
        return _zip()

    got = io_.fetch("320193", "daily", "2025-07-10T00:00:00+00:00", get)
    assert asked[:2] == [insiders.URL.format(year=2025, quarter=3),
                         insiders.URL.format(year=2025, quarter=4)]  # fmt: skip
    assert [(b.time, b.values[io_.OWNER]) for b in got] == [
        ("2025-08-12T00:00:00+00:00", 2.0), ("2025-08-12T00:00:00.000001+00:00", 3.0),
        ("2025-08-12T00:00:00.000002+00:00", 9.0), ("2025-10-02T00:00:00+00:00", 7.0)]  # fmt: skip
    assert got[0].values[KNOWN] == datetime(2025, 8, 13, tzinfo=UTC).timestamp()
    assert got[1].values["buys"] == 30.0
    with pytest.raises(ValueError, match="not a CIK"):
        io_.fetch("AAPL", "daily", None, get)


def test_a_first_fetch_starts_in_2006(monkeypatch):
    monkeypatch.setattr(io_, "_read", {})
    monkeypatch.setattr(io_, "datetime", _Now)
    asked = []

    def get(url):
        asked.append(url)
        return _zip(submission=SUBMISSION[:1])

    assert io_.fetch("320193", "daily", None, get) == []
    assert asked[0] == insiders.URL.format(year=2006, quarter=1)
    assert len(asked) == len(insiders.quarters(insiders.FIRST, (2025, 4)))


def test_the_registry_reads_the_dataset_through_the_sec_s_contact():
    assert io_.DATASET in fetchers.FETCHERS


def test_an_owner_s_day_sums_its_trades_and_keeps_each_role_once():
    day = {"buys": 1.0, "officer": 1.0, "director": 0.0}
    io_._add(day, {"buys": 2.0, "officer": 1.0, "director": 1.0})
    assert day == {"buys": 3.0, "officer": 1.0, "director": 1.0}


def test_a_purchase_of_no_shares_gives_its_owner_no_row():
    submission = [*SUBMISSION[:1], "b1\t12-AUG-2025\t4\t0000320193"]
    owners = [*OWNERS[:1], "b1\t9\tOfficer"]
    trades = [*TRADES[:1], "b1\tP\t0\t10"]
    assert io_.owners(_zip(submission, owners, trades)) == {}


def test_non_decimal_digit_ciks_are_refused():
    with pytest.raises(ValueError, match="not a CIK"):
        io_.fetch("²", "daily", None, lambda _: b"")
    submission = [*SUBMISSION[:1], "b1\t12-AUG-2025\t4\t0000320193"]
    owners = [*OWNERS[:1], "b1\t²\tOfficer"]
    trades = [*TRADES[:1], "b1\tP\t5\t10"]
    assert io_.owners(_zip(submission, owners, trades)) == {}
    bad_owner = (
        "<ownershipDocument><documentType>4</documentType>"
        "<issuer><issuerCik>1</issuerCik></issuer>"
        "<reportingOwner><reportingOwnerId><rptOwnerCik>²</rptOwnerCik></reportingOwnerId>"
        "</reportingOwner></ownershipDocument>"
    ).encode()
    assert io_.parse_xml(bad_owner) == (1, [])
