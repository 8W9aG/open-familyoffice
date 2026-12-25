"""Polymarket's markets as a price history from the data API (#1656, #3183).

The Gamma and resolution responses are cut from ones the APIs returned on 2026-12-04 for the
2024 presidential market. The price history has the shape that the data API's
``/v2/prices-history`` returned on 2026-12-16. An answer holds the points of each step, then
one point at ``end`` with ``resolution_seconds`` 0. It has a cursor when more pages follow.
"""

import json
import urllib.parse
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.prediction_series import Listed, membership
from open_familyoffice.data.markets import fetchers, kalshi, polymarket, web
from open_familyoffice.data.markets import polymarket_prices as prices
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

CONDITION = "0xdd22472e552920b8438158ea7238bfadfa4f736aa4cee91a6b86c39ead110917"
YES, NO = "2174263314346390629", "4833104333661288389"
GAMMA = {"conditionId": CONDITION, "startDate": "2024-01-04T22:58:00Z",
         "endDate": "2024-11-05T12:00:00Z", "closedTime": "2024-11-06 15:17:41+00",
         "clobTokenIds": json.dumps([YES, NO]),
         "description": "This market will resolve to Yes if Donald J. Trump wins."}  # fmt: skip
UMA = {"condition_id": CONDITION, "status": "resolved", "was_disputed": False,
       "price": "1000000000000000000", "last_update_timestamp": "1730902492"}  # fmt: skip
NOW = datetime(2026, 12, 4, tzinfo=UTC)


def _when(text):
    return datetime.fromisoformat(text)


def _query(url):
    return {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).items()}


def _history(q, history, limit):
    """The data API's answer to the query ``q``: one page of ``limit`` points at most."""
    start, stop, step = int(q["start"]), int(q["end"]), int(q["bucket_seconds"])
    found = [{"timestamp": t, "price": p, "resolution_seconds": step}
             for t, p in sorted((history or {}).items()) if start <= t < stop]  # fmt: skip
    found.append({"timestamp": stop, "price": 0.0, "resolution_seconds": 0})  # the "as of" end
    offset = int(q.get("cursor", 0))
    more = offset + limit < len(found)
    return {"data": found[offset:offset + limit],
            "pagination": {"limit": limit, "offset": offset, "has_more": more,
                           "next_cursor": str(offset + limit) if more else None}}  # fmt: skip


def _reader(history=None, gamma=(GAMMA,), events=None, limit=10000):
    """A fake of the three APIs. ``history`` gives each point's price by its time."""
    asked = []

    def read(url):
        asked.append(url)
        if url.startswith(prices.HISTORY_URL):
            return _history(_query(url), history, limit)
        if url.startswith(polymarket.EVENTS_URL):
            closed = _query(url)["closed"] == "true"
            return {"events": events if closed and events else []}
        if url.startswith(polymarket.GAMMA_URL):
            return list(gamma) if "closed=true" in url else []
        if "/resolutions" in url:
            return {"data": [UMA]}
        raise AssertionError(url)

    return read, asked


def test_the_token_is_the_first_outcome():
    assert prices.token(GAMMA) == YES
    assert prices.token(GAMMA | {"clobTokenIds": None}) is None
    assert prices.token(GAMMA | {"clobTokenIds": "[]"}) is None
    assert prices.token(None) is None


def test_the_end_is_the_close_or_now():
    closed = datetime(2024, 11, 6, 15, 17, 41, tzinfo=UTC)
    assert prices.end(GAMMA, NOW) == closed
    assert prices.end(GAMMA, closed - timedelta(days=1)) == closed - timedelta(days=1)
    assert prices.end(GAMMA | {"closedTime": None}, NOW) == NOW
    assert prices.end(None, NOW) == NOW


def test_points_are_read_one_span_at_a_time_and_each_time_once():
    start = _when("2024-07-01T00:00:00+00:00")
    first = int(start.timestamp())
    seam = first + prices.SPAN  # the end of one span and the start of the next
    history = {first: 0.6, seam: 0.61, seam + 3600: 0.62}
    read, asked = _reader(history)
    stop = start + timedelta(days=prices.SPAN_DAYS + 3)
    got = prices.points(YES, start, stop, 3600, read)
    assert got == [{"t": first, "p": 0.6}, {"t": seam, "p": 0.61}, {"t": seam + 3600, "p": 0.62}]
    spans = [_query(url) for url in asked]
    assert [(int(q["start"]), int(q["end"])) for q in spans] == [
        (first, seam), (seam, int(stop.timestamp()))]  # fmt: skip
    assert spans[0]["token_id"] == YES and spans[0]["bucket_seconds"] == "3600"
    asked.clear()
    assert prices.points(YES, stop, stop, 3600, read) == []  # no span to read
    assert asked == []
    assert prices.SPAN == 14 * 86400


