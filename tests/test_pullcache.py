"""The cache of local backtests' pulls: a rerun fetches only what is new (#1093)."""

import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store import pullcache
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

SPY, TLT = Source("prices", "SPY"), Source("prices", "TLT")
BTC = Source("coinbase-exchange", "BTC-USD")
DAY0 = datetime(2026, 11, 2, tzinfo=UTC)


class Prices:
    """A fetcher of daily bars up to ``last_day``, which records each call."""

    def __init__(self):
        self.calls, self.last_day = [], DAY0 + timedelta(days=4)

    def __call__(self, symbol, horizon, last):
        self.calls.append((symbol, horizon, last))
        start = datetime.fromisoformat(last) if last else DAY0
        days = (self.last_day - start).days
        step = timedelta(hours=1) if horizon == HOURLY else timedelta(days=1)
        count = days * 24 if horizon == HOURLY else days
        return [Bar((start + step * i).isoformat(), {"Close": 100.0 + i}) for i in range(count + 1)]


def test_the_cache_is_outside_the_repo_and_follows_xdg():
    assert pullcache.cache_root({"XDG_CACHE_HOME": "/c"}) == Path("/c/open-familyoffice/backtests")
    assert pullcache.cache_root({}) == Path.home() / ".cache/open-familyoffice/backtests"
    assert pullcache.cache_root({"XDG_CACHE_HOME": ""}) == pullcache.cache_root({})
    assert pullcache.cache_root() == pullcache.CACHE


def test_a_rerun_fetches_only_what_is_new(tmp_path):
    prices = Prices()
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    plan = {(SPY, DAILY): DAILY}
    first = DAY0 + timedelta(days=4, hours=12)
    assert pullcache.pull_through(store, shared, {"prices": prices}, plan, first) == {
        "prices/SPY": "ok"}  # fmt: skip
    assert prices.calls == [("SPY", DAILY, None)]
    assert len(store.bars(SPY)) == 5
    # The same day: not due, so no fetch at all.
    pullcache.pull_through(store, shared, {"prices": prices}, plan, first + timedelta(hours=1))
    assert len(prices.calls) == 1
    # Three days later: one fetch, from the last bar on, and the store gets the new days.
    prices.last_day += timedelta(days=3)
    pullcache.pull_through(store, shared, {"prices": prices}, plan, first + timedelta(days=3))
    assert prices.calls[-1] == ("SPY", DAILY, (DAY0 + timedelta(days=4)).isoformat())
    assert len(store.bars(SPY)) == 8


def test_two_strategies_that_read_one_series_make_one_fetch(tmp_path):
    prices = Prices()
    shared = Store(tmp_path / pullcache.SHARED)
    now = DAY0 + timedelta(days=4, hours=12)
    one, two = Store(tmp_path / "s1"), Store(tmp_path / "s2")
    pullcache.pull_through(one, shared, {"prices": prices}, {(SPY, DAILY): DAILY}, now)
    pullcache.pull_through(two, shared, {"prices": prices},
                           {(SPY, DAILY): DAILY, (TLT, DAILY): DAILY}, now)  # fmt: skip
    assert [c[0] for c in prices.calls] == ["SPY", "TLT"]  # SPY once, for both strategies
    assert one.bars(SPY) == two.bars(SPY) == shared.bars(SPY)
    assert one.bars(TLT) == [] and len(two.bars(TLT)) == 5


def test_daily_and_hourly_bars_stay_apart(tmp_path):
    prices = Prices()
    shared, store = Store(tmp_path / pullcache.SHARED), Store(tmp_path / "hourly")
    now = DAY0 + timedelta(days=4, hours=12)
    pullcache.pull_through(store, shared, {"prices": prices},
                           {(SPY, HOURLY): HOURLY, (SPY, DAILY): DAILY}, now)  # fmt: skip
    assert len(store.bars(SPY, HOURLY)) == 4 * 24 + 1 and len(store.bars(SPY, DAILY)) == 5
    assert store.bars(SPY, DAILY) != store.bars(SPY, HOURLY)


