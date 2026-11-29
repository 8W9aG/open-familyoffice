"""The data-quality report finds each fault planted in a series, as known at the read (#441)."""

import math
import random
import statistics
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

from open_familyoffice import quality
from open_familyoffice.units import Source

START = datetime(2024, 1, 1, tzinfo=UTC)  # a Monday
AT = datetime(2026, 1, 1, tzinfo=UTC)


def _line(day, close, seen=None):
    time = START + timedelta(days=day)
    return {"time": time.isoformat(), "values": {"Close": close},
            "seen_at": (seen or time + timedelta(hours=20)).isoformat()}  # fmt: skip


def _weekdays(n, seed=0, vol=0.01):
    """A random walk on the first ``n`` weekdays from START, as (day offset, close)."""
    r, p, out, day = random.Random(seed), 100.0, [], 0
    while len(out) < n:
        if (START + timedelta(days=day)).weekday() < 5:
            p *= math.exp(r.gauss(0, vol))
            out.append((day, p))
        day += 1
    return out


def _lines(points):
    return [_line(d, c) for d, c in points]


def test_a_clean_series_passes():
    q = quality.report(_lines(_weekdays(200)), AT)
    assert q == quality.Quality(200, 0, 0, 0, 0, 0, (), 0)
    assert quality.check("AAA", q).passed


def test_weekends_are_not_gaps_but_missing_weekdays_are():
    days = [date(2024, 1, 5), date(2024, 1, 8), date(2024, 1, 12), date(2024, 1, 13)]
    assert quality.gaps(days, every_day=False) == (3, 1, 3)  # 9, 10 and 11 January
    assert quality.gaps(days, every_day=True) == (5, 2, 3)  # 6, 7 and 9 to 11 January


def test_a_long_gap_fails_the_check_and_a_holiday_does_not():
    points = _weekdays(200)
    holiday = quality.report(_lines(points[:50] + points[51:]), AT)
    assert (holiday.missing, holiday.longest_gap) == (1, 1)
    assert quality.check("AAA", holiday).passed
    outage = quality.report(_lines(points[:50] + points[55:]), AT)
    assert (outage.missing, outage.gaps, outage.longest_gap) == (5, 1, 5)
    assert not quality.check("AAA", outage).passed


def test_gaps_are_not_counted_for_a_series_that_is_not_daily():
    q = quality.report(_lines(_weekdays(100)[::5]), AT, every_day=None)
    assert (q.missing, q.gaps, q.longest_gap) == (None, 0, 0)
    assert "gaps not counted" in quality.check("AAA", q).reason


def test_a_run_of_the_same_close_is_stale():
    assert quality.stale([1, 2, 2, 2, 2, 2, 3, 3, 3, 3]) == (1, 5)
    assert quality.stale([1, 1, 1, 1]) == (0, 0)
    assert quality.stale([4, 4, 4, 4, 4, 4]) == (1, 6)
    points = _weekdays(200)
    frozen = points[:100] + [(d, points[99][1]) for d, _ in points[100:107]] + points[107:]
    q = quality.report(_lines(frozen), AT)
    assert (q.stale, q.longest_stale) == (1, 8)
    assert not quality.check("AAA", q).passed


def test_a_jump_and_a_split_like_move_are_suspect():
    points = _weekdays(200)
    jumped = points[:120] + [(d, c * 1.3) for d, c in points[120:]]
    q = quality.report(_lines(jumped), AT)
    assert q.suspect == ((START + timedelta(days=points[120][0])).isoformat(),)
    scale = points[29][1] / points[30][1] / 2  # day 30 closes at exactly half of day 29
    halved = points[:30] + [(d, c * scale) for d, c in points[30:]]
    q = quality.report(_lines(halved), AT)
    assert q.suspect == ((START + timedelta(days=points[30][0])).isoformat(),)
    assert "1 suspect moves, first 2024" in quality.check("AAA", q).reason


def test_a_jump_needs_a_full_window_before_it():
    times = [START + timedelta(days=d) for d in range(quality.WINDOW + 1)]
    closes = [100.0 * (1.001 if i % 2 else 1) for i in range(quality.WINDOW)] + [200.0]
    assert quality.jumps(times, closes) == []
    flat = [100.0] * (quality.WINDOW + 2)
    assert quality.jumps([*times, times[-1]], flat[:-1] + [150.0]) == []  # no deviation


