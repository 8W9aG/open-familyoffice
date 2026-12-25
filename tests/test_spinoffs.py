"""Spin-offs from SEC EDGAR as dated events (#803), offline, on excerpts of real filings."""

import gzip
import io
import json
import time
import urllib.error
import urllib.parse
from datetime import UTC, date, datetime

import pytest

from open_familyoffice.data.filings import spinoffs
from open_familyoffice.data.filings.spinoffs import (
    AMENDMENT,
    DEBT_TO_ASSETS,
    DEBT_TO_EQUITY,
    DISTRIBUTED,
    DISTRIBUTION,
    INCENTIVE_SHARE,
    PRO_FORMA_DEBT,
    RATIO,
    RECORD,
    REGISTRATION,
    SPINCO,
)
from open_familyoffice.data.markets import fetchers

# Sandisk's information statement, EX-99.1 of its last Form 10-12B/A (2025-01-27).
SANDISK = (
    "The spin-off will be effected through a pro rata distribution of 80.1% of the outstanding"
    " shares of Spinco common stock to holders of WDC common stock. Each WDC stockholder will"
    " receive one-third (1/3) of one share of Spinco common stock for each share of WDC common"
    " stock held by such WDC stockholder as of 1:00 pm Pacific time on February 12, 2025, the"
    " record date for the distribution. We expect our common stock will be distributed by WDC"
    " to you on or about February 21, 2025, the distribution date."
)
# Hewlett Packard Enterprise's, EX-99.1 of its last Form 10-12B/A (2015-10-07).
HPE = (
    "HP Co. will distribute all of the shares of Hewlett Packard Enterprise common stock on a"
    " pro rata basis to HP Co. stockholders in a distribution that is intended to be tax-free."
    " Each HP Co. stockholder will receive one share of Hewlett Packard Enterprise common stock"
    " for every one share of HP Co. common stock held on October 21, 2015, the record date for"
    " the distribution. The distribution is expected to occur on November 1, 2015."
    " You do not need to surrender your shares to participate in the spin-off."
)
# Promus Hotel's Form 10-12B/A (1995-05-03), whose distribution date was still to be set.
PROMUS = (
    "Each stockholder will receive one share of PHC Common Stock for every two shares of Promus"
    " Common Stock held by such stockholder. It is currently anticipated that the Promus Board"
    " will set a distribution record date of approximately June 12, 1995. Distribution Date."
    " The Distribution Date will be established by the Promus Board following the Annual"
    " Meeting. Spin-off transaction expenses, net of tax benefit."
)


def _day(text):
    return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=UTC).timestamp()


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (SANDISK, {RATIO: 1 / 3, RECORD: _day("2025-02-12"), DISTRIBUTION: _day("2025-02-21"),
                   DISTRIBUTED: 0.801}),
        (HPE, {RATIO: 1.0, RECORD: _day("2015-10-21"), DISTRIBUTION: _day("2015-11-01"),
               DISTRIBUTED: 1.0}),
        (PROMUS, {RATIO: 0.5, RECORD: _day("1995-06-12")}),
    ],
)  # fmt: skip
def test_the_terms_of_three_known_spin_offs(words, expected):
    assert spinoffs.terms(words) == pytest.approx(expected)
    assert spinoffs.is_spin_off(words)


def test_a_form_10_that_isnt_a_spin_off_has_no_terms():
    shell = "We are registering our common stock under Section 12(g). We have no operations."
    assert not spinoffs.is_spin_off(shell) and spinoffs.terms(shell) == {}
    assert not spinoffs.is_spin_off("The spin-off of our hopes.")  # no distribution
    assert not spinoffs.is_spin_off("The distribution of our products.")  # no spin-off
    assert spinoffs.is_spin_off("The SPIN-OFF DISTRIBUTION of shares.")  # case-insensitive


@pytest.mark.parametrize(
    ("words", "number"),
    [("", 1.0), ("one", 1.0), ("two", 2.0), ("0.25", 0.25), ("3", 3.0), ("one-third (1/3) of one",
     1 / 3), ("one-half of one", 0.5), ("two-thirds of one", 2 / 3), ("a", 1.0), ("many", None),
     ("one-dozen", None), ("one (1/0) of one", None)],
)  # fmt: skip
def test_a_count_of_shares_as_a_filing_writes_it(words, number):
    assert spinoffs._number(words) == (pytest.approx(number) if number else None)


