"""Unit tests for ``open_familyoffice.data.markets.options.alpha_vantage`` (#3798)."""

from __future__ import annotations

import io
import json
import math
import time
import urllib.parse
import urllib.request
from dataclasses import replace
from datetime import date, timedelta

import pytest

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS, FetchSkipped
from open_familyoffice.data.markets.options import alpha_vantage as avo
from open_familyoffice.data.markets.options import american
from open_familyoffice.data.markets.options.underlying import Underlying

DAY = date(2026, 12, 18)
RATE = 0.04
YIELD = 200 * (math.exp(RATE / 2) - 1)
STOCK = Underlying(
    closes={DAY: 120.0},
    paid=[(date(2026, 10, 14), 0.5)],  # so the next is expected on 2027-01-13
    splits=[],
    yields=[(date(2026, 12, 17), YIELD)],
)


def _quotes(side: str, exp: str, strike: float, vol: float, wide: float = 0.1) -> dict[str, str]:
    """The bid, ask and mark of an option worth ``vol``, with a bid-ask spread of ``wide``."""
    dte = (date.fromisoformat(exp) - DAY).days
    paid = STOCK.expected(DAY, date.fromisoformat(exp))
    option = american.Option(side == "call", 120.0, strike, dte / 365, RATE, paid)
    middle = american.price(option, vol)
    return {
        "bid": repr(middle - wide / 2),
        "ask": repr(middle + wide / 2),
        "mark": repr(middle),
    }


def _contract(
    side: str,
    exp: str,
    strike: str,
    iv: str,
    delta: str,
    bid: str = "4.80",
    ask: str = "5.20",
    mark: str = "5.00",
    vol: str = "10",
    oi: str = "100",
) -> dict[str, str]:
    return {
        "type": side,
        "expiration": exp,
        "strike": strike,
        "implied_volatility": iv,
        "delta": delta,
        "bid": bid,
        "ask": ask,
        "mark": mark,
        "volume": vol,
        "open_interest": oi,
    }


def test_registered_in_fetchers_and_backfill():
    assert avo.DATASET in FETCHERS
    assert avo.DATASET in BACKFILL


def _pair(exp, strike, call_vol, put_vol, delta="0.50", wide=0.1, **more):
    """A call and a put whose quotes give two volatilities, while the provider's say 0.99."""
    return [
        _contract(
            side, exp, str(strike), "0.99", d, **_quotes(side, exp, strike, vol, wide), **more
        )
        for side, vol, d in (("call", call_vol, delta), ("put", put_vol, "-0.50"))
    ]


def test_the_volatilities_come_from_the_quotes_and_not_from_the_provider():
    near, front, back = "2027-02-01", "2027-01-15", "2027-03-19"  # 45, 28 and 91 days
    chain = [
        # Rows that give no quote. Each would win the choice if it were read.
        {"type": "other", "expiration": near, "strike": "100", "volume": "5"},
        {"type": "call", "expiration": "bad-date", "strike": "100"},
        {"type": "call", "expiration": near, "strike": ""},
        *_pair(near, 121, 0.7, 0.7, delta="0.52", vol="25", oi="200"),
        *_pair(near, 120, 0.84, 0.78, delta="0.51", vol="10", oi="100"),
        *_pair(near, 119, 0.7, 0.7, delta="0.49", vol="0", oi="0"),  # a tie: the first wins
        *_pair(near, 130, 0.7, 0.7, delta="0.45", vol="3", oi="20")[:1],  # no put
        *_pair(front, 120, 1.1, 1.0, delta="0.53", vol="0", oi="0"),
        *_pair(back, 120, 0.75, 0.73, delta="0.505", vol="0", oi="0"),
    ]
    out = avo.summarize(chain, DAY, STOCK)
    assert out is not None
    # The nearest 0.50 of the 30 to 90 day pairs, not the 91 day one.
    assert out["call_iv"] == pytest.approx(0.84, abs=2e-6)
    assert out["put_iv"] == pytest.approx(0.78, abs=2e-6)
    assert out["iv_spread"] == pytest.approx(0.06, abs=2e-6)
    assert out["atm_iv"] == pytest.approx(0.81, abs=2e-6)
    # The front window has the 45 day pairs too, and the 0.51 delta wins there as well.
    assert out["front_iv"] == pytest.approx(0.81, abs=2e-6)
    assert out["back_iv"] == pytest.approx(0.74, abs=2e-6)
    assert out["term_slope"] == pytest.approx(0.07, abs=2e-6)
    assert all(round(v, 6) == v for k, v in out.items())
    vega = 120 * 0.3989 * math.sqrt(45 / 365)
    assert out["iv_spread_error"] == pytest.approx(2 * 0.05 / vega, rel=0.03)
    marks = sum(float(row["mark"]) for row in chain[5:7])
    assert out["atm_spread_bps"] == pytest.approx(0.2 / marks * 10000, abs=0.01)
    assert round(out["atm_spread_bps"], 2) == out["atm_spread_bps"]
    assert (out["call_vol"], out["put_vol"]) == (38.0, 35.0)
    assert (out["call_oi"], out["put_oi"]) == (320.0, 300.0)
    assert out["cp_vol_ratio"] == round(38 / 73, 6)


