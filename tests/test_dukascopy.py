"""Dukascopy's hourly mid bars of a currency pair, from its free datafeed (#3287)."""

import io
import lzma
import math
import urllib.error
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.data import dukascopy as dk
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import FETCHERS, HOURLY_BACKFILL
from open_familyoffice.schedule import HOURLY

T0 = datetime(2024, 1, 1, tzinfo=UTC)


def _candles(rows):
    """A candle file: each row is (seconds, open, close, low, high, volume) in points."""
    return lzma.compress(b"".join(dk.CANDLE.pack(*r) for r in rows))


def _ticks(rows):
    """A tick file: each row is (milliseconds, ask, bid, ask volume, bid volume)."""
    return lzma.compress(b"".join(dk.TICK.pack(*r) for r in rows))


class Feed:
    """The datafeed: files by path. Records each path read. A missing path is a 404."""

    def __init__(self, files):
        self.files, self.paths = files, []

    def __call__(self, path):
        self.paths.append(path)
        return self.files.get(path)


def test_unpack_reads_records_and_refuses_bad_files():
    assert dk.unpack(b"", dk.CANDLE) == []
    assert dk.unpack(_candles([(0, 1, 2, 3, 4, 5.0)]), dk.CANDLE) == [(0, 1, 2, 3, 4, 5.0)]
    with pytest.raises(ValueError, match="whole 24-byte records"):
        dk.unpack(lzma.compress(b"x" * 25), dk.CANDLE)


def test_unpack_refuses_a_file_that_unpacks_too_large(monkeypatch):
    monkeypatch.setattr(dk, "MAX_BYTES", 48)
    assert len(dk.unpack(lzma.compress(bytes(48)), dk.CANDLE)) == 2
    with pytest.raises(ValueError, match="more than 48 bytes"):
        dk.unpack(lzma.compress(bytes(72)), dk.CANDLE)


def test_candles_scale_points_and_stamp_from_the_files_start():
    (start, values), = dk.candles(_candles([(3600, 110000, 110500, 109000, 111000, 2.5)]),
                                  T0, 1e5)  # fmt: skip
    assert start == T0 + timedelta(hours=1)
    assert values == {"Open": 1.1, "Close": 1.105, "Low": 1.09, "High": 1.11, "Volume": 2.5}


def test_hours_join_minutes_into_hourly_candles():
    def row(minute, o, h, lo, c, v):
        return T0 + timedelta(minutes=minute), {"Open": o, "High": h, "Low": lo, "Close": c,
                                                "Volume": v}  # fmt: skip

    rows = [row(0, 1, 3, 1, 2, 1), row(1, 2, 5, 0.5, 4, 2), row(59.99, 4, 4, 4, 3, 1),
            row(60, 7, 8, 6, 7, 1)]  # fmt: skip
    assert dk.hours(rows) == [
        (T0, {"Open": 1, "High": 5, "Low": 0.5, "Close": 3, "Volume": 4}),
        (T0 + timedelta(hours=1), {"Open": 7, "High": 8, "Low": 6, "Close": 7, "Volume": 1}),
    ]


def test_ticks_make_each_sides_candle():
    packed = _ticks([(1000, 1002, 1000, 1.0, 2.0), (2000, 1006, 1004, 0.5, 0.5),
                     (3000, 1003, 999, 1.0, 1.0)])  # fmt: skip
    sides = dk.ticks(packed, T0, 1e3)
    assert sides["ASK"] == [(T0, {"Open": 1.002, "High": 1.006, "Low": 1.002, "Close": 1.003,
                                  "Volume": 2.5})]  # fmt: skip
    assert sides["BID"] == [(T0, {"Open": 1.0, "High": 1.004, "Low": 0.999, "Close": 0.999,
                                  "Volume": 3.5})]  # fmt: skip
    assert dk.ticks(b"", T0, 1e3) == {"ASK": [], "BID": []}


def test_mid_averages_the_sides_and_drops_empty_and_one_sided_hours():
    def candle(hour, price, volume):
        return T0 + timedelta(hours=hour), {"Open": price, "High": price + 2, "Low": price - 2,
                                            "Close": price + 1, "Volume": volume}  # fmt: skip

    sides = {"BID": [candle(1, 10, 1), candle(0, 10, 0), candle(2, 10, 0), candle(3, 10, 1)],
             "ASK": [candle(1, 12, 3), candle(0, 12, 0), candle(2, 12, 1),
                     candle(4, 12, 1)]}  # fmt: skip
    bars = dk.mid(sides)
    assert [b.time for b in bars] == [(T0 + timedelta(hours=h)).isoformat() for h in (1, 2)]
    assert bars[0].values == {"Open": 11, "Close": 12, "Low": 9, "High": 13, "Volume": 4,
                              "Spread": 2}  # fmt: skip
    assert dk.mid({}) == []