@pytest.mark.parametrize(
    ("words", "field", "day"),
    [
        ("set February 3, 2020 (the “record date”) for it", RECORD, "2020-02-03"),
        ("The record date for the distribution is March 9, 2021.", RECORD, "2021-03-09"),
        ("The record date will be on April 1, 2019.", RECORD, "2019-04-01"),
        ("The distribution date is on or about May 2, 2018.", DISTRIBUTION, "2018-05-02"),
        ("The distribution will be made on June 30, 2017.", DISTRIBUTION, "2017-06-30"),
        ("The distribution of our common stock is expected to take place on or about July 1,"
         " 2016.", DISTRIBUTION, "2016-07-01"),
    ],
)  # fmt: skip
def test_each_way_a_filing_states_a_date(words, field, day):
    assert spinoffs.terms(words)[field] == _day(day)


def test_the_first_date_stated_wins_whichever_pattern_finds_it():
    words = ("The distribution date will be March 2, 2020. Later on or about April 9, 2020,"
             " the distribution date, as amended.")  # fmt: skip
    assert spinoffs.terms(words)[DISTRIBUTION] == _day("2020-03-02")


def test_a_ratio_with_a_count_that_isnt_one_is_left_out():
    assert RATIO not in spinoffs.terms("You will receive many shares of X common stock for each"
                                       " share of Y common stock.")  # fmt: skip
    assert spinoffs.terms("You will receive 3 shares of X common stock for every 2 shares of Y"
                          " common stock.")[RATIO] == 1.5  # fmt: skip


def test_the_quarters_of_the_index():
    assert spinoffs.quarters(date(2024, 11, 20), date(2025, 4, 1)) == [(2024, 4), (2025, 1),
                                                                     (2025, 2)]  # fmt: skip
    assert spinoffs.quarters(date(2025, 3, 31), date(2025, 3, 31)) == [(2025, 1)]


INDEX = """Form Type   Company Name      CIK         Date Filed  File Name
---------------------------------------------------------------------------------
10-12B           Sandisk Corp                                                  2023554     2024-11-25  edgar/data/2023554/0001193125-24-264578.txt
10-12G/A         A SHELL INC                                                   77          2024-12-02  edgar/data/77/0000000077-24-000001.txt
10-K             Sandisk Corp                                                  2023554     2024-12-30  edgar/data/2023554/0000000000-24-000009.txt
10-12B/A         BAD LINE
"""  # noqa: E501


def test_the_filers_of_a_form_10_in_a_quarter():
    assert spinoffs.filers(INDEX) == {2023554, 77}


def _page(*rows):
    return {"form": [r[0] for r in rows], "acceptanceDateTime": [r[1] for r in rows],
            "accessionNumber": [r[2] for r in rows],
            "primaryDocument": ["d.htm"] * len(rows)}  # fmt: skip


SANDISK_PAGE = _page(("8-K", "2025-02-03T21:26:53.000Z", "0001193125-25-019298"),
                     ("10-12B/A", "2025-01-27T21:02:52.000Z", "0001193125-25-013282"),
                     ("10-12B", "2024-11-23T02:25:04.000Z", "0001193125-24-264578"))  # fmt: skip
OLD_PAGE = _page(("10-12G", "2024-11-23T02:25:04.000Z", "0000000077-24-000001"))


