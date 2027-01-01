"""Kalshi's and Polymarket's markets, trades and resolutions, as known at each time (#686).

The responses are cut from ones the two APIs returned on 2026-11-30.
"""

import gzip
import io
import json
import urllib.error
from datetime import UTC, datetime

import pytest

from open_familyoffice.data.markets import fetchers, kalshi, polymarket, web


def _error(code):
    return urllib.error.HTTPError("https://x", code, "no", None, None)  # type: ignore[arg-type]


# Kalshi

TICKER = "KXMVECROSSCATEGORY-S2026865BD8D13C8-5A8FF4D262A"
MARKET = {"ticker": TICKER, "open_time": "2026-09-30T23:47:16Z", "status": "finalized",
          "close_time": "2026-09-30T23:52:54Z", "result": "no",
          "settlement_ts": "2026-09-30T23:53:06.45679Z", "settlement_value_dollars": "0.0000",
          "rules_primary": "If the parlay wins, the market resolves to Yes.",
          "rules_secondary": ""}  # fmt: skip
TRADE = {"count_fp": "359.71", "created_time": "2026-09-30T23:47:52.900247Z",
         "taker_outcome_side": "yes", "ticker": TICKER, "trade_id": "07232669",
         "yes_price_dollars": "0.0260"}  # fmt: skip


def _kalshi(live_market=None, pages=None):
    asked = []

    def read(url):
        asked.append(url)
        if "/markets/" in url and "/trades" not in url and "candlesticks" not in url:
            historical = "/historical/" in url
            if historical or live_market is None:
                if historical and live_market is None:
                    return {"market": MARKET}
                raise _error(404)
            return {"market": live_market}
        key = "historical" if "/historical/" in url else "live"
        return (pages or {}).get(key, [{"trades": [], "cursor": ""}]).pop(0)

    return read, asked


def test_a_market_is_read_live_first_then_from_the_historical_tier():
    read, asked = _kalshi()
    assert kalshi.market(TICKER, read) == MARKET
    assert asked == [f"{kalshi.URL}/markets/{TICKER}", f"{kalshi.URL}/historical/markets/{TICKER}"]
    live = MARKET | {"status": "active"}
    assert kalshi.market(TICKER, _kalshi(live_market=live)[0]) == live

    def nowhere(url):
        raise _error(404)

    assert kalshi.market(TICKER, nowhere) is None

    def down(url):
        raise _error(503)

    with pytest.raises(urllib.error.HTTPError):
        kalshi.market(TICKER, down)


def test_trades_page_both_tiers_and_count_a_trade_once():
    second = TRADE | {"trade_id": "b", "created_time": "2026-09-30T23:48:00Z"}
    pages = {"historical": [{"trades": [TRADE], "cursor": "c1"},
                            {"trades": [second], "cursor": ""}],
             "live": [{"trades": [TRADE], "cursor": None}]}  # fmt: skip
    read, asked = _kalshi(pages=pages)
    since = datetime(2026, 9, 1, tzinfo=UTC)
    got = kalshi.trades(TICKER, since, read)
    assert sorted(t["trade_id"] for t in got) == ["07232669", "b"]
    assert f"min_ts={int(since.timestamp())}" in asked[0] and "cursor=c1" in asked[1]
    assert f"ticker={TICKER}" in asked[0] and "limit=1000" in asked[0]
    assert (
        asked[0].startswith(f"{kalshi.URL}/historical/trades?") and "/markets/trades?" in asked[2]
    )
    read, asked = _kalshi()
    kalshi.trades(TICKER, None, read)
    assert "min_ts" not in asked[0]


def test_trades_stop_after_the_most_pages(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 2)
    with pytest.raises(RuntimeError, match=f"^Kalshi {TICKER}/historical trades: no short page"):
        kalshi.trades(TICKER, None, lambda url: {"trades": [], "cursor": "again"})
    live = {"/historical/": {"trades": [], "cursor": ""}}

    def only_live_pages(url):
        return live.get(
            "/historical/" if "/historical/" in url else "x", {"trades": [], "cursor": "on"}
        )

    with pytest.raises(RuntimeError, match=f"^Kalshi {TICKER} live trades: no short page"):
        kalshi.trades(TICKER, None, only_live_pages)