def test_the_point_at_the_end_of_each_answer_is_left_out():
    """The data API ends each answer with the price "as of" ``end``, which can be 0.0."""
    start = _when("2024-07-01T00:00:00+00:00")
    first = int(start.timestamp())
    read, _ = _reader({first: 0.6})
    stop = start + timedelta(hours=5)
    assert prices.points(YES, start, stop, 3600, read) == [{"t": first, "p": 0.6}]
    answer = read(prices.HISTORY_URL + f"?start={first}&end={int(stop.timestamp())}"
                  "&bucket_seconds=3600")  # fmt: skip
    assert answer["data"][-1]["resolution_seconds"] == 0  # the fake gives it


def test_each_page_of_an_answer_is_read_with_the_same_query():
    start = _when("2024-07-01T00:00:00+00:00")
    first = int(start.timestamp())
    history = {first + 3600 * i: 0.5 + i / 100 for i in range(5)}
    read, asked = _reader(history, limit=2)
    got = prices.points(YES, start, start + timedelta(hours=5), 3600, read)
    assert got == [{"t": t, "p": p} for t, p in history.items()]
    pages = [_query(url) for url in asked]
    assert [q.get("cursor") for q in pages] == [None, "2", "4"]
    assert {(q["token_id"], q["start"], q["end"], q["bucket_seconds"]) for q in pages} == {
        (YES, str(first), str(first + 5 * 3600), "3600")}  # fmt: skip


def test_a_page_with_no_cursor_is_the_last():
    calls = []

    def read(url):
        calls.append(url)
        return {"data": [], "pagination": {"has_more": True, "next_cursor": None}}

    assert prices.page(YES, 0, 3600, 3600, read) == []
    assert len(calls) == 1
    calls.clear()
    assert prices.page(YES, 0, 3600, 3600, lambda url: calls.append(url) or {"data": []}) == []
    assert len(calls) == 1


def test_a_price_history_that_never_ends_stops_after_the_most_pages(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 3)
    calls = []

    def read(url):
        calls.append(_query(url).get("cursor"))
        return {"data": [], "pagination": {"has_more": True, "next_cursor": "again"}}

    with pytest.raises(RuntimeError, match=f"Polymarket {YES} price history: no short page in 3"):
        prices.page(YES, 0, 3600, 3600, read)
    assert calls == [None, "again", "again"]


def test_a_read_starts_at_the_start_of_a_step():
    """A start inside a step would change that step's price, so the read starts before it."""
    day = _when("2024-07-01T00:00:00+00:00")
    read, asked = _reader({int(day.timestamp()): 0.6})
    got = prices.points(YES, day + timedelta(hours=5), day + timedelta(days=2), 86400, read)
    assert got == [{"t": int(day.timestamp()), "p": 0.6}]
    assert int(_query(asked[0])["start"]) == int(day.timestamp())
    read, asked = _reader()
    prices.points(YES, day + timedelta(minutes=20), day + timedelta(days=1), 3600, read)
    assert int(_query(asked[0])["start"]) == int(day.timestamp())


def test_bars_are_the_prices_the_rules_and_the_payout():
    found = [{"t": 1730851202, "p": 0.58}, {"t": 1730902492, "p": 0.99}]
    got = prices.bars(GAMMA, UMA, found)
    assert [b.time for b in got] == ["2024-01-04T22:58:00+00:00", "2024-11-06T00:00:02+00:00",
                                     "2024-11-06T14:14:52+00:00",
                                     "2024-11-06T14:14:52.000001+00:00"]  # fmt: skip
    assert got[0].values == {"rules": kalshi.rules_hash(GAMMA["description"])}
    assert got[1].values == {"price": 0.58}
    assert got[2].values == {"price": 0.99}  # the price comes first at a shared time
    assert got[3].values == {"payout": 1.0, "disputed": 0.0}


def test_a_market_is_read_from_its_start_to_its_close_at_the_horizon_s_step():
    opened = int(_when(GAMMA["startDate"]).timestamp())
    read, asked = _reader({opened + 3600: 0.5})
    got = prices.fetch(CONDITION, DAILY, None, read, now=NOW)
    rules = {"rules": kalshi.rules_hash(GAMMA["description"])}
    assert [b.values for b in got] == [rules, {"price": 0.5}, {"payout": 1.0, "disputed": 0.0}]
    spans = [_query(url) for url in asked if url.startswith(prices.HISTORY_URL)]
    assert int(spans[0]["start"]) == opened // 86400 * 86400
    assert spans[0]["bucket_seconds"] == "86400"
    assert {q["token_id"] for q in spans} == {YES}
    assert int(spans[-1]["end"]) == int(prices.end(GAMMA, NOW).timestamp())
    read, asked = _reader()
    prices.fetch(CONDITION, HOURLY, None, read, now=NOW)
    steps = {_query(u)["bucket_seconds"] for u in asked if u.startswith(prices.HISTORY_URL)}
    assert steps == {"3600"}