class FakeSec:
    """The SEC's files for two filers: Sandisk, and a shell whose older page holds its Form 10."""

    def __init__(self, *, efts_fails: bool = False):
        self.asked = []
        self.efts_fails = efts_fails
        early = SANDISK.replace("February 12, 2025", "[•]")  # a blank date
        exhibits = {"0001193125-24-264578": early, "0001193125-25-013282": SANDISK}
        self.files = {"/full-index/2024/QTR4/form.gz": gzip.compress(INDEX.encode()),
                      "/full-index/2025/QTR1/form.gz": INDEX.splitlines()[2].replace(
                          "10-12B  ", "10-12B/A").encode(),
                      "/cik-lookup-data.txt": "",
                      "/company_tickers.json": "{}",
                      "/CIK0002023554.json": json.dumps({"filings": {"recent": SANDISK_PAGE}}),
                      "/CIK0000000077.json": json.dumps({"filings": {"recent": _page(), "files":
                                                         [{"name": "CIK0000000077-1.json"}]}}),
                      "/CIK0000000077-1.json": json.dumps(OLD_PAGE)}  # fmt: skip
        for accession, words in exhibits.items():
            folder = f"/2023554/{accession.replace('-', '')}"
            listing = {"directory": {"item": [{"name": "d.htm"}, {"name": "dex991.htm"}]}}
            self.files[f"{folder}/index.json"] = json.dumps(listing)
            self.files[f"{folder}/dex991.htm"] = f"<p>{words}</p>"
        self.files["/77/000000007724000001/index.json"] = json.dumps({"directory": {"item": []}})
        self.files["/77/000000007724000001/0000000077-24-000001.txt"] = "<p>A shell.</p>"

    def __call__(self, url):
        assert len(self.asked) < 50
        self.asked.append(url)
        if url.startswith(spinoffs.EFTS_URL):
            if self.efts_fails:
                raise urllib.error.HTTPError(url, 503, "Unavailable", {}, None)
            hits = [{"_source": {"ciks": ["0002023554"]}}, {"_source": {"ciks": ["0000000077"]}}]
            return json.dumps({"hits": {"total": {"value": 2}, "hits": hits}}).encode()
        found = [v for k, v in self.files.items() if url.endswith(k)]
        assert len(found) == 1, url
        return found[0] if isinstance(found[0], bytes) else found[0].encode()


def test_the_bars_are_each_spin_off_filing_with_what_it_stated_then():
    sec = FakeSec()
    bars = spinoffs.bars(sec, date(2024, 11, 1), date(2025, 1, 31))
    assert [b.time for b in bars] == ["2024-11-23T02:25:04+00:00", "2025-01-27T21:02:52+00:00"]
    first, last = (b.values for b in bars)
    assert first[SPINCO] == 2023554 and first[REGISTRATION] == 1 and AMENDMENT not in first
    assert RECORD not in first and first[RATIO] == pytest.approx(1 / 3)  # a blank date
    assert last[AMENDMENT] == 1 and REGISTRATION not in last
    assert last[RECORD] == _day("2025-02-12") and last[DISTRIBUTION] == _day("2025-02-21")
    assert any(u.endswith("CIK0000000077-1.json") for u in sec.asked)  # its older page
    assert any(u.endswith("0000000077-24-000001.txt") for u in sec.asked)  # no EX-99.1
    assert sec.asked[0].startswith(spinoffs.EFTS_URL)


def test_a_later_pull_keeps_only_its_filings_but_still_counts_the_first():
    bars = spinoffs.bars(FakeSec(), date(2025, 1, 27), date(2025, 1, 31))
    assert [b.time for b in bars] == ["2025-01-27T21:02:52+00:00"]
    assert bars[0].values[AMENDMENT] == 1


def test_two_filings_at_the_same_time_are_both_kept():
    sec = FakeSec()
    same = _page(("10-12G", "2024-11-23T02:25:04.000Z", "0000000077-24-000001"))
    sec.files["/CIK0000000077.json"] = json.dumps({"filings": {"recent": same}})
    sec.files["/77/000000007724000001/0000000077-24-000001.txt"] = f"<p>{HPE}</p>"
    bars = spinoffs.bars(sec, date(2024, 11, 1), date(2024, 12, 31))
    assert [b.time for b in bars][:2] == ["2024-11-23T02:25:04+00:00",
                                          "2024-11-23T02:25:04.000001+00:00"]  # fmt: skip
    assert [b.values[SPINCO] for b in bars][:2] == [77, 2023554]


def test_a_day_that_the_calendar_lacks_counts_as_not_stated():
    words = "The record date is February 30, 2025. The distribution date is March 3, 2025."
    assert spinoffs.terms(words) == {DISTRIBUTION: _day("2025-03-03")}


