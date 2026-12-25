"""The ``emotion`` input: a jump in one emotion in the news about a ticker (#1986)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies, tick
from open_familyoffice.data.macro import emotions, gdelt
from open_familyoffice.rules import emotion_reads, expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

DAY = timedelta(days=1)
PX = {t: Source("prices", t) for t in ("A", "B")}
NEWS = {t: Source(gdelt.DATASET, t) for t in ("A", "B")}
FEAR = {"emotion": {"name": "fear"}}


def _registry(strategies_=None):
    """Two stocks, each with prices and its gdelt series."""
    datasets = {name: Dataset(name, "N", "d", "p", "u", "free", ("daily", "hourly"), "free", "raw")
                for name in ("prices", gdelt.DATASET)}  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "NYSE", True, "USD", (PX[t],)) for t in ("A", "B")}
    return Registry(datasets, tickers, strategies_ or {}, {})


def _day(day, fear, words=1000.0):
    """One day's scored bar, as ``emotions.daily`` gives it, with ``fear`` words per 1,000."""
    return Bar(day.isoformat(), {"mentions": 1.0, "words": words, "fear": fear,
                                 KNOWN: (day + DAY).timestamp()})  # fmt: skip


def _news(first, fears):
    """One 15-minute gdelt bar a day from ``first``, with the words that give each fear score."""
    return [Bar((first + i * DAY + timedelta(hours=12)).isoformat(),
                {"mentions": 1.0, "words": 1000.0, "wna negative-fear": f})
            for i, f in enumerate(fears)]  # fmt: skip


def _closes(first, count):
    """Daily closes at the start of each UTC day from ``first``."""
    return [Bar((first + i * DAY).isoformat(), {"Close": 10.0 + i}) for i in range(count)]


# The jumps


def test_a_jump_is_the_day_s_score_against_the_days_with_a_mention_before_it():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    days = [_day(start + i * DAY, f) for i, f in enumerate([1.0, 3.0, 2.0, 8.0, 2.0])]
    found = emotions.jumps(days, "fear", window=3)
    # Day 4 against 1, 3 and 2 (mean 2, deviation 1). Day 5 against 3, 2 and 8.
    assert [b.time for b in found] == [days[3].time, days[4].time]
    assert found[0].values == {"value": pytest.approx(6.0), KNOWN: days[3].values[KNOWN]}
    assert found[1].values["value"] == pytest.approx((2.0 - 13.0 / 3) / 3.2145502536643185)


def test_a_day_with_no_score_is_not_in_the_window_and_a_flat_window_has_no_jump():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    unscored = Bar(
        (start + 2 * DAY).isoformat(),
        {"mentions": 1.0, "words": 0.0, KNOWN: (start + 3 * DAY).timestamp()},
    )
    days = [_day(start, 1.0), _day(start + DAY, 3.0), unscored, _day(start + 3 * DAY, 5.0)]
    # The unscored day is skipped, so day 4 is measured against days 1 and 2.
    found = emotions.jumps(days, "fear", window=2)
    assert [(b.time, b.values["value"]) for b in found] == [(days[3].time, pytest.approx(
        (5.0 - 2.0) / 1.4142135623730951))]  # fmt: skip
    flat = [_day(start + i * DAY, 2.0) for i in range(3)]
    assert emotions.jumps(flat, "fear", window=2) == []
    assert emotions.jumps(days[:2], "fear", window=2) == []  # too few days
    assert emotions.WINDOW == 60  # docs/emotions.md, The signal


# The grammar


def test_emotion_parses_and_checks_its_name():
    assert expr.parse("emotion(fear)") == FEAR
    assert spec.uses(FEAR, "emotion")
    rule = {"score": FEAR, "sizing": {"weights": "equal", "side": "long"}}
    assert spec.check(rule, {}) == rule
    with pytest.raises(spec.SpecError, match="emotion.name: one of anger, anticipation"):
        spec.check({**rule, "score": {"emotion": {"name": "trust"}}}, {})


# The reading


def test_a_jump_counts_once_at_the_first_bar_that_can_see_it():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    # Two quiet days, then a jump on 3 January, public at the start of 4 January.
    series = {PX["A"]: _closes(start, 6), NEWS["A"]: _news(start, [1.0, 3.0, 9.0])}
    data = strategies.Data(_registry(), series)
    days = emotions.daily(series[NEWS["A"]])
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(emotions, "WINDOW", 2)
        jump = emotions.jumps(days, "fear", window=2)[0].values["value"]
        ctx = Context(data, ("A",), {}, "A", start + 6 * DAY)
        # The bars of 3 to 6 January, newest first: the jump shows on 4 January only. The
        # window of 2 days fills with 2 January's score, public on 3 January. So the bars
        # before 3 January have no value, and the run starts when the rule can act.
        assert [value(FEAR, ctx, back) for back in range(4)] == [0.0, 0.0, jump, 0.0]
        with pytest.raises(Short):
            value(FEAR, ctx, 4)
        parameters = {"z": 2, "n": 2, "zero": 0, "one": 1}
        rule = spec.check(expr.compile_rule({
            "score": "$one", "when": "sum(gt(emotion(fear), $z), n) > $zero",
            "sizing": {"weights": "equal", "side": "long"}}), parameters)  # fmt: skip
        held = interpret(rule, ("A",), parameters)

        def held_at(days):  # the targets at the close of the day-th bar, 21:00 UTC
            data = strategies.Data(_registry(), {**series, PX["A"]: _closes(start, days)})
            return held(data, start + (days - 1) * DAY + timedelta(hours=21))

        assert held_at(3) == {}  # 3 January: the jump isn't public until 4 January
        assert held_at(4) == {"A": 1.0}  # 4 January: the first close after it
        assert held_at(5) == {"A": 1.0}  # 5 January: within 2 bars
        assert held_at(6) == {}  # 6 January: the jump has left the window