def test_a_copied_line_keeps_the_time_of_its_fetch_not_of_the_copy(tmp_path):
    prices = Prices()
    shared, store = Store(tmp_path / pullcache.SHARED), Store(tmp_path / "s1")
    fetched = DAY0 + timedelta(days=4, hours=12)
    pullcache.pull_through(Store(tmp_path / "s0"), shared, {"prices": prices},
                           {(SPY, DAILY): DAILY}, fetched)  # fmt: skip
    copied = fetched + timedelta(hours=2)  # a later run, the same day: a copy, no fetch
    pullcache.pull_through(store, shared, {"prices": prices}, {(SPY, DAILY): DAILY}, copied)
    assert len(prices.calls) == 1
    seen = {line["seen_at"] for line in store.records(SPY)}
    assert seen == {fetched.isoformat()}  # known from the fetch, as in the shared cache (#3429)
    again = copied + timedelta(hours=1)
    pullcache.pull_through(store, shared, {"prices": prices}, {(SPY, DAILY): DAILY}, again)
    assert store.raw_records(SPY) == shared.raw_records(SPY)  # no line recorded twice


DAYS = [(DAY0 + timedelta(days=d)).isoformat() for d in range(2)]
BTC_STEPS = [  # the shared cache's history: two bars, then a revision of each (as in #3429)
    ([Bar(t, {"Close": 1.0}) for t in DAYS], DAY0 + timedelta(days=2)),
    ([Bar(DAYS[0], {"Close": 2.0})], DAY0 + timedelta(days=3)),
    ([Bar(DAYS[1], {"Close": 3.0})], DAY0 + timedelta(days=4)),
]


def _btc_history(shared, copy=None):
    """Write :data:`BTC_STEPS` to the shared cache, with ``copy`` called after each step."""
    for bars, seen in BTC_STEPS:
        shared.record(BTC, bars, seen)
        if copy is not None:
            copy(seen + timedelta(hours=1))


def test_stores_copied_at_other_times_have_the_shared_cache_s_revisions(tmp_path):
    from open_familyoffice.store import quality

    shared = Store(tmp_path / pullcache.SHARED)
    pull, plan = {"coinbase-exchange": lambda *_: []}, {(BTC, DAILY): DAILY}
    often, once = Store(tmp_path / "often"), Store(tmp_path / "once")
    # One strategy runs after each step of the shared cache, the other only at the end.
    _btc_history(shared, lambda now: pullcache.pull_through(often, shared, pull, plan, now))
    pullcache.pull_through(once, shared, pull, plan, DAY0 + timedelta(days=9))
    assert often.raw_records(BTC) == once.raw_records(BTC) == shared.raw_records(BTC)
    at = DAY0 + timedelta(days=10)
    assert quality.revisions(shared.records(BTC), at) == 2
    assert quality.revisions(often.records(BTC), at) == 2
    assert quality.revisions(once.records(BTC), at) == 2  # the old copy gave 0: latest only


def test_a_store_with_copy_stamped_lines_is_rewritten_to_the_shared_lines(tmp_path):
    shared, stale = Store(tmp_path / pullcache.SHARED), Store(tmp_path / "stale")
    _btc_history(shared)
    # The old copy stamped the latest bar of each time with the time of the copy.
    stale.record(BTC, shared.bars(BTC), DAY0 + timedelta(days=7))
    now = DAY0 + timedelta(days=8)
    pullcache.pull_through(stale, shared, {"coinbase-exchange": lambda *_: []},
                           {(BTC, DAILY): DAILY}, now)  # fmt: skip
    assert stale.raw_records(BTC) == shared.raw_records(BTC)
    assert stale.as_of(BTC, DAY0 + timedelta(days=3)) == [
        Bar(DAY0.isoformat(), {"Close": 2.0}), Bar((DAY0 + timedelta(days=1)).isoformat(),
                                                    {"Close": 1.0})]  # fmt: skip


