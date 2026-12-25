"""Treasury auctions as point-in-time events, from Fiscal Data and TreasuryDirect (#1395)."""

import urllib.parse
from datetime import UTC, date, datetime, time

import pytest

from open_familyoffice.data.macro import auctions as a
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 2, 20, tzinfo=UTC)


def _history_row(**over):
    row = {"cusip": "912828AA1", "security_type": "Note", "security_term": "9-Year 10-Month",
           "original_security_term": "10-Year", "announcemt_date": "2026-02-05",
           "auction_date": "2026-02-11", "closing_time_comp": "01:00 PM",
           "offering_amt": "42000000000",
           "reopening": "Yes", "high_yield": "4.250", "high_discnt_rate": "null",
           "high_discnt_margin": "null", "bid_to_cover_ratio": "2.50",
           "indirect_bidder_accepted": "60", "direct_bidder_accepted": "25",
           "primary_dealer_accepted": "15", "inflation_index_security": "No",
           "floating_rate": "No", "cash_management_bill_cmb": "No"}  # fmt: skip
    return row | over


def _recent_row(**over):
    row = {"cusip": "912797XQ5", "securityType": "Bill", "securityTerm": "13-Week",
           "originalSecurityTerm": "26-Week", "announcementDate": "2026-11-26T00:00:00",
           "competitiveAuctionCloseDate": "2026-11-30T00:00:00",
           "competitiveAuctionCloseTime": "11:30 AM", "offeringAmount": "95000000000",
           "reopening": "No", "highYield": "", "highRate": "4.220", "highDiscountMargin": "",
           "bidToCoverRatio": "2.70", "indirectBiddersCompetitiveParAwarded": "50",
           "directBiddersCompetitiveParAwarded": "10", "primaryDealersCompetitiveParAwarded": "40",
           "inflationProtected": "No", "floatingRate": "", "cashManagementBill": "No"}  # fmt: skip
    return row | over


def test_a_term_and_a_kind_make_the_series_key():
    assert a.term("10-Year") == "10y" and a.term("5-Year 2-Month") == "5y2m"
    assert a.term("13-Week") == "13w" and a.term("119-Day") == "119d"
    assert a.term(None) is None and a.term("null") is None
    assert a.kind("Note", True, False, False) == "tips"
    assert a.kind("Note", False, True, False) == "frn"
    assert a.kind("Bill", False, False, True) == "cmb"
    assert a.kind("Bond", False, False, False) == "bond"
    assert a.key("note", "9-Year 10-Month", "10-Year") == "note-10y"  # a reopening: first term
    assert a.key("note", "2-Year", None) == "note-2y"
    assert a.key("bill", "13-Week", "26-Week") == "bill-13w"  # a bill: its term as auctioned
    assert a.key("cmb", "42-Day", "6-Week") == "cmb-42d"
    assert a.key("bill", None, None) is None


def test_a_fiscal_data_row_reads_as_an_auction():
    found = a.from_history(_history_row())
    assert found == a.Auction("912828AA1", "note-10y", date(2026, 2, 5), date(2026, 2, 11),
                              time(13, 0), 42e9, True, 4.25, 2.5, 0.6, 0.25, 0.15)  # fmt: skip
    bill = a.from_history(_history_row(security_type="Bill", security_term="26-Week",
                                       closing_time_comp="null", high_yield="null",
                                       high_discnt_rate="4.1", reopening="No"))  # fmt: skip
    assert (bill.key, bill.close, bill.high, bill.reopening) == ("bill-26w", time(11, 30), 4.1,
                                                                 False)  # fmt: skip
    frn = a.from_history(_history_row(floating_rate="Yes", original_security_term="2-Year",
                                      high_yield="null", high_discnt_margin="0.05"))  # fmt: skip
    assert (frn.key, frn.high) == ("frn-2y", 0.05)
    tips = a.from_history(_history_row(inflation_index_security="Yes"))
    assert tips.key == "tips-10y"
    cmb = a.from_history(_history_row(security_type="Bill", security_term="42-Day",
                                      cash_management_bill_cmb="Yes"))  # fmt: skip
    assert cmb.key == "cmb-42d"
    unawarded = a.from_history(_history_row(indirect_bidder_accepted="null"))
    assert (unawarded.indirect, unawarded.direct, unawarded.dealers) == (None, None, None)
    nothing = a.from_history(_history_row(indirect_bidder_accepted="0", direct_bidder_accepted="0",
                                          primary_dealer_accepted="0"))  # fmt: skip
    assert nothing.indirect is None
    assert a.from_history(_history_row(security_type="Bill", security_term="null")) is None
    assert a.from_history(_history_row(offering_amt="null")) is None


