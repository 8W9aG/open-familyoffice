"""The incremental feed shows the same bars as actions.basis at every read (#839)."""

import random
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.data.markets.actions import SPLIT, basis
from open_familyoffice.rules.feed import Basis, incremental, incremental_scheduled
from open_familyoffice.store.store import KNOWN

T0 = datetime(2024, 1, 1, 21, tzinfo=UTC)


def _series(seed, days=120, delay_pull=True):
    """A daily series with revisions, splits, values known ahead and lines out of order."""
    r, lines = random.Random(seed), []
    pull = T0 + timedelta(days=days + 30)  # a back-fill: every first line seen at the end
    for d in range(days):
        t = T0 + timedelta(days=d)
        values = {"Close": 100.0 + d, "Volume": 1000.0 + d}
        if r.random() < 0.04:
            values[SPLIT] = r.choice([2.0, 3.0, 0.5])
        seen = pull if delay_pull and r.random() < 0.5 else t + timedelta(hours=2)
        lines.append({"time": t.isoformat(), "values": values, "seen_at": seen.isoformat()})
    for _ in range(25):  # revisions of earlier bars, seen later
        d = r.randrange(days)
        t = T0 + timedelta(days=d)
        seen = t + timedelta(days=r.randrange(1, 40))
        lines.append({"time": t.isoformat(), "values": {"Close": 50.0 + r.random()},
                      "seen_at": seen.isoformat()})  # fmt: skip
    for _ in range(5):  # values public before their own time, as FRED's vintages are
        d = r.randrange(10, days)
        t = T0 + timedelta(days=d)
        known = (t - timedelta(days=r.randrange(1, 9))).timestamp()
        lines.append({"time": t.isoformat(), "values": {"Close": 7.0, KNOWN: known},
                      "seen_at": (t + timedelta(days=1)).isoformat()})  # fmt: skip
    return lines


@pytest.mark.parametrize("seed", range(12))
@pytest.mark.parametrize("delay", [None, timedelta(days=1)])
def test_every_read_matches_basis(seed, delay):
    lines = _series(seed)
    index = Basis(lines, delay)
    for d in range(-2, 160, 1):
        t = T0 + timedelta(days=d, hours=d % 5)
        assert index.at(t) == basis(lines, t, delay), (seed, d)


def test_reads_that_skip_ahead_still_match():
    lines = _series(3)
    index = Basis(lines, timedelta(days=1))
    for d in (5, 6, 40, 41, 41, 90, 200):
        t = T0 + timedelta(days=d)
        assert index.at(t) == basis(lines, t, timedelta(days=1))


def test_a_basis_never_goes_back_but_the_feed_falls_back():
    lines = _series(4)
    index = Basis(lines, None)
    index.at(T0 + timedelta(days=50))
    with pytest.raises(ValueError, match="^a Basis only moves forward"):
        index.at(T0 + timedelta(days=10))
    feed = incremental()
    later, earlier = T0 + timedelta(days=50), T0 + timedelta(days=10)
    assert feed(lines, later, None) == basis(lines, later, None)
    assert feed(lines, earlier, None) == basis(lines, earlier, None)  # rebuilt from scratch


def test_the_feed_keeps_one_index_per_series():
    a, b = _series(5), _series(6)
    feed = incremental()
    for d in range(0, 130, 7):
        t = T0 + timedelta(days=d)
        assert feed(a, t, None) == basis(a, t, None)
        assert feed(b, t, None) == basis(b, t, None)


def test_a_read_shows_no_bar_after_its_time():
    lines = _series(7)
    index = Basis(lines, None)
    for d in range(0, 130, 3):
        t = T0 + timedelta(days=d)
        assert all(datetime.fromisoformat(b.time) <= t for b in index.at(t))


def test_a_run_is_the_same_on_the_incremental_feed():
    from open_familyoffice.evaluation.harness import Settings, evaluate
    from open_familyoffice.units import Source
    from tests.test_harness import AT, FREE, _registry, _walk

    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(300, seed=8)}

    def swing(data, _now):
        bars = data.ticker("AAA")
        return {"AAA": 1.0 if len(bars) > 1 and bars[-1].values["Close"] > bars[-2].values["Close"]
                else 0.0}  # fmt: skip

    new = evaluate(reg, records, s, swing, AT, Settings(FREE))
    old = evaluate(reg, records, s, swing, AT, Settings(FREE, feed=lambda r, t, d: basis(r, t, d)))
    assert new.series == old.series and new.verdict == old.verdict


