"""The event study of the soccer loss effect (#1912): model 1 and its tests."""

# Reads data: scripts

import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import soccer_model as sm  # noqa: E402

from open_familyoffice.data.markets import cups  # noqa: E402


def _match(day, home, away, hg, ag, cup="UEFA Euro", shootout=None):
    """One match of a cup."""
    return cups.Match(date.fromisoformat(day), home, away, cup, "Germany", hg, ag, shootout)


def test_events_keep_the_wins_and_losses_of_the_teams_from_the_start():
    matches = [_match("2004-06-10", "A", "B", 1, 0), _match("2005-06-10", "A", "B", 1, 0),
               _match("2005-06-10", "C", "D", 1, 1), _match("2005-06-14", "A", "C", 0, 2),
               _match("2005-06-14", "B", "D", 1, 1, shootout="B"),
               _match("2005-06-18", "A", "D", 1, 1), _match("2005-06-18", "B", "C", None, None),
               _match("2006-07-01", "A", "B", 2, 0, cup="FIFA World Cup")]  # fmt: skip
    found = sm.events(matches, ["A", "B"])
    assert [(e.day.isoformat(), e.team, e.result) for e in found] == [
        ("2005-06-10", "A", sm.WIN), ("2005-06-10", "B", sm.LOSS), ("2005-06-14", "A", sm.LOSS),
        ("2005-06-14", "B", sm.WIN), ("2006-07-01", "A", sm.WIN), ("2006-07-01", "B", sm.LOSS),
    ]  # fmt: skip
    assert found[-1].cup == "FIFA World Cup" and found[0].cup == "UEFA Euro"
    assert found[0].elimination is False
    assert sm.events(matches, ["A"], start=date(2006, 1, 1)) == [found[4]]
    assert date(2005, 1, 1) == sm.START


def test_series_pairs_each_return_with_the_world_s_over_the_same_span():
    closes = {date(2024, 6, 17): 100.0, date(2024, 6, 18): 110.0, date(2024, 6, 20): 99.0}
    world = {date(2024, 6, 18): 10.0, date(2024, 6, 19): 12.0, date(2024, 6, 20): 15.0}
    s = sm.series(closes, world)
    # 18 June has no world close before it, so its return is left out.
    assert s.days == (date(2024, 6, 20),)
    assert s.returns == (pytest.approx(math.log(0.9)),)
    assert s.world == (pytest.approx(math.log(1.5)),)  # from 18 June's close to 20 June's
    assert sm.series({}, world) == sm.Series((), (), ())


def test_design_has_model_1_s_columns_and_counts_the_holidays_before_a_day():
    days = [date(2024, 12, 20) + timedelta(days=k) for k in (0, 3, 4, 7, 10, 11)]
    s = sm.Series(tuple(days), (0.1, 0.2, 0.3, 0.4, 0.5, 0.6), (1.0, 2.0, 3.0, 4.0, 5.0, 6.0))
    x, y, rows = sm.design(s)
    assert rows == days[1:-1] and list(y) == [0.2, 0.3, 0.4, 0.5]
    # Monday 23 December: lag 0.1, world 1, 2 and 3, Monday, no holiday.
    assert list(x[0]) == [1.0, 0.1, 1.0, 2.0, 3.0, 1.0, 0, 0, 0, 0, 0, 0, 0, 0]
    # Friday 27 December, after 25 and 26 December: two holidays.
    assert list(x[2]) == [1.0, 0.3, 3.0, 4.0, 5.0, 0, 0, 0, 0, 0, 1.0, 0, 0, 0]
    assert list(x[3][5:]) == [1.0, 0, 0, 0, 0, 0, 0, 0, 0]  # Monday 30 December
    long = sm.Series(tuple(date(2024, 1, 1) + timedelta(days=k) for k in (0, 1, 15, 16)),
                     (0.0,) * 4, (0.0,) * 4)  # fmt: skip
    assert list(sm.design(long)[0][1][9:]) == [0, 0, 0, 0, 1.0]  # 9 holidays count as 5
    assert sm.gap(date(2024, 6, 14), date(2024, 6, 17)) == 0
    assert sm.gap(date(2024, 6, 13), date(2024, 6, 18)) == 2