def test_clearing_the_cache_fetches_from_scratch(tmp_path):
    prices = Prices()
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    now = DAY0 + timedelta(days=4, hours=12)
    plan = {(SPY, DAILY): DAILY}
    pullcache.pull_through(store, shared, {"prices": prices}, plan, now)
    pullcache.clear(tmp_path)
    assert not (tmp_path / pullcache.SHARED).exists()
    pullcache.pull_through(store, Store(tmp_path / pullcache.SHARED), {"prices": prices}, plan,
                           now + timedelta(hours=1))  # fmt: skip
    assert prices.calls == [("SPY", DAILY, None), ("SPY", DAILY, None)]
    pullcache.clear(tmp_path / "nowhere")  # an empty cache clears quietly


def test_a_series_with_nothing_cached_copies_nothing(tmp_path):
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    now = DAY0 + timedelta(days=1)
    calls = 0

    def empty(symbol, horizon, last):
        nonlocal calls
        calls += 1
        return []

    found = pullcache.pull_through(store, shared, {"prices": empty}, {(SPY, DAILY): DAILY}, now)
    assert found == {"prices/SPY": "no bars"} and store.bars(SPY) == []
    # Empty first pulls don't stamp last_pull, so a rerun immediately retries (#1096).
    again = pullcache.pull_through(
        store, shared, {"prices": empty}, {(SPY, DAILY): DAILY}, now + timedelta(hours=1)
    )
    assert again == {"prices/SPY": "no bars"} and calls == 2


def test_series_with_known_copies_every_vintage_and_repairs_stale_stores(tmp_path):
    from open_familyoffice.store import vintages

    cpi = Source("fred", "CPIAUCSL")
    obs = "2015-06-01T00:00:00+00:00"
    first_known = datetime(2015, 7, 18, tzinfo=UTC).timestamp()
    mid_known = datetime(2016, 2, 19, tzinfo=UTC).timestamp()
    last_known = datetime(2020, 2, 12, tzinfo=UTC).timestamp()
    all_vintages = [
        Bar(obs, {"value": 237.6, "known": first_known}),
        Bar(obs, {"value": 237.7, "known": mid_known}),
        Bar(obs, {"value": 237.8, "known": last_known}),
    ]
    shared = Store(tmp_path / pullcache.SHARED)
    fresh = Store(tmp_path / "fresh")
    now = datetime(2026, 12, 1, 12, tzinfo=UTC)
    plan = {(cpi, DAILY): DAILY}

    pullcache.pull_through(fresh, shared, {"fred": lambda *_: all_vintages}, plan, now)
    assert [r["values"]["known"] for r in fresh.records(cpi)] == [
        first_known,
        mid_known,
        last_known,
    ]
    obs_ts = datetime.fromisoformat(obs).timestamp()
    assert vintages.released(fresh.records(cpi), None) == {obs_ts: first_known}
    assert fresh.bars(cpi) == [all_vintages[-1]]

    # A rerun adds no duplicate vintages.
    pullcache.pull_through(
        fresh, shared, {"fred": lambda *_: all_vintages}, plan, now + timedelta(hours=1)
    )
    assert len(fresh.records(cpi)) == 3

    # A pre-#1128 strategy store holding only the last vintage is backfilled cleanly.
    stale = Store(tmp_path / "stale")
    stale.record(cpi, [all_vintages[-1]], now - timedelta(days=1))
    pullcache.pull_through(
        stale, shared, {"fred": lambda *_: all_vintages}, plan, now + timedelta(hours=2)
    )
    assert len(stale.records(cpi)) == 3
    assert vintages.released(stale.records(cpi), None) == {obs_ts: first_known}
    assert stale.bars(cpi) == [all_vintages[-1]]