def test_the_feed_builds_one_index_per_series_and_reuses_it(monkeypatch):
    from open_familyoffice.rules import feed as module

    built, fallbacks = [], []
    real_basis = module.basis
    monkeypatch.setattr(module, "Basis", lambda r, d: built.append(1) or Basis(r, d))
    monkeypatch.setattr(module, "basis", lambda *a: fallbacks.append(1) or real_basis(*a))
    a, b = _series(9), _series(10)
    read = incremental()
    t = T0 + timedelta(days=30)
    for lines in (a, b, a, b):
        read(lines, t, None)
        read(lines, t, None)  # the same time again: no fallback
    assert len(built) == 2 and not fallbacks
    read(a, t - timedelta(days=1), None)
    assert len(fallbacks) == 1


def test_a_read_back_in_time_keeps_the_back_fill_delay():
    lines = _series(11)
    read, delay = incremental(), timedelta(days=1)
    read(lines, T0 + timedelta(days=80), delay)
    earlier = T0 + timedelta(days=20)
    assert read(lines, earlier, delay) == basis(lines, earlier, delay)
    assert basis(lines, earlier, delay) != basis(lines, earlier, None)


def test_a_split_scales_prices_and_volume_and_nothing_else():
    from open_familyoffice.data.markets.actions import Known, scaled

    t = T0
    bar = scaled(Known(t, {"Close": 10.0, "Volume": 100.0, SPLIT: 2.0, "Other": 5.0}, t), 2.0)
    assert bar.values == {"Close": 5.0, "Volume": 200.0, SPLIT: 2.0, "Other": 5.0}


def test_the_harness_uses_the_incremental_feed_by_default(monkeypatch):
    from open_familyoffice.evaluation import harness
    from open_familyoffice.units import Source
    from tests.test_harness import AT, _registry, _walk

    made = []
    monkeypatch.setattr(harness, "incremental", lambda: made.append(1) or incremental())
    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(30, seed=1)}
    harness.strategy_policy(reg, s, records, lambda _d, _n: {})(AT, {})
    assert made == [1]
    harness.strategy_policy(reg, s, records, lambda _d, _n: {}, feed=basis)(AT, {})
    harness.strategy_policy(reg, s, records, lambda _d, _n: {}, feed=lambda *a: basis(*a))(AT, {})
    assert made == [1, 1]  # basis is the default: only another feed is used as given


def test_lazy_reads_only_accessed_sources_and_caches_per_bar():
    from open_familyoffice.rules.feed import Lazy
    from open_familyoffice.units import Source

    calls: list[Source] = []

    def spy(records, t, delay):
        calls.append(records[0]["src"])
        return basis(records, t, delay)

    a, b = Source("prices", "A"), Source("prices", "B")
    lines_a = [{**row, "src": a} for row in _series(1, days=15)]
    lines_b = [{**row, "src": b} for row in _series(2, days=15)]
    lazy = Lazy({a: lines_a, b: lines_b}, T0 + timedelta(days=3), spy, {})
    assert len(lazy) == 2 and list(lazy) == [a, b] and not calls
    first = lazy[a]
    second = lazy[a]
    assert first is second and calls == [a]  # B is never read; A is cached for the bar


def test_lazy_before_reads_each_time_as_it_was_known_then_and_never_ahead():
    from open_familyoffice.rules.feed import Lazy
    from open_familyoffice.units import Source

    def line(day: int, value: float, known: int) -> dict:
        at = (T0 + timedelta(days=known)).timestamp()
        return {"time": (T0 + timedelta(days=day)).isoformat(), "seen_at": T0.isoformat(),
                "values": {"value": value, "known": at}}  # fmt: skip

    filed, dates = Source("sec-xbrl", "1.equity"), Source("macro-calendar", "FOMC")
    lines = {filed: [line(0, 1.0, 1), line(0, 9.0, 20), line(5, 2.0, 6)],
             dates: [line(15, 1.0, 2), line(30, 1.0, 12)]}  # fmt: skip
    now = Lazy(lines, T0 + timedelta(days=25), incremental(), {}, events=incremental_scheduled())
    then = now.before(T0 + timedelta(days=3))
    kept = then[filed]
    assert [b.values["value"] for b in kept] == [1.0]
    # The feed moves on in place, and the earlier read keeps its bars.
    assert [b.values["value"] for b in now[filed]] == [9.0, 2.0]
    assert [b.values["value"] for b in kept] == [1.0]
    # Once the feed has moved on, an earlier read still gives the value of that time.
    assert [b.values["value"] for b in now.before(T0 + timedelta(days=10))[filed]] == [1.0, 2.0]
    # A scheduled date known by then shows, although it lies ahead.
    assert [b.time[:10] for b in then[dates]] == [(T0 + timedelta(days=15)).date().isoformat()]
    assert now.before(T0 + timedelta(days=25))[filed] == now[filed]
    with pytest.raises(ValueError, match="is after .* the time of the read"):
        now.before(T0 + timedelta(days=26))