@pytest.mark.parametrize(
    "bad",
    [
        {"bid": "0"},
        {"bid": "-1"},
        {"bid": "9", "ask": "8"},
        {"bid": None},
        {"ask": "x"},
        {"implied_volatility": "9.99"},
        {"implied_volatility": "5.0"},
        {"implied_volatility": "0"},
        {"implied_volatility": ""},
        {"delta": "nan"},
        {"delta": "0.76"},
        {"delta": "0.24"},
        {"expiration": "2027-01-16"},  # 29 days
        {"expiration": "2027-03-19"},  # 91 days
        {"expiration": None},
        {"strike": "0"},
        {"bid": "0.01", "ask": "0.02", "strike": "100"},  # under the exercise value
        {"bid": "200", "ask": "201"},  # over the stock's price
    ],
)
def test_a_row_with_no_usable_quote_gives_no_bar(bad):
    call, put = _pair("2027-02-01", 120, 0.8, 0.7)
    put = put | {k: v for k, v in bad.items() if k in ("strike", "expiration")}
    assert avo.summarize([call | bad, put], DAY, STOCK) is None


def test_the_next_best_pair_stands_in_for_one_with_no_volatility():
    broken = _pair("2027-02-01", 120, 0.8, 0.7)
    good = _pair("2027-02-01", 121, 0.6, 0.5, delta="0.40")
    for side in (0, 1):
        chain = [*broken, *good]
        chain[side] = chain[side] | {"bid": "200", "ask": "201"}
        out = avo.summarize(chain, DAY, STOCK)
        assert out is not None and out["call_iv"] == pytest.approx(0.6, abs=2e-6)


@pytest.mark.parametrize(("exp", "delta"), [("2027-01-17", "0.25"), ("2027-03-18", "0.75")])
def test_the_windows_edges_count(exp, delta):
    chain = _pair(exp, 120, 0.8, 0.75, delta=delta, vol="0")
    chain = [row | {"mark": "0"} for row in chain]
    out = avo.summarize(chain, DAY, STOCK)
    assert out is not None and out["call_iv"] == pytest.approx(0.8, abs=2e-6)
    assert "cp_vol_ratio" not in out
    assert "term_slope" not in out
    middles = sum((float(row["bid"]) + float(row["ask"])) / 2 for row in chain)
    assert out["atm_spread_bps"] == pytest.approx(0.2 / middles * 10000, abs=0.01)


