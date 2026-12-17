"""The measures of the paper on the insider-copy family (#3385)."""

import math
import statistics
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import insider_copy_measures as cm  # noqa: E402

STAMPS = [float(i) for i in range(8)]
CLOSES = [10.0 + i for i in range(8)]


def test_events_follow_the_rule_s_record_and_choice():
    # Insider 9 buys at bars 1 and 2, and insider 10 sells: each has two outcomes by bar 4.
    owners = [(0.5, 9, 100.0), (0.5, 10, -40.0), (1.5, 9, 50.0), (1.5, 10, -30.0),
              (4.5, 9, 100.0), (4.5, 10, 50.0), (4.5, 10, 0.0), (9.0, 9, 1.0)]  # fmt: skip
    found = cm.events(STAMPS, CLOSES, owners, hold=2, least=2, share=0.5)
    assert [(e.bar, e.owner, e.net) for e in found] == [
        (1, 9, 100.0), (1, 10, -40.0), (2, 9, 50.0), (2, 10, -30.0), (5, 9, 100.0),
        (5, 10, 50.0)]  # fmt: skip
    first = found[0]
    assert (first.n, first.t, first.skilled, first.hashed) == (0, 0.0, False, False)
    nine, ten = found[4], found[5]
    assert nine.n == ten.n == 2
    assert nine.t > 0 > ten.t
    assert nine.skilled and not ten.skilled
    assert ten.hashed and not nine.hashed  # 10 x 0.618 has a fractional part of 0.18


def test_forward_returns_end_with_the_data():
    assert cm.forward(CLOSES, 1, 2) == pytest.approx(13 / 11 - 1)
    assert cm.forward(CLOSES, 1, 6) == pytest.approx(17 / 11 - 1)
    assert cm.forward(CLOSES, 2, 6) is None


def test_summary_and_newey_west():
    assert cm.summary([]) == {"n": 0, "mean": None, "se": None, "t": None}
    assert cm.summary([2.0]) == {"n": 1, "mean": 2.0, "se": None, "t": None}
    got = cm.summary([1.0, 3.0])
    assert got == {"n": 2, "mean": 2.0, "se": 1.0, "t": 2.0}
    assert cm.summary([1.0, 1.0])["t"] is None
    assert cm.newey_west([]) == {"n": 0, "mean": None, "se": None, "t": None}
    assert cm.newey_west([1.0, 1.0])["se"] is None
    values = [1.0, -2.0, 3.0, 0.5, 2.0]
    plain = cm.newey_west(values, lags=0)
    var = statistics.pvariance(values)
    assert plain["se"] == pytest.approx(math.sqrt(var / 5))
    mean = statistics.fmean(values)
    d = [v - mean for v in values]
    lag1 = sum(d[i] * d[i - 1] for i in range(1, 5)) / 5
    one = cm.newey_west(values, lags=1)
    assert one["se"] == pytest.approx(math.sqrt((var + 2 * 0.5 * lag1) / 5))
    assert one["t"] == pytest.approx(mean / one["se"])
    assert cm.newey_west([1.0, 2.0], lags=5)["n"] == 2  # the lags stop at n - 1


def test_quintiles_split_ranks_evenly():
    assert [cm.quintile(i, 10) for i in range(10)] == [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
    assert [cm.quintile(i, 5) for i in range(5)] == [1, 2, 3, 4, 5]


def test_persistence_ranks_each_month_and_skips_thin_ones():
    rows = [{"month": "2020-01", "t": float(i), "y": float(i)} for i in range(10)]
    rows += [{"month": "2020-02", "t": float(i), "y": 2.0 * i} for i in range(5)]
    rows += [{"month": "2020-03", "t": 1.0, "y": 9.0}, {"month": "2020-01", "t": 9.9, "y": None}]
    got = cm.persistence(rows, "y")
    top = got["quintiles"][-1]
    assert top["n"] == 3 and top["mean"] == pytest.approx((8 + 9 + 8) / 3)
    assert got["quintiles"][0]["mean"] == pytest.approx((0 + 1 + 0) / 3)
    assert got["spread"]["n"] == 2
    assert got["spread"]["mean"] == pytest.approx(((8.5 - 0.5) + 8.0) / 2)


def test_follow_averages_each_month_first():
    rows = [{"month": "2020-01", "a": 1.0}, {"month": "2020-01", "a": 3.0},
            {"month": "2020-02", "a": 0.0}, {"month": "2020-03", "a": None}]  # fmt: skip
    got = cm.follow(rows, ["a"])["a"]
    assert got["n"] == 2 and got["mean"] == pytest.approx(1.0) and got["purchases"] == 3


def test_the_index_averages_the_stocks_with_a_close_each_day():
    series = {"A": (["d1", "d2", "d3"], [10.0, 11.0, 11.0]), "B": (["d2", "d3"], [5.0, 6.0]),
              "C": ([], [])}  # fmt: skip
    got = cm.index_levels(series)
    assert got["d1"] == 1.0
    assert got["d2"] == pytest.approx(1.1)  # B's first close has no return
    assert got["d3"] == pytest.approx(1.1 * (1 + (0.0 + 0.2) / 2))


def test_held_counts_the_stocks_with_a_recent_purchase_each_day():
    dates = {"A": ["d1", "d2", "d3"], "B": ["d2", "d3"]}
    got = cm.held({"A": [0], "B": [1]}, dates, window=2)
    # d1: A. d2: A (1 bar after). d3: B only (A's purchase is 2 bars back).
    assert got == {"mean": 1.0, "zero": 0.0}
    assert cm.held({}, dates, 2) == {"mean": 0.0, "zero": 1.0}
    assert cm.held({}, {}, 2) == {"mean": None, "zero": None}
    assert cm.held({"A": [0], "B": [1]}, dates, 2, since="d3") == {"mean": 1.0, "zero": 0.0}
    assert cm.held({"A": [0]}, dates, 2, since="d2") == {"mean": 0.5, "zero": 0.5}