def test_kalshi_bars_are_the_trades_the_rules_at_the_open_and_the_payout_at_settlement():
    got = kalshi.bars(MARKET, [TRADE, TRADE | {"trade_id": "x", "taker_outcome_side": "no"}])
    assert [b.time for b in got] == ["2026-09-30T23:47:16+00:00",
                                     "2026-09-30T23:47:52.900247+00:00",
                                     "2026-09-30T23:47:52.900248+00:00",
                                     "2026-09-30T23:53:06.456790+00:00"]  # fmt: skip
    assert got[0].values == {"rules": kalshi.rules_hash(MARKET["rules_primary"] + "\n")}
    assert got[1].values == {"price": 0.026, "size": 359.71, "yes taker": 1.0}
    assert got[2].values["yes taker"] == 0.0
    assert got[3].values == {"payout": 0.0}
    open_market = MARKET | {"settlement_ts": None, "settlement_value_dollars": None}
    assert [b.values for b in kalshi.bars(open_market, [])] == [{"rules": got[0].values["rules"]}]
    unpriced = MARKET | {"settlement_value_dollars": None}
    assert len(kalshi.bars(unpriced, [])) == 1
    assert kalshi.bars(None, []) == []
    bare = {k: v for k, v in MARKET.items() if k != "rules_secondary"}
    assert kalshi.bars(bare, [])[0].values == got[0].values  # no secondary rules: none
    edited = kalshi.bars(MARKET | {"rules_secondary": "Edited."}, [])
    assert edited[0].values != got[0].values  # an edit is a new value at the same time


def test_the_kalshi_fetch_reads_trades_from_a_week_before_the_last():
    read, asked = _kalshi()
    got = kalshi.fetch(TICKER, "daily", "2026-09-30T00:00:00+00:00", read)
    assert [list(b.values) for b in got] == [["rules"], ["payout"]]
    week = int(datetime(2026, 9, 23, tzinfo=UTC).timestamp())
    assert any(f"min_ts={week}" in url and f"ticker={TICKER}" in url for url in asked)


# Polymarket

CONDITION = "0xdd22472e552920b8438158ea7238bfadfa4f736aa4cee91a6b86c39ead110917"
GAMMA = {"conditionId": CONDITION, "startDate": "2024-01-04T22:58:00Z",
         "description": "This market will resolve to Yes if Donald J. Trump wins."}  # fmt: skip
UMA = {"condition_id": CONDITION, "status": "resolved", "was_disputed": False,
       "price": "1000000000000000000", "last_update_timestamp": "1730902492"}  # fmt: skip
PM_TRADE = {"condition_id": CONDITION, "side": "SELL", "size": 94.37, "price": 0.998,
            "timestamp": 1730906435, "outcome": "Yes", "outcome_index": 0}  # fmt: skip


def test_a_payout_comes_from_either_form():
    assert polymarket.payout(UMA) == 1.0
    assert polymarket.payout(UMA | {"price": "500000000000000000"}) == 0.5  # a 50/50
    assert polymarket.payout({"payouts": [0, 1000000]}) == 0.0
    assert polymarket.payout({"payouts": [1, 1]}) == 0.5
    assert polymarket.payout({"payouts": [0, 0]}) == 0.0


def test_a_time_is_unix_seconds_or_iso():
    assert polymarket._at("1730902492") == datetime(2024, 11, 6, 14, 14, 52, tzinfo=UTC)
    assert polymarket._at(1730902492) == polymarket._at("1730902492")
    assert polymarket._at("2026-11-30T10:25:45Z") == datetime(2026, 11, 30, 10, 25, 45, tzinfo=UTC)


def test_polymarket_bars_with_a_disputed_50_50_resolution():
    disputed = UMA | {"was_disputed": True, "price": "500000000000000000"}
    got = polymarket.bars(GAMMA, disputed, [PM_TRADE, PM_TRADE | {"side": "BUY",
                                                                  "outcome_index": 1}])  # fmt: skip
    assert [b.time for b in got] == ["2024-01-04T22:58:00+00:00", "2024-11-06T14:14:52+00:00",
                                     "2024-11-06T15:20:35+00:00",
                                     "2024-11-06T15:20:35.000001+00:00"]  # fmt: skip
    assert got[0].values == {"rules": kalshi.rules_hash(GAMMA["description"])}
    assert got[1].values == {"payout": 0.5, "disputed": 1.0}
    assert got[2].values == {"price": 0.998, "size": 94.37, "buy": 0.0, "outcome": 0.0}
    assert got[3].values["buy"] == 1.0 and got[3].values["outcome"] == 1.0
    reported = {"status": "resolved", "was_disputed": False, "payouts": [1, 0],
                "resolved_at": "2026-11-30T10:25:45Z", "last_update_timestamp": "1"}  # fmt: skip
    assert polymarket.bars(None, reported, [])[0].time == "2026-11-30T10:25:45+00:00"
    assert polymarket.bars(GAMMA | {"startDate": None}, UMA | {"status": "proposed"}, []) == []
    no_text = polymarket.bars(GAMMA | {"description": None}, None, [])
    assert no_text[0].values == {"rules": kalshi.rules_hash("")}
    prop_at = datetime(2024, 11, 6, 12, 14, 52, tzinfo=UTC)
    with_prop = polymarket.bars(GAMMA, UMA, [], proposed=prop_at)
    assert [(b.time, b.values) for b in with_prop] == [
        ("2024-01-04T22:58:00+00:00", {"rules": kalshi.rules_hash(GAMMA["description"])}),
        ("2024-11-06T12:14:52+00:00", {polymarket.PROPOSED: 1.0}),
        ("2024-11-06T14:14:52+00:00", {"payout": 1.0, "disputed": 0.0}),
    ]


