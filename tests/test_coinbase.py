"""Coinbase Exchange's candles, with a delisted product's last bar marked (#935)."""

import urllib.parse
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.data.markets import coinbase, fetchers
from open_familyoffice.schedule import DAILY, HOURLY

NOW = datetime(2026, 12, 2, 12, tzinfo=UTC)
DAY = 86400


class Fake:
    """The API: each product's candles by start, and the product list. Records each URL."""

    def __init__(self, candles, products):
        self.candles, self.products, self.urls = candles, products, []

    def __call__(self, url):
        self.urls.append(url)
        if url.endswith("/products"):
            return self.products
        query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        symbol = url.split("/products/")[1].split("/")[0]
        lo, hi = (datetime.fromisoformat(query[k][0]).timestamp() for k in ("start", "end"))
        rows = [c for c in self.candles.get(symbol, []) if lo <= c[0] <= hi]
        return sorted(rows, reverse=True)[: coinbase.PAGE]  # newest first, as the API gives


def _daily(first, days, close=10.0):
    start = int(first.timestamp())
    return [[start + i * DAY, close - 1, close + 1, close, close + i, 100.0] for i in range(days)]


PRODUCTS = [{"id": "BTC-USD", "status": "online"}, {"id": "OLD-USD", "status": "delisted"}]


@pytest.fixture(autouse=True)
def _fresh(monkeypatch):
    coinbase.clear()
    monkeypatch.setattr(coinbase, "PAGE", 10)  # small windows, so the walk pages
    yield
    coinbase.clear()


def test_a_candle_is_a_bar_at_its_start_with_yahoo_s_fields():
    bar = coinbase.bar([1704067200, 1.0, 3.0, 2.0, 2.5, 7.0])
    assert bar.time == "2024-01-01T00:00:00+00:00"
    assert bar.values == {"Low": 1.0, "High": 3.0, "Open": 2.0, "Close": 2.5, "Volume": 7.0}
    with pytest.raises(ValueError, match="isn't finite"):
        coinbase.bar([1704067200, 1.0, float("nan"), 2.0, 2.5, 7.0])


def test_a_short_candle_is_refused():
    with pytest.raises(ValueError):
        coinbase.bar([1704067200, 1.0, 3.0, 2.0, 2.5])


def test_progress_names_the_product_and_counts_the_windows_to_the_floor(monkeypatch):
    made = []

    class Spy:
        def __init__(self, what, total):
            made.append((what, total))

        def step(self):
            pass

    monkeypatch.setattr(coinbase, "Progress", Spy)
    coinbase.fetch("BTC-USD", DAILY, None, read=Fake({}, PRODUCTS),
                   now=coinbase.START + timedelta(days=95))  # fmt: skip
    assert made == [("Coinbase windows read for BTC-USD", 10)]


def test_a_whole_history_pages_back_and_stops_after_empty_windows():
    first = NOW - timedelta(days=45)
    fake = Fake({"BTC-USD": _daily(first.replace(hour=0), 45)}, PRODUCTS)
    bars = coinbase.fetch("BTC-USD", DAILY, None, read=fake, now=NOW)
    assert len(bars) == 45 and bars == sorted(bars, key=lambda b: b.time)
    assert bars[0].time == first.replace(hour=0).isoformat()
    assert "Delisted" not in bars[-1].values  # online
    windows = [u for u in fake.urls if "/candles" in u]
    assert len(windows) == 5 + coinbase.EMPTY_RUN  # 45 days in windows of 10, then 3 empty


def test_a_gap_shorter_than_the_empty_run_doesn_t_end_the_walk():
    old = _daily(NOW.replace(hour=0) - timedelta(days=60), 5)  # 25 days before the gap ends
    recent = _daily(NOW.replace(hour=0) - timedelta(days=20), 20)
    fake = Fake({"BTC-USD": old + recent}, PRODUCTS)
    assert len(coinbase.fetch("BTC-USD", DAILY, None, read=fake, now=NOW)) == 25


def test_the_walk_stops_at_the_floor():
    fake = Fake({"BTC-USD": _daily(coinbase.START - timedelta(days=5), 10)}, PRODUCTS)
    now = coinbase.START + timedelta(days=5, hours=1)
    bars = coinbase.fetch("BTC-USD", DAILY, None, read=fake, now=now)
    assert [b.time[:10] for b in bars] == [f"2015-01-0{d}" for d in range(1, 6)]  # 5th closed


def test_a_delisted_product_s_last_bar_is_marked():
    last_day = datetime(2024, 3, 10, tzinfo=UTC)
    fake = Fake({"OLD-USD": _daily(last_day - timedelta(days=4), 5)}, PRODUCTS)
    bars = coinbase.fetch("OLD-USD", DAILY, None, read=fake, now=NOW)
    assert bars[-1].time == last_day.isoformat() and bars[-1].values["Delisted"] == 1.0
    assert all("Delisted" not in b.values for b in bars[:-1])
    assert len(bars) == 5  # found far behind many empty windows


