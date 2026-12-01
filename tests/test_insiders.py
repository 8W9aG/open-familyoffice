"""Insider trades from SEC EDGAR's quarterly Form 3, 4 and 5 data sets (#566)."""

import io
import urllib.error
import zipfile
from datetime import UTC, datetime

import pytest

from open_familyoffice import fetchers, insiders, spinoffs
from open_familyoffice.store import KNOWN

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
TRADES = ["ACCESSION_NUMBER\tTRANS_CODE\tTRANS_SHARES\tTRANS_PRICEPERSHARE",
          "a1\tS\t100.0\t10.0", "a1\tS\t50\t", "a2\tP\t20\t5.5", "a3\tA\t1000\t0",
          "a4\tP\t999\t1", "a5\tP\t7\tx"]  # fmt: skip


def _zip(submission=SUBMISSION, owners=OWNERS, trades=TRADES):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, lines in (("SUBMISSION.tsv", submission), ("REPORTINGOWNER.tsv", owners),
                            ("NONDERIV_TRANS.tsv", trades)):  # fmt: skip
            archive.writestr(name, ("\n".join(lines) + "\n").encode() + b"\xff\n")  # a bad byte
    return data.getvalue()


def test_a_quarter_sums_each_issuer_s_form_4s_by_day():
    got = insiders.days(_zip())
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


def test_the_quarters_run_across_years():
    assert insiders.quarters((2025, 3), (2026, 2)) == [(2025, 3), (2025, 4), (2026, 1), (2026, 2)]
    assert insiders.quarters((2026, 1), (2026, 1)) == [(2026, 1)]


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
    assert insiders.quarter(get, (2025, 4)) == {}
    assert insiders.quarter(get, (2025, 4)) == {}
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
        asked.append(url)
        return _zip()

    bars = insiders.fetch("320193", "daily", "2025-07-10T00:00:00+00:00", get)
    assert asked == [insiders.URL.format(year=2025, quarter=3)]
    assert [b.time for b in bars] == ["2025-08-12T00:00:00+00:00", "2025-08-29T00:00:00+00:00"]
    assert bars[0].values[KNOWN] == datetime(2025, 8, 13, tzinfo=UTC).timestamp()
    assert bars[0].values["sells"] == 150.0
    asked.clear()
    insiders.fetch("789019", "daily", "2025-07-05T00:00:00+00:00", get)  # a week back: Q2
    assert asked == [insiders.URL.format(year=2025, quarter=2)]
    assert insiders.fetch("1", "daily", "2025-08-01T00:00:00+00:00", get) == []


class _October(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2025, 10, 1, tzinfo=UTC)


def test_the_fetch_reads_to_the_quarter_of_today(monkeypatch):
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(insiders, "datetime", _October)
    asked = []
    insiders.fetch(
        "320193", "daily", "2025-09-20T00:00:00+00:00", lambda u: asked.append(u) or _zip()
    )
    assert asked == [insiders.URL.format(year=2025, quarter=q) for q in (3, 4)]


def test_a_first_fetch_starts_in_2006_and_the_symbol_is_a_cik(monkeypatch):
    monkeypatch.setattr(insiders, "_read", {})
    monkeypatch.setattr(insiders, "datetime", _Now)
    asked = []
    insiders.fetch("320193", "daily", None, lambda url: asked.append(url) or _zip())
    assert asked[0] == insiders.URL.format(year=2006, quarter=1) and len(asked) == 79
    asked.clear()
    insiders.fetch("320193", "daily", "2001-01-01T00:00:00+00:00", lambda u: asked.append(u) or b"")
    assert len(asked) == 0  # every quarter from 2006 is read already
    with pytest.raises(ValueError, match="is not a CIK"):
        insiders.fetch("AAPL", "daily", None, lambda url: b"")


def test_the_registry_reads_through_the_sec_s_paced_contact(monkeypatch):
    fetcher = fetchers.FETCHERS["sec-insiders"]
    assert fetcher.func is insiders.fetch
    monkeypatch.setattr(spinoffs.time, "sleep", lambda s: None)
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    monkeypatch.setattr(insiders, "_read", {})
    with pytest.raises(fetchers.FetchSkipped, match="SEC_USER_AGENT"):
        fetcher("320193", "daily", None)


def test_an_oversized_table_in_a_quarter_zip_is_refused(monkeypatch):
    monkeypatch.setattr(insiders, "MAX_TABLE", 10)
    with pytest.raises(ValueError, match=r"SUBMISSION\.tsv.*over 10 bytes"):
        insiders.days(_zip())
