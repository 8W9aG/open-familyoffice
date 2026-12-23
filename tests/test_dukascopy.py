"""Dukascopy's hourly mid bars of a currency pair, from its free datafeed (#3287)."""

import http.client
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
    """A reply of the feed. ``length`` counts the bytes still to come, as http.client's does."""

    def __init__(self, body=b"", status=200, will_close=False, missing=0):
        super().__init__(body)
        self.status, self.reason, self.headers = status, "busy", {}
        self.will_close, self.length, self.sizes = will_close, len(body) + missing, []

    def read1(self, size=-1):
        self.sizes.append(size)
        chunk = super().read1(size)
        self.length -= len(chunk)
        return chunk


class Host:
    """The feed's host. Each request takes its next answer: a reply, or an error to raise.

    A clock that only a sleep or an answer moves gives the time.
    """

    def __init__(self, monkeypatch, *answers, took=0.0):
        self.answers, self.took, self.now = list(answers), took, 1000.0
        self.sleeps, self.timeouts, self.opened, self.requests = [], [], [], []
        monkeypatch.setattr(dk.time, "monotonic", lambda: self.now)
        monkeypatch.setattr(dk.time, "sleep", self.sleep)
        monkeypatch.setattr(dk.http.client, "HTTPSConnection", self.connection)

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds

    def connection(self, host, timeout):
        assert host == "datafeed.dukascopy.com"
        self.opened.append(Connection(self, timeout))
        return self.opened[-1]


class Connection:
    """One connection to :class:`Host`, which must not be used before its reply is closed."""

    def __init__(self, host, timeout):
        self.host, self.timeout, self.sock = host, timeout, None
        self.closed, self.reply = False, None

    def connect(self):
        self.sock = self

    def settimeout(self, seconds):
        self.timeout = seconds

    def request(self, method, path, headers):
        assert self.sock is self and not self.closed
        assert self.reply is None or self.reply.closed
        self.host.requests.append((method, path, headers))
        self.host.timeouts.append(self.timeout)

    def getresponse(self):
        host = self.host
        host.now += min(host.took, self.timeout)
        answer = host.answers.pop(0) if len(host.answers) > 1 else host.answers[0]
        if isinstance(answer, BaseException):
            raise answer
        self.reply = answer
        return answer

    def close(self):
        self.closed = True


def test_get_retries_then_returns_the_file_or_none(monkeypatch):
    line = dk.Line()
    host = Host(monkeypatch, OSError("reset"), Reply(status=503), Reply(b"data"),
                Reply(b"no such file", status=404))  # fmt: skip
    path = "EURUSD/2024/00/BID_candles_hour_1.bi5"
    assert dk.get(path, line=line) == b"data"
    assert host.requests == [("GET", f"/datafeed/{path}", {"User-Agent": web.AGENT})] * 3
    assert host.timeouts == [dk.TIMEOUT] * 3
    assert host.sleeps == [dk.WAIT, 2 * dk.WAIT]
    assert dk.get("x", line=line) is None
    assert [c.closed for c in host.opened] == [True, True, False]  # a 404 keeps the connection


def test_files_share_one_connection_until_it_is_idle(monkeypatch):
    line = dk.Line()
    host = Host(monkeypatch, *(Reply(b) for b in (b"a", b"b", b"c", b"d")))
    assert not line.ready()
    assert dk.get("a", line=line) == b"a" and line.ready()
    host.now += dk.IDLE - 1
    assert dk.get("b", deadline=host.now + 5, line=line) == b"b"
    assert len(host.opened) == 1 and host.timeouts == [dk.TIMEOUT, 5.0]
    host.now += dk.IDLE
    assert not line.ready()
    assert dk.get("c", line=line) == b"c"
    assert [c.closed for c in host.opened] == [True, False]
    assert host.sleeps == []