def test_a_later_pull_reads_from_a_week_before_the_last_bar():
    read, asked = _reader()
    prices.fetch(CONDITION, DAILY, "2024-11-01T00:00:00+00:00", read, now=NOW)
    spans = [_query(url) for url in asked if url.startswith(prices.HISTORY_URL)]
    week = int(_when("2024-10-25T00:00:00+00:00").timestamp())
    assert [int(q["start"]) for q in spans] == [week]


def test_a_market_with_no_token_or_no_start_has_no_prices():
    for market in (GAMMA | {"clobTokenIds": None}, GAMMA | {"startDate": None}):
        read, asked = _reader({1720000000: 0.5}, gamma=(market,))
        got = prices.fetch(CONDITION, DAILY, None, read, now=NOW)
        assert not any(url.startswith(prices.HISTORY_URL) for url in asked)
        assert all("price" not in b.values for b in got) and got
    read, asked = _reader(gamma=())
    assert prices.fetch(CONDITION, DAILY, None, read, now=NOW) == [
        polymarket.bars(None, UMA, [])[0]]  # fmt: skip


def test_the_horizon_must_have_a_step():
    read, asked = _reader()
    with pytest.raises(ValueError, match="no 'weekly' step"):
        prices.fetch(CONDITION, "weekly", None, read)
    assert asked == []


@pytest.mark.parametrize("closes", [None, "2999-01-01 00:00:00+00"])
def test_the_clock_is_the_default_now(closes):
    """A market that is open, or that closes after now, is read to the clock's time in UTC."""
    open_market = GAMMA | {
        "closedTime": closes,
        "startDate": (datetime.now(UTC) - timedelta(days=1)).isoformat(),
    }
    read, asked = _reader(gamma=(open_market,))
    before = int(datetime.now(UTC).timestamp())  # the request gives whole seconds
    prices.fetch(CONDITION, DAILY, None, read)
    stop = int(_query([u for u in asked if u.startswith(prices.HISTORY_URL)][-1])["end"])
    assert before <= stop <= datetime.now(UTC).timestamp()


def test_a_series_records_each_market_s_prices_and_returns_its_membership(tmp_path):
    opened = int(_when(GAMMA["startDate"]).timestamp())
    events = [{"startDate": "2024-01-04T00:00:00Z", "endDate": "2024-11-05T12:00:00Z",
               "markets": [GAMMA, {"conditionId": "0xb", "endDate": None}]}]  # fmt: skip
    read, asked = _reader({opened + 60: 0.5}, events=events)
    got = prices.fetch("tag:us-elections", DAILY, None, read, root=tmp_path, now=NOW)
    second, closes = _when("2024-01-04T00:00:00+00:00"), _when("2024-11-05T12:00:00+00:00")
    assert got == membership([Listed(CONDITION, _when("2024-01-04T22:58:00+00:00"), closes),
                              Listed("0xb", second, closes)])  # fmt: skip
    store = Store(tmp_path)
    kept = store.bars(Source(prices.DATASET, CONDITION))
    assert [list(b.values) for b in kept] == [["rules"], ["price"], ["disputed", "payout"]]
    assert store.bars(Source(polymarket.DATASET, CONDITION)) == []  # apart from the trades
    assert any("tag_slug=us-elections" in url for url in asked)


def test_a_series_reads_each_market_from_its_own_last_bar_at_the_horizon(tmp_path):
    events = [{"startDate": "2024-01-04T00:00:00Z", "endDate": "2024-11-05T12:00:00Z",
               "markets": [GAMMA | {"closedTime": None}]}]  # fmt: skip
    store = Store(tmp_path)
    held = _when("2024-11-01T00:00:00+00:00")
    store.record(
        Source(prices.DATASET, CONDITION),
        prices.bars(None, None, [{"t": int(held.timestamp()), "p": 0.5}]),
        NOW,
        HOURLY,
    )
    read, asked = _reader(events=events)

    def unresolved(url):  # the market has no resolution yet, so the series reads it again
        return {"data": []} if "/resolutions" in url else read(url)

    prices.fetch("tag:us-elections", HOURLY, None, unresolved, root=tmp_path, now=NOW)
    spans = [_query(url) for url in asked if url.startswith(prices.HISTORY_URL)]
    week = int(_when("2024-10-25T00:00:00+00:00").timestamp())
    assert int(spans[0]["start"]) == week and spans[0]["bucket_seconds"] == "3600"
    assert store.bars(Source(prices.DATASET, "tag:us-elections"), HOURLY) == []  # the tick's
    assert store.bars(Source(prices.DATASET, CONDITION), DAILY) == []  # only the hourly file


def test_the_fetcher_is_registered_and_gets_the_root():
    assert fetchers.FETCHERS[prices.DATASET] is prices.fetch
    assert prices.DATASET in fetchers.ROOTED