def test_the_largest_jump_since_the_bar_before_counts_and_a_later_one_waits():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    data = strategies.Data(_registry(), {PX["A"]: _closes(start, 2)})
    found = [(start.timestamp() + 1, 1.0), (start.timestamp() + 2, 4.0),
             ((start + 5 * DAY).timestamp(), 9.0)]  # fmt: skip
    kept = emotion_reads.News([], jumps={"fear": found}, full={"fear": start.timestamp()})
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(emotion_reads, "news", lambda ctx: kept)
        ctx = Context(data, ("A",), {}, "A", start + 2 * DAY)
        # Both early jumps are public by the second bar, read at now: the larger counts. The
        # one public on 6 January is after now, so no bar sees it.
        assert emotion_reads.on_bars(ctx, "fear") == [0.0, 4.0]
        assert emotion_reads.on_bars(ctx, "joy") == []  # its window never filled
        # A reading before the newest bar's own time still reads that bar at its own time.
        three = strategies.Data(_registry(), {PX["A"]: _closes(start, 3)})
        found[2] = ((start + DAY + timedelta(hours=18)).timestamp(), 9.0)
        early = Context(three, ("A",), {}, "A", start + DAY + timedelta(hours=12))
        assert emotion_reads.on_bars(early, "fear") == [0.0, 4.0, 9.0]
        empty = strategies.Data(_registry(), {PX["A"]: []})
        assert emotion_reads.on_bars(Context(empty, ("A",), {}, "A", start), "fear") == []
        # A jump public after the newest bar's time, but by now, shows at the newest bar.
        found[2] = ((start + DAY + timedelta(hours=12)).timestamp(), 6.0)
        assert emotion_reads.on_bars(ctx, "fear") == [0.0, 6.0]


def test_views_and_carry_still_read_on_the_ticker_s_bars():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    ctx = Context(strategies.Data(_registry(), {PX["A"]: _closes(start, 2)}), ("A",), {}, "A",
                  start + 2 * DAY)  # fmt: skip
    # A has no article and no rates, so each reads nothing on its bars.
    assert ctx.input("views", {}) == ([], 0)
    assert ctx.input("carry", {}) == ([], 0)


def test_the_reading_keeps_its_work_and_agrees_with_the_jumps_of_the_whole_series():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    fears = [1.0, 3.0, 2.0, 2.0, 2.0, 8.0, 1.0, 5.0]
    bars = _news(start, fears)
    quiet = Bar((start + 8 * DAY + timedelta(hours=1)).isoformat(), {"mentions": 0.0, "words": 0.0})
    unscored = Bar(
        (start + 9 * DAY + timedelta(hours=1)).isoformat(), {"mentions": 1.0, "words": 0.0}
    )
    whole = [*bars, quiet, unscored]
    feed: list[Bar] = []  # the feed's list, which grows in place as the run moves on
    data = strategies.Data(_registry(), {NEWS["A"]: feed})
    history: dict = {}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(emotions, "WINDOW", 3)
        kept = None
        for day in range(1, 12):
            feed.extend(b for b in whole[len(feed):]
                        if datetime.fromisoformat(b.time) < start + day * DAY)  # fmt: skip
            ctx = Context(data, ("A",), {}, "A", start + day * DAY, history=history)
            found = emotion_reads.news(ctx)
            assert kept is None or found is kept  # the list grew in place: the work is kept
            # The days before the reading's day are public at its start, read exactly then.
            assert len(found.scores.get("fear", [])) == min(day, len(fears))
            kept = found
        expected = emotions.jumps(emotions.daily(whole), "fear", window=3)
        assert kept.jumps["fear"] == [(b.values[KNOWN], b.values["value"]) for b in expected]
        assert kept.scores["fear"] == fears  # the quiet and unscored days add no score
        assert kept.open == {} and kept.seen == len(whole)
        assert kept.full["fear"] == (start + 3 * DAY).timestamp()  # day 3, public on day 4
        # A new list, as when the feed rebuilds its view, starts the work again.
        rebuilt = strategies.Data(_registry(), {NEWS["A"]: list(whole)})
        again = emotion_reads.news(Context(rebuilt, ("A",), {}, "A", start + 11 * DAY,
                                           history=history))  # fmt: skip
        assert again is not kept and again.jumps == kept.jumps
        assert again.open == {}  # the quiet day, closed with later days in one read, skips
        # A bar changed in place, in the same list, starts the work again too.
        one = [bars[0]]
        same = strategies.Data(_registry(), {NEWS["B"]: one})
        first = emotion_reads.news(Context(same, ("B",), {}, "B", start, history=history))
        one[0] = bars[1]
        one.append(bars[2])
        second = emotion_reads.news(Context(same, ("B",), {}, "B", start, history=history))
        assert second is not first and second.open.keys() == {start + DAY, start + 2 * DAY}
        # A ticker with no gdelt series has no news.
        none = strategies.Data(_registry(), {})
        assert emotion_reads.news(Context(none, ("B",), {}, "B", start)).jumps == {}
        # A flat window has no jump.
        flat = strategies.Data(_registry(), {NEWS["B"]: _news(start, [2.0] * 5)})
        assert emotion_reads.news(Context(flat, ("B",), {}, "B", start + 6 * DAY)).jumps == {}


