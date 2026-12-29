"""The fee to borrow a new stock, from its options (#4865), on made-up quotes."""

import io
import json
import math
from datetime import UTC, date, datetime, timedelta
from urllib.parse import parse_qs, urlparse

import pytest

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS, FetchSkipped
from open_familyoffice.data.markets.options import listing_fees
from open_familyoffice.data.markets.options.listing_fees import fetch, implied, parity, session

D0 = date(2024, 4, 9)
RATE = 0.05


def _row(side, days, strike, bid, ask):
    return {"type": side, "expiration": (D0 + timedelta(days=days)).isoformat(),
            "strike": str(strike), "bid": str(bid), "ask": str(ask)}  # fmt: skip


def _pair(strike, fee, days=100, close=20.0, put=9.0):
    """A call and a put whose middles imply a fee."""
    years = days / 365
    gap = (close * math.exp((RATE - fee) * years) - strike) * math.exp(-RATE * years)
    call = put + gap
    return [_row("call", days, strike, call - 0.1, call + 0.1),
            _row("put", days, strike, put - 0.05, put + 0.05)]  # fmt: skip


def test_the_expiry_nearest_to_100_days_is_read():
    chain = [r for days in (29, 40, 130, 150, 201) for r in _pair(20, 0.1, days)]
    assert parity(chain, D0)[0] == 130
    assert parity(_pair(20, 0.1, 30), D0)[0] == 30
    assert parity(_pair(20, 0.1, 200), D0)[0] == 200
    # Two are as near, so the first is read.
    assert parity(_pair(20, 0.1, 110) + _pair(20, 0.1, 90), D0)[0] == 90


@pytest.mark.parametrize("days", [29, 201])
def test_an_expiry_too_near_or_too_far_is_not_read(days):
    assert parity(_pair(20, 0.1, days), D0) == (0, {})
    assert parity([], D0) == (0, {})
    assert implied(_pair(20, 0.1, days) + _pair(21, 0.1, days), D0, 20.0, RATE) is None


def test_a_strike_needs_both_sides_with_a_bid_below_the_ask():
    chain = [_row("call", 100, 10, 1, 3), _row("put", 100, 10, 0.5, 1.5),
             _row("call", 100, 11, 0, 3), _row("put", 100, 11, 0.5, 1.5),
             _row("call", 100, 12, 2, 2), _row("put", 100, 12, 0.5, 1.5),
             _row("call", 100, 13, 1, 3), _row("put", 90, 13, 0.5, 1.5),
             _row("put", 100, 14, 0.5, 1.5)]  # fmt: skip
    assert parity(chain, D0) == (100, {10.0: 1.0})


@pytest.mark.parametrize("fee", [0.0, 0.03, 0.4])
def test_the_fee_is_the_one_that_the_quotes_hold(fee):
    chain = _pair(19, fee) + _pair(20, fee) + _pair(21, fee)
    assert implied(chain, D0, 20.0, RATE) == pytest.approx(fee)


def test_the_four_strikes_nearest_to_the_close_give_the_median():
    chain = [r for strike, fee in ((14, 0.0), (18, 0.1), (19, 0.2), (21, 0.4), (22, 0.8), (26, 0.9))
             for r in _pair(strike, fee)]  # fmt: skip
    assert implied(chain, D0, 20.0, RATE) == pytest.approx(0.3)


def test_one_strike_is_too_few_and_two_are_enough():
    assert implied(_pair(20, 0.1), D0, 20.0, RATE) is None
    assert implied(_pair(20, 0.1) + _pair(21, 0.3), D0, 20.0, RATE) == pytest.approx(0.2)


def test_of_two_strikes_as_near_the_lower_is_read():
    chain = [r for strike, fee in ((17, 0.1), (19, 0.2), (20, 0.2), (21, 0.2), (23, 0.9))
             for r in _pair(strike, fee)]  # fmt: skip
    near = [r for strike, fee in ((17, 0.1), (23, 0.9), (19, 0.5), (21, 0.6), (20, 0.7))
            for r in _pair(strike, fee)]  # fmt: skip
    assert implied(chain, D0, 20.0, RATE) == pytest.approx(0.2)
    assert implied(near, D0, 20.0, RATE) == pytest.approx(0.55)


def test_a_forward_below_a_cent_counts_as_a_cent():
    chain = [_row("call", 100, k, 0.01, 0.03) for k in (1, 2)]
    chain += [_row("put", 100, k, 40, 42) for k in (1, 2)]
    want = RATE - math.log(0.01 / 20) / (100 / 365)
    assert implied(chain, D0, 20.0, RATE) == pytest.approx(want)


def test_the_session_is_the_last_before_day_100():
    days = [date(2024, 1, 1) + timedelta(days=k) for k in (0, 50, 98, 99, 100, 101)]
    assert session(days) == date(2024, 1, 1) + timedelta(days=99)
    assert session(days[:4]) is None
    assert session([days[0], days[1], days[5]]) == days[1]


