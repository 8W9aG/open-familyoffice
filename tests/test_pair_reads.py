"""The ``ticker`` input: another ticker's close, on the reading ticker's bars (#1188)."""

from datetime import UTC, datetime

import pytest

from open_familyoffice.rules import expr, pair_reads, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.rules.interpreter_context import clock_of
from open_familyoffice.store.store import Bar

SLV = {"ticker": {"id": "SLV"}}
P = {"w": 2}
T0 = datetime(2025, 1, 1, tzinfo=UTC)


def _bars(points):
    """Bars at each (day, close), with one bar that has no close first."""
    out = [Bar("2024-01-01T00:00:00+00:00", {"Volume": 1.0})]
    return out + [Bar(f"2024-01-{d:02d}T00:00:00+00:00", {"Close": c}) for d, c in points]


class Feed:
    """Two tickers' daily bars, as the harness's feed shows them up to now."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, **bars):
        self.bars = {t: _bars(p) for t, p in bars.items()}

    def ticker(self, ticker):
        return self.bars[ticker]


GLD = [(2, 200.0), (3, 202.0), (4, 204.0), (5, 206.0), (8, 210.0)]


def _read(node, feed, back=0, reading="GLD"):
    return value(node, Context(feed, ("GLD", "SLV"), P, reading), back)


def test_each_bar_reads_the_other_ticker_s_last_close_at_or_before_it():
    # SLV lists a day later, misses day 5 and has a bar on day 6 that GLD hasn't.
    feed = Feed(GLD=GLD, SLV=[(3, 20.0), (4, 21.0), (6, 22.0), (8, 23.0)])
    xs, n = pair_reads.aligned(Context(feed, ("GLD", "SLV"), P, "GLD"), "SLV")
    assert (xs, n) == ([20.0, 21.0, 21.0, 23.0], 4)  # GLD's days 3, 4, 5 and 8
    assert _read(SLV, feed) == 23.0 and _read(SLV, feed, 2) == 21.0
    with pytest.raises(Short):
        _read(SLV, feed, 4)  # GLD's day 2: SLV has no close yet
    ratio = {"ratio": {"a": {"price": {}}, "b": SLV}}
    assert _read(ratio, feed) == pytest.approx(210.0 / 23.0)


def test_a_close_after_the_last_bar_is_never_read():
    later = Feed(GLD=GLD[:3], SLV=[(2, 20.0), (3, 21.0), (4, 22.0), (5, 99.0)])
    assert _read(SLV, later) == 22.0  # GLD's last bar is day 4: SLV's day 5 is later


def test_the_reading_is_cached_per_ticker_and_counts_bars_like_price():
    feed = Feed(GLD=GLD, SLV=[(2, 20.0), (8, 23.0)])
    ctx = Context(feed, ("GLD", "SLV"), P, "GLD")
    first = pair_reads.aligned(ctx, "SLV")
    feed.bars["SLV"] = _bars([(2, 99.0)])  # the cache is per reading: this one isn't seen
    assert pair_reads.aligned(ctx, "SLV") == first
    assert clock_of(SLV, {}) == "bars"
    mean = {"mean": {"of": SLV, "window": "w"}}
    spec.node(mean, P, "test")
    assert _read(mean, Feed(GLD=GLD, SLV=[(2, 20.0), (8, 23.0)])) == pytest.approx(21.5)


def test_the_text_form_and_the_check_of_the_strategy_s_tickers():
    rule = expr.compile_rule({"score": "ratio(price, ticker(SLV))",
                              "sizing": {"weights": "equal", "side": "long"}})  # fmt: skip
    assert rule["score"] == {"ratio": {"a": {"price": {}}, "b": SLV}}
    assert spec.check(rule, {}, ("GLD", "SLV")) == rule
    assert spec.check(rule, {}) == rule  # no tickers given: names unchecked
    with pytest.raises(spec.SpecError, match=r"^rule: ticker\(SLV\) isn't one of the strategy"):
        spec.check(rule, {}, ("GLD",))
    nested = {"and": {"of": [{"gt": {"a": SLV, "b": {"ticker": {"id": "PPLT"}}}}]}}
    assert spec.named_tickers({"when": nested, "x": [1, "a"]}) == ["SLV", "PPLT"]
    assert spec.named_tickers({"ticker": "SLV"}) == []  # not a node: a field named ticker


def test_a_gold_silver_ratio_rule_holds_gold_when_the_ratio_is_high():
    rule = {"score": {"price": {}},
            "when": {"gt": {"a": {"ratio": {"a": {"price": {}}, "b": SLV}},
                            "b": {"value": {"name": "w"}}}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    spec.check(rule, P, ("GLD", "SLV"))
    targets = interpret(rule, ("GLD",), P)
    assert targets(Feed(GLD=GLD, SLV=[(2, 60.0), (8, 70.0)]), T0) == {
        "GLD": 1.0
    }  # 210/70 = 3, over 2
    assert targets(Feed(GLD=GLD, SLV=[(2, 60.0), (8, 105.0)]), T0) == {}  # 210/105 = 2, not over 2


def test_two_other_tickers_in_one_reading_each_keep_their_own_closes():
    feed = Feed(GLD=GLD, SLV=[(2, 20.0)], PPLT=[(2, 900.0)])
    ctx = Context(feed, ("GLD", "SLV", "PPLT"), P, "GLD")
    assert pair_reads.aligned(ctx, "SLV")[0][-1] == 20.0
    assert pair_reads.aligned(ctx, "PPLT")[0][-1] == 900.0


class _GrowingFeed:
    """Append-only feed mimicking ``feed.incremental()`` across forward bars (#1722)."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, **bars):
        self.bars = {t: list(bs) for t, bs in bars.items()}

    def ticker(self, ticker):
        return self.bars[ticker]


def _iso(day: int, offset: str = "+00:00", hour: int = 0) -> str:
    """ISO-8601 timestamp in January 2024 for ``day`` and ``hour``."""
    return f"2024-01-{day:02d}T{hour:02d}:00:00{offset}"


def _fresh_aligned(feed, reading: str, other: str) -> list[float]:
    """Reference full alignment with a fresh empty history."""
    return list(pair_reads.aligned(Context(feed, (reading, other), P, reading), other)[0])


def test_incremental_run_parses_each_bar_once_not_quadratically(monkeypatch):
    """An N-bar incremental run parses and aligns O(N) times, not O(N^2) (#1722)."""
    parses = 0
    searches = 0
    real_datetime = pair_reads.datetime
    real_bisect_right = pair_reads.bisect.bisect_right

    class _CountingDatetime:
        @staticmethod
        def fromisoformat(text: str) -> datetime:
            nonlocal parses
            parses += 1
            return real_datetime.fromisoformat(text)

    def _counting_bisect_right(a, x, *args):
        nonlocal searches
        searches += 1
        return real_bisect_right(a, x, *args)

    monkeypatch.setattr(pair_reads, "datetime", _CountingDatetime)
    monkeypatch.setattr(pair_reads.bisect, "bisect_right", _counting_bisect_right)
    n_bars = 40
    feed = _GrowingFeed(GLD=[], SLV=[], PPLT=[])
    history: dict = {}
    for i in range(1, n_bars + 1):
        day = (i - 1) // 2 + 1
        hour = (i - 1) % 2 * 12
        ts = _iso(day, hour=hour)
        feed.bars["GLD"].append(Bar(ts, {"Close": 100.0 + i}))
        if i % 5 == 0:
            feed.bars["SLV"].append(Bar(ts, {"Volume": 1.0}))  # no Close: skipped
        else:
            feed.bars["SLV"].append(Bar(ts, {"Close": 20.0 + i}))
        feed.bars["PPLT"].append(Bar(ts, {"Close": 900.0 + i}))
        ctx = Context(feed, ("GLD", "SLV", "PPLT"), P, "GLD", history=history)
        got_slv, count_slv = pair_reads.aligned(ctx, "SLV")
        got_pplt, count_pplt = pair_reads.aligned(ctx, "PPLT")
        assert count_slv == len(got_slv) and count_pplt == len(got_pplt)
        # Re-evaluating with unchanged bars does zero extra parsing or alignment.
        ctx_same = Context(feed, ("GLD", "SLV", "PPLT"), P, "GLD", history=history)
        assert pair_reads.aligned(ctx_same, "SLV") == (got_slv, count_slv)
        assert pair_reads.aligned(ctx_same, "PPLT") == (got_pplt, count_pplt)
    priced_slv = sum(1 for b in feed.bars["SLV"] if "Close" in b.values)
    assert parses == priced_slv + n_bars  # O(N) parses across both other tickers, not O(N^2)
    assert searches == 2 * n_bars  # O(N) alignment searches across both pairs, not O(N^2)
    # Final incremental results match fresh uncached alignments.
    monkeypatch.setattr(pair_reads, "datetime", real_datetime)
    monkeypatch.setattr(pair_reads.bisect, "bisect_right", real_bisect_right)
    assert got_slv == _fresh_aligned(feed, "GLD", "SLV")
    assert got_pplt == _fresh_aligned(feed, "GLD", "PPLT")


def test_incremental_alignment_handles_empty_delayed_and_rewound_bars():
    """Empty starts, delayed other bars, duplicate stamps, and leading skips match full runs."""
    feed = _GrowingFeed(GLD=[], SLV=[Bar(_iso(3), {"Close": 20.0})])
    history: dict = {}

    def step(reading: str = "GLD", other: str = "SLV") -> list[float]:
        ctx = Context(feed, ("GLD", "SLV"), P, reading, history=history)
        got, count = pair_reads.aligned(ctx, other)
        assert count == len(got)
        assert got == _fresh_aligned(feed, reading, other)
        return list(got)

    # Reading ticker empty while other is non-empty.
    assert step() == []
    # One reading bar before other's first close increments skip by 1.
    feed.bars["GLD"].append(Bar(_iso(1), {"Close": 100.0}))
    assert step() == []
    feed.bars["GLD"].append(Bar(_iso(3), {"Close": 102.0}))
    assert step() == [20.0]
    feed.bars["GLD"].append(Bar(_iso(4), {"Close": 103.0}))
    assert step() == [20.0, 20.0]
    # Delayed bar arriving at the exact timestamp of GLD's last bar rewinds and updates it.
    feed.bars["SLV"].append(Bar(_iso(4), {"Close": 21.0}))
    assert step() == [20.0, 21.0]
    # Rewinding back to the first aligned bar verifies skip == 1 (not 2).
    feed.bars["SLV"].append(Bar(_iso(3), {"Close": 22.0}))
    feed.bars["SLV"].sort(key=lambda b: b.time)
    feed.bars["SLV"] = list(feed.bars["SLV"])  # rebuild cleanly after out-of-order insert
    assert step() == [22.0, 21.0]
    # Rewind at start == 1 (single reading bar) updates it in place.
    single = _GrowingFeed(GLD=[Bar(_iso(2), {"Close": 100.0})], SLV=[Bar(_iso(2), {"Close": 15.0})])
    sh: dict = {}
    assert pair_reads.aligned(Context(single, ("GLD", "SLV"), P, "GLD", history=sh), "SLV") == (
        [15.0],
        1,
    )
    single.bars["SLV"].append(Bar(_iso(2), {"Close": 18.0}))
    assert pair_reads.aligned(Context(single, ("GLD", "SLV"), P, "GLD", history=sh), "SLV") == (
        [18.0],
        1,
    )
    # Rewind after a single leading skipped bar (skip == 1) and after two (skip == 2).
    for skipped_days in ((1,), (1, 2)):
        skip_feed = _GrowingFeed(
            GLD=[
                *(Bar(_iso(d), {"Close": 98.0 + d}) for d in skipped_days),
                Bar(_iso(3), {"Close": 100.0}),
                Bar(_iso(4), {"Close": 101.0}),
            ],
            SLV=[Bar(_iso(3), {"Close": 20.0})],
        )
        skip_history: dict = {}
        ctx_s1 = Context(skip_feed, ("GLD", "SLV"), P, "GLD", history=skip_history)
        assert pair_reads.aligned(ctx_s1, "SLV") == ([20.0, 20.0], 2)
        skip_feed.bars["SLV"].append(Bar(_iso(3), {"Close": 25.0}))
        ctx_s2 = Context(skip_feed, ("GLD", "SLV"), P, "GLD", history=skip_history)
        assert pair_reads.aligned(ctx_s2, "SLV") == ([25.0, 25.0], 2)
    # Second reading ticker sharing the same history keeps its own alignment state.
    assert step(reading="SLV", other="GLD") == [102.0, 102.0, 103.0]


def test_incremental_alignment_when_other_starts_empty_then_arrives():
    """Other starting empty tracks skipped reading bars and rewinds if other back-fills."""
    feed = _GrowingFeed(
        GLD=[Bar(_iso(2), {"Close": 100.0}), Bar(_iso(3), {"Close": 101.0})],
        SLV=[],
    )
    history: dict = {}

    def step() -> list[float]:
        ctx = Context(feed, ("GLD", "SLV"), P, "GLD", history=history)
        got, count = pair_reads.aligned(ctx, "SLV")
        assert count == len(got)
        assert got == _fresh_aligned(feed, "GLD", "SLV")
        return list(got)

    assert step() == []
    # Other arrives strictly after previous GLD bars: skip stays 2, then later rewind uses skip.
    feed.bars["GLD"].append(Bar(_iso(4), {"Close": 102.0}))
    feed.bars["SLV"].append(Bar(_iso(4), {"Close": 20.0}))
    assert step() == [20.0]
    feed.bars["SLV"].append(Bar(_iso(4), {"Close": 25.0}))
    assert step() == [25.0]

    # Separate pair where other starts empty and then lands at or before an existing GLD bar.
    feed2 = _GrowingFeed(
        GLD=[Bar(_iso(2), {"Close": 100.0}), Bar(_iso(3), {"Close": 101.0})],
        SLV=[],
    )
    history2: dict = {}
    ctx0 = Context(feed2, ("GLD", "SLV"), P, "GLD", history=history2)
    assert pair_reads.aligned(ctx0, "SLV") == ([], 0)
    feed2.bars["SLV"].append(Bar(_iso(2), {"Close": 30.0}))
    ctx1 = Context(feed2, ("GLD", "SLV"), P, "GLD", history=history2)
    assert pair_reads.aligned(ctx1, "SLV") == ([30.0, 30.0], 2)
    # A second delayed bar after empty->filled verifies state.skip was updated cleanly.
    feed2.bars["SLV"].append(Bar(_iso(2), {"Close": 35.0}))
    ctx2 = Context(feed2, ("GLD", "SLV"), P, "GLD", history=history2)
    assert pair_reads.aligned(ctx2, "SLV") == ([35.0, 35.0], 2)


def test_incremental_alignment_rebuilds_on_list_replacement_and_handles_timezones():
    """Replacing either ticker's bar list (as on a split) rebuilds, and time zones align."""
    from open_familyoffice.rules.feed import incremental

    feed = _GrowingFeed(
        GLD=[Bar(_iso(2, "-05:00", hour=16), {"Close": 200.0})],
        SLV=[Bar(_iso(2, "+00:00", hour=21), {"Close": 20.0})],  # same UTC instant
    )
    history: dict = {}
    ctx1 = Context(feed, ("GLD", "SLV"), P, "GLD", history=history)
    assert pair_reads.aligned(ctx1, "SLV") == ([20.0], 1)

    # Replacing other's list (as a split does) forces a clean rebuild.
    feed.bars["SLV"] = [Bar(_iso(2, "+00:00", hour=21), {"Close": 10.0})]
    ctx2 = Context(feed, ("GLD", "SLV"), P, "GLD", history=history)
    assert pair_reads.aligned(ctx2, "SLV") == ([10.0], 1)

    # Replacing the reading ticker's list also forces a clean rebuild.
    feed.bars["GLD"] = [
        Bar(_iso(2, "-05:00", hour=16), {"Close": 200.0}),
        Bar(_iso(3, "-05:00", hour=16), {"Close": 205.0}),
    ]
    ctx3 = Context(feed, ("GLD", "SLV"), P, "GLD", history=history)
    assert pair_reads.aligned(ctx3, "SLV") == ([10.0, 10.0], 2)

    # End-to-end check with feed.incremental() through a 2-for-1 split on SLV.
    gld_recs = [
        {"time": _iso(2), "seen_at": _iso(2), "values": {"Close": 200.0}},
        {"time": _iso(3), "seen_at": _iso(3), "values": {"Close": 202.0}},
    ]
    slv_recs = [
        {"time": _iso(2), "seen_at": _iso(2), "values": {"Close": 40.0}},
        {"time": _iso(3), "seen_at": _iso(3), "values": {"Close": 21.0, "Stock Splits": 2.0}},
    ]
    inc = incremental()

    class _IncFeed:
        series: dict = {}  # noqa: RUF012

        def __init__(self, now: datetime):
            self.now = now

        def ticker(self, ticker: str):
            return inc(gld_recs if ticker == "GLD" else slv_recs, self.now, None)

    split_history: dict = {}
    t2 = datetime.fromisoformat(_iso(2))
    t3 = datetime.fromisoformat(_iso(3))
    c2 = Context(_IncFeed(t2), ("GLD", "SLV"), P, "GLD", history=split_history)
    assert pair_reads.aligned(c2, "SLV") == ([40.0], 1)
    c3 = Context(_IncFeed(t3), ("GLD", "SLV"), P, "GLD", history=split_history)
    # After the 2-for-1 split on day 3, day 2's SLV close is split-adjusted to 20.0.
    assert pair_reads.aligned(c3, "SLV") == ([20.0, 21.0], 2)