@pytest.mark.parametrize(
    "error", [ValueError("bad text"), OverflowError("too large"), float("inf")]
)
def test_one_filers_bad_text_skips_only_that_filer(monkeypatch, capsys, error):
    real = spinoffs.add_spinco_events

    def add(cik, name, docs, start, get, lookup, cache, events, fields):
        if cik == 77:
            real(cik, name, docs, start, get, lookup, cache, events, fields)
            assert events
            if isinstance(error, Exception):
                raise error
            next(iter(events.values()))[RATIO] = error
            return
        real(cik, name, docs, start, get, lookup, cache, events, fields)

    sec = FakeSec()
    sec.files["/77/000000007724000001/0000000077-24-000001.txt"] = f"<p>{HPE}</p>"
    monkeypatch.setattr(spinoffs, "add_spinco_events", add)
    bars = spinoffs.bars(sec, date(2024, 11, 1), date(2025, 1, 31))
    assert [b.values[SPINCO] for b in bars] == [2023554, 2023554]
    reason = error if isinstance(error, Exception) else "a value is not finite"
    assert f"spin-offs: skipped the filer 77 ({reason})\n" in capsys.readouterr().err


def test_the_text_drops_markup_and_entities():
    # A non-breaking space is a space.
    assert spinoffs.text(b"<p>A&nbsp;&amp;\n <b>B</b></p>") == " A & B "


def test_the_paced_reader_waits_before_each_request(monkeypatch):
    waits = []
    monkeypatch.setattr(spinoffs.time, "sleep", waits.append)
    read = spinoffs.paced(lambda url: url.encode(), 0.5)
    assert read("u") == b"u" and waits == [0.5]
    assert spinoffs.GAP >= 0.1  # under the SEC's 10 requests a second


def test_sec_edgar_reads_the_spin_offs_from_the_quarter_of_the_last_bar(monkeypatch):
    seen = {}

    def bars(get, start, end):
        seen.update(get=get, start=start, end=end)
        return []

    monkeypatch.setattr(spinoffs, "bars", bars)
    before = datetime.now(UTC).date()
    assert fetchers.sec_edgar("spin-offs", "daily", "2025-01-08T00:00:00+00:00") == []
    assert seen["start"] == date(2025, 1, 1)
    assert before <= seen["end"] <= datetime.now(UTC).date()
    fetchers.sec_edgar("spin-offs", "daily", None)
    assert seen["start"] == spinoffs.FIRST == date(1993, 1, 1)


def test_sec_edgar_reads_the_spin_offs_to_today_in_utc(monkeypatch):
    seen = {}

    class Clock(datetime):
        """A clock at 02:00 UTC, when the date west of UTC is still the day before."""

        @classmethod
        def now(cls, tz=None):
            utc = datetime(2025, 1, 8, 2, tzinfo=UTC)
            return utc.astimezone(tz) if tz else datetime(2025, 1, 7, 21)

    monkeypatch.setattr(spinoffs, "bars", lambda get, start, end: seen.update(end=end) or [])
    monkeypatch.setattr(fetchers, "datetime", Clock)
    fetchers.sec_edgar("spin-offs", "daily", None)
    assert seen["end"] == date(2025, 1, 8)