def test_an_event_day_follows_a_close_on_or_before_the_match_within_the_span():
    days = [date(2024, 1, 1), date(2024, 1, 11), date(2024, 1, 22)]
    assert sm.event_day(days, date(2024, 1, 5)) == 1  # a span of 10 days
    assert sm.event_day(days, date(2024, 1, 15)) is None  # a span of 11 days
    assert sm.event_day(days, date(2023, 12, 31)) is None
    assert sm.event_day(days, date(2024, 1, 1)) == 1
    assert sm.SPAN == 10


def test_abnormal_fits_only_the_earlier_days_that_the_fit_keeps():
    rng = np.random.default_rng(0)
    n = 300
    x = np.column_stack([np.ones(n), rng.normal(size=n)])
    y = 0.5 + 2.0 * x[:, 1]
    y[280] = 99.0  # a later outlier, which a fit before it must not see
    y[100] += 50.0  # an earlier event day, which the fit leaves out
    fit = np.ones(n, dtype=bool)
    fit[100] = False
    t = 260
    assert sm.abnormal(x, y, fit, t) == pytest.approx(0.0, abs=1e-9)
    y[t] += 0.25
    assert sm.abnormal(x, y, fit, t) == pytest.approx(0.25)
    # 250 earlier days that the fit keeps are enough, 249 are not.
    assert sm.abnormal(x, y, fit, 251) is not None
    assert sm.abnormal(x, y, fit, 250) is None
    assert sm.MIN_FIT == 250


def test_summary_tests_the_pooled_mean_and_the_date_portfolios_one_sided():
    d1, d2, d3 = date(2024, 6, 1), date(2024, 6, 2), date(2024, 6, 3)
    found = [(d1, -1.0), (d1, -3.0), (d2, 0.0), (d3, -2.0)]
    got = sm.summary(found, -1.0)
    pooled, dates = got["pooled"], got["dates"]
    assert pooled["n"] == 4 and pooled["mean"] == pytest.approx(-1.5)
    assert pooled["se"] == pytest.approx(np.std([-1, -3, 0, -2], ddof=1) / 2)
    assert pooled["t"] == pytest.approx(-1.5 / pooled["se"])
    assert pooled["p"] < 0.1
    # The two losses of 1 June are one portfolio: −2. Then 0 and −2.
    assert dates["n"] == 3 and dates["mean"] == pytest.approx(-4 / 3)
    rise = sm.summary(found, 1.0)["pooled"]["p"]
    assert rise == pytest.approx(1 - pooled["p"])
    one = sm.summary([(d1, -1.0)], -1.0)["pooled"]
    assert one["n"] == 1 and one["mean"] == -1.0 and math.isnan(one["p"])
    assert math.isnan(one["se"]) and math.isnan(one["t"])
    none = sm.summary([], -1.0)["pooled"]
    assert none["n"] == 0 and math.isnan(none["mean"])
    flat = sm.summary([(d1, 1.0), (d2, 1.0)], -1.0)["pooled"]
    assert flat["se"] == 0.0 and math.isnan(flat["t"]) and math.isnan(flat["p"])


def _side(day, team, hg, ag, announced, public):
    """Team A's or B's side of one match between them, with its two public times."""
    match = _match(day, "A", "B", hg, ag)
    return cups.Side(match, team, False, announced.timestamp(), public.timestamp())