def test_equal_deltas_go_to_the_expiry_nearest_the_target():
    chain = [*_pair("2027-01-27", 120, 0.9, 0.9), *_pair("2027-02-03", 120, 0.7, 0.7)]
    out = avo.summarize(chain, DAY, STOCK)  # 40 and 47 days, for a target of 45
    assert out is not None and out["call_iv"] == pytest.approx(0.7, abs=2e-6)
    # The front window aims at 30 days, and the back window at 90.
    chain = [
        *_pair("2027-01-15", 120, 0.5, 0.5),  # 28 days
        *_pair("2027-01-20", 120, 0.6, 0.6),  # 33 days
        *_pair("2027-03-16", 120, 0.7, 0.7),  # 88 days
        *_pair("2027-03-21", 120, 0.8, 0.8),  # 93 days
    ]
    out = avo.summarize(chain, DAY, STOCK)
    assert out is not None
    assert out["front_iv"] == pytest.approx(0.5, abs=2e-6)
    assert out["back_iv"] == pytest.approx(0.7, abs=2e-6)


def test_no_bar_without_a_pair_a_close_or_a_yield():
    chain = _pair("2027-02-01", 120, 0.8, 0.7)
    assert avo.summarize([], DAY, STOCK) is None
    assert avo.summarize(chain, DAY, STOCK) is not None
    assert avo.summarize(chain, DAY, replace(STOCK, closes={})) is None
    assert avo.summarize(chain, DAY, replace(STOCK, yields=[])) is None


def test_pull_dates_weekly_vs_daily():
    weekly = avo.pull_dates(date(2026, 12, 14), date(2026, 12, 20), "weekly")
    daily = avo.pull_dates(date(2026, 12, 14), date(2026, 12, 20), "daily")
    assert weekly == [date(2026, 12, 18)]
    assert len(daily) == 5


def test_fetch_requires_key(monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    with pytest.raises(FetchSkipped, match="no key: set ALPHA_VANTAGE_API_KEY"):
        avo.fetch("KOD", "weekly", None)


def test_default_get_sleeps_and_reads(monkeypatch):
    slept = []
    monkeypatch.setattr(time, "sleep", slept.append)

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

    seen_urls = []
    seen_sources = []

    def fake_open(url, timeout=0):
        seen_urls.append((url, timeout))
        return FakeResp(b'{"data": []}')

    def fake_read(resp, source):
        seen_sources.append(source)
        return resp.read()

    monkeypatch.setattr(urllib.request, "urlopen", fake_open)
    monkeypatch.setattr(avo.web, "read", fake_read)
    assert avo._default_get("https://example.com/test") == b'{"data": []}'
    assert slept == [avo.GAP]
    assert seen_urls == [("https://example.com/test", 60)]
    assert seen_sources == [avo.DATASET]


def _row(close="120", dividend="0.0"):
    return {"4. close": close, "7. dividend amount": dividend, "8. split coefficient": "1.0"}


class FakeProvider:
    """Alpha Vantage with one stock, whose closes are on the given days."""

    def __init__(self, days, chains=None):
        self.asked = []
        self.replies = {
            "TIME_SERIES_DAILY_ADJUSTED": {"Time Series (Daily)": {d: _row() for d in days}},
            "TREASURY_YIELD": {"data": [{"date": "2026-01-02", "value": "4.0"}]},
        }
        self.chain = {
            "data": [
                _contract("call", "2027-01-22", "120", "0.82", "0.50", bid="9.9", ask="10.1"),
                _contract("put", "2027-01-22", "120", "0.78", "-0.50", bid="9.9", ask="10.1"),
            ]
        }
        self.chains = chains or {}

    def __call__(self, url):
        address, _, text = url.partition("?")
        assert address == "https://www.alphavantage.co/query"
        query = dict(urllib.parse.parse_qsl(text))
        assert query.pop("apikey") == "test-key"
        self.asked.append(query)
        name = query["function"]
        reply = self.replies.get(name) or self.chains.get(query.get("date"), self.chain)
        return json.dumps(reply).encode()

    def days(self):
        return [q["date"] for q in self.asked if q["function"] == "HISTORICAL_OPTIONS"]


@pytest.fixture
def key(monkeypatch):
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "test-key")