def test_mid_drops_an_hour_that_is_not_finite():
    hour = {"Open": float("nan"), "High": 1, "Low": 1, "Close": 1, "Volume": 1}
    assert dk.mid({"BID": [(T0, hour)], "ASK": [(T0, hour)]}) == []


def test_months_and_folders():
    assert dk.months(date(2024, 1, 31), date(2024, 3, 1)) == [
        date(2024, 1, 1), date(2024, 2, 1), date(2024, 3, 1)]  # fmt: skip
    assert dk.months(date(2024, 3, 5), date(2024, 2, 1)) == []
    assert dk.folder("USDJPY", date(2003, 5, 4)) == "USDJPY/2003/04/"


def _month(symbol, month, rows_bid, rows_ask):
    path = dk.folder(symbol, month)
    return {f"{path}BID_candles_hour_1.bi5": _candles(rows_bid),
            f"{path}ASK_candles_hour_1.bi5": _candles(rows_ask)}  # fmt: skip


def _day(symbol, day, rows_bid, rows_ask):
    path = f"{dk.folder(symbol, day)}{day.day:02d}/"
    return {f"{path}BID_candles_min_1.bi5": _candles(rows_bid),
            f"{path}ASK_candles_min_1.bi5": _candles(rows_ask)}  # fmt: skip


def test_fetch_reads_months_then_days_then_todays_ticks(monkeypatch):
    progress = []

    def made(*args):
        progress.append(args)
        return type("P", (), {"step": lambda s: None})()

    monkeypatch.setattr(dk, "Progress", made)
    now = datetime(2024, 2, 2, 2, tzinfo=UTC)  # the 01:00 bar has just closed
    files = _month("EURUSD", date(2024, 1, 1),
                   [(3600, 100000, 100010, 99990, 100020, 1.0)],
                   [(3600, 100002, 100012, 99992, 100022, 1.0)])  # fmt: skip
    # February has no month file: its first day is read from minutes, today from ticks.
    files |= _day("EURUSD", date(2024, 2, 1),
                  [(60, 110000, 110000, 110000, 110000, 1.0),
                   (120, 110000, 110010, 109990, 110020, 1.0)],
                  [(60, 110002, 110002, 110002, 110002, 1.0)])  # fmt: skip
    files["EURUSD/2024/01/02/00h_ticks.bi5"] = _ticks([(0, 120002, 120000, 1.0, 1.0)])
    files["EURUSD/2024/01/02/01h_ticks.bi5"] = _ticks([(0, 125002, 125000, 1.0, 1.0)])
    files["EURUSD/2024/01/02/02h_ticks.bi5"] = _ticks([(0, 130002, 130000, 1.0, 1.0)])
    feed = Feed(files)
    bars = dk.fetch("EURUSD", HOURLY, None, read=feed, now=now)
    assert [b.time for b in bars] == ["2024-01-01T01:00:00+00:00", "2024-02-01T00:00:00+00:00",
                                      "2024-02-02T00:00:00+00:00",
                                      "2024-02-02T01:00:00+00:00"]  # fmt: skip
    closes = pytest.approx([1.00011, 1.10006, 1.20001, 1.25001])
    assert [b.values["Close"] for b in bars] == closes
    assert progress == [("Dukascopy months read for EURUSD", 250)]
    # No request for 2003's months before the pair's history, beyond their month files.
    assert "EURUSD/2024/01/02/02h_ticks.bi5" not in feed.paths  # the hour still open
    assert "EURUSD/2024/01/02/01h_ticks.bi5" in feed.paths
    assert not any(p.startswith("EURUSD/2003/04/0") for p in feed.paths)
    assert feed.paths.count("EURUSD/2003/04/BID_candles_hour_1.bi5") == 1