def test_trades_page_back_and_stop_at_the_floor():
    newer, older = PM_TRADE | {"timestamp": 200}, PM_TRADE | {"timestamp": 100}
    pages = [{"data": [newer], "pagination": {"has_more": True, "next_cursor": "c1"}},
             {"data": [older], "pagination": {"has_more": True, "next_cursor": "c2"}}]  # fmt: skip
    asked = []

    def read(url):
        asked.append(url)
        return pages[len(asked) - 1]

    since = datetime.fromtimestamp(150, UTC)
    assert polymarket.trades(CONDITION, since, read) == [newer]  # the older page ends it
    assert "cursor=c1" in asked[1] and len(asked) == 2 and f"condition={CONDITION}" in asked[0]
    assert "limit=500" in asked[0]
    last = [{"data": [older], "pagination": {"has_more": False}}]
    assert polymarket.trades(CONDITION, None, lambda url: last[0]) == [older]
    assert polymarket.trades(CONDITION, None, lambda url: {"data": []}) == []


def test_polymarket_trades_stop_after_the_most_pages(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 2)
    page = {"data": [PM_TRADE], "pagination": {"has_more": True, "next_cursor": "c"}}
    with pytest.raises(RuntimeError, match="no short page in 2 pages"):
        polymarket.trades(CONDITION, None, lambda url: page)


def test_the_polymarket_fetch_tries_closed_markets_then_open_ones():
    asked = []

    def read(url):
        asked.append(url)
        if url.startswith(polymarket.GAMMA_URL):
            return [] if "closed=true" in url else [GAMMA]
        if "/resolutions" in url:
            return {"data": [UMA]}
        old = PM_TRADE | {"timestamp": 1700000000}  # before the week before the last bar
        return {"data": [PM_TRADE, old], "pagination": {"has_more": False}}

    got = polymarket.fetch(CONDITION, "daily", "2024-11-10T00:00:00+00:00", read)
    assert [list(b.values) for b in got] == [["rules"], ["payout", "disputed"],
                                             ["price", "size", "buy", "outcome"]]  # fmt: skip
    prop_at = datetime(2024, 11, 6, 12, 0, 0, tzinfo=UTC)
    got_prop = polymarket.fetch(CONDITION, "daily", "2024-11-10T00:00:00+00:00", read,
                                lookup=lambda res: prop_at if res == UMA else None)  # fmt: skip
    assert [list(b.values) for b in got_prop] == [["rules"], [polymarket.PROPOSED],
                                                  ["payout", "disputed"],
                                                  ["price", "size", "buy", "outcome"]]  # fmt: skip
    assert asked[0].endswith("&closed=true") and not asked[1].endswith("closed=true")
    assert f"/resolutions?condition={CONDITION}" in asked[2]
    assert asked[3].startswith(f"{polymarket.DATA_URL}/trades?condition={CONDITION}")
    none = polymarket.fetch(CONDITION, "daily", None, lambda url: [] if "gamma" in url else
                            {"data": [], "pagination": {}})  # fmt: skip
    assert none == []


# The registry and the readers


@pytest.mark.parametrize("module", [kalshi, polymarket])
def test_each_reads_json_with_a_generic_client_name(monkeypatch, module):
    seen = []

    def urlopen(request, timeout):
        seen.append((request.get_header("User-agent"), timeout))
        return io.BytesIO(json.dumps({"ok": 1}).encode())

    monkeypatch.setattr(module.urllib.request, "urlopen", urlopen)
    assert module.get("https://example.org/x") == {"ok": 1}
    assert seen == [(web.AGENT, 60)]


def test_polymarket_names_the_url_of_a_gzip_reply_that_unpacks_too_large(monkeypatch):
    packed = gzip.compress(b" " * 1000)
    monkeypatch.setattr(
        polymarket.urllib.request, "urlopen", lambda _r, timeout: io.BytesIO(packed)
    )
    monkeypatch.setattr(web, "MAX_BYTES", 500)
    with pytest.raises(ValueError, match=r"^https://example\.org/x is over 500 bytes$"):
        polymarket._once("https://example.org/x")


def test_both_are_registered():
    assert fetchers.FETCHERS["kalshi"] is kalshi.fetch
    assert fetchers.FETCHERS["polymarket"] is polymarket.fetch
    assert kalshi.rules_hash("a") == float(int("ca978112ca1b", 16))


@pytest.mark.parametrize("module", [kalshi, polymarket])
def test_a_document_over_the_cap_is_refused_with_its_url(monkeypatch, module):
    monkeypatch.setattr(module.urllib.request, "urlopen",
                        lambda request, timeout: io.BytesIO(b"x" * 10))  # fmt: skip
    monkeypatch.setattr(web, "MAX_BYTES", 5)
    with pytest.raises(ValueError, match="https://example.org/big"):
        module.get("https://example.org/big")