def test_fetch_asks_for_the_stock_the_yields_and_each_day(key):
    provider = FakeProvider(["2026-12-11", "2026-12-18"])
    bars = avo.fetch(
        "KOD", "weekly", None, get=provider, dates=[date(2026, 12, 18), date(2026, 12, 11)]
    )
    assert [bar.time for bar in bars] == ["2026-12-11T05:00:00+00:00", "2026-12-18T05:00:00+00:00"]
    assert 0.3 < bars[0].values["call_iv"] < 0.8
    assert provider.asked == [
        {"function": "TIME_SERIES_DAILY_ADJUSTED", "symbol": "KOD", "outputsize": "full"},
        {"function": "TREASURY_YIELD", "interval": "daily", "maturity": "3month"},
        {"function": "HISTORICAL_OPTIONS", "symbol": "KOD", "date": "2026-12-11"},
        {"function": "HISTORICAL_OPTIONS", "symbol": "KOD", "date": "2026-12-18"},
    ]


def test_fetch_stops_on_a_rate_limit_and_keeps_the_bars_before_it(key):
    days = [date(2026, 12, 11), date(2026, 12, 18), date(2026, 12, 21)]
    limited = FakeProvider(
        [d.isoformat() for d in days], {"2026-12-18": {"Information": "rate limit"}}
    )
    with pytest.raises(FetchSkipped, match="^partial: no chain: rate limit$") as stopped:
        avo.fetch("KOD", "weekly", None, get=limited, dates=days)
    assert [bar.time[:10] for bar in stopped.value.bars] == ["2026-12-11"]
    assert limited.days() == ["2026-12-11", "2026-12-18"]
    first = FakeProvider(["2026-12-18"], {"2026-12-18": {"a": "one", "b": "two"}})
    with pytest.raises(FetchSkipped, match="^no chain: one two$"):
        avo.fetch("KOD", "weekly", None, get=first, dates=days[1:2])


def test_a_failed_request_keeps_the_bars_before_it(key):  # #3846
    days = [date(2026, 12, 11), date(2026, 12, 18)]
    provider = FakeProvider([d.isoformat() for d in days])

    def broken(url):
        if "date=2026-12-18" in url:
            raise OSError("timed out")
        return provider(url)

    with pytest.raises(FetchSkipped, match="^partial: OSError: timed out$") as stopped:
        avo.fetch("KOD", "weekly", None, get=broken, dates=days)
    assert [bar.time[:10] for bar in stopped.value.bars] == ["2026-12-11"]
    with pytest.raises(OSError, match="^timed out$"):  # nothing read, so nothing to keep
        avo.fetch("KOD", "weekly", None, get=broken, dates=days[1:])


def test_a_pull_asks_for_a_limited_number_of_chains_and_the_next_goes_on(key, monkeypatch):
    assert avo.MAX_CHAINS == 500  # #3846
    monkeypatch.setattr(avo, "MAX_CHAINS", 2)
    monkeypatch.setattr(avo, "DEFAULT_START", date(2026, 12, 7))
    days = [f"2026-12-{d:02d}" for d in (7, 8, 9, 10, 11)]
    end = date(2026, 12, 11)
    # The first three days give no bar. A stop there would make the next pull ask for them again.
    provider = FakeProvider(days, {d: {"data": []} for d in days[:3]})
    with pytest.raises(FetchSkipped, match="^partial: read 4 chains, up to 2026-12-11$") as stopped:
        avo.fetch("KOD", "daily", None, get=provider, today=end)
    assert provider.days() == days[:4]
    [bar] = stopped.value.bars
    assert bar.time[:10] == "2026-12-10"
    assert [b.time[:10] for b in avo.fetch("KOD", "daily", bar.time, get=provider, today=end)] == [
        "2026-12-11"
    ]
    # With a bar from the first day, the pull stops at the limit.
    full = FakeProvider(days)
    with pytest.raises(FetchSkipped, match="^partial: read 2 chains, up to 2026-12-09$"):
        avo.fetch("KOD", "daily", None, get=full, today=end)
    assert full.days() == days[:2]
    # Exactly the limit is a whole pull, and named dates have no limit.
    late = "2026-12-09T05:00:00+00:00"
    assert len(avo.fetch("KOD", "daily", late, get=provider, today=end)) == 2
    named = [date.fromisoformat(d) for d in days]
    assert len(avo.fetch("KOD", "daily", None, get=FakeProvider(days), dates=named)) == 5