def test_the_paced_reader_asks_the_sec_with_the_contact(monkeypatch):
    asked = []

    def urlopen(request, timeout):
        asked.append(request)
        return io.BytesIO(b"x")

    monkeypatch.setattr(fetchers.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(spinoffs.time, "sleep", lambda s: None)
    monkeypatch.setenv("SEC_USER_AGENT", "A client contact@example.org")
    seen = {}

    def bars(get, start, end):
        seen.update(b=get("https://www.sec.gov/u"))
        return []

    monkeypatch.setattr(spinoffs, "bars", bars)
    fetchers.sec_edgar("spin-offs", "daily", None)
    assert seen["b"] == b"x"
    assert asked[0].get_header("User-agent") == "A client contact@example.org"


def test_filings_and_bars_skip_missing_timestamps_and_unreachable_ciks():
    import urllib.error

    page = _page(("10-12B", "", "0000000001-94-000001"),
                 ("10-12B", "2024-11-23T02:25:04.000Z", "0001193125-24-264578"))  # fmt: skip
    assert len(spinoffs.filings([page])) == 1
    sec = FakeSec()

    def flaky(url):
        if "CIK0000000077" in url:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return sec(url)

    bars = spinoffs.bars(flaky, date(2024, 11, 1), date(2024, 12, 31))
    assert len(bars) == 2 and all(b.values[SPINCO] == 2023554 for b in bars)

    # A second Form 10 without /A is still marked as an amendment.
    two = _page(("10-12B", "2024-11-23T02:25:04.000Z", "0001193125-24-264578"),
                ("10-12B", "2025-01-27T21:02:52.000Z", "0001193125-25-013282"))  # fmt: skip
    sec.files["/CIK0002023554.json"] = json.dumps({"filings": {"recent": two}})
    marked = spinoffs.bars(sec, date(2024, 11, 1), date(2025, 1, 31))
    assert REGISTRATION in marked[0].values and AMENDMENT in marked[1].values


def test_a_filer_whose_first_filing_in_edgar_is_an_amendment_has_no_registration():
    sec = FakeSec()
    only = _page(("10-12G/A", "2024-12-02T15:00:00.000Z", "0000000077-24-000001"))
    sec.files["/CIK0000000077.json"] = json.dumps({"filings": {"recent": only}})
    sec.files["/77/000000007724000001/0000000077-24-000001.txt"] = f"<p>{HPE}</p>"
    bars = spinoffs.bars(sec, date(2024, 11, 1), date(2024, 12, 31))
    shell = next(b.values for b in bars if b.values[SPINCO] == 77)
    assert shell[AMENDMENT] == 1 and REGISTRATION not in shell


def test_efts_discovery_paginates_splits_capped_windows_and_falls_back_to_form_gz(monkeypatch):
    seen_params = []

    def paged_get(url):
        assert len(seen_params) < 10
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        seen_params.append({k: v[0] for k, v in qs.items()})
        q, offset = qs["q"][0], int(qs["from"][0])
        if q == spinoffs.EFTS_QUERIES[0]:
            pages = {
                0: {"total": {"value": 2}, "hits": [{"_source": {"ciks": ["0000000101"]}}]},
                1: {"total": {"value": 2}, "hits": [{"_source": {"ciks": ["0000000102"]}}]},
            }
            return json.dumps({"hits": pages[offset]}).encode()
        return json.dumps({"hits": {"total": {"value": 1}, "hits": []}}).encode()

    got = spinoffs.efts_filers(paged_get, date(2024, 1, 1), date(2024, 1, 31))
    assert got == {101, 102}
    assert seen_params[0] == {
        "q": spinoffs.EFTS_QUERIES[0],
        "forms": "10-12B,10-12G",
        "dateRange": "custom",
        "startdt": "2024-01-01",
        "enddt": "2024-01-31",
        "from": "0",
    }
    assert seen_params[1]["from"] == "1"

    # When total > EFTS_CAP and start < end, split into [start, mid] and [mid + 1d, end].
    monkeypatch.setattr(spinoffs, "EFTS_CAP", 2)
    windows = []

    def capped_get(url):
        assert len(windows) < 10
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        span = (qs["startdt"][0], qs["enddt"][0])
        windows.append(span)
        if span == ("2024-01-01", "2024-01-03"):
            return json.dumps({"hits": {"total": {"value": 3}, "hits": []}}).encode()
        if span == ("2024-01-01", "2024-01-02"):
            return json.dumps(
                {"hits": {"total": {"value": 2}, "hits": [{"_source": {"ciks": ["10"]}}] * 2}}
            ).encode()
        return json.dumps(
            {"hits": {"total": {"value": 3}, "hits": [{"_source": {"ciks": ["20"]}}] * 3}}
        ).encode()

    assert spinoffs._efts_window(capped_get, "q", date(2024, 1, 1), date(2024, 1, 3)) == {10, 20}
    assert windows == [
        ("2024-01-01", "2024-01-03"),
        ("2024-01-01", "2024-01-02"),
        ("2024-01-03", "2024-01-03"),
    ]

    # When EFTS fails, bars() falls back to gzipped form.gz quarterly indexes.
    monkeypatch.setattr(spinoffs.time, "sleep", lambda _s: None)
    sec = FakeSec(efts_fails=True)
    assert spinoffs.index_filers(sec, date(2024, 11, 1), date(2024, 12, 31)) == {2023554, 77}
    bars = spinoffs.bars(sec, date(2024, 11, 1), date(2025, 1, 31))
    assert len(bars) == 2
    assert "https://www.sec.gov/Archives/edgar/full-index/2024/QTR4/form.gz" in sec.asked
    assert "https://www.sec.gov/Archives/edgar/full-index/2025/QTR1/form.gz" in sec.asked


def test_efts_retries_5xx_and_timeouts_with_growing_pause_but_never_4xx(monkeypatch):
    waits: list[float] = []
    monkeypatch.setattr(spinoffs.time, "sleep", waits.append)

    # Three transient errors (500, 503, TimeoutError) then success keeps the search result.
    attempts = 0

    def flaky_ok(url):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise urllib.error.HTTPError(url, 500, "Server Error", {}, None)
        if attempts == 2:
            raise urllib.error.URLError("temporary dns")
        if attempts == 3:
            raise TimeoutError("timed out")
        return json.dumps(
            {"hits": {"total": {"value": 1}, "hits": [{"_source": {"ciks": ["42"]}}]}}
        ).encode()

    assert spinoffs._efts_window(flaky_ok, "q", date(2024, 1, 1), date(2024, 1, 31)) == {42}
    assert waits == [0.5, 1.0, 2.0]

    # A 4xx error (including 499) is never retried.
    waits.clear()
    for code in (400, 499):
        calls = 0

        def fail_4xx(url, *, status=code):
            nonlocal calls
            calls += 1
            raise urllib.error.HTTPError(url, status, "Bad Request", {}, None)

        with pytest.raises(urllib.error.HTTPError):
            spinoffs._efts_get(fail_4xx, spinoffs.EFTS_URL)
        assert calls == 1 and waits == []

    # Backoff never drops below GAP, and persistent TimeoutError stops after EFTS_RETRIES.
    monkeypatch.setattr(spinoffs, "EFTS_BACKOFF", 0.01)
    timeout_calls = 0

    def always_timeout(_url):
        nonlocal timeout_calls
        timeout_calls += 1
        raise TimeoutError("stuck")

    with pytest.raises(TimeoutError):
        spinoffs._efts_get(always_timeout, spinoffs.EFTS_URL)
    assert timeout_calls == spinoffs.EFTS_RETRIES + 1
    assert waits == [spinoffs.GAP, spinoffs.GAP, spinoffs.GAP]


def test_discover_falls_back_only_for_failed_window_uses_pre_2001_indexes_and_logs(
    monkeypatch, capsys
):
    monkeypatch.setattr(spinoffs.time, "sleep", lambda _s: None)
    asked: list[str] = []

    def mixed(url):
        asked.append(url)
        if url.startswith(spinoffs.EFTS_URL):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            if qs["startdt"][0].startswith("2024"):
                raise urllib.error.HTTPError(url, 500, "Boom", {}, None)
            hits = [{"_source": {"ciks": ["2025001"]}}]
            return json.dumps({"hits": {"total": {"value": 1}, "hits": hits}}).encode()
        if "/2024/QTR4/" in url:
            return gzip.compress(INDEX.encode())
        if "/2000/QTR4/" in url:
            return b"10-12B           OLD SPIN  999  2000-11-01  edgar/data/999/0.txt\n"
        raise AssertionError(f"unexpected URL: {url}")

    # 2024 fails after retries and falls back to 2024 Q4 only; 2025 stays on EFTS.
    got = spinoffs.discover(mixed, date(2024, 11, 1), date(2025, 1, 31))
    assert got == {2023554, 77, 2025001}
    assert any("/2024/QTR4/form.gz" in u for u in asked)
    assert not any("/2025/QTR1/form.gz" in u for u in asked)
    err = capsys.readouterr().err
    assert "EFTS failed for 2024-11-01..2024-12-31" in err
    assert "falling back to quarterly indexes" in err
    assert "discovery used search (1 candidates) and indexes (2 candidates) (3 total)" in err

    # Pure post-2001 success logs search only; pure pre-2001 logs indexes only.
    asked.clear()
    assert spinoffs.discover(mixed, spinoffs.EFTS_FIRST, spinoffs.EFTS_FIRST) == {2025001}
    got_search = spinoffs.discover(mixed, date(2025, 1, 1), date(2025, 1, 31))
    assert got_search == {2025001}
    assert "discovery used search (1 candidates) (1 total)" in capsys.readouterr().err

    got_pre = spinoffs.discover(mixed, date(2000, 10, 1), date(2000, 12, 31))
    assert got_pre == {999}
    assert not any(u.startswith(spinoffs.EFTS_URL) for u in asked if "2000" in u)
    assert "discovery used indexes (1 candidates) (1 total)" in capsys.readouterr().err

    # Range crossing EFTS_FIRST (2001-01-01) uses indexes for pre-2001 and EFTS for 2001+.
    asked.clear()
    got_cross = spinoffs.discover(mixed, date(2000, 11, 1), date(2001, 2, 1))
    assert got_cross == {999, 2025001}
    assert any("/2000/QTR4/form.gz" in u for u in asked)
    assert not any("/2001/QTR1/form.gz" in u for u in asked)
    efts_starts = [
        urllib.parse.parse_qs(urllib.parse.urlparse(u).query)["startdt"][0]
        for u in asked
        if u.startswith(spinoffs.EFTS_URL)
    ]
    assert efts_starts == ["2001-01-01", "2001-01-01"]

    # Multiple index windows (pre-2001 plus a failing post-2001 window) union their CIKs.
    asked.clear()
    got_both = spinoffs.discover(
        lambda u: (
            b"10-12B           TWO  888  2024-11-01  edgar/data/888/0.txt\n"
            if "/2024/QTR4/" in u
            else (
                b"10-12B           ONE  777  2023-11-01  edgar/data/777/0.txt\n"
                if "/2023/QTR4/" in u
                else (
                    (_ for _ in ()).throw(urllib.error.HTTPError(u, 500, "Err", {}, None))
                    if u.startswith(spinoffs.EFTS_URL)
                    else b""
                )
            )
        ),
        date(2023, 11, 1),
        date(2024, 12, 31),
    )
    assert got_both == {777, 888}


def test_text_strips_uuencode_caps_document_bytes_and_runs_in_linear_time(monkeypatch):
    # Embedded uuencoded binary attachments are cut at the first block before stripping.
    sgml = b"<p>Spin-off summary.</p>\nbegin 644 a.gif\nGARBAGE\nend\nbegin 644 b.gif\nM<tag\nend\n"
    assert spinoffs.text(sgml) == " Spin-off summary. "
    assert spinoffs.text(b"<p>abcdef</p>", max_bytes=6) == " abc"

    # Unclosed '<' characters never trigger quadratic backtracking.
    t0 = time.thread_time()
    cleaned = spinoffs.text(b"<" * 50_000 + b"<p>done</p>")
    assert cleaned.endswith(" done ") and time.thread_time() - t0 < 0.5

    # document() enforces MAX_DOC_BYTES, and the default covers large EX-99.1 filings.
    assert spinoffs.MAX_DOC_BYTES == 10 * 1024 * 1024
    sec = FakeSec()
    monkeypatch.setattr(spinoffs, "MAX_DOC_BYTES", 20)
    short = spinoffs.document(2023554, "0001193125-25-013282", sec)
    assert short == " The spin-off will"


def test_bars_include_incentive_share_and_pro_forma_debt_at_each_filings_acceptance_time():
    from tests.test_spinoff_sections import SANDISK_FINAL, SANDISK_INITIAL

    sec = FakeSec()
    sec.files["/2023554/000119312524264578/dex991.htm"] = (
        f"<p>{SANDISK.replace('February 12, 2025', '[•]')} {SANDISK_INITIAL}</p>"
    )
    sec.files["/2023554/000119312525013282/dex991.htm"] = f"<p>{SANDISK} {SANDISK_FINAL}</p>"
    bars = spinoffs.bars(sec, date(2024, 11, 1), date(2025, 1, 31))
    first, last = (b.values for b in bars)
    assert INCENTIVE_SHARE not in first
    assert first[PRO_FORMA_DEBT] == pytest.approx(1_963_000_000.0)
    assert first[DEBT_TO_EQUITY] == pytest.approx(1963.0 / 11085.0)
    assert first[DEBT_TO_ASSETS] == pytest.approx(1963.0 / 14832.0)
    assert last[INCENTIVE_SHARE] == pytest.approx(0.12)
    assert last[PRO_FORMA_DEBT] == pytest.approx(1_943_000_000.0)
    assert last[DEBT_TO_EQUITY] == pytest.approx(1943.0 / 11444.0)
    assert last[DEBT_TO_ASSETS] == pytest.approx(1943.0 / 15171.0)
