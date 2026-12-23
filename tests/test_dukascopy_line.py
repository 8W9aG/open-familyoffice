"""One kept-alive connection to Dukascopy's datafeed (#3845)."""

import http.client
import math
import urllib.error

import pytest

from open_familyoffice.data import dukascopy_line as dk
from open_familyoffice.data.markets import web
from tests.dukascopy_host import Host, Reply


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


@pytest.mark.parametrize(("body", "last"), [(b"data", True), (b"data" * 3, False)])
def test_a_connection_with_an_unread_or_last_reply_is_closed(monkeypatch, body, last):
    monkeypatch.setattr(dk, "MAX_BYTES", 10)
    line = dk.Line()
    host = Host(monkeypatch, Reply(body, will_close=last))
    assert line.read("x", math.inf) == body[:11]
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
    "error",
    [OSError("reset"), http.client.BadStatusLine("?"), None],  # None: a 503
)
def test_get_gives_up_after_its_retries(monkeypatch, error):
    host = Host(monkeypatch, error or Reply(status=503))
    with pytest.raises(dk.FAILURES):
        dk.get("x", line=dk.Line())
    assert host.sleeps == [dk.WAIT * n for n in range(1, dk.RETRIES + 1)]


@pytest.mark.parametrize("error", [OSError("timed out"), None])  # None: a 503)
def test_get_stops_at_its_deadline(monkeypatch, error):
    host = Host(monkeypatch, error or Reply(status=503), took=50.0)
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