def test_trades_short_both_over_the_match_and_the_loser_once_the_loss_is_public():
    days = [date(2024, 6, 17) + timedelta(days=k) for k in (0, 1, 2, 3, 4, 7)]  # Mon to Mon
    closes = dict(zip(days, (100.0, 102.0, 100.0, 95.0, 96.0, 90.0), strict=True))
    early = datetime(2024, 5, 1, tzinfo=UTC)
    night = datetime(2024, 6, 20, 1, tzinfo=UTC)  # before 20 June's bar at 04:00 UTC
    lost = _side("2024-06-19", "A", 0, 1, early, night)
    got = sm.trades(closes, [lost])
    # Both: Wednesday's close to Thursday's. Loss: Thursday's close to Friday's.
    assert got["both"] == [(days[2], pytest.approx(0.05))]
    assert got["loss"] == [(days[3], pytest.approx(1 - 96 / 95))]
    # A Sunday match is held from Friday's close to Monday's. A win is no loss trade.
    sunday = _side("2024-06-23", "B", 0, 1, early, datetime(2024, 6, 24, 1, tzinfo=UTC))
    assert sm.trades(closes, [sunday]) == {"both": [(days[4], pytest.approx(1 - 90 / 96))],
                                          "loss": []}  # fmt: skip
    # A fixture public after the bar is no trade. So is a loss public before the first bar,
    # or at the last bar, which has no next close.
    late = _side("2024-06-19", "A", 0, 1, datetime(2024, 6, 19, 5, tzinfo=UTC), night)
    assert sm.trades(closes, [late])["both"] == []
    before = _side("2024-06-14", "A", 0, 1, early, datetime(2024, 6, 15, tzinfo=UTC))
    last = _side("2024-06-21", "A", 0, 1, early, datetime(2024, 6, 22, tzinfo=UTC))
    assert sm.trades(closes, [before, last])["loss"] == []
    # A match after the last close, and a match not played, give nothing.
    unplayed = _side("2024-06-26", "A", None, None, early, night)
    assert sm.trades(closes, [unplayed]) == {"both": [], "loss": []}


def test_signal_gives_the_mean_hit_rate_and_t():
    d = date(2024, 6, 17)
    got = sm.signal([(d, 0.01), (d, -0.02), (d, 0.04)])
    assert got["n"] == 3 and got["mean"] == pytest.approx(0.01)
    assert got["hit"] == pytest.approx(2 / 3)
    assert got["t"] == pytest.approx(0.01 / (np.std([0.01, -0.02, 0.04], ddof=1) / math.sqrt(3)))
    empty = sm.signal([])
    assert empty["n"] == 0 and math.isnan(empty["hit"]) and math.isnan(empty["mean"])


def test_abnormals_keep_each_event_with_a_fit_and_leave_event_days_out_of_it():
    import soccer_study  # the study's script: it reads prices only in closes and run

    rng = np.random.default_rng(1)
    days = [date(2020, 1, 6) + timedelta(days=k) for k in range(560) if k % 7 < 5]
    world, prices = {}, {}
    level, price = 100.0, 50.0
    for day in days:
        move = rng.normal(0, 0.01)
        level *= math.exp(move)
        price *= math.exp(0.5 * move)
        world[day], prices[day] = level, price
    # A shock of 2% on the day after a match, which the model can't explain.
    shock = days[380]
    for day in days[380:]:
        prices[day] *= 1.02
    events = [
        sm.Event("A", days[379], sm.LOSS, True, "UEFA Euro"),
        sm.Event("A", days[10], sm.LOSS, False, "UEFA Euro"),  # too early for a fit
        sm.Event("A", days[-1], sm.WIN, False, "UEFA Euro"),
    ]  # no day after it
    got = soccer_study.abnormals(prices, world, events)
    assert [(e.day, d) for e, d, _ in got] == [(days[379], shock)]
    assert got[0][2] == pytest.approx(math.log(1.02), abs=1e-6)
    assert soccer_study.abnormals({}, world, events) == []


def test_the_running_mean_averages_each_day_s_losses_first():
    import soccer_figures

    lines = [{"kind": "event", "instrument": "fund", "result": -1.0, "day": "2024-06-20",
              "abnormal": a} for a in (0.01, 0.03)]  # fmt: skip
    lines += [{"kind": "event", "instrument": "fund", "result": -1.0, "day": "2024-06-21",
               "abnormal": -0.02},
              {"kind": "event", "instrument": "index", "result": -1.0, "day": "2024-06-21",
               "abnormal": 9.0},
              {"kind": "event", "instrument": "fund", "result": 1.0, "day": "2024-06-21",
               "abnormal": 9.0}]  # fmt: skip
    got = soccer_figures._running(lines)
    assert [d for d, _, _ in got] == ["2024-06-20", "2024-06-21"]
    assert got[0][1:] == (pytest.approx(0.02), 0.0)
    assert got[1][1] == pytest.approx(0.0)
    assert got[1][2] == pytest.approx(np.std([0.02, -0.02], ddof=1) / math.sqrt(2))