def test_a_revised_series_without_known_copies_each_revision_with_its_time(tmp_path):
    shared, store = Store(tmp_path / pullcache.SHARED), Store(tmp_path / "s1")
    bar_day = DAY0.isoformat()
    shared.record(SPY, [Bar(bar_day, {"Close": 100.0})], DAY0 + timedelta(days=1))
    shared.record(SPY, [Bar(bar_day, {"Close": 99.5})], DAY0 + timedelta(days=2))
    now = DAY0 + timedelta(days=2, hours=1)
    shared.pulled(SPY, now)

    pullcache.pull_through(store, shared, {"prices": lambda *_: []}, {(SPY, DAILY): DAILY}, now)
    assert [r["values"]["Close"] for r in store.records(SPY)] == [100.0, 99.5]
    assert store.as_of(SPY, DAY0 + timedelta(days=1)) == [Bar(bar_day, {"Close": 100.0})]
    # Rerunning does not duplicate lines.
    pullcache.pull_through(
        store, shared, {"prices": lambda *_: []}, {(SPY, DAILY): DAILY}, now + timedelta(hours=1)
    )
    assert [r["values"]["Close"] for r in store.records(SPY)] == [100.0, 99.5]


def _rewrite(shared, source, keep, horizon=DAILY):
    """Repair the shared cache by hand: rewrite its file with only the lines ``keep`` passes."""
    shared.mirror(source, [line for line in shared.raw_records(source, horizon) if keep(line)],
                  horizon)  # fmt: skip


def test_a_bar_the_shared_cache_dropped_is_dropped_from_the_run_s_store(tmp_path):
    prices = Prices()
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    plan = {(SPY, DAILY): DAILY}
    first = DAY0 + timedelta(days=4, hours=12)
    pullcache.pull_through(store, shared, {"prices": prices}, plan, first)
    seen = {line["time"]: line["seen_at"] for line in store.records(SPY)}
    dropped = (DAY0 + timedelta(days=2)).isoformat()
    _rewrite(shared, SPY, lambda line: line["time"] != dropped)  # a repair of the shared cache
    later = first + timedelta(hours=1)  # not due: a copy, no fetch
    pullcache.pull_through(store, shared, {"prices": prices}, plan, later)
    assert len(prices.calls) == 1
    assert store.bars(SPY) == shared.bars(SPY) and len(store.bars(SPY)) == 4
    assert dropped not in {line["time"] for line in store.records(SPY)}
    # The kept bars keep the time they were fetched.
    assert {line["time"]: line["seen_at"] for line in store.records(SPY)} == {
        t: s for t, s in seen.items() if t != dropped}  # fmt: skip


def test_a_value_the_shared_cache_dropped_is_dropped_from_the_run_s_store(tmp_path):
    shared, store = Store(tmp_path / pullcache.SHARED), Store(tmp_path / "s1")
    day = DAY0.isoformat()
    shared.record(SPY, [Bar(day, {"Close": 100.0})], DAY0 + timedelta(days=1))
    now = DAY0 + timedelta(days=1, hours=1)
    shared.pulled(SPY, now)
    pull = {"prices": lambda *_: []}
    pullcache.pull_through(store, shared, pull, {(SPY, DAILY): DAILY}, now)
    # The shared file is repaired: the bad value goes, a good one takes its place.
    _rewrite(shared, SPY, lambda line: False)
    shared.record(SPY, [Bar(day, {"Close": 99.0})], now + timedelta(hours=1))
    later = now + timedelta(hours=2)
    pullcache.pull_through(store, shared, pull, {(SPY, DAILY): DAILY}, later)
    assert [r["values"] for r in store.records(SPY)] == [{"Close": 99.0}]
    assert store.as_of(SPY, later) == [Bar(day, {"Close": 99.0})]


def test_older_values_the_shared_cache_still_holds_are_kept(tmp_path):
    shared, store = Store(tmp_path / pullcache.SHARED), Store(tmp_path / "s1")
    day = DAY0.isoformat()
    shared.record(SPY, [Bar(day, {"Close": 100.0, "Open": 1.0})], DAY0 + timedelta(days=1))
    now = DAY0 + timedelta(days=1, hours=1)
    shared.pulled(SPY, now)
    pull = {"prices": lambda *_: []}
    pullcache.pull_through(store, shared, pull, {(SPY, DAILY): DAILY}, now)
    shared.record(SPY, [Bar(day, {"Open": 1.0, "Close": 99.5})], now)  # a revision
    pullcache.pull_through(store, shared, pull, {(SPY, DAILY): DAILY}, now + timedelta(hours=1))
    assert [r["values"]["Close"] for r in store.records(SPY)] == [100.0, 99.5]