def test_a_jump_at_the_threshold_is_not_suspect():
    up, down = 1.01, 1 / 1.01
    closes = [100.0]
    for i in range(quality.WINDOW):
        closes.append(closes[-1] * (up if i % 2 else down))
    returns = [b / a - 1 for a, b in zip(closes, closes[1:], strict=False)]
    sd = statistics.stdev(returns)
    times = [START + timedelta(days=d) for d in range(len(closes) + 1)]
    edge = closes + [closes[-1] * (1 + quality.JUMP * sd * 0.999)]
    assert quality.jumps(times, edge) == []
    over = closes + [closes[-1] * (1 + quality.JUMP * sd * 1.001)]
    assert quality.jumps(times, over) == [times[-1]]


def test_only_revisions_known_at_the_read_count():
    lines = _lines(_weekdays(20))
    revised = dict(lines[5], values={"Close": 1.0}, seen_at="2025-06-01T00:00:00+00:00")
    records = [*lines, revised]
    assert quality.report(records, datetime(2025, 1, 1, tzinfo=UTC)).revised == 0
    q = quality.report(records, AT)
    assert q.revised == 1
    assert not quality.check("AAA", q).passed
    assert quality.revisions(records, AT) == 1


def test_the_report_reads_only_bars_known_at_the_read():
    lines = _lines(_weekdays(50))
    early = datetime.fromisoformat(lines[19]["seen_at"])
    assert quality.report(lines, early).bars == 20


def test_the_reason_names_every_number():
    q = quality.Quality(10, 4, 2, 3, 1, 6, ("2024-02-01T00:00:00+00:00",), 2)
    reason = quality.check("AAA", q).reason
    assert reason == (
        "a warning that doesn't change the verdict (#441): AAA, 10 bars: 4 expected days "
        "missing in 2 runs, the longest 3, 1 runs of 5 or more equal closes, the longest 6, "
        "1 suspect moves, "
        "first 2024-02-01T00:00:00+00:00, 2 times revised"
    )
    assert not quality.check("AAA", q).passed
    assert quality.check("AAA", quality.Quality(10, 3, 1, 3, 0, 0, (), 0)).passed


def test_a_revision_seen_at_the_read_counts():
    lines = _lines(_weekdays(10))
    revised = dict(lines[2], values={"Close": 1.0}, seen_at="2025-06-01T00:00:00+00:00")
    assert quality.revisions([*lines, revised], datetime(2025, 6, 1, tzinfo=UTC)) == 1


def test_a_bar_with_no_positive_close_is_left_out():
    lines = _lines(_weekdays(10))
    lines[4] = dict(lines[4], values={"Close": 0.0})
    assert quality.report(lines, AT).bars == 9


def test_a_crypto_series_expects_weekends():
    q = quality.report(_lines(_weekdays(10)), AT, every_day=True)
    assert (q.missing, q.gaps, q.longest_gap) == (2, 1, 2)  # the one weekend inside


def _registry(market):
    tickers = {"AAA": SimpleNamespace(market=market)}
    return SimpleNamespace(tickers=tickers)


def test_checks_count_gaps_for_a_daily_strategy_only():
    src = Source("yahoo-finance", "AAA")
    points = _weekdays(30)
    records = {src: _lines(points)}
    daily = quality.checks(_registry("equities"), records, {"AAA": src}, AT, "daily")
    assert "0 expected days missing" in daily[0].reason
    crypto = quality.checks(_registry("crypto"), records, {"AAA": src}, AT, "daily")
    assert "10 expected days missing" in crypto[0].reason  # five weekends
    weekly = quality.checks(_registry("equities"), records, {"AAA": src}, AT, "weekly")
    assert "gaps not counted" in weekly[0].reason


def test_checks_use_the_datasets_backfill_delay():
    src = Source("yahoo-finance", "AAA")
    late = [dict(line, seen_at="2025-12-31T00:00:00+00:00") for line in _lines(_weekdays(30))]
    read = START + timedelta(days=60)  # long before the pull, after each bar's own day
    (check,) = quality.checks(_registry("equities"), {src: late}, {"AAA": src}, read, "daily")
    assert "30 bars" in check.reason  # back-filled: known a day after its own time
    other = Source("prices", "AAA")
    (none,) = quality.checks(_registry("equities"), {other: late}, {"AAA": other}, read, "daily")
    assert "0 bars" in none.reason