@pytest.mark.parametrize("name", ["TIME_SERIES_DAILY_ADJUSTED", "TREASURY_YIELD"])
def test_fetch_is_skipped_without_the_stock_or_the_yields(key, name):
    provider = FakeProvider(["2026-12-18"])
    provider.replies[name] = {"a": "x" * 150, "b": "y" * 150}
    with pytest.raises(FetchSkipped) as error:
        avo.fetch("KOD", "weekly", None, get=provider, dates=[DAY])
    assert str(error.value) == f"no {name}: {'x' * 150} {'y' * 49}"


def test_fetch_passes_over_a_holiday_and_stops_after_the_last_close(key):
    # 2026-12-15 has no close, but a later day has: the market was closed.
    provider = FakeProvider(["2026-12-14", "2026-12-16"])
    start = date(2026, 12, 14)
    dates = [start + timedelta(days=n) for n in range(5)]
    bars = avo.fetch("KOD", "daily", None, get=provider, dates=dates)
    assert [bar.time[:10] for bar in bars] == ["2026-12-14", "2026-12-16"]
    assert provider.days() == ["2026-12-14", "2026-12-16"]


def test_fetch_goes_on_from_the_last_bar(key, monkeypatch):
    provider = FakeProvider(["2026-12-10", "2026-12-11", "2026-12-14"])
    last = "2026-12-10T05:00:00+00:00"
    bars = avo.fetch("KOD", "daily", last, get=provider, today=date(2026, 12, 11))
    assert [bar.time for bar in bars] == ["2026-12-11T05:00:00+00:00"]
    seen_tz = []

    class FakeDT(avo.datetime):
        @classmethod
        def now(cls, tz=None):
            seen_tz.append(tz)
            return avo.datetime(2026, 12, 14, 12, 0, tzinfo=avo.UTC)

    monkeypatch.setattr(avo, "datetime", FakeDT)
    # Without today, the pull ends yesterday (UTC).
    bars = avo.fetch("KOD", "daily", last, get=provider)
    assert [bar.time for bar in bars] == ["2026-12-11T05:00:00+00:00"]
    assert seen_tz == [avo.UTC]
    # With no new day, it asks for nothing.
    provider.asked.clear()
    late = "2026-12-18T05:00:00+00:00"
    assert avo.fetch("KOD", "weekly", late, get=provider, today=date(2026, 12, 18)) == []
    assert provider.asked == []


def test_fetch_leaves_out_a_day_with_no_pair(key):
    provider = FakeProvider(["2026-12-11"], {"2026-12-11": {"data": []}})
    assert avo.fetch("KOD", "weekly", None, get=provider, dates=[date(2026, 12, 11)]) == []


def test_a_note_hides_a_key_that_the_cut_would_split(key):
    provider = FakeProvider(["2026-12-18"])
    provider.replies["TREASURY_YIELD"] = {"Information": "x" * 195 + "test-key is over its limit"}
    with pytest.raises(FetchSkipped) as error:
        avo.fetch("KOD", "weekly", None, get=provider, dates=[DAY])
    assert str(error.value) == f"no TREASURY_YIELD: {'x' * 195}*** i"
    assert web.note({"a": "x" * 300, "b": 1}) == "x" * web.MAX_NOTE


def test_a_window_tries_at_most_the_first_pairs(monkeypatch):
    tried = []
    monkeypatch.setattr(avo, "_pairs", lambda *_: [({"n": n}, {"n": n}) for n in range(500)])
    monkeypatch.setattr(avo, "_solve", lambda quote, *_: tried.append(quote["n"]))
    assert avo._atm_pair([], DAY, avo.ATM_DTE, 45, None, 0.04) is None
    assert sorted(set(tried)) == list(range(avo.MAX_PAIRS)) and avo.MAX_PAIRS == 100