def test_lazy_vintages_gives_every_public_line_in_the_order_it_became_public():
    from open_familyoffice.rules.feed import Lazy
    from open_familyoffice.units import Source

    def line(day: int, value: float, known: int | None, seen: int = 0) -> dict:
        stamp = {} if known is None else {"known": (T0 + timedelta(days=known)).timestamp()}
        return {"time": (T0 + timedelta(days=day)).isoformat(), "values": {"value": value, **stamp},
                "seen_at": (T0 + timedelta(days=seen)).isoformat()}  # fmt: skip

    src, plain = Source("sec-xbrl", "1.equity"), Source("prices", "A")
    lines = {
        src: [line(0, 3.0, 20), line(0, 1.0, 1), line(0, 2.0, 10), line(5, 4.0, 10),
              line(0, 9.0, 26), line(24, 8.0, 2), line(25, 7.0, 3)],
        plain: [line(1, 1.0, None, 30), line(1, 2.0, None, 40)],
    }  # fmt: skip

    def shown(src: Source, day: int) -> list[tuple[float, float]]:
        lazy = Lazy(lines, T0 + timedelta(days=day), incremental(), {"prices": timedelta(days=2)})
        bars = lazy.vintages(src)
        return [(b.values["value"], (b.values["known"] - T0.timestamp()) / 86400) for b in bars]

    # No line from after the read, by when it became public or by its own time. Two lines that
    # became public together keep the order in which they were stored.
    assert shown(src, 24) == [(1.0, 1), (8.0, 2), (2.0, 10), (4.0, 10), (3.0, 20)]
    assert shown(src, 10) == [(1.0, 1), (2.0, 10), (4.0, 10)]
    # A line with no time of its own release takes the dataset's delay, or when it was seen.
    assert shown(plain, 2) == []
    assert shown(plain, 3) == [(1.0, 3)]
    assert shown(plain, 40) == [(1.0, 3), (2.0, 40)]
    assert shown(Source("prices", "B"), 40) == []  # no such series
    assert "known" not in lines[plain][0]["values"]  # the stored lines stay as they are


def test_oracle_skips_checked_prefix_and_falls_back_on_rewrites(monkeypatch):
    from open_familyoffice.evaluation import oracle as oracle_mod
    from open_familyoffice.evaluation.oracle import Oracle
    from open_familyoffice.store.store import Bar
    from open_familyoffice.strategies import Data
    from open_familyoffice.units import Source
    from tests.test_harness import _registry

    parsed: list[str] = []

    class _CountingDatetime:
        @staticmethod
        def fromisoformat(text: str) -> datetime:
            parsed.append(text)
            return datetime.fromisoformat(text)

    monkeypatch.setattr(oracle_mod, "datetime", _CountingDatetime)
    reg, _ = _registry(["AAA"])
    src = Source("prices", "AAA")
    b0 = Bar(T0.isoformat(), {"Close": 1.0})
    b1 = Bar((T0 + timedelta(days=1)).isoformat(), {"Close": 1.1})
    future = Bar((T0 + timedelta(days=5)).isoformat(), {"Close": 2.0})

    oracle = Oracle("AAA")
    assert oracle._checked == 0
    assert oracle(Data(reg, {src: [b0]}), T0) == {} and not oracle.saw_future
    assert parsed == [b0.time]
    assert oracle(Data(reg, {src: [b0, b1]}), T0 + timedelta(days=1)) == {}
    assert parsed == [b0.time, b1.time]  # b0 was not re-parsed on the second bar
    # A new future bar appended at the end is caught immediately.
    assert oracle(Data(reg, {src: [b0, b1, future]}), T0 + timedelta(days=1)) == {"AAA": 1.0}
    assert oracle.saw_future and parsed == [b0.time, b1.time, future.time]

    # A replacement inside the checked prefix triggers a full rescan and catches a leak.
    oracle2 = Oracle("AAA")
    assert oracle2(Data(reg, {src: [b0, b1]}), T0 + timedelta(days=1)) == {}
    rebuilt_b1 = Bar(b1.time, {"Close": 1.1})  # new object: identity differs from cached tail
    assert oracle2(Data(reg, {src: [future, rebuilt_b1]}), T0 + timedelta(days=1)) == {"AAA": 1.0}
    assert oracle2.saw_future

    # Stepping backward in time triggers a full rescan.
    oracle3 = Oracle("AAA")
    assert oracle3(Data(reg, {src: [b0, b1]}), T0 + timedelta(days=2)) == {}
    assert oracle3(Data(reg, {src: [b0, b1]}), T0) == {"AAA": 1.0} and oracle3.saw_future


