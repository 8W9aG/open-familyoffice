"""Tests of the measures and helpers of the paper on ``accruals-sp100`` (#2392)."""

# Reads data: open_familyoffice, units

from __future__ import annotations

import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import accruals_model as am  # noqa: E402
import accruals_study as st  # noqa: E402
import mayer_multiple_model as mm  # noqa: E402

from open_familyoffice import units  # noqa: E402


def test_equal_weights_each_name_alike():
    assert am.equal(["A", "B", "C", "D"]) == {"A": 0.25, "B": 0.25, "C": 0.25, "D": 0.25}
    assert am.equal([]) == {}


def test_random_books_take_the_rule_s_count_from_each_decision_s_members():
    scored = [["A"], ["A", "B", "C", "D"], ["E", "F", "G"]]
    draws = am.random_books(scored, 2, 50, seed=3)
    assert len(draws) == 50
    for books in draws:
        assert books[0] == ["A"]  # fewer members than the count: all of them
        assert len(books[1]) == 2 and set(books[1]) <= {"A", "B", "C", "D"}
        assert books[1] == sorted(books[1])
        assert len(books[2]) == 2 and set(books[2]) <= {"E", "F", "G"}
    assert draws == am.random_books(scored, 2, 50, seed=3)
    assert len({tuple(b[1]) for b in draws}) > 1  # the draws differ


def test_held_counts_ranks_the_names_by_count_then_name():
    books = [{"B": 0.5, "A": 0.5}, {"B": 1.0}, {"C": 0.5, "A": 0.5, "Z": 0.0}]
    assert am.held_counts(books) == [("A", 2), ("B", 2), ("C", 1)]


def test_doubled_counts_books_with_both_share_classes():
    books = [{"GOOG": 0.5, "GOOGL": 0.5}, {"GOOG": 1.0}, {"GOOGL": 0.5, "X": 0.5}]
    assert am.doubled(books) == 1
    assert am.doubled(books, pairs=(("GOOGL", "X"),)) == 1
    assert am.doubled([{}]) == 0


def test_overlap_is_the_mean_shared_share_where_the_first_run_holds():
    a = [{"A": 0.5, "B": 0.5}, {}, {"C": 1.0}]
    b = [{"A": 1.0}, {"Q": 1.0}, {"C": 1.0}]
    assert am.overlap(a, b) == pytest.approx((0.5 + 1.0) / 2)


def test_paired_t_gives_the_mean_gap_and_its_t():
    got = am.paired_t([0.03, 0.01, 0.05], [0.01, 0.02, 0.01])
    gaps = [0.02, -0.01, 0.04]
    mean = sum(gaps) / 3
    se = (sum((g - mean) ** 2 for g in gaps) / 2) ** 0.5 / 3**0.5
    assert got["mean"] == pytest.approx(mean) and got["se"] == pytest.approx(se)
    assert got["t"] == pytest.approx(mean / se)
    assert got["wins"] == pytest.approx(2 / 3) and got["periods"] == 3


def test_span_indices_keep_both_ends():
    times = ["2017-12-31T05:00", "2018-01-01T05:00", "2018-06-01T05:00", "2019-01-01T05:00"]
    assert am.span_indices(times, "2018-01-01", "2018-12-31") == [1, 2]


def test_quarter_label_names_the_calendar_quarter():
    assert am.quarter_label("2009-10-02T04:00:00+00:00") == "2009-Q4"
    assert am.quarter_label("2010-01-04T05:00:00+00:00") == "2010-Q1"
    assert am.quarter_label("2010-06-30T04:00:00+00:00") == "2010-Q2"
    assert am.quarter_label("2010-07-01T04:00:00+00:00") == "2010-Q3"


def test_frames_count_each_followed_name_as_it_goes():
    books = [{"A": 0.5, "X": 0.5}, {"B": 1.0}, {"A": 0.5, "B": 0.5}]
    starts = ["2010-01-04", "2010-04-01", "2010-07-01"]
    got = am.frames(books, starts, ("A", "B"))
    assert [r["quarter"] for r in got] == ["2010-Q1", "2010-Q2", "2010-Q3"]
    assert [r["held"] for r in got] == [["A"], ["B"], ["A", "B"]]
    assert got[-1]["counts"] == {"A": 2, "B": 2}
    assert got[0]["counts"] == {"A": 1, "B": 0}


def test_sharpe_gap_scales_by_the_given_year():
    rng = random.Random(1)
    a = [rng.gauss(0.001, 0.01) for _ in range(200)]
    b = [rng.gauss(0.0, 0.01) for _ in range(200)]
    stocks = mm.sharpe_gap(a, b, block=5, replicates=50, seed=0, ann=252.0)
    coins = mm.sharpe_gap(a, b, block=5, replicates=50, seed=0)
    assert stocks["gap"] == pytest.approx(coins["gap"] * (252 / 365) ** 0.5)
    assert stocks["low"] == pytest.approx(coins["low"] * (252 / 365) ** 0.5)


