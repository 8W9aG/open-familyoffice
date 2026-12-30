"""The limit on the time that a source can take from one tick (#3624)."""

import signal
import time
from datetime import UTC, datetime

import pytest

from open_familyoffice.storage import time_limit
from open_familyoffice.storage.time_limit import SourceHung, SourceLimit, held
from open_familyoffice.store.records import line_text
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source


@pytest.fixture(autouse=True)
def the_timer_is_left_as_it_was():
    before = signal.getsignal(signal.SIGALRM)
    yield
    assert signal.getsignal(signal.SIGALRM) is before
    assert signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0)


def test_a_block_that_ends_in_time_is_left_alone():
    before = time.monotonic()
    with time_limit.time_limit(900):
        delay, again = signal.getitimer(signal.ITIMER_REAL)
        assert 900 - (time.monotonic() - before) <= delay <= 900 and again == time_limit.AGAIN


def test_a_block_that_hangs_is_stopped_through_its_own_retries():
    tries = []
    with pytest.raises(SourceHung, match=r"^stopped after 900 s$"), time_limit.time_limit(900):
        while True:
            try:
                tries.append(1)
                signal.setitimer(signal.ITIMER_REAL, 0.01)  # the limit's timer, brought forward
                time.sleep(3600)
            except Exception:  # noqa: BLE001, S110  (as a fetcher that tries again)
                pass
    assert tries == [1]


def _sleep_unheld():
    """Hang with no hold, inside a block of :func:`held`."""
    try:
        time_limit._holds -= 1
        time.sleep(3600)
    finally:
        time_limit._holds += 1


def test_a_block_that_swallows_the_stop_still_fails(monkeypatch):
    monkeypatch.setattr(time_limit, "AGAIN", 0.05)
    swallowed = []
    # Under held(), a stop comes only in the sleep, however slow the rest is.
    with pytest.raises(SourceHung), time_limit.time_limit(0.05), held():
        for _ in range(2):  # the timer tries again
            try:
                _sleep_unheld()
            except BaseException as stop:  # noqa: BLE001
                swallowed.append(type(stop).__name__)
    assert swallowed == ["_Stop", "_Stop"]


def test_an_error_of_the_block_comes_out_as_it_is():
    with pytest.raises(KeyError), time_limit.time_limit(30):
        raise KeyError("x")


def test_a_held_block_is_not_stopped_until_it_ends(monkeypatch):
    monkeypatch.setattr(time_limit, "AGAIN", 0.05)
    done = []
    with pytest.raises(SourceHung), time_limit.time_limit(0.05):
        with held(), held():
            until = time.monotonic() + 0.3
            while time.monotonic() < until:
                time.sleep(0.01)
            done.append("written")
        time.sleep(60)
    assert done == ["written"]
    with pytest.raises(KeyError), held():
        raise KeyError("x")
    assert time_limit._holds == 0  # an error in the block frees it too


def test_the_store_holds_a_stop_back_while_it_writes(tmp_path, monkeypatch):
    seen = []

    def text(record):
        seen.append(time_limit._holds)
        return line_text(record)

    monkeypatch.setattr("open_familyoffice.store.store.line_text", text)
    now = datetime(2026, 1, 5, 10, 7, tzinfo=UTC)
    Store(tmp_path).record(
        Source("kalshi", "M"), [Bar("2026-01-05T00:00:00+00:00", {"v": 1.0})], now
    )
    assert seen == [1] and time_limit._holds == 0


class Clock:
    """A clock that a fetch moves on."""

    def __init__(self, monkeypatch):
        self.now = 1000.0
        self.limits = []
        monkeypatch.setattr(time_limit.time, "monotonic", lambda: self.now)
        real = time_limit.time_limit

        def limited(seconds):
            self.limits.append(seconds)
            return real(seconds)

        monkeypatch.setattr(time_limit, "time_limit", limited)

    def takes(self, seconds, error=None):
        def fetch(symbol, *, root=None):
            self.now += seconds
            if error:
                raise error
            return symbol, root

        return fetch