def _daily(days, split_day=None):
    """Daily closes, each seen at its own time, with one split when ``split_day`` is set."""
    lines = []
    for d in range(days):
        t = T0 + timedelta(days=d)
        values = {"Close": 100.0 + d, "Volume": 10.0}
        if d == split_day:
            values[SPLIT] = 2.0
        lines.append({"time": t.isoformat(), "values": values, "seen_at": t.isoformat()})
    return lines


def _revise(lines, day, seen_day, values):
    t = T0 + timedelta(days=day)
    seen = T0 + timedelta(days=seen_day)
    return [*lines, {"time": t.isoformat(), "values": values, "seen_at": seen.isoformat()}]


def test_a_revision_keeps_the_bars_before_it_in_a_new_list():  # (#3494)
    lines = _revise(_daily(30, split_day=5), 15, 21, {"Close": 1.0, "Volume": 10.0})
    index = Basis(lines, None)
    before = index.at(T0 + timedelta(days=20))
    kept = list(before)
    after = index.at(T0 + timedelta(days=22))
    assert after is not before  # a reader that kept the old list sees the change
    assert all(a is b for a, b in zip(after[:15], kept[:15], strict=True))  # not scaled again
    assert after[15] is not kept[15]
    assert after == basis(lines, T0 + timedelta(days=22))


def test_a_revision_that_removes_a_split_scales_every_bar_again():  # (#3494)
    lines = _revise(_daily(12, split_day=5), 5, 8, {"Close": 105.0, "Volume": 10.0})
    index = Basis(lines, None)
    assert index.at(T0 + timedelta(days=7))[0].values["Close"] == 50.0  # before the split, halved
    after = index.at(T0 + timedelta(days=9))
    assert after[0].values["Close"] == 100.0
    assert after == basis(lines, T0 + timedelta(days=9))


def test_a_revision_with_no_split_in_view_keeps_the_raw_bars():  # (#3494)
    lines = _revise(_daily(12), 3, 8, {"Close": 1.0})
    index = Basis(lines, None)
    kept = list(index.at(T0 + timedelta(days=7)))
    after = index.at(T0 + timedelta(days=9))
    assert after[:3] == kept[:3] and after[3].values == {"Close": 1.0}
    assert after == basis(lines, T0 + timedelta(days=9))


@pytest.mark.parametrize("seed", range(20))
def test_the_split_factors_are_the_floats_of_actions(seed):  # (#3494)
    from open_familyoffice.data.markets.actions import Known, _factors
    from open_familyoffice.rules.feed import _factors as suffixed

    r = random.Random(seed)
    bars = []
    for d in range(60):
        t = T0 + timedelta(days=d)
        values = {"Close": 1.0}
        if r.random() < 0.2:
            values[SPLIT] = r.choice([2.0, 3.0, 0.5, 1.5, 7.0, 0.1])
        bars.append(Known(t, values, t + timedelta(days=r.choice([0, 0, 3, 20]))))
    splits = [(b.time, b.values[SPLIT]) for b in bars if b.values.get(SPLIT)]
    assert suffixed(bars, splits) == _factors(bars)


@pytest.mark.parametrize("seed", range(12, 40))
def test_many_revisions_and_splits_match_basis(seed):  # (#3494)
    r = random.Random(seed)
    lines = _series(seed, days=80)
    for _ in range(30):  # revisions that add or drop a split, seen later
        t = T0 + timedelta(days=r.randrange(80))
        values = {"Close": 9.0, SPLIT: r.choice([2.0, 4.0])} if r.random() < 0.3 else {"Close": 8.0}
        seen = t + timedelta(days=r.randrange(0, 30), hours=r.randrange(24))
        lines.append({"time": t.isoformat(), "values": values, "seen_at": seen.isoformat()})
    index = Basis(lines, None)
    for hours in range(0, 130 * 24, 9):
        t = T0 + timedelta(hours=hours)
        assert index.at(t) == basis(lines, t), (seed, hours)