def test_an_empty_shared_series_leaves_the_run_s_store_as_it_is(tmp_path):
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    now = DAY0 + timedelta(days=1)
    store.record(SPY, [Bar(DAY0.isoformat(), {"Close": 1.0})], now)
    found = pullcache.pull_through(store, shared, {"prices": lambda *_: []},
                                   {(SPY, DAILY): DAILY}, now)  # fmt: skip
    assert found == {"prices/SPY": "no bars"}
    assert store.bars(SPY) == [Bar(DAY0.isoformat(), {"Close": 1.0})]


def test_an_hourly_series_follows_the_shared_cache_apart_from_the_daily_one(tmp_path):
    prices = Prices()
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    plan = {(SPY, HOURLY): HOURLY, (SPY, DAILY): DAILY}
    first = DAY0 + timedelta(days=4, hours=12)
    pullcache.pull_through(store, shared, {"prices": prices}, plan, first)
    daily = store.records(SPY, DAILY)
    hourly = store.records(SPY, HOURLY)
    dropped = (DAY0 + timedelta(hours=5)).isoformat()
    _rewrite(shared, SPY, lambda line: line["time"] != dropped, HOURLY)
    copied = first + timedelta(minutes=1)  # not due: a copy, which keeps each bar's seen_at
    pullcache.pull_through(store, shared, {"prices": prices}, plan, copied)
    assert len(prices.calls) == 2  # each horizon fetched once, on the first run
    assert store.records(SPY, HOURLY) == [line for line in hourly if line["time"] != dropped]
    assert store.records(SPY, DAILY) == daily


def test_a_pull_before_the_series_last_pull_is_refused(tmp_path):
    # A rerun pinned to an earlier time once pulled at that time, so the bars that it fetched
    # looked known before they came out (#2834).
    prices = Prices()
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    plan = {(TLT, DAILY): DAILY, (SPY, DAILY): DAILY}
    first = DAY0 + timedelta(days=4, hours=12)
    pullcache.pull_through(store, shared, {"prices": prices}, {(SPY, DAILY): DAILY}, first)
    before = store.records(SPY)
    pinned = first - timedelta(seconds=1)
    with pytest.raises(ValueError, match=r"^prices/SPY: a pull at .* is before its last pull at "
                                         + re.escape(first.isoformat())):  # fmt: skip
        pullcache.pull_through(store, shared, {"prices": prices}, plan, pinned)
    assert len(prices.calls) == 1  # nothing fetched: not TLT either, which has no pull yet
    assert store.records(SPY) == before
    assert store.records(TLT) == []
    # A pull at the last pull's own time is allowed: it is not due, so it fetches nothing.
    assert pullcache.pull_through(store, shared, {"prices": prices}, plan, first) == {
        "prices/TLT": "ok", "prices/SPY": "not due"}  # fmt: skip


def test_the_refusal_reads_the_last_pull_of_the_series_own_horizon(tmp_path):
    prices = Prices()
    store, shared = Store(tmp_path / "s1"), Store(tmp_path / pullcache.SHARED)
    first = DAY0 + timedelta(days=4, hours=12)
    pullcache.pull_through(store, shared, {"prices": prices}, {(SPY, HOURLY): HOURLY}, first)
    early = first - timedelta(hours=1)
    with pytest.raises(ValueError, match="^prices/SPY: a pull at "):  # the hourly bars' pull
        pullcache.pull_through(store, shared, {"prices": prices}, {(SPY, HOURLY): HOURLY}, early)
    # The daily bars have no pull yet, so the same time is allowed for them.
    assert pullcache.pull_through(store, shared, {"prices": prices}, {(SPY, DAILY): DAILY},
                                  early) == {"prices/SPY": "ok"}  # fmt: skip


class SlowPrices(Prices):
    """A fetcher that takes a second, and writes a line to a file for each call (#3198)."""

    def __init__(self, calls_file):
        super().__init__()
        self.calls_file = calls_file

    def __call__(self, symbol, horizon, last):
        with self.calls_file.open("a") as f:
            f.write(f"{symbol}\n")
        import time

        time.sleep(1)  # so the other process asks for the series while this one pulls it
        return super().__call__(symbol, horizon, last)


