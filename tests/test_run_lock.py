"""The lock that lets one scheduled run work on the Volume at a time (#3624)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.storage import run_lock
from tests.test_modal_app import Entries

T0 = datetime(2026, 1, 5, 10, 7, tzinfo=UTC)
LONGEST, WAIT = timedelta(hours=2), timedelta(minutes=2)


class Clock:
    """A clock that a wait moves on, and that can call something at each wait."""

    def __init__(self, at_wait=lambda: None):
        self.now, self.at_wait, self.waits = T0, at_wait, []

    def sleep(self, seconds):
        self.waits.append(seconds)
        self.now += timedelta(seconds=seconds)
        self.at_wait()


def _alone(entries, holder, clock):
    return run_lock.alone(entries, holder, LONGEST, WAIT, lambda: clock.now, clock.sleep)


def _held(holder, ago=timedelta(0)):
    return Entries({run_lock.KEY: {"holder": holder, "at": (T0 - ago).isoformat()}})


def test_a_run_holds_a_free_lock_for_its_block_and_frees_it_after_an_error():
    entries, clock = Entries(), Clock()
    with pytest.raises(KeyError), _alone(entries, "a", clock) as taken:
        assert taken is True
        assert entries == {"scheduled": {"holder": "a", "at": T0.isoformat()}}
        raise KeyError("x")
    assert entries == {} and clock.waits == []


def test_a_run_waits_for_the_lock_and_takes_it_when_it_is_free(capsys):
    entries = _held("a")
    clock = Clock(lambda: entries.clear() if len(clock.waits) == 2 else None)
    with _alone(entries, "b", clock) as taken:
        assert taken and entries[run_lock.KEY]["holder"] == "b"
    assert clock.waits == [30.0, 30.0]
    assert capsys.readouterr().out == "another run still works on the Volume: waiting\n" * 2


def test_a_run_that_waited_too_long_has_no_lock_and_leaves_the_other_s():
    entries, clock = _held("a"), Clock()
    with _alone(entries, "b", clock) as taken:
        assert taken is False
    assert clock.waits == [30.0] * 4 and entries == _held("a")


@pytest.mark.parametrize(("ago", "taken"), [(LONGEST, True), (LONGEST - timedelta(hours=1), False)])
def test_a_lock_older_than_the_longest_run_is_taken_over(ago, taken):
    entries, clock = _held("dead", ago), Clock()
    with _alone(entries, "b", clock) as got:
        assert got is taken
        assert entries[run_lock.KEY]["holder"] == ("b" if taken else "dead")
        if taken:
            assert entries[run_lock.KEY]["at"] == T0.isoformat() and clock.waits == []


def test_a_restarted_run_has_its_own_lock_at_once():
    entries, clock = _held("a", timedelta(minutes=5)), Clock()
    with _alone(entries, "a", clock) as taken:
        assert taken and clock.waits == []
        assert entries[run_lock.KEY]["at"] == T0.isoformat()
    assert entries == {}


def test_a_run_does_not_free_a_lock_that_another_run_took_over():
    entries = Entries()
    with _alone(entries, "a", Clock()):
        entries[run_lock.KEY] = {"holder": "b", "at": T0.isoformat()}
    assert entries[run_lock.KEY]["holder"] == "b"
    with _alone(Entries(), "a", Clock()):
        pass


def test_a_lock_freed_between_the_put_and_the_read_is_taken_at_the_next_try():
    class Freed(Entries):
        def get(self, key, default=None):
            if len(clock.waits) == 0:
                self.pop(key, None)
            return super().get(key, default)

    entries, clock = Freed(_held("a")), Clock()
    with _alone(entries, "b", clock) as taken:
        assert taken and clock.waits == [30.0]


def test_a_dead_lock_that_another_run_removes_first_is_no_error():
    class Removed(Entries):
        def get(self, key, default=None):
            found = super().get(key, default)
            if found and found["holder"] == "dead":
                del self[key]
            return found

    entries = Removed(_held("dead", LONGEST))
    with _alone(entries, "b", Clock()) as taken:
        assert taken and entries[run_lock.KEY]["holder"] == "b"


def test_another_run_that_takes_a_dead_lock_first_wins():
    class Raced(Entries):
        def pop(self, key, default=None):
            old = super().pop(key, default)
            if old and old["holder"] == "dead":
                self[key] = {"holder": "c", "at": T0.isoformat()}
            return old

    entries = Raced(_held("dead", LONGEST))
    with _alone(entries, "b", Clock()) as taken:
        assert taken is False
    assert entries[run_lock.KEY]["holder"] == "c"


def test_the_lock_reads_the_clock_in_utc_by_default():
    entries, before = Entries(), datetime.now(UTC)
    with run_lock.alone(entries, "a", LONGEST, WAIT):
        at = datetime.fromisoformat(entries[run_lock.KEY]["at"])
        assert at.utcoffset() == timedelta(0) and before <= at <= datetime.now(UTC)


def test_two_waiters_reading_the_same_dead_lock_cannot_both_take_it():
    # Waiter C already holds the takeover key, so waiter B cannot take over.
    entries = _held("dead", LONGEST)
    entries[run_lock.TAKEOVER] = {"holder": "c", "at": T0.isoformat()}
    assert run_lock._take(entries, "b", LONGEST, T0) is False
    assert entries[run_lock.KEY]["holder"] == "dead"

    # Waiter C took over between B's first read and B's takeover check: B leaves C's live lock.
    seen = []

    class ReplacedBeforeTakeover(Entries):
        def put(self, key, value, *, skip_if_exists):
            ok = super().put(key, value, skip_if_exists=skip_if_exists)
            if ok and key == run_lock.TAKEOVER:
                seen.append(value)
                self[run_lock.KEY] = {"holder": "c", "at": T0.isoformat()}
            return ok

    raced = ReplacedBeforeTakeover(_held("dead", LONGEST))
    assert run_lock._take(raced, "b", LONGEST, T0) is False
    assert seen == [{"holder": "b", "at": T0.isoformat()}]
    assert raced[run_lock.KEY]["holder"] == "c"
    assert run_lock.TAKEOVER not in raced


def test_takeover_cleans_up_its_guard_even_when_pop_fails():
    class FailingPop(Entries):
        def pop(self, key, default=None):
            if key == run_lock.KEY:
                raise RuntimeError("boom")
            return super().pop(key, default)

    entries = FailingPop(_held("dead", LONGEST))
    with pytest.raises(RuntimeError, match="boom"):
        run_lock._take(entries, "b", LONGEST, T0)
    assert run_lock.TAKEOVER not in entries


@pytest.mark.parametrize(("ago", "dead"), [
    (run_lock.GUARD, True), (run_lock.GUARD - timedelta(seconds=1), False)])  # fmt: skip
def test_a_takeover_that_a_killed_run_left_is_removed_and_the_next_try_takes_the_lock(ago, dead):
    entries = _held("dead", LONGEST)
    entries[run_lock.TAKEOVER] = {"holder": "killed", "at": (T0 - ago).isoformat()}
    assert run_lock._take(entries, "b", LONGEST, T0) is False
    assert entries[run_lock.KEY]["holder"] == "dead"  # not in the same try
    assert (run_lock.TAKEOVER not in entries) is dead
    assert run_lock._take(entries, "b", LONGEST, T0) is dead
    assert entries[run_lock.KEY]["holder"] == ("b" if dead else "dead")


def test_a_takeover_that_ends_between_the_put_and_the_read_is_no_error():
    class Ended(Entries):
        def get(self, key, default=None):
            if key == run_lock.TAKEOVER:
                self.pop(key, None)
            return super().get(key, default)

    entries = Ended(_held("dead", LONGEST))
    entries[run_lock.TAKEOVER] = {"holder": "c", "at": T0.isoformat()}
    assert run_lock._take(entries, "b", LONGEST, T0) is False


def test_a_dead_takeover_that_another_run_removes_first_is_no_error():
    class Removed(Entries):
        def get(self, key, default=None):
            found = super().get(key, default)
            if key == run_lock.TAKEOVER:
                self.clear()  # another run read the same dead entry, and was quicker
            return found

    entries = Removed(_held("dead", LONGEST))
    entries[run_lock.TAKEOVER] = {"holder": "killed", "at": (T0 - run_lock.GUARD).isoformat()}
    assert run_lock._take(entries, "b", LONGEST, T0) is False
    assert entries == {}
