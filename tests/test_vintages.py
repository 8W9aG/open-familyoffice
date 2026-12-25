from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import tick
from open_familyoffice.rules.interpreter import Context
from open_familyoffice.store import vintages
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Source
from tests.test_interpreter_align import _setup, stamp

FIRST = datetime(2002, 1, 15, tzinfo=UTC)  # the series' first vintage, as ALFRED's
LAG = timedelta(days=40)  # the usual lag of the later observations


def line(t, known, value=1.0):
    return {"time": t.isoformat(), "values": {"value": value, KNOWN: known.timestamp()},
            "seen_at": "2026-12-01T00:00:00+00:00"}  # fmt: skip


def series(later=vintages.MIN_LAGS, lag=LAG, old=None):
    """Old monthly observations all first in FIRST's vintage, and ``later`` ones after it."""
    old = old or [datetime(2001, m, 1, tzinfo=UTC) for m in range(1, 13)]
    lines = [line(t, FIRST) for t in old]
    months = range(1, later + 1)
    lines += [line(t, t + lag) for t in (datetime(2002 + m // 12, m % 12 + 1, 1, tzinfo=UTC)
                                         for m in months)]  # fmt: skip
    return lines


def test_a_first_vintage_observation_is_estimated_at_its_time_plus_the_usual_lag():
    lines = series()
    june = datetime(2001, 6, 1, tzinfo=UTC)
    assert vintages.released(lines, None)[june.timestamp()] == FIRST.timestamp()
    got = vintages.released(lines, None, estimated=True)
    assert got[june.timestamp()] == (june + LAG).timestamp()
    # A later observation keeps its own first release.
    feb = datetime(2002, 2, 1, tzinfo=UTC)
    assert got[feb.timestamp()] == (feb + LAG).timestamp()


def test_the_usual_lag_is_the_median_of_the_later_first_releases():
    lines = series()
    # One late first release among the later ones moves a mean, not the median.
    lines[-1] = line(datetime.fromisoformat(lines[-1]["time"]), datetime(2004, 1, 1, tzinfo=UTC))
    june = datetime(2001, 6, 1, tzinfo=UTC)
    got = vintages.released(lines, None, estimated=True)
    assert got[june.timestamp()] == (june + LAG).timestamp()


FIRST_DAILY = datetime(2005, 6, 29, tzinfo=UTC)  # a Wednesday, as DGS10's first vintage


def business_days(start, n):
    """``n`` weekdays from ``start`` on, as the times of a daily FRED series."""
    days = (start + timedelta(days=i) for i in range(n * 2))
    return [d for d in days if d.weekday() < 5][:n]


def daily(later_weeks=vintages.MIN_LAGS, old_weeks=4, friday=timedelta(days=4)):
    """A daily series: posted two days after a weekday's value, and ``friday`` after Friday's."""
    old = business_days(FIRST_DAILY - timedelta(weeks=old_weeks), old_weeks * 5)
    lines = [line(t, FIRST_DAILY) for t in old]
    later = business_days(FIRST_DAILY, later_weeks * 5)
    lines += [line(t, t + (friday if t.weekday() == 4 else timedelta(days=2))) for t in later]
    return lines, old


def test_a_daily_series_has_a_usual_lag_for_each_weekday():
    lines, old = daily()
    got = vintages.released(lines, None, estimated=True)
    for t in old:
        lag = timedelta(days=4 if t.weekday() == 4 else 2)
        # A Friday value is known from Tuesday, after FRED posts it on Monday: not on Sunday.
        # The last days before the first vintage are known at it.
        assert got[t.timestamp()] == min(t + lag, FIRST_DAILY).timestamp(), t


def test_a_weekday_with_too_few_lags_takes_the_series_usual_lag():
    lines, old = daily(later_weeks=vintages.MIN_LAGS - 1)
    got = vintages.released(lines, None, estimated=True)
    friday = next(t for t in old if t.weekday() == 4)
    # 11 Fridays measure no lag of their own: 55 lags give the median of all, 2 days.
    assert got[friday.timestamp()] == (friday + timedelta(days=2)).timestamp()


def test_a_weekday_lag_is_never_below_0():
    lines, old = daily(friday=-timedelta(days=1))
    friday = next(t for t in old if t.weekday() == 4)
    assert vintages.released(lines, None, estimated=True)[friday.timestamp()] == friday.timestamp()


def test_usual_lags_of_a_daily_series_and_of_a_series_with_longer_gaps():
    day = timedelta(days=1).total_seconds()
    monday = datetime(2026, 11, 30, tzinfo=UTC).timestamp()
    # Two weeks of weekdays: the gaps are one day, and three days over the weekend.
    weekdays = {t.timestamp(): float(t.weekday()) for t in business_days(
        datetime.fromtimestamp(monday, UTC), vintages.MIN_LAGS * 5)}  # fmt: skip
    lag, by_day = vintages.usual_lags(weekdays)
    assert lag == 2.0
    assert by_day == {0: 0.0, 1: 1.0, 2: 2.0, 3: 3.0, 4: 4.0}
    # A gap just over one day makes the series not daily.
    sparse = {monday + i * (day + 1): float(i % 7) for i in range(vintages.MIN_LAGS * 7)}
    assert vintages.usual_lags(sparse)[1] == {}
    exact = {monday + i * day: float(i % 7) for i in range(vintages.MIN_LAGS * 7)}
    assert len(vintages.usual_lags(exact)[1]) == 7


def test_an_estimate_is_never_after_the_first_vintage_nor_before_the_observation():
    late = datetime(2001, 12, 25, tzinfo=UTC)  # its time plus the lag is after FIRST
    lines = series(old=[datetime(2001, 1, 1, tzinfo=UTC), late])
    assert vintages.released(lines, None, estimated=True)[late.timestamp()] == FIRST.timestamp()
    # A later observation's vintage before its own time gives a lag below 0; the floor holds.
    early = series(lag=-timedelta(days=3))
    jan = datetime(2001, 1, 1, tzinfo=UTC)
    assert vintages.released(early, None, estimated=True)[jan.timestamp()] == jan.timestamp()


def test_too_few_later_first_releases_keep_the_strict_reading():
    june = datetime(2001, 6, 1, tzinfo=UTC).timestamp()
    few = series(later=vintages.MIN_LAGS - 1)
    assert vintages.released(few, None, estimated=True)[june] == FIRST.timestamp()
    enough = series(later=vintages.MIN_LAGS)
    assert vintages.released(enough, None, estimated=True)[june] < FIRST.timestamp()
    # A series with no vintages at all, only lines seen, has nothing to estimate.
    seen = [{"time": FIRST.isoformat(), "values": {"value": 1.0},
             "seen_at": (FIRST + LAG).isoformat()}]  # fmt: skip
    got = vintages.released(seen, None, estimated=True)
    assert got == {FIRST.timestamp(): (FIRST + LAG).timestamp()}
    assert vintages.released([], None, estimated=True) == {}


def test_an_old_observation_first_in_a_later_vintage_is_estimated_and_adds_no_lag():
    # As a DGS day missing from ALFRED's first vintage and first held by a later one.
    gap = datetime(2001, 3, 15, tzinfo=UTC)
    lines = [*series(later=vintages.MIN_LAGS - 1), line(gap, datetime(2005, 1, 1, tzinfo=UTC))]
    june = datetime(2001, 6, 1, tzinfo=UTC).timestamp()
    assert vintages.released(lines, None, estimated=True)[june] == FIRST.timestamp()
    lines = [*series(), line(gap, datetime(2005, 1, 1, tzinfo=UTC))]
    got = vintages.released(lines, None, estimated=True)
    assert got[gap.timestamp()] == (gap + LAG).timestamp()
    # Without the estimate, its late release would hold back every later value on the bars.
    assert (
        vintages.released(lines, None)[gap.timestamp()]
        == datetime(2005, 1, 1, tzinfo=UTC).timestamp()
    )


def test_an_observation_at_the_first_vintage_s_own_time_gives_a_lag_and_keeps_its_release():
    at_start = line(FIRST, FIRST + timedelta(days=100))
    june = datetime(2001, 6, 1, tzinfo=UTC).timestamp()
    got = vintages.released([*series(later=vintages.MIN_LAGS - 1), at_start], None, estimated=True)
    assert got[june] < FIRST.timestamp()
    assert got[FIRST.timestamp()] == (FIRST + timedelta(days=100)).timestamp()


def test_a_scheduled_line_known_ahead_keeps_its_earlier_time():
    ahead = datetime(2002, 3, 10, tzinfo=UTC)  # after FIRST, but in FIRST's vintage
    lines = series(old=[datetime(2001, 1, 1, tzinfo=UTC), ahead])
    got = vintages.released(lines, None, scheduled=True, estimated=True)
    assert got[ahead.timestamp()] == FIRST.timestamp()


@pytest.mark.parametrize(("dataset", "estimated"), [("fred", True), ("yahoo-finance", False)])
def test_releases_estimates_only_the_datasets_that_need_it(dataset, estimated):
    june = datetime(2001, 6, 1, tzinfo=UTC)
    got = vintages.releases({})(series(), dataset)[june.timestamp()]
    assert got == ((june + LAG) if estimated else FIRST).timestamp()
    assert (dataset in vintages.ESTIMATED) is estimated


def test_the_tick_estimates_a_fred_series_first_vintage(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(vintages, "released", lambda *a: seen.append(a) or {})
    reg, s, store = _setup(tmp_path)
    tick.act_strategy(reg, store, s, stamp(59), lambda _: None)
    assert seen and seen[0][3] is True


class Monthly:
    """A daily ticker and the estimated monthly series, as the interpreter reads them."""

    def __init__(self, lines):
        self.series = {Source("fred", "CPI"): [
            Bar(x["time"], {"value": x["values"]["value"]}) for x in lines]}  # fmt: skip
        self.first = vintages.released(lines, None, estimated=True)

    def ticker(self, ticker):
        return [Bar((self.start + timedelta(days=i)).isoformat(), {"Close": 1.0})
                for i in range(30)]  # fmt: skip

    start = datetime(2001, 7, 1, 5, tzinfo=UTC)

    def released(self, dataset, symbol):
        return self.first


def test_the_bars_before_the_first_vintage_read_the_estimated_values():
    lines = series()
    for i, x in enumerate(lines):
        x["values"]["value"] = float(i)
    reader = Monthly(lines)
    now = reader.start + timedelta(days=29)
    c = Context(reader, ("A",), {}, ticker="A", now=now)
    got = c.aligned({"dataset": "fred", "symbol": "CPI"})
    # On 2001-07-01, May is public (May plus 40 days is 10 June), June is not (10 July).
    assert len(got) == 30
    assert got[0] == 4.0
    assert got[-1] == 5.0
    # Release times never fall, so a value never counts before one ahead of it.
    seen = c._released({"dataset": "fred", "symbol": "CPI"})
    assert all(a <= b for a, b in zip(seen, seen[1:], strict=False))


def test_a_revision_does_not_move_an_observation_s_first_vintage_or_the_lag():
    lines = series()
    # Each later observation's revision, three years on, comes after its first release.
    lines += [line(datetime.fromisoformat(x["time"]), FIRST + timedelta(days=1100))
              for x in lines[12:]]  # fmt: skip
    june = datetime(2001, 6, 1, tzinfo=UTC)
    assert (
        vintages.released(lines, None, estimated=True)[june.timestamp()] == (june + LAG).timestamp()
    )


def test_estimate_moves_only_the_line_of_each_old_time_s_first_vintage():
    # #1133: the feed reads these lines, so a revision must keep its own vintage.
    june = datetime(2001, 6, 1, tzinfo=UTC)
    revision = line(june, datetime(2003, 1, 1, tzinfo=UTC), value=7.0)
    lines = [revision, *series()]  # the revision comes first in the written order
    got = vintages.estimate(lines)
    assert len(got) == len(lines)
    assert got[0] == revision
    first = next(x for x in got[1:] if x["time"] == june.isoformat())
    assert first["values"] == {"value": 1.0, KNOWN: (june + LAG).timestamp()}
    # The stored lines don't change.
    assert all(x["values"][KNOWN] == FIRST.timestamp() for x in lines[1:13])
    # A later observation keeps its own first release.
    assert got[-1] == lines[-1]


def test_estimate_of_two_lines_with_one_first_vintage_moves_the_first_written():
    june = datetime(2001, 6, 1, tzinfo=UTC)
    lines = [*series(), line(june, FIRST, value=2.0)]
    got = vintages.estimate(lines)
    assert got[5]["values"][KNOWN] == (june + LAG).timestamp()
    assert got[-1] == lines[-1]


def test_estimate_keeps_the_lines_with_too_few_lags_or_no_vintages():
    few = series(later=vintages.MIN_LAGS - 1)
    assert vintages.estimate(few) == few
    seen = [{"time": FIRST.isoformat(), "values": {"value": 1.0}, "seen_at": FIRST.isoformat()}]
    assert vintages.estimate(seen) == seen
    assert vintages.estimate([]) == []


def test_released_with_the_estimate_is_released_of_the_estimated_lines():
    lines = series()
    assert vintages.released(lines, None, estimated=True) == vintages.released(
        vintages.estimate(lines), None)  # fmt: skip


@pytest.mark.parametrize(("dataset", "ahead"), [("macro-calendar", True), ("fred", False)])
def test_releases_reads_a_line_known_ahead_only_for_a_scheduled_dataset(dataset, ahead):
    event = datetime(2024, 6, 1, tzinfo=UTC)
    lines = [line(event, FIRST)]
    got = vintages.releases({})(lines, dataset)[event.timestamp()]
    assert got == (FIRST if ahead else event).timestamp()


def test_estimated_estimates_only_a_dataset_that_needs_it():
    lines = series()
    assert vintages.estimated(lines, "fred") == vintages.estimate(lines) != lines
    assert vintages.estimated(lines, "prices") is lines