def _pull_in_a_child(root, run, start, now):
    """One process's pull of SPY through the shared cache, after ``start`` lets both go."""
    start.wait(3600)  # so that a child whose sibling died does not wait for ever
    plan = {(SPY, DAILY): DAILY, (Source("prices", run.upper()), DAILY): DAILY}
    pullcache.pull_through(Store(root / run), pullcache.shared_store(root),
                           {"prices": SlowPrices(root / "calls.txt")}, plan, now)  # fmt: skip


def test_two_processes_that_pull_one_series_at_once_fetch_it_once(tmp_path):
    import json
    import multiprocessing

    spawn = multiprocessing.get_context("spawn")
    now, start = DAY0 + timedelta(days=4, hours=12), spawn.Barrier(2)
    children = [spawn.Process(target=_pull_in_a_child, args=(tmp_path, run, start, now),
                              daemon=True) for run in ("one", "two")]  # fmt: skip
    for child in children:
        child.start()
    for child in children:
        child.join()
    assert [child.exitcode for child in children] == [0, 0]
    calls = (tmp_path / "calls.txt").read_text().splitlines()
    assert sorted(calls) == ["ONE", "SPY", "TWO"]  # SPY once: the other found it not due
    shared = Store(tmp_path / pullcache.SHARED)
    lines = shared.raw_records(SPY)
    assert len(lines) == 5 == len({(line["time"], str(line["values"])) for line in lines})
    for run in ("one", "two"):
        assert Store(tmp_path / run).bars(SPY) == shared.bars(SPY)
    state = json.loads((tmp_path / pullcache.SHARED / "state.json").read_text())
    assert state["pulls"] == dict.fromkeys(["prices/ONE", "prices/SPY", "prices/TWO"],
                                           now.isoformat())  # fmt: skip
    assert not list((tmp_path / pullcache.SHARED).glob("*.part"))


def _pull_now_in_a_child(root, waiting):
    """One process's pull of SPY at the current time, which says first that it is about to wait."""
    waiting.set()
    pullcache.pull_through(Store(root / "two"), pullcache.shared_store(root),
                           {"prices": Prices()}, {(SPY, DAILY): DAILY})  # fmt: skip


def test_a_pull_made_while_another_process_waits_for_the_lock_is_not_in_its_future(tmp_path):
    # #4390: the second process read its time, waited, and then refused the first one's pull.
    import multiprocessing

    from open_familyoffice.storage.files import hold_locks

    spawn = multiprocessing.get_context("spawn")
    waiting, shared = spawn.Event(), pullcache.shared_store(tmp_path)
    child = spawn.Process(target=_pull_now_in_a_child, args=(tmp_path, waiting), daemon=True)
    with hold_locks(shared.root, ["prices/SPY"]):
        child.start()
        assert waiting.wait(3600)
        child.join(0.5)  # time for the child to reach the lock
        assert child.is_alive()  # it waits there
        pulled = datetime.now(UTC)
        shared.record(SPY, [Bar(DAY0.isoformat(), {"Close": 1.0})], pulled)
        shared.pulled(SPY, pulled)
    child.join()
    assert child.exitcode == 0
    assert shared.last_pull(SPY) == pulled  # not due, so the child fetched nothing
    assert Store(tmp_path / "two").raw_records(SPY) == shared.raw_records(SPY) != []


def test_the_pull_s_time_is_read_after_the_seed(tmp_path):
    store, shared, prices = Store(tmp_path / "s1"), pullcache.shared_store(tmp_path), Prices()
    plan, times = {(SPY, DAILY): DAILY, (TLT, DAILY): DAILY}, []

    def seed(cache, needed):  # the Volume's tick pulled SPY after this run started
        times.append(datetime.now(UTC))
        cache.pulled(SPY, times[0])

    assert pullcache.pull_through(store, shared, {"prices": prices}, plan, seed=seed) == {
        "prices/SPY": "not due", "prices/TLT": "ok"}  # fmt: skip
    assert times[0] <= shared.last_pull(TLT) <= datetime.now(UTC)
    assert {line["seen_at"] for line in store.records(TLT)} == {
        shared.last_pull(TLT).isoformat()}  # fmt: skip
    # A time that the caller pins before the seed's pull is still refused (#2834).
    with pytest.raises(ValueError, match="^prices/SPY: a pull at .* pull at the real time$"):
        pullcache.pull_through(store, shared, {"prices": prices}, plan,
                               times[0] - timedelta(seconds=1))  # fmt: skip