def test_variants_change_one_thing_in_the_registered_rule():
    unit = units.load().strategies[st.UNIT]
    scored = am.variant(unit, "scored")
    assert scored.parameters["holdings"] == am.ALL and scored.rule == unit.rule
    high = am.variant(unit, "high")
    assert high.rule["score"]["ratio"]["a"]["difference"] == {
        "a": {"filed": {"field": "net_income"}},
        "b": {"filed": {"field": "operating_cash_flow"}},
    }
    assert high.rule["sizing"] == unit.rule["sizing"]
    assert unit.rule["score"] != high.rule["score"]  # the unit's own rule is not changed
    dep = am.variant(unit, "depreciation")
    assert dep.rule["score"]["ratio"]["a"]["difference"]["b"] == {
        "filed": {"field": "depreciation"}
    }
    noncash = am.variant(unit, "noncash")
    outer = noncash.rule["score"]["ratio"]["a"]["difference"]
    assert outer["b"] == {"filed": {"field": "share_based_compensation"}}
    assert outer["a"] == dep.rule["score"]["ratio"]["a"]  # depreciation's score, less pay
    assert noncash.rule["score"]["ratio"]["b"] == {"filed": {"field": "assets"}}
    without = am.variant(unit, "without")
    assert set(unit.tickers) - set(without.tickers) == set(am.LEFT_OUT)
    with pytest.raises(ValueError, match="no variant"):
        am.variant(unit, "other")


def test_record_line_keeps_the_verdict_and_counts_bad_ticks():
    checks = [{"name": "bad tick", "passed": True, "reason": "x"},
              {"name": "StepM", "passed": True, "reason": "y", "extra": 1}]  # fmt: skip
    metrics = dict.fromkeys(
        (
            "costs",
            "turnover",
            "mean gross exposure",
            "time in market",
            "capital efficiency",
            "dsr",
            "beta, benchmark",
            "beta, market",
            "beta, market down",
            "beta, market up",
            "excess over competitor",
            "excess over exposure-matched buy and hold",
            "other",
        ),
        0.1,
    )
    recorded = {
        "verdict": "paper trade",
        "run": "2026-12-09T13:56",
        "start": "2009-10-02T04",
        "end": "2026-12-08T05",
        "periods": 3,
        "fingerprint": "f",
        "strategy, net": {},
        "buy and hold": {},
        "1/N": {},
        "metrics": metrics,
        "checks": checks,
    }
    got = st.record_line(recorded)
    assert got["verdict"] == "paper trade" and got["bad_ticks"] == 1
    assert got["checks"] == [{"name": "StepM", "passed": True, "reason": "y"}]
    assert "other" not in got["metrics"] and got["run"] == "2026-12-09"
    assert got["factors"] == {} and got["start"] == "2009-10-02"


def test_run_lines_and_gap_lines_cover_every_run():
    times = [f"2010-03-{d:02d}" for d in range(20, 32)] + [f"2018-01-{d:02d}" for d in range(2, 32)]
    n = len(times)
    rng = random.Random(2)
    returns = {k: [rng.gauss(0.0005, 0.01) for _ in range(n)] for k in st.NAMES}
    bills = [0.0001] * n
    lines = st.run_lines(times, returns, bills)
    assert len(lines) == len(st.NAMES) * (2 + len(st.PERIODS))
    first = [x for x in lines if x["span"] == "2009-2017"]
    assert {x["periods"] for x in first} == {12}
    assert {x["periods"] for x in lines if x["span"] == st.FULL[0]} == {30}
    gaps = st.gap_lines(times, returns, bills)
    assert [g["against"] for g in gaps] == list(st.NAMES[1:]) * 2
    assert [g["span"] for g in gaps] == ["all"] * 7 + [st.FULL[0]] * 7
    assert all(g["low"] <= g["high"] for g in gaps)
    leads = st.lead_lines(times, returns, bills)
    assert leads[0]["over"] == "bills" and leads[0]["span"] == "all"
    assert [x["over"] for x in leads[1:]] == list(st.LEADS) * 2
    late = [x for x in leads if x["span"] == st.FULL[0]]
    rule, other = returns["rule"][12:], returns[late[0]["over"]][12:]
    assert late[0]["ratio"] == pytest.approx(am.information_ratio(rule, other))


def test_information_ratio_is_the_sharpe_ratio_of_the_difference():
    a, b = [0.02, 0.01, 0.03, 0.0], [0.01, 0.01, 0.01, 0.01]
    gaps = [0.01, 0.0, 0.02, -0.01]
    mean = sum(gaps) / 4
    sd = (sum((g - mean) ** 2 for g in gaps) / 3) ** 0.5
    assert am.information_ratio(a, b, ann=4.0) == pytest.approx(mean / sd * 2.0)
    assert am.information_ratio(a, b) == pytest.approx(mean / sd * 252**0.5)


def test_years_for_follows_the_fixed_length_and_refuses_no_edge():
    assert am.years_for(1.0) == pytest.approx((1.6449 + 0.8416) ** 2)
    assert am.years_for(0.5) == pytest.approx(4 * am.years_for(1.0))
    assert am.years_for(0.0) is None
    assert am.years_for(-0.3) is None


def test_until_keeps_each_series_lines_up_to_the_record_s_last_bar():
    data = {"a": [{"time": "2026-12-11T05:00:00+00:00"}, {"time": "2026-12-14T05:00:00+00:00"},
                  {"time": "2026-12-15T05:00:00+00:00"}],
            "b": [{"time": "2026-12-15T00:00:00+00:00"}]}  # fmt: skip
    got = am.until(data, "2026-12-14T05:00:00+00:00")
    assert [x["time"][:10] for x in got["a"]] == ["2026-12-11", "2026-12-14"]
    assert got["b"] == [] and len(data["a"]) == 3  # the input is not changed