def test_a_treasurydirect_row_reads_as_an_auction():
    found = a.from_recent(_recent_row())
    assert found == a.Auction("912797XQ5", "bill-13w", date(2026, 11, 26), date(2026, 11, 30),
                              time(11, 30), 95e9, False, 4.22, 2.7, 0.5, 0.1, 0.4)  # fmt: skip
    tips = a.from_recent(_recent_row(securityType="Note", inflationProtected="Yes",
                                     securityTerm="10-Year", originalSecurityTerm="10-Year",
                                     highYield="2.9", competitiveAuctionCloseTime=""))  # fmt: skip
    assert (tips.key, tips.high, tips.close) == ("tips-10y", 2.9, time(13, 0))
    frn = a.from_recent(_recent_row(securityType="Note", floatingRate="Yes", highRate="",
                                    originalSecurityTerm="2-Year",
                                    highDiscountMargin="0.05"))  # fmt: skip
    assert (frn.key, frn.high) == ("frn-2y", 0.05)
    late = a.from_recent(_recent_row(competitiveAuctionCloseTime="01:00 PM"))
    assert late.close == time(13, 0)  # the source's close, not a bill's usual 11:30
    cmb = a.from_recent(_recent_row(cashManagementBill="Yes", securityTerm="42-Day"))
    assert cmb.key == "cmb-42d"
    by_date = a.from_recent(_recent_row(competitiveAuctionCloseDate="", auctionDate="2026-12-01"))
    assert by_date.held == date(2026, 12, 1)
    assert a.from_recent(_recent_row(competitiveAuctionCloseDate="", auctionDate=None)) is None
    assert a.from_recent(_recent_row(securityTerm="")) is None
    assert a.from_recent(_recent_row(offeringAmount="")) is None


def test_the_sources_merge_and_one_bar_keeps_the_larger_offering():
    old = a.from_history(_history_row())
    same = a.Auction(old.cusip, old.key, old.announced, old.held, old.close, old.offering,
                     old.reopening, 4.3, 2.6, 0.5, 0.3, 0.2)  # fmt: skip
    twin = a.Auction("912828ZZ9", old.key, old.announced, old.held, old.close, 50e9, False,
                     None, None, None, None, None)  # fmt: skip
    small = a.Auction("912828YY8", old.key, old.announced, old.held, old.close, 10e9, False,
                      None, None, None, None, None)  # fmt: skip
    assert a.merged([old], [same]) == [same]  # TreasuryDirect wins an auction in both
    assert a.merged([old, twin, small], []) == [twin]  # one bar: the largest offering
    later = a.Auction("912828XX7", "note-2y", old.announced, date(2026, 3, 1), old.close, 1e9,
                      False, None, None, None, None, None)  # fmt: skip
    assert a.merged([later, old], []) == [old, later]  # by key, then day


def test_an_auction_is_known_from_its_announcement_and_its_results_at_its_close():
    found = [a.from_history(_history_row()), a.from_recent(_recent_row())]
    close = datetime(2026, 2, 11, 13, tzinfo=ET).astimezone(UTC)
    (event,) = a.bars(found, a.EVENT, "note-10y", NOW)
    assert event.time == close.isoformat()
    assert event.values == {"offering": 42.0, "reopening": 1.0,
                            KNOWN: datetime(2026, 2, 5, 17, tzinfo=ET).timestamp()}  # fmt: skip
    (result,) = a.bars(found, a.RESULT, "note-10y", NOW)
    assert result.values == {"high": 4.25, "bid_to_cover": 2.5, "indirect": 0.6, "direct": 0.25,
                             "dealers": 0.15, KNOWN: close.timestamp()}  # fmt: skip
    assert a.bars(found, a.RESULT, "note-10y", close.replace(year=2025)) == []  # still to come
    same_day = a.from_history(
        _history_row(announcemt_date="2026-02-11", closing_time_comp="11:00 AM")
    )
    (early,) = a.bars([same_day], a.EVENT, "note-10y", NOW)
    assert early.values[KNOWN] == datetime(2026, 2, 11, 11, tzinfo=ET).timestamp()  # not later
    bare = a.from_history(_history_row(high_yield="null", bid_to_cover_ratio="null"))
    assert a.bars([bare], a.RESULT, "note-10y", NOW) == []  # no results
    partial = a.from_history(_history_row(bid_to_cover_ratio="null", indirect_bidder_accepted=""))
    (some,) = a.bars([partial], a.RESULT, "note-10y", NOW)
    assert set(some.values) == {"high", KNOWN}
    assert a.symbols(found) == ["auction.bill-13w", "auction.note-10y", "result.bill-13w",
                                "result.note-10y"]  # fmt: skip