LISTED = date(2024, 1, 1)


def _replies(chain, last=101, yields=(("2024-04-08", "5.0629"), ("2024-04-09", "9"))):
    """The three replies of a stock that closes at USD 20 on each day from its listing."""
    row = {"4. close": "20", "5. adjusted close": "20", "6. volume": "1", "1. open": "20",
           "2. high": "20", "3. low": "20", "7. dividend amount": "0",
           "8. split coefficient": "1"}  # fmt: skip
    days = {(LISTED + timedelta(days=k)).isoformat(): row for k in range(last)}
    return {"TIME_SERIES_DAILY_ADJUSTED": {"Time Series (Daily)": days},
            "TREASURY_YIELD": {"data": [{"date": d, "value": v} for d, v in yields]},
            "HISTORICAL_OPTIONS": {"data": chain}}  # fmt: skip


def _get(replies, asked=None):
    def get(url):
        query = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
        if asked is not None:
            asked.append((url.split("?")[0], query))
        return json.dumps(replies[query["function"]]).encode()

    return get


@pytest.fixture
def key(monkeypatch):
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "k")


def test_a_stock_has_one_bar_with_its_fee_and_its_listing_day(key):
    asked = []
    chain = _pair(19, 0.12) + _pair(20, 0.12)
    (bar,) = fetch("NEW", "daily", None, get=_get(_replies(chain), asked))
    assert bar.time == "2024-04-09T04:00:00+00:00"  # midnight in New York
    assert bar.values["fee"] == pytest.approx(0.12, abs=2e-5)
    assert bar.values["listed"] == datetime(2024, 1, 1, tzinfo=UTC).timestamp()
    assert len(str(bar.values["fee"]).split(".")[1]) <= 6
    assert asked == [
        ("https://www.alphavantage.co/query", {"function": "TIME_SERIES_DAILY_ADJUSTED",
         "symbol": "NEW", "outputsize": "full", "apikey": "k"}),
        ("https://www.alphavantage.co/query", {"function": "TREASURY_YIELD", "interval": "daily",
         "maturity": "3month", "apikey": "k"}),
        ("https://www.alphavantage.co/query", {"function": "HISTORICAL_OPTIONS", "symbol": "NEW",
         "date": "2024-04-09", "apikey": "k"}),
    ]  # fmt: skip


def test_with_no_yield_before_the_day_the_rate_is_0(key):
    chain = _pair(19, 0.12) + _pair(20, 0.12)
    (bar,) = fetch("NEW", "daily", None, get=_get(_replies(chain, yields=[("2025-01-01", "5")])))
    want = implied(chain, D0, 20.0, 0.0)
    assert bar.values["fee"] == pytest.approx(want, abs=1e-6)


def test_a_stock_with_a_bar_asks_for_nothing(monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    assert fetch("NEW", "daily", "2024-04-09T04:00:00+00:00", get=None) == []
    with pytest.raises(FetchSkipped, match="^no key: set ALPHA_VANTAGE_API_KEY$"):
        fetch("NEW", "daily", None, get=None)


def test_a_young_stock_or_too_few_quotes_give_no_bar(key):
    asked = []
    assert fetch("NEW", "daily", None, get=_get(_replies([], last=100), asked)) == []
    assert len(asked) == 1
    assert fetch("NEW", "daily", None, get=_get(_replies(_pair(20, 0.1)))) == []


@pytest.mark.parametrize(("function", "field"), [
    ("TIME_SERIES_DAILY_ADJUSTED", "Time Series (Daily)"), ("TREASURY_YIELD", "data"),
    ("HISTORICAL_OPTIONS", "data"),
])  # fmt: skip
def test_a_reply_with_no_rows_is_skipped_with_its_note(key, function, field):
    replies = _replies(_pair(20, 0.1) + _pair(21, 0.1))
    replies[function] = {"Note": "too fast", field: []}
    with pytest.raises(FetchSkipped, match=f"^no {function}: .*too fast"):
        fetch("NEW", "daily", None, get=_get(replies))


def test_a_page_is_read_after_a_pause(monkeypatch):
    waits, asked = [], []

    def urlopen(url, timeout):
        asked.append((url, timeout))
        return io.BytesIO(b"abc")

    monkeypatch.setattr(listing_fees.time, "sleep", waits.append)
    monkeypatch.setattr(listing_fees.urllib.request, "urlopen", urlopen)
    assert listing_fees._read("https://a.test") == b"abc"
    assert (waits, asked) == ([0.85], [("https://a.test", 60)])
    monkeypatch.setattr(web, "MAX_BYTES", 2)
    with pytest.raises(ValueError, match="^alpha-vantage-listing-fees: the reply is over 2 bytes$"):
        listing_fees._read("https://a.test")


def test_the_series_is_public_a_day_after_its_session():
    assert BACKFILL[listing_fees.DATASET] == timedelta(days=1)
    assert FETCHERS[listing_fees.DATASET] is fetch