def test_a_delisted_product_s_padding_after_its_last_trade_is_dropped():
    last_day = NOW.replace(hour=0) - timedelta(days=20)
    padding = [[c[0], 4.0, 4.0, 4.0, 4.0, 0.0] for c in _daily(last_day + timedelta(days=1), 18)]
    quiet = [int((last_day - timedelta(days=2)).timestamp()), 1.0, 1.0, 1.0, 1.0, 0.0]
    candles = sorted([*_daily(last_day - timedelta(days=1), 2), quiet, *padding])
    bars = coinbase.fetch("OLD-USD", DAILY, None, read=Fake({"OLD-USD": candles}, PRODUCTS),
                          now=NOW)  # fmt: skip
    assert [b.time for b in bars][-1] == last_day.isoformat() and len(bars) == 3
    assert bars[-1].values["Delisted"] == 1.0 and bars[0].values["Volume"] == 0.0  # kept
    padded_online = coinbase.fetch("BTC-USD", DAILY, None, now=NOW,
                                   read=Fake({"BTC-USD": candles}, PRODUCTS))  # fmt: skip
    assert len(padded_online) == len(candles)  # a live product keeps every candle


def test_a_delisted_product_that_never_traded_has_no_bars():
    flat = [
        [c[0], 1.0, 1.0, 1.0, 1.0, 0.0] for c in _daily(NOW.replace(hour=0) - timedelta(days=5), 3)
    ]
    assert coinbase.fetch("OLD-USD", DAILY, None, read=Fake({"OLD-USD": flat}, PRODUCTS),
                          now=NOW) == []  # fmt: skip


def test_the_product_list_is_read_once():
    fake = Fake({"OLD-USD": _daily(NOW.replace(hour=0) - timedelta(days=3), 2)}, PRODUCTS)
    coinbase.fetch("OLD-USD", DAILY, None, read=fake, now=NOW)
    coinbase.fetch("OLD-USD", DAILY, None, read=fake, now=NOW)
    assert sum(u.endswith("/products") for u in fake.urls) == 1
    assert coinbase.statuses(fake) == {"BTC-USD": "online", "OLD-USD": "delisted"}


def test_no_candles_walks_to_the_floor_and_skips_the_product_list():
    fake = Fake({}, PRODUCTS)
    now = coinbase.START + timedelta(days=95)
    assert coinbase.fetch("NEW-USD", DAILY, None, read=fake, now=now) == []
    assert len(fake.urls) == 10  # every window back to the floor, past the empty run
    assert not any(u.endswith("/products") for u in fake.urls)


def test_a_later_pull_starts_a_week_before_its_last_bar():
    fake = Fake({"BTC-USD": _daily(NOW.replace(hour=0) - timedelta(days=40), 40)}, PRODUCTS)
    last = (NOW.replace(hour=0) - timedelta(days=2)).isoformat()
    bars = coinbase.fetch("BTC-USD", DAILY, last, read=fake, now=NOW)
    assert bars[0].time == (NOW.replace(hour=0) - timedelta(days=9)).isoformat()
    assert len([u for u in fake.urls if "/candles" in u]) == 1  # 9.5 days fit one window


def test_the_open_candle_is_left_out():
    today = NOW.replace(hour=0)  # starts at 00:00 and closes at midnight, after NOW
    fake = Fake({"BTC-USD": _daily(today - timedelta(days=1), 2)}, PRODUCTS)
    bars = coinbase.fetch("BTC-USD", DAILY, None, read=fake, now=NOW)
    assert [b.time for b in bars] == [(today - timedelta(days=1)).isoformat()]


def test_hourly_candles_ask_for_an_hour_s_granularity():
    start = int((NOW - timedelta(hours=3)).timestamp())
    candles = [[start + i * 3600, 1.0, 2.0, 1.5, 1.6, 3.0] for i in range(3)]
    fake = Fake({"BTC-USD": candles}, PRODUCTS)
    bars = coinbase.fetch("BTC-USD", HOURLY, None, read=fake, now=NOW)
    assert len(bars) == 3 and "granularity=3600" in fake.urls[0]


def test_the_fetcher_is_registered_with_a_delay_to_the_bar_s_close():
    assert fetchers.FETCHERS["coinbase-exchange"] is coinbase.fetch
    assert fetchers.backfill(DAILY)["coinbase-exchange"] == timedelta(days=1)
    assert fetchers.backfill(HOURLY)["coinbase-exchange"] == timedelta(hours=1)


def test_get_sends_a_generic_agent_and_parses_json(monkeypatch):
    seen = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def urlopen(request, timeout):
        seen["agent"], seen["timeout"] = request.get_header("User-agent"), timeout
        return Response()

    monkeypatch.setattr(coinbase.time, "sleep", lambda s: seen.setdefault("slept", s))
    monkeypatch.setattr(coinbase.urllib.request, "urlopen", urlopen)

    def read(response, url):
        return b'[{"id": "X"}]' if response and url else b"[]"

    monkeypatch.setattr(coinbase.web, "read", read)
    assert coinbase.get("https://api.exchange.coinbase.com/products") == [{"id": "X"}]
    assert seen == {"agent": "open-familyoffice", "timeout": 60, "slept": coinbase.GAP}