class FakeSources:
    """Fiscal Data in pages of two rows, and TreasuryDirect, counting each request."""

    def __init__(self, rows, recent):
        self.rows, self.recent, self.asked = rows, recent, []

    def __call__(self, url):
        self.asked.append(url)
        parsed = urllib.parse.urlparse(url)
        query = urllib.parse.parse_qs(parsed.query)
        if url.startswith(a.RECENT):
            assert query == {"format": ["json"], "days": [str(a.DAYS)]}
            return self.recent
        assert url.startswith(a.HISTORY) and query["sort"] == ["auction_date"]
        number = int(query["page[number]"][0])
        size = int(query["page[size]"][0])
        page = self.rows[(number - 1) * size : number * size]
        return {"data": page, "meta": {"total-count": len(self.rows)}}


def test_the_history_is_read_in_pages_and_merged_with_the_recent_once_an_hour(monkeypatch):
    monkeypatch.setattr(a, "PAGE", 2)
    rows = [_history_row(cusip=f"C{i}", auction_date=f"2026-02-1{i}") for i in range(3)]
    rows.append(_history_row(security_term="null", security_type="Bill"))  # skipped: no term
    fake = FakeSources(rows, [_recent_row(), _recent_row(securityTerm="")])
    a._CACHE.clear()
    found = a.load(fake, NOW)
    assert [x.cusip for x in found] == ["912797XQ5", "C0", "C1", "C2"]
    assert len(fake.asked) == 4  # two full pages, an empty one, and TreasuryDirect
    assert a.load(fake, NOW.replace(minute=59)) is found and len(fake.asked) == 4  # same hour
    a.load(fake, NOW.replace(hour=21))
    assert len(fake.asked) == 8 and len(a._CACHE) == 1  # a new hour reads again, and forgets
    a._CACHE.clear()


def test_a_history_with_no_short_page_is_refused(monkeypatch):
    monkeypatch.setattr(a, "PAGE", 1)
    monkeypatch.setattr(a.web, "MAX_PAGES", 2)
    with pytest.raises(ValueError, match="Fiscal Data's auctions"):
        a.history(FakeSources([_history_row()] * 5, []))


def test_fetch_asks_with_the_project_s_agent(monkeypatch):
    seen = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def urlopen(req, timeout):
        seen.append((req.full_url, req.get_header("User-agent"), timeout))
        return Response()

    monkeypatch.setattr(a.urllib.request, "urlopen", urlopen)
    read = []
    monkeypatch.setattr(a.web, "read", lambda r, what: read.append((r, what)) or b'{"ok": 1}')
    assert a.fetch("https://example.test/x") == {"ok": 1}
    assert isinstance(read[0][0], Response) and read[0][1] == "treasury auctions"
    assert seen == [("https://example.test/x", web.AGENT, 120)]


def test_the_macro_calendar_reads_an_auction_series(monkeypatch):
    from open_familyoffice.data.markets import fetchers

    found, asked = [a.from_history(_history_row())], []
    monkeypatch.setattr(a, "load", lambda get, now: asked.append(now) or found)
    before = datetime.now(UTC)
    assert len(fetchers.macro_calendar("auction.note-10y", "daily", None)) == 1
    assert len(fetchers.macro_calendar("result.note-10y", "daily", None)) == 1
    assert fetchers.macro_calendar("auction.bond-99y", "daily", None) == []
    after = datetime.now(UTC)  # each call gets the pull's own time, in UTC
    assert all(n.tzinfo is UTC and before <= n <= after for n in asked)


def test_the_history_says_how_far_it_is(monkeypatch):
    made = []

    class Seen(a.Progress):
        def __init__(self, what, total):
            made.append((what, total))
            super().__init__(what, total)

    monkeypatch.setattr(a, "Progress", Seen)
    a.history(FakeSources([_history_row()], []))
    assert made == [("Fiscal Data auction rows read", 1)]