def test_failed_fetches_use_up_a_source_s_time_and_good_ones_do_not(monkeypatch):
    clock, limit = Clock(monkeypatch), SourceLimit(100)
    good = limit.guard("kalshi", clock.takes(90))
    bad = limit.guard("kalshi", clock.takes(40, OSError("down")))
    assert good("A", root="r") == ("A", "r") and good("B") == ("B", None)
    for _ in range(3):  # 40, 80, then 120 of 100 seconds
        with pytest.raises(OSError, match="down"):
            bad("C")
    assert clock.limits == [100, 100, 100, 60, 20]
    with pytest.raises(SourceHung, match=r"^kalshi lost 100 s in this tick$"):
        good("A")
    assert len(clock.limits) == 5  # it wasn't called
    assert limit.guard("fred", clock.takes(1))("X") == ("X", None)  # another source has its own


def test_each_family_of_the_macro_calendar_has_its_own_time(monkeypatch):  # #4522
    clock, limit = Clock(monkeypatch), SourceLimit(100)
    bad = limit.guard("macro-calendar", clock.takes(100, OSError("down")))
    good = limit.guard("macro-calendar", clock.takes(1))
    with pytest.raises(OSError, match="down"):
        bad("ecb.rate")
    with pytest.raises(SourceHung, match=r"^macro-calendar/ecb lost 100 s in this tick$"):
        good("ecb.decision")
    assert good("boe.rate") == ("boe.rate", None)
    assert limit.lost == {"macro-calendar/ecb": 100}
    limit.guard("kalshi", clock.takes(1))("ecb.rate")  # another dataset has one time for all
    with pytest.raises(OSError, match="down"):
        limit.guard("kalshi", clock.takes(100, OSError("down")))("ecb.rate")
    assert limit.lost["kalshi"] == 100


def test_a_source_with_exactly_no_time_left_is_not_called(monkeypatch):
    clock, limit = Clock(monkeypatch), SourceLimit(40)
    with pytest.raises(OSError, match="down"):
        limit.guard("kalshi", clock.takes(40, OSError("down")))("A")
    with pytest.raises(SourceHung):
        limit.guard("kalshi", clock.takes(1))("A")


def test_one_hang_uses_up_a_source_s_time():
    limit = SourceLimit(0.05)
    with pytest.raises(SourceHung, match="stopped after"):
        limit.guard("kalshi", time.sleep)(60)
    assert limit.lost == {"kalshi": 0.05}
    assert SourceLimit().seconds == time_limit.LIMIT == 900


def test_good_fetches_use_up_a_source_s_total(monkeypatch):  # #4805
    clock, limit = Clock(monkeypatch), SourceLimit(100, total=150)
    good = limit.guard("kalshi", clock.takes(60))
    assert good("A") == ("A", None) and good("B") == ("B", None) and good("C") == ("C", None)
    assert clock.limits == [100, 90, 30]  # what is left of the total, once it is less
    with pytest.raises(SourceHung, match=r"^kalshi used 150 s in this tick$"):
        good("D")
    assert limit.guard("fred", clock.takes(1))("X") == ("X", None)


def test_a_failed_fetch_counts_in_the_total_too(monkeypatch):
    clock, limit = Clock(monkeypatch), SourceLimit(100, total=150)
    with pytest.raises(OSError, match="down"):
        limit.guard("kalshi", clock.takes(70, OSError("down")))("A")
    good = limit.guard("kalshi", clock.takes(80))
    good("B")
    assert clock.limits == [100, 30]
    with pytest.raises(SourceHung, match=r"^kalshi used 150 s in this tick$"):
        good("C")


def test_a_slow_source_is_stopped_at_its_total():
    limit = SourceLimit(60, total=0.05)
    with pytest.raises(SourceHung, match=r"^stopped after 0 s$"):
        limit.guard("kalshi", time.sleep)(60)
    with pytest.raises(SourceHung, match="in this tick$"):
        limit.guard("kalshi", time.sleep)(0)
    assert SourceLimit().total == time_limit.TOTAL == 2700