def test_data_reads_a_ticker_s_jumps_from_its_gdelt_series():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    fears = [1.0, 2.0] * 30 + [20.0]
    data = strategies.Data(_registry(), {NEWS["A"]: _news(start, fears)})
    found = data.emotion("A", "fear")
    assert len(found) == 1 and found[0].time == (start + 60 * DAY).isoformat()
    assert data.emotion("B", "fear") == []  # its series isn't read here


# The pull plan


def test_a_rule_that_reads_emotion_reads_each_ticker_s_gdelt_series_hourly():
    rule = {"score": FEAR, "sizing": {"weights": "equal", "side": "long"}}
    s = Strategy("e", "E", "d", "daily", "prelive", ("A", "B"), (), {}, rule=rule)
    reg = _registry({"e": s})
    assert strategies.filed(reg, s) == [NEWS["A"], NEWS["B"]]
    assert strategies.filed(reg, replace(s, rule={**rule, "score": {"price": {}}})) == []
    assert strategies.bars_of(NEWS["A"], "daily") == "hourly"
    # The tick pulls the prices, but not the gdelt series: pull-gdelt pulls them all.
    wanted = tick.needs(reg, [])
    assert (PX["A"], "daily") in wanted
    assert not [key for key in wanted if key[0].dataset == gdelt.DATASET]


def test_a_reader_keeps_the_gdelt_bars_that_the_store_holds():
    from open_familyoffice.data.markets.fetchers import FETCHERS

    # pull-gdelt writes every ticker's series at once, so one series' fetch adds nothing.
    assert FETCHERS[gdelt.DATASET] is gdelt.kept
    assert gdelt.kept("AAPL", "hourly", "2026-12-01T00:00:00+00:00") == []


def test_on_bars_window_boundaries():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    data = strategies.Data(_registry(), {PX["A"]: _closes(start, 3)})
    # Window fills exactly at cutoff and a jump lands at cutoff: keeps the last bar.
    cutoff = start + 3 * DAY
    at_cutoff = cutoff.timestamp()
    before_full = (start + timedelta(hours=12)).timestamp()
    kept = emotion_reads.News(
        [],
        jumps={"fear": [(before_full, 3.0), (at_cutoff, 5.0)]},
        full={"fear": at_cutoff},
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(emotion_reads, "news", lambda ctx: kept)
        ctx = Context(data, ("A",), {}, "A", cutoff)
        assert emotion_reads.on_bars(ctx, "fear") == [5.0]
        # Window fills strictly after cutoff: no bar is eligible yet.
        kept.full["fear"] = (start + 4 * DAY).timestamp()
        assert emotion_reads.on_bars(ctx, "fear") == []


def test_records_public_and_known_times_rules():
    from open_familyoffice.store import records as rec

    # KNOWN short-circuits seen_at parsing and is never pulled earlier by backfill delay.
    t0 = "2025-01-01T00:00:00+00:00"
    t0_ts = datetime.fromisoformat(t0).timestamp()
    later = (datetime(2025, 1, 10, tzinfo=UTC)).timestamp()
    with_known = {"time": t0, "seen_at": "not-a-timestamp", "values": {KNOWN: later}}
    assert rec.public(with_known) == later
    assert rec.known_times([with_known], delay=None) == [(later, with_known)]
    assert rec.known_times([with_known], delay=DAY) == [(later, with_known)]
    # Only the first un-stamped line for a time uses the backfill delay; a revision uses seen_at.
    first = {"time": t0, "seen_at": "2025-01-10T00:00:00+00:00", "values": {"v": 1.0}}
    rev = {"time": t0, "seen_at": "2025-01-11T00:00:00+00:00", "values": {"v": 2.0}}
    rev_ts = datetime(2025, 1, 11, tzinfo=UTC).timestamp()
    assert rec.known_times([first, rev], delay=DAY) == [(t0_ts + 86400.0, first), (rev_ts, rev)]