def _bars(*closes):
    start = datetime(2017, 3, 1, tzinfo=UTC)
    return [coinbase.bar([int((start + timedelta(hours=i)).timestamp()), c, c, c, c, 1.0])
            for i, c in enumerate(closes)]  # fmt: skip


def _closes(bars):
    return [b.values["Close"] for b in bars]


@pytest.mark.parametrize("spike", [50.18, 5.0])  # up, more than twice; down, under half
def test_a_bad_print_between_two_closes_that_agree_is_dropped_and_logged(spike, caplog):
    bars = _bars(15.0, 15.86, spike, 15.9, 16.0)
    with caplog.at_level("WARNING", logger="open_familyoffice.data.markets.coinbase"):
        kept = coinbase.bad_prints("ETH-USD", bars)
    assert _closes(kept) == [15.0, 15.86, 15.9, 16.0]
    assert caplog.messages == [f"coinbase ETH-USD: dropped the bad print at {bars[2].time}, "
                               f"close {spike} between 15.86 and 15.9"]  # fmt: skip


def test_the_spike_must_pass_both_neighbours_not_only_the_nearer():
    # 2.1 times 10, but under twice 10.9: the neighbours agree within 10%, and it stays.
    assert _closes(coinbase.bad_prints("X", _bars(10.0, 21.0, 10.9))) == [10.0, 21.0, 10.9]
    assert _closes(coinbase.bad_prints("X", _bars(10.9, 5.2, 10.0))) == [10.9, 5.2, 10.0]
    # Just past both: twice the larger, and half the smaller.
    assert _closes(coinbase.bad_prints("X", _bars(10.0, 21.9, 10.9))) == [10.0, 10.9]
    assert _closes(coinbase.bad_prints("X", _bars(10.9, 4.9, 10.0))) == [10.9, 10.0]


def test_the_limits_themselves_are_kept():
    assert _closes(coinbase.bad_prints("X", _bars(10.0, 22.0, 11.0))) == [10.0, 22.0, 11.0]
    assert _closes(coinbase.bad_prints("X", _bars(11.0, 5.0, 10.0))) == [11.0, 5.0, 10.0]


def test_a_spike_between_closes_that_disagree_is_a_real_move():
    # BTC-USD on 2015-01-12: 360, 184, 260. The neighbours are 38% apart.
    assert _closes(coinbase.bad_prints("X", _bars(360.0, 100.0, 260.0))) == [360.0, 100.0, 260.0]
    # Just over 10% apart is too far; exactly 10% agrees.
    assert _closes(coinbase.bad_prints("X", _bars(10.0, 30.0, 11.01))) == [10.0, 30.0, 11.01]
    assert _closes(coinbase.bad_prints("X", _bars(10.0, 30.0, 11.0))) == [10.0, 11.0]


def test_the_first_and_last_bars_and_two_bad_prints_in_a_row_stay():
    assert coinbase.bad_prints("X", []) == []
    assert _closes(coinbase.bad_prints("X", _bars(50.0))) == [50.0]
    assert _closes(coinbase.bad_prints("X", _bars(50.0, 10.0))) == [50.0, 10.0]
    for closes in ([50.0, 10.0, 10.0, 50.0], [10.0, 50.0, 50.0, 10.0]):
        assert _closes(coinbase.bad_prints("X", _bars(*closes))) == closes


def test_a_pull_drops_a_bad_print(caplog):
    first = (NOW - timedelta(hours=6)).replace(minute=0)
    start = int(first.timestamp())
    closes = [15.86, 15.86, 50.18, 15.86, 16.0]
    candles = [[start + i * 3600, c, c, c, c, 1.0] for i, c in enumerate(closes)]
    with caplog.at_level("WARNING", logger="open_familyoffice.data.markets.coinbase"):
        bars = coinbase.fetch("BTC-USD", HOURLY, None, read=Fake({"BTC-USD": candles}, PRODUCTS),
                              now=NOW)  # fmt: skip
    assert _closes(bars) == [15.86, 15.86, 15.86, 16.0]
    assert len(caplog.messages) == 1 and caplog.messages[0].startswith("coinbase BTC-USD: dropped")


def test_fetch_uses_utc_clock_when_now_is_none_and_empty_run_one(monkeypatch):
    last = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    assert coinbase.fetch("BTC-USD", DAILY, last, read=Fake({}, PRODUCTS)) == []
    monkeypatch.setattr(coinbase, "EMPTY_RUN", 1)
    old = _daily(NOW.replace(hour=0) - timedelta(days=15), 2)
    bars = coinbase.fetch("BTC-USD", DAILY, None, read=Fake({"BTC-USD": old}, PRODUCTS), now=NOW)
    assert len(bars) == 2