def test_the_shared_store_locks_its_state_and_the_seed_runs_under_the_series_locks(tmp_path):
    import fcntl

    shared = pullcache.shared_store(tmp_path)
    assert shared.root == tmp_path / pullcache.SHARED and shared.locked
    held, names = [], ("prices%2FSPY", "prices%2FTLT%40hourly")  # each series' own lock

    def seed(store, needed):
        for name in names:
            lock = tmp_path / pullcache.SHARED / "locks" / f"{name}.lock"
            with lock.open("a") as f:
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    held.append((name, store, list(needed)))

    plan = {(SPY, DAILY): DAILY, (TLT, HOURLY): HOURLY}
    pullcache.pull_through(Store(tmp_path / "s1"), shared, {"prices": Prices()}, plan,
                           DAY0 + timedelta(days=4, hours=12), seed=seed)  # fmt: skip
    assert held == [(name, shared, list(plan)) for name in names]


def test_a_replay_at_a_record_s_time_reads_the_same_after_a_later_pull_and_refresh(tmp_path):
    # #2841: the Volume's copy replaced the local lines, so a pinned rerun read other values.
    from open_familyoffice.data.markets.actions import total_returns
    from open_familyoffice.store import volume_seed

    held = Store(tmp_path / "volume")  # the Volume, whose tick pulls the same series
    shared, store = Store(tmp_path / pullcache.SHARED), Store(tmp_path / "s1")
    days = [(DAY0 + timedelta(days=d)).isoformat() for d in range(9)]
    closes = {"factor": 1.0}  # a provider's rewrite of the whole history changes it

    def fetch(symbol, horizon, last):
        return [Bar(t, {"Close": (100.0 + i * i) * closes["factor"] + i * closes["factor"] ** 2})
                for i, t in enumerate(days) if t <= closes["now"]]  # fmt: skip

    class Volume:
        def read_file(self, path):
            return [(held.root / path).read_bytes()]

    def run(now):
        closes["now"] = now.isoformat()
        return pullcache.pull_through(
            store, shared, {"prices": fetch}, {(SPY, DAILY): DAILY}, now,
            seed=lambda cache, needed: volume_seed.seed(Volume(), cache, needed, now))  # fmt: skip

    def replay(at):
        return total_returns(store.records(SPY), at, timedelta(days=1))

    def tick(now):  # the Volume's own pull, with the history that the provider gives then
        closes["now"] = now.isoformat()
        held.record(SPY, fetch("SPY", DAILY, None), now)
        held.pulled(SPY, now)

    at = DAY0 + timedelta(days=4, hours=12)
    assert run(at) == {"prices/SPY": "ok"}
    recorded, lines = replay(at), store.raw_records(SPY)
    assert len(recorded) == 4
    closes["factor"] = 1.01
    tick(DAY0 + timedelta(days=6, hours=1))  # the Volume's first pull: a new history
    closes["factor"] = 1.02
    assert run(DAY0 + timedelta(days=6, hours=12)) == {"prices/SPY": "not due"}  # refreshed
    assert replay(at) == recorded
    assert run(DAY0 + timedelta(days=8, hours=12)) == {"prices/SPY": "ok"}  # and pulled again
    assert replay(at) == recorded
    assert store.raw_records(SPY)[: len(lines)] == lines
    # At the newest time, the replay reads the newest values, as before.
    now = DAY0 + timedelta(days=8, hours=13)
    assert store.bars(SPY) == fetch("SPY", DAILY, None) and len(replay(now)) == 8