def test_fetch_reads_a_recent_month_with_no_file_day_by_day(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    now = datetime(2024, 2, 1, 1, 5, tzinfo=UTC)
    files = _day("USDJPY", date(2024, 1, 31), [(0, 150000, 150000, 150000, 150000, 1.0)],
                 [(0, 150010, 150010, 150010, 150010, 1.0)])  # fmt: skip
    files["USDJPY/2024/01/01/00h_ticks.bi5"] = _ticks([(0, 151002, 151000, 1.0, 1.0)])
    feed = Feed(files)
    bars = dk.fetch("USDJPY", HOURLY, "2024-01-31T04:00:00+00:00", read=feed, now=now)
    assert [b.time for b in bars] == ["2024-02-01T00:00:00+00:00"]  # Jan 31 00:00 is before it
    bars = dk.fetch("USDJPY", HOURLY, "2024-01-31T02:00:00+00:00", read=feed, now=now)
    assert feed.paths[0] == "USDJPY/2024/00/BID_candles_hour_1.bi5"
    assert [b.time for b in bars] == ["2024-01-31T00:00:00+00:00", "2024-02-01T00:00:00+00:00"]
    assert bars[0].values["Open"] == bars[0].values["Close"] == pytest.approx(150.005)


def test_fetch_refuses_daily_bars_and_is_registered():
    with pytest.raises(ValueError, match="hourly bars"):
        dk.fetch("EURUSD", "daily", None, read=Feed({}))
    assert FETCHERS[dk.DATASET] is dk.fetch
    assert HOURLY_BACKFILL[dk.DATASET] == timedelta(hours=1)


class Reply(io.BytesIO):
    sizes: list = []

    def read1(self, size=-1):
        self.sizes.append(size)
        return super().read1(size)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_get_retries_then_returns_the_file_or_none(monkeypatch):
    calls, sleeps = [], []
    replies = [OSError("reset"), urllib.error.HTTPError("u", 503, "busy", {}, None), b"data"]

    def urlopen(request, timeout):
        calls.append((request.full_url, timeout))
        assert request.get_header("User-agent") == web.AGENT
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return Reply(reply)

    monkeypatch.setattr(dk.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(dk.time, "sleep", sleeps.append)
    assert dk.get("EURUSD/2024/00/BID_candles_hour_1.bi5") == b"data"
    assert calls[0] == (dk.URL + "EURUSD/2024/00/BID_candles_hour_1.bi5", dk.TIMEOUT)
    assert sleeps == [dk.WAIT, 2 * dk.WAIT]
    replies.append(urllib.error.HTTPError("u", 404, "none", {}, None))
    assert dk.get("x") is None


def test_a_body_is_read_in_parts_to_one_byte_past_the_cap(monkeypatch):
    monkeypatch.setattr(dk, "MAX_BYTES", 10)
    monkeypatch.setattr(dk.web, "CHUNK", 4)
    Reply.sizes.clear()
    assert dk._body(Reply(b"x" * 20), "x", math.inf) == b"x" * 11
    assert Reply.sizes == [4, 4, 3, 0]  # the read of 0 bytes ends the loop
    assert dk._body(Reply(b"x" * 10), "x", math.inf) == b"x" * 10


def test_a_slow_body_stops_at_the_deadline(monkeypatch):
    clock = Clock(monkeypatch, took=0.0)

    class Slow(Reply):
        def read1(self, size=-1):
            clock.now += 10.0
            return super().read1(1)

    monkeypatch.setattr(dk.urllib.request, "urlopen", lambda *_, **__: Slow(b"x" * 100))
    with pytest.raises(TimeoutError, match="^dukascopy: no time left to read x$"):
        dk.get("x", deadline=1030.0)
    assert clock.now == 1030.0  # and no pause or second try
    assert dk._body(Slow(b"xy"), "x", 1060.1) == b"xy"


@pytest.mark.parametrize(
    "error", [OSError("reset"), urllib.error.HTTPError("u", 503, "busy", {}, None)]
)
def test_get_gives_up_after_its_retries(monkeypatch, error):
    def urlopen(request, timeout):
        raise error

    sleeps = []
    monkeypatch.setattr(dk.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(dk.time, "sleep", sleeps.append)
    with pytest.raises(OSError):
        dk.get("x")
    assert len(sleeps) == dk.RETRIES


@pytest.mark.parametrize("minute", [0, 30])  # 00:00 is the moment that January's 23:00 closes
def test_fetch_reads_a_month_file_once_its_last_hour_has_closed(monkeypatch, minute):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    now = datetime(2024, 2, 1, 0, minute, tzinfo=UTC)  # January's last hour, 23:00, has closed
    files = _month("EURUSD", date(2024, 1, 1), [(2674800, 100000, 100010, 99990, 100020, 1.0)],
                   [(2674800, 100002, 100012, 99992, 100022, 1.0)])  # fmt: skip
    feed = Feed(files)
    bars = dk.fetch("EURUSD", HOURLY, "2024-01-31T22:00:00+00:00", read=feed, now=now)
    assert [b.time for b in bars] == ["2024-01-31T23:00:00+00:00"]
    assert feed.paths == ["EURUSD/2024/00/BID_candles_hour_1.bi5",
                          "EURUSD/2024/00/ASK_candles_hour_1.bi5"]  # fmt: skip


def test_a_day_is_read_from_its_minute_files_once_it_has_ended():
    day = date(2024, 2, 1)
    feed = Feed(_day("EURUSD", day, [(0, 110000, 110000, 110000, 110000, 1.0)],
                     [(0, 110002, 110002, 110002, 110002, 1.0)]))  # fmt: skip
    ended = datetime(2024, 2, 2, tzinfo=UTC) - dk.HOUR  # the pull runs at 00:00 the next day
    assert [b.time for b in dk.day_bars("EURUSD", day, ended, feed, 1e5)] == [
        "2024-02-01T00:00:00+00:00"]  # fmt: skip
    assert feed.paths[0] == "EURUSD/2024/01/01/BID_candles_min_1.bi5"


def test_a_day_with_no_minute_files_reads_only_its_own_hours():
    day = date(2024, 1, 31)
    feed = Feed({"EURUSD/2024/00/31/00h_ticks.bi5": _ticks([(0, 110002, 110000, 1.0, 1.0)])})
    until = datetime(2024, 2, 1, 5, tzinfo=UTC)
    assert [b.time for b in dk.day_bars("EURUSD", day, until, feed, 1e5)] == [
        "2024-01-31T00:00:00+00:00"]  # fmt: skip
    assert len(feed.paths) == 1 + 24  # the missing BID minute file, then each hour's ticks


def test_a_later_pull_reads_only_the_ticks_from_its_start_hour():
    day = date(2024, 1, 31)
    feed = Feed(
        {
            "EURUSD/2024/00/31/04h_ticks.bi5": _ticks([(0, 110002, 110000, 1.0, 1.0)]),
            "EURUSD/2024/00/31/05h_ticks.bi5": _ticks([(0, 120002, 120000, 1.0, 1.0)]),
        }
    )
    until = datetime(2024, 1, 31, 5, tzinfo=UTC)
    since = datetime(2024, 1, 31, 4, 30, 5, 7, tzinfo=UTC)  # the bars start on the hour
    bars = dk.day_bars("EURUSD", day, until, feed, 1e5, since)
    assert [b.time for b in bars] == ["2024-01-31T04:00:00+00:00", "2024-01-31T05:00:00+00:00"]
    assert feed.paths == ["EURUSD/2024/00/31/04h_ticks.bi5", "EURUSD/2024/00/31/05h_ticks.bi5"]


def test_a_since_before_the_day_reads_the_day_from_its_first_hour():
    day = date(2024, 1, 31)
    feed = Feed({})
    until = datetime(2024, 1, 31, 1, tzinfo=UTC)
    dk.day_bars("EURUSD", day, until, feed, 1e5, datetime(2024, 1, 30, 22, tzinfo=UTC))
    assert feed.paths == ["EURUSD/2024/00/31/00h_ticks.bi5", "EURUSD/2024/00/31/01h_ticks.bi5"]


def test_fetch_after_a_last_bar_reads_today_from_the_overlap(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    feed = Feed({})
    now = datetime(2024, 2, 2, 15, 5, tzinfo=UTC)
    dk.fetch("EURUSD", HOURLY, "2024-02-02T13:00:00+00:00", read=feed, now=now)
    assert feed.paths == [f"EURUSD/2024/01/02/{h:02d}h_ticks.bi5" for h in (10, 11, 12, 13, 14)]


def test_fetch_keeps_the_bars_of_each_month(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    files = _month("EURUSD", date(2024, 1, 1), [(0, 100000, 100000, 100000, 100000, 1.0)],
                   [(0, 100000, 100000, 100000, 100000, 1.0)])  # fmt: skip
    files |= _month("EURUSD", date(2024, 2, 1), [(0, 110000, 110000, 110000, 110000, 1.0)],
                    [(0, 110000, 110000, 110000, 110000, 1.0)])  # fmt: skip
    now = datetime(2024, 3, 1, 1, tzinfo=UTC)
    bars = dk.fetch("EURUSD", HOURLY, "2024-01-01T03:00:00+00:00", read=Feed(files), now=now)
    assert [b.time for b in bars] == ["2024-01-01T00:00:00+00:00", "2024-02-01T00:00:00+00:00"]


@pytest.mark.parametrize(("when", "shut"), [
    (datetime(2024, 1, 5, 21), False), (datetime(2024, 1, 5, 22), True),
    (datetime(2024, 1, 6, 0), True), (datetime(2024, 1, 6, 23), True),
    (datetime(2024, 1, 7, 20), True), (datetime(2024, 1, 7, 21), False),
    (datetime(2024, 1, 4, 22), False), (datetime(2024, 1, 8, 0), False),
])  # fmt: skip
def test_the_market_is_closed_from_friday_night_to_sunday_night(when, shut):
    assert dk.closed(when.replace(tzinfo=UTC)) is shut


def test_a_weekend_pull_reads_no_file_of_a_closed_hour(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    feed = Feed({})
    last = "2024-01-05T21:00:00+00:00"  # a Friday's last bar
    sunday = datetime(2024, 1, 7, 22, 5, tzinfo=UTC)
    dk.fetch("EURUSD", HOURLY, last, read=feed, now=sunday)
    friday = "EURUSD/2024/00/05/"
    assert feed.paths == [f"{friday}BID_candles_min_1.bi5",
                          *(f"{friday}{h}h_ticks.bi5" for h in (18, 19, 20, 21)),
                          "EURUSD/2024/00/07/21h_ticks.bi5"]  # fmt: skip
    feed.paths.clear()
    assert dk.day_bars("EURUSD", date(2024, 1, 6), sunday, feed, 1e5) == []
    assert feed.paths == []


class Clock:
    """A clock that only a sleep or a request moves."""

    def __init__(self, monkeypatch, took):
        self.now, self.took, self.timeouts = 1000.0, took, []
        monkeypatch.setattr(dk.time, "monotonic", lambda: self.now)
        monkeypatch.setattr(dk.time, "sleep", self.sleep)
        monkeypatch.setattr(dk.urllib.request, "urlopen", self.urlopen)

    def sleep(self, seconds):
        self.now += seconds

    def urlopen(self, _request, timeout):
        self.timeouts.append(timeout)
        self.now += min(self.took, timeout)
        raise self.error

    error: Exception = OSError("timed out")


@pytest.mark.parametrize(
    "error", [OSError("timed out"), urllib.error.HTTPError("u", 503, "busy", {}, None)]
)
def test_get_stops_at_its_deadline(monkeypatch, error):
    clock = Clock(monkeypatch, took=50.0)
    clock.error = error
    with pytest.raises(type(error)):
        dk.get("x", deadline=1120.0)
    # 50 s, a pause of 10 s, 50 s, and then a pause of 20 s would pass the deadline.
    assert clock.timeouts == [60.0, 60.0] and clock.now == 1110.0
    clock.now, clock.took = 1085.0, 25.0
    with pytest.raises(type(error)):
        dk.get("x", deadline=1120.0)
    assert clock.timeouts[2:] == [35.0] and clock.now == 1110.0  # 10 s more is the deadline
    clock.now = 1120.0
    with pytest.raises(TimeoutError, match="^dukascopy: no time left to read x$"):
        dk.get("x", deadline=1120.0)
    assert len(clock.timeouts) == 3


def test_only_a_later_pull_has_a_budget(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    clock = Clock(monkeypatch, took=60.0)
    now = datetime(2024, 2, 2, 15, 5, tzinfo=UTC)
    with pytest.raises(OSError, match="timed out"):
        dk.fetch("EURUSD", HOURLY, "2024-02-02T13:00:00+00:00", now=now)
    assert clock.timeouts == [60.0, 50.0] and clock.now == 1000.0 + dk.BUDGET
    clock.timeouts.clear()
    with pytest.raises(OSError, match="timed out"):
        dk.fetch("EURUSD", HOURLY, None, now=now)
    assert len(clock.timeouts) == dk.RETRIES + 1


def test_a_pause_that_ends_before_the_deadline_is_not_late(monkeypatch):
    Clock(monkeypatch, took=0.0)  # the time is 1000 s, and the first pause is 10 s
    assert not dk._late(0, 1011.0) and dk._late(0, 1010.0)
    assert not dk._late(1, 1021.0) and dk._late(1, 1020.0)


def test_a_pull_with_no_time_given_reads_up_to_now(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    last = datetime.now(UTC) - timedelta(days=1)
    assert dk.fetch("EURUSD", HOURLY, last.isoformat(), read=Feed({})) == []