def test_a_pull_reads_over_the_shared_connection(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    monkeypatch.setattr(dk.LINE, "connection", None)
    host = Host(monkeypatch, Reply(status=404))
    now = datetime(2024, 2, 2, 15, 5, tzinfo=UTC)
    host.answers = [Reply(status=404) for _ in range(10)]
    for pair in ("EURUSD", "USDJPY"):
        assert dk.fetch(pair, HOURLY, "2024-02-02T13:00:00+00:00", now=now) == []
    assert len(host.requests) == 10 and host.opened == [dk.LINE.connection]


def test_a_kept_connection_that_the_feed_closed_is_opened_again_at_once(monkeypatch):
    line = dk.Line()
    gone = http.client.RemoteDisconnected("closed")
    host = Host(monkeypatch, Reply(b"a"), gone, Reply(b"b"))
    assert dk.get("a", line=line) == b"a"
    assert dk.get("b", line=line) == b"b"
    assert host.sleeps == [0.0] and len(host.opened) == 2


def test_an_error_status_on_a_kept_connection_waits(monkeypatch):
    line = dk.Line()
    host = Host(monkeypatch, Reply(b"a"), Reply(status=503), Reply(b"b"))
    assert dk.get("a", line=line) == b"a"
    assert dk.get("b", line=line) == b"b"
    assert host.sleeps == [dk.WAIT] and len(host.opened) == 2


@pytest.mark.parametrize("reply", [Reply(b"data", will_close=True), Reply(b"data" * 3)])
def test_a_connection_with_an_unread_or_last_reply_is_closed(monkeypatch, reply):
    monkeypatch.setattr(dk, "MAX_BYTES", 10)
    line = dk.Line()
    host = Host(monkeypatch, reply)
    assert line.read("x", math.inf) == b"datadatadat"[: 4 if reply.will_close else 11]
    assert host.opened[0].closed and line.connection is None


def test_a_reply_of_exactly_the_cap_keeps_the_connection(monkeypatch):
    monkeypatch.setattr(dk, "MAX_BYTES", 4)
    line = dk.Line()
    host = Host(monkeypatch, Reply(b"data"))
    assert line.read("x", math.inf) == b"data"
    assert line.connection is host.opened[0] and not host.opened[0].closed


def test_a_stop_in_a_read_closes_the_connection(monkeypatch):
    class Stop(BaseException):
        """As time_limit's stop: no fetcher catches it."""

    line = dk.Line()
    host = Host(monkeypatch, Reply(b"a"), Stop())
    assert dk.get("a", line=line) == b"a"
    with pytest.raises(Stop):
        dk.get("b", line=line)
    assert host.opened[0].closed and line.connection is None and host.sleeps == []


def test_an_error_status_names_the_file(monkeypatch):
    Host(monkeypatch, Reply(status=503))
    with pytest.raises(urllib.error.HTTPError, match="^HTTP Error 503: busy$") as raised:
        dk.Line().read("x", math.inf)
    assert raised.value.url == "https://datafeed.dukascopy.com/datafeed/x"
    assert raised.value.headers == {}


def test_a_body_is_read_in_parts_to_one_byte_past_the_cap(monkeypatch):
    monkeypatch.setattr(dk, "MAX_BYTES", 10)
    monkeypatch.setattr(dk.web, "CHUNK", 4)
    long = Reply(b"x" * 20)
    assert dk._body(long, "x", math.inf) == b"x" * 11
    assert long.sizes == [4, 4, 3, 0]  # the read of 0 bytes ends the loop
    assert dk._body(Reply(b"x" * 10), "x", math.inf) == b"x" * 10


@pytest.mark.parametrize("size", [3, 10])  # 10 is the cap
def test_a_cut_body_is_an_error(monkeypatch, size):
    monkeypatch.setattr(dk, "MAX_BYTES", 10)
    with pytest.raises(ConnectionResetError, match="^dukascopy: x ended 1 bytes early$"):
        dk._body(Reply(b"x" * size, missing=1), "x", math.inf)


def test_a_slow_body_stops_at_the_deadline(monkeypatch):
    class Slow(Reply):
        def read1(self, size=-1):
            host.now += 10.0
            return super().read1(1)

    host = Host(monkeypatch, Slow(b"x" * 100))
    with pytest.raises(TimeoutError, match="^dukascopy: no time left to read x$"):
        dk.get("x", deadline=1030.0, line=dk.Line())
    assert host.now == 1030.0  # and no pause or second try
    assert dk._body(Slow(b"xy"), "x", 1060.1) == b"xy"


@pytest.mark.parametrize(
    "error", [OSError("reset"), http.client.BadStatusLine("?"), Reply(status=503)]
)
def test_get_gives_up_after_its_retries(monkeypatch, error):
    host = Host(monkeypatch, error)
    with pytest.raises(dk.FAILURES):
        dk.get("x", line=dk.Line())
    assert host.sleeps == [dk.WAIT * n for n in range(1, dk.RETRIES + 1)]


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
    list(dk.day_bars("EURUSD", day, until, feed, 1e5, datetime(2024, 1, 30, 22, tzinfo=UTC)))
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
    assert list(dk.day_bars("EURUSD", date(2024, 1, 6), sunday, feed, 1e5)) == []
    assert feed.paths == []


@pytest.mark.parametrize("error", [OSError("timed out"), Reply(status=503)])
def test_get_stops_at_its_deadline(monkeypatch, error):
    host = Host(monkeypatch, error, took=50.0)
    with pytest.raises(OSError):
        dk.get("x", deadline=1120.0, line=dk.Line())
    # 50 s, a pause of 10 s, 50 s, and then a pause of 20 s would pass the deadline.
    assert host.timeouts == [60.0, 60.0] and host.now == 1110.0
    host.now, host.took = 1085.0, 25.0
    with pytest.raises(OSError):
        dk.get("x", deadline=1120.0, line=dk.Line())
    assert host.timeouts[2:] == [35.0] and host.now == 1110.0  # 10 s more is the deadline
    host.now = 1120.0
    with pytest.raises(TimeoutError, match="^dukascopy: no time left to read x$"):
        dk.get("x", deadline=1120.0, line=dk.Line())
    assert len(host.timeouts) == 3


def test_only_a_later_pull_has_a_budget(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    monkeypatch.setattr(dk.LINE, "connection", None)
    host = Host(monkeypatch, OSError("timed out"), took=60.0)
    now = datetime(2024, 2, 2, 15, 5, tzinfo=UTC)
    with pytest.raises(OSError, match="timed out"):
        dk.fetch("EURUSD", HOURLY, "2024-02-02T13:00:00+00:00", now=now)
    assert host.timeouts == [60.0, 50.0] and host.now == 1000.0 + dk.BUDGET
    host.timeouts.clear()
    with pytest.raises(OSError, match="timed out"):
        dk.fetch("EURUSD", HOURLY, None, now=now)
    assert len(host.timeouts) == dk.RETRIES + 1


class Failing(Feed):
    """A datafeed that fails at one path."""

    def __init__(self, files, at, error):
        super().__init__(files)
        self.at, self.error = at, error

    def __call__(self, path):
        if path == self.at:
            raise self.error
        return super().__call__(path)


@pytest.mark.parametrize("error", [TimeoutError("late"), http.client.BadStatusLine("?")])
def test_a_later_pull_that_fails_keeps_the_bars_before_the_failure(monkeypatch, error):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    folder = "EURUSD/2024/01/02/"
    files = {f"{folder}{h:02d}h_ticks.bi5": _ticks([(0, 110002, 110000, 1.0, 1.0)])
             for h in range(10, 15)}  # fmt: skip
    feed = Failing(files, f"{folder}13h_ticks.bi5", error)
    now = datetime(2024, 2, 2, 15, 5, tzinfo=UTC)

    def pull(last):
        return [b.time[11:13] for b in dk.fetch("EURUSD", HOURLY, last, read=feed, now=now)]

    assert pull("2024-02-02T11:00:00+00:00") == ["10", "11", "12"]
    assert f"{folder}14h_ticks.bi5" not in feed.paths  # it never skips past the failure
    with pytest.raises(type(error)):
        pull("2024-02-02T12:00:00+00:00")  # the newest bar read isn't new
    feed.at = f"{folder}10h_ticks.bi5"
    with pytest.raises(type(error)):
        pull("2024-02-02T12:00:00+00:00")  # no bar at all


def test_a_first_pull_that_fails_keeps_nothing(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    files = _month("EURUSD", dk.FIRST, [(0, 100000, 100000, 100000, 100000, 1.0)],
                   [(0, 100000, 100000, 100000, 100000, 1.0)])  # fmt: skip
    feed = Failing(files, "EURUSD/2003/05/BID_candles_hour_1.bi5", TimeoutError("late"))
    with pytest.raises(TimeoutError, match="late"):
        dk.fetch("EURUSD", HOURLY, None, read=feed, now=datetime(2003, 8, 1, tzinfo=UTC))
    assert "EURUSD/2003/04/ASK_candles_hour_1.bi5" in feed.paths  # May was read


def test_a_pull_with_no_time_given_reads_up_to_now(monkeypatch):
    monkeypatch.setattr(dk, "Progress", lambda *a: type("P", (), {"step": lambda s: None})())
    last = datetime.now(UTC) - timedelta(days=1)
    assert dk.fetch("EURUSD", HOURLY, last.isoformat(), read=Feed({})) == []
