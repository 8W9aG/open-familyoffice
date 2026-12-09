"""The bad-print rule, and the harness's skip of a bad print in a stored series (#2414)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import prints
from open_familyoffice.harness import Settings, evaluate, market, simulate
from open_familyoffice.benchmarks import buy_and_hold
from open_familyoffice.costs import CHECKED, CostModel
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2017, 2, 28, 20, tzinfo=UTC)
AT = datetime(2017, 3, 10, tzinfo=UTC)
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.org/", "2026-01-01", CHECKED)


def _lines(closes):
    """Hourly lines of one ticker, each seen an hour after its bar."""
    out = []
    for i, c in enumerate(closes):
        t = T0 + timedelta(hours=i)
        out.append({"time": t.isoformat(), "seen_at": (t + timedelta(hours=1)).isoformat(),
                    "values": {"Close": c, "High": c * 1.01, "Low": c * 0.99}})  # fmt: skip
    return out


def test_the_rule_flags_a_close_far_from_two_neighbours_that_agree():
    assert prints.flagged([15.86, 15.86, 50.18, 15.86, 16.12]) == [2]
    assert prints.flagged([10.0, 4.9, 10.9]) == [1]  # under half of both
    assert prints.flagged([10.0, 22.0, 11.0]) == []  # the limits are kept
    assert prints.flagged([10.0, 30.0, 11.01]) == []  # the neighbours disagree
    assert prints.flagged([50.0, 10.0, 10.0, 50.0]) == []  # two in a row stay
    assert prints.flagged([50.0, 10.0]) == prints.flagged([]) == []


def test_skipped_gives_the_times_of_the_bad_prints():
    times = [T0 + timedelta(hours=h) for h in range(4)]
    closes = dict(zip(times, [10.0, 10.0, 31.0, 10.5], strict=True))
    assert prints.skipped(dict(reversed(closes.items()))) == [times[2]]


def test_each_skipped_bar_is_a_warning_that_names_it():
    (check,) = prints.checks({"ETH-USD": [T0]})
    assert check.name == "bad print" and not check.passed
    assert check.reason.endswith(": ETH-USD bar 2017-02-28T20:00:00+00:00 skipped as a bad "
                                 "print, over 2x or under 1/2 of both neighbours")  # fmt: skip
    assert check.reason.startswith(prints.WARNING)
    assert prints.checks({}) == ()


CLEAN = [100.0, 101.0, 100.5, 102.0, 101.0, 103.0, 102.5]
SPIKED = [*CLEAN[:3], 300.0, *CLEAN[4:]]  # bar 3 printed at 300 between 100.5 and 101


def test_a_planted_one_hour_spike_that_reverses_gives_the_clean_run():
    clean = market({"A": _lines(CLEAN), "B": _lines(CLEAN)}, AT)
    spiked = market({"A": _lines(SPIKED), "B": _lines(CLEAN)}, AT)
    bar = T0 + timedelta(hours=3)
    assert spiked.dropped == {"A": [bar]} and clean.dropped == {}
    assert spiked.times == clean.times  # B still has the hour
    assert spiked.closes["A"][bar] == 100.5  # carried from the bar before
    assert bar not in spiked.highs["A"] and bar not in spiked.lows["A"]
    one = market({"A": _lines(SPIKED)}, AT)  # alone, the hour is gone
    assert bar not in one.times
    assert simulate(one, buy_and_hold(["A"]), FREE, 1000.0).returns == pytest.approx(
        [0.01, 100.5 / 101 - 1, 101 / 100.5 - 1, 103 / 101 - 1, 102.5 / 103 - 1])


def test_a_move_that_stays_is_not_skipped():
    m = market({"A": _lines([*CLEAN[:3], 300.0, 301.0, 302.0])}, AT)
    assert m.dropped == {} and m.closes["A"][T0 + timedelta(hours=3)] == 300.0


def test_an_evaluation_warns_of_each_skipped_bar():
    data = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("hourly",),
                   "free", "derived")  # fmt: skip
    ticker = Ticker("A", "A", "crypto", "X", True, "USD", (Source("prices", "A"),))
    s = Strategy("s", "S", "D", "hourly", "prelive", ("A",), ())
    reg = Registry({"prices": data}, {"A": ticker}, {"s": s}, {})
    closes = [100.0 + (i % 5) for i in range(80)]
    closes[40] = 400.0
    e = evaluate(reg, {Source("prices", "A"): _lines(closes)}, s, lambda _d, _n: {"A": 1.0},
                 AT, Settings(FREE))  # fmt: skip
    found = [c.reason for c in e.checks if c.name == "bad print"]
    assert found == [prints.checks({"A": [T0 + timedelta(hours=40)]})[0].reason]
    assert max(r for _, r, _ in e.series) < 0.05  # no +300% hour
