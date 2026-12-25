"""Tests of the study behind the paper on ``futures-dual-ma-trend-financial-slots`` (#4179)."""

# Reads data: backtests/futures-dual-ma-trend-financial-slots.json

from __future__ import annotations

import math
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import financial_slots_lab as lab  # noqa: E402
import financial_slots_model as model  # noqa: E402
import financial_slots_study as study  # noqa: E402

from open_familyoffice.evaluation.stats.metrics import max_drawdown  # noqa: E402


def _market(n: int = 600, k: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """Random flags in long spells, and random moves, one contract a column.

    Args:
        n: The days.
        k: The contracts.
    """
    rng = np.random.default_rng(7)
    flags = np.array([(np.arange(n) // (20 + 7 * j)) % 2 == 0 for j in range(k)]).T
    return flags, rng.normal(0.0004, 0.01, (n, k))


def _days(n: int, first: date = date(2008, 1, 1)) -> list[date]:
    """Consecutive days.

    Args:
        n: How many.
        first: The first one.
    """
    return [first + timedelta(days=i) for i in range(n)]


def test_drawdowns_and_sharpes_match_the_packages_own():
    paths = np.random.default_rng(1).normal(0.0002, 0.01, (3, 400))
    paths[1, 0] = -0.2  # a fall from the start counts from a wealth of 1
    falls = model.drawdowns(paths)
    assert np.allclose(falls, [abs(max_drawdown(list(p))) for p in paths])
    assert np.allclose(model.sharpes(paths), [model.annual_sharpe(list(p)) for p in paths])


def test_the_histogram_counts_every_value_in_its_bin():
    assert model.histogram(np.array([0.01, 0.04, 0.06, -0.01])) == [[-0.05, 1], [0.0, 2], [0.05, 1]]


def test_the_p_value_counts_ties_and_the_rule_itself():
    assert model.upper_p(np.array([1.0, 2.0, 3.0]), 2.0) == 3 / 4


def test_the_gap_is_the_mean_on_less_the_mean_off():
    flags = np.array([True, True, False, False])
    moves = np.array([0.03, 0.01, 0.00, -0.02])
    got = model.gap(flags, moves)
    assert math.isclose(got["gap"], 300) and math.isclose(got["on"], 200)
    assert got["days on"] == 0.5
    assert math.isclose(got["t"], 0.03 / math.sqrt(2 * 0.0002 / 2))
    assert math.isclose(got["scaled"], 0.03 / moves.std(ddof=1) * math.sqrt(252))


def test_the_parts_add_up_and_flags_that_never_change_have_no_timing():
    flags, moves = _market()
    got = model.parts(flags, moves, 0.5)
    assert math.isclose(got["rule"], 0.5 * float((flags * moves).sum(axis=1).mean()) * 252)
    assert math.isclose(got["exposure"] + got["tilt"] + got["timing"], got["rule"])
    fixed = model.parts(np.tile([True, True, False], (600, 1)), moves, 0.5)
    means = 0.5 * 252 * moves.mean(axis=0)
    assert math.isclose(fixed["exposure"], 2 / 3 * means.sum())
    assert abs(fixed["timing"]) < 1e-12
    assert math.isclose(fixed["tilt"], means[:2].sum() - 2 / 3 * means.sum())


@pytest.mark.parametrize("shift", [0, 1, 37])
def test_a_shifted_gap_moves_the_flags_later(shift: int):
    flags, moves = _market()
    want = [model.gap(np.roll(flags[:, j], shift), moves[:, j])["scaled"] for j in range(3)]
    assert np.allclose(model.shifted_gaps(flags, moves)[shift], want)


def test_the_past_mean_uses_only_the_days_before():
    moves = np.array([[-0.02, 0.01], [0.03, -0.01], [0.0, -0.01], [0.0, 0.0]])
    want = [[True, True], [False, True], [True, False], [True, False]]
    assert model.past_mean(moves).tolist() == want


def test_a_group_takes_its_mean_gap_and_a_second_groups_off():
    gaps = np.array([[1.0, 3.0, -1.0], [0.0, 0.0, 0.0], [2.0, 4.0, 0.0]])
    one = model.group_line("a", [0, 1], gaps)
    assert (one["gap"], one["positive"], one["contracts"]) == (2.0, 2, 2)
    assert one["p"] == 2 / 3  # one of the two shifts has a mean of 3
    assert model.group_line("a less c", [0, 1], gaps, [2])["gap"] == 3.0


def test_the_raw_gap_uses_only_closes_known_before_the_day():
    # The price rises for 6 days and then falls. With windows of 1 and 3, the signal is on
    # from the first full window. It goes off on the day after the first fall.
    prices = [10.0, 11, 12, 13, 14, 15, 12, 9, 6]
    closes = [(f"2020-01-0{i + 1}", p) for i, p in enumerate(prices)]
    got = model.raw_gap(closes, "2020-01-04", "2020-01-09", 1, 3)
    on = [13 / 12 - 1, 14 / 13 - 1, 15 / 14 - 1, 12 / 15 - 1]
    assert math.isclose(got["days on"], 4 / 6)
    assert math.isclose(got["on"], 1e4 * float(np.mean(on)))
    assert math.isclose(got["off"], 1e4 * float(np.mean([9 / 12 - 1, 6 / 9 - 1])))
    later = model.raw_gap(closes, "2020-01-05", "2020-01-09", 1, 3)
    assert math.isclose(later["days on"], 3 / 5)


@pytest.mark.parametrize("together", [False, True])
def test_the_shift_test_finds_timing_that_is_planted(together: bool):
    flags, moves = _market()
    bills = np.full(len(flags), 0.0001)
    chance = model.shift_test(flags, moves, bills, 1 / 3, together=together, draws=700)
    timed = model.shift_test(flags, moves + 0.01 * flags, bills, 1 / 3, together=together,
                             draws=700)  # fmt: skip
    own = (flags * moves).sum(axis=1) / 3
    assert math.isclose(chance["excess"]["rule"], own.mean() * 252)
    assert math.isclose(chance["drawdown"]["rule"], abs(max_drawdown(list(own + bills))))
    assert timed["sharpe"]["p"] < 0.05 < chance["sharpe"]["p"]
    assert timed["excess"]["rule"] > timed["excess"]["mean"]
    assert timed["drawdown"]["rule"] < timed["drawdown"]["mean"]
    assert sum(n for _, n in chance["bins"]) == sum(n for _, n in chance["fall bins"]) == 700


def test_every_set_is_counted_and_the_chosen_one_is_found():
    rng = np.random.default_rng(3)
    excess, held = rng.normal(0.0003, 0.004, (300, 5)), rng.normal(0.0002, 0.005, (300, 5))
    bills = np.full(300, 0.0001)
    got = model.sets_of(2, excess, held, bills, [3, 1])
    mine, theirs = excess[:, [1, 3]].sum(axis=1), held[:, [1, 3]].sum(axis=1)
    assert got["sets"] == 10 == sum(n for _, n in got["bins"])
    assert math.isclose(got["sharpe"]["chosen"], model.annual_sharpe(list(mine)))
    assert math.isclose(got["held"]["chosen"], model.annual_sharpe(list(theirs)))
    assert math.isclose(got["lead"]["chosen"], got["sharpe"]["chosen"] - got["held"]["chosen"])
    fall = [abs(max_drawdown(list(x + bills))) for x in (mine, theirs)]
    assert math.isclose(got["shallower"]["chosen"], fall[1] - fall[0])
    calm = theirs * mine.std(ddof=1) / theirs.std(ddof=1)
    matched = abs(max_drawdown(list(calm + bills)))
    assert math.isclose(got["shallower, matched"]["chosen"], matched - fall[0])


def test_the_paired_bootstrap_sees_no_gap_between_equal_books():
    rule = np.random.default_rng(2).normal(0.0004, 0.01, 500)
    bills = np.zeros(500)
    same = model.paired_bootstrap(rule, rule, bills, 20, 600)
    assert same["sharpe"] == {"difference": 0.0, "low": 0.0, "high": 0.0, "no better": 1.0}
    better = model.paired_bootstrap(rule + 0.002, rule, bills, 20, 600)
    assert better["sharpe"]["low"] > 0 and better["sharpe"]["no better"] == 0
    assert better["drawdown"]["difference"] < 0 and better["drawdown"]["high"] < 0


def test_a_falls_line_gives_each_books_return_over_the_fall():
    book = np.array([0.1, -0.2, -0.1, 0.5, 0.01])
    (line,) = model.fall_lines({"a": book, "b": np.full(5, 0.01)}, _days(5), "a", 1)
    assert (line["peak"], line["trough"]) == ("2008-01-01", "2008-01-03")
    assert math.isclose(line["a"], 0.8 * 0.9 - 1) and math.isclose(line["b"], 1.01**2 - 1)


def test_a_run_that_differs_from_its_record_stops_the_study():
    record = {"strategy": "x", "series": [["t1", 0.01, 0.0], ["t2", 0.02, 0.0]]}
    lab.matches(SimpleNamespace(times=("t1", "t2"), returns=(0.01, 0.02)), record)
    with pytest.raises(SystemExit, match="differs from the record by"):
        lab.matches(SimpleNamespace(times=("t1", "t2"), returns=(0.01, 0.021)), record)
    with pytest.raises(SystemExit, match="days differ"):
        lab.matches(SimpleNamespace(times=("t1", "t3"), returns=(0.01, 0.02)), record)


def test_the_cap_lets_full_slots_drift_inside_their_buffer():
    slots = dict.fromkeys("ABCDEF", 0.1667)
    top = lab.most(slots, 0.1)
    drifted = dict.fromkeys(slots, 0.18)  # inside the buffer: 0.0133 is under 10% of 0.18
    assert lab.apply_buffer(slots, drifted, 0.1, top) == drifted
    assert lab.apply_buffer(slots, drifted, 0.1, 1.0) == slots  # a cap of 1 drops the buffer
    past = drifted | {"A": 0.19}
    assert lab.apply_buffer(slots, past, 0.1, top) == drifted | {"A": 0.1667}


def test_a_cost_line_gives_a_books_costs_a_year():
    run = SimpleNamespace(turnover=0.01, drags=(0.0001, 0.0003), held=({"A": 0.2}, {}))
    line = lab.cost_line("rule", run)
    assert math.isclose(line["costs a year"], 0.0002 * 252)
    assert (line["book"], line["turnover"], line["exposure"]) == ("rule", 0.01, 0.1)


def test_bars_of_volume_zero_are_counted_inside_the_record():
    at = [datetime(2020, 1, d) for d in range(1, 6)]
    volumes = {"A": dict(zip(at, (0.0, 0.0, 5.0, 0.0, 0.0), strict=True)), "B": {at[2]: 1.0}}
    assert lab.idle_bars(volumes, at[1], at[3]) == {"A": 2, "B": 0}


def test_the_silent_bars_are_those_whose_newest_line_has_a_volume_of_0():
    lines = [{"time": t, "values": v} for t, v in (
        ("2020-01-01", {"Volume": 0.0}), ("2020-01-02", {"Volume": 0.0}),
        ("2020-01-03", {"Volume": 7.0}), ("2020-01-04", {"Close": 1.0}),
        ("2020-01-02", {"Volume": 9.0}), ("2020-01-03", {"Volume": 0.0}))]  # fmt: skip
    assert lab.silent(lines) == {datetime(2020, 1, 1): 0.0, datetime(2020, 1, 3): 0.0}


def test_the_flags_of_a_run_are_the_contracts_it_holds():
    run = SimpleNamespace(held=({"A": 0.1}, {}, {"A": 0.1, "B": 0.2}))
    assert lab.flags_of(run, ["A", "B"]).tolist() == [[True, False], [False, False], [True, True]]


def test_the_excess_after_tax_is_read_from_its_check():
    reason = "per period the gap is 0.03, and its mean excess over the benchmark is 0.000139"
    assert study.after_tax([{"name": "excess after costs and tax", "reason": reason}]) == 0.000139
    with pytest.raises(ValueError, match="no excess"):
        study.after_tax([{"name": "excess after costs and tax", "reason": "none"}])


def test_the_record_line_copies_the_records_numbers():
    record = study.load(study.ROOT / "backtests" / f"{study.UNIT}.json")
    line = study.record_line(record)
    assert line["dsr"] == record["metrics"]["dsr"] and line["verdict"] == record["verdict"]
    assert line["net"] == record["strategy, net"] and line["suspect ticks"] > 0


def test_books_and_tests_cover_each_period():
    n = 365 * 14
    days, bills = _days(n), np.full(n, 0.0001)
    rng = np.random.default_rng(5)
    books = {"rule": rng.normal(0.0004, 0.01, n), "held": rng.normal(0.0003, 0.01, n)}
    periods = {"all": (2008, 2021), "early": (2008, 2014), "late": (2015, 2021)}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(study, "PERIODS", periods)
        patch.setattr(study, "p_value", lambda *_: 0.5)
        found = study.book_lines(books, bills, days, net=True)
        tests = study.test_lines(books, bills, days, 20)
    assert [(x["book"], x["period"]) for x in found] == [(b, p) for p in periods for b in books]
    assert sum(x["days"] for x in found if x["book"] == "rule" and x["period"] != "all") == n
    whole = {x["book"]: x["sharpe"] for x in found if x["period"] == "all"}
    gaps = {x["period"]: x for x in tests if x["kind"] == "gap"}
    assert math.isclose(gaps["all"]["difference"], whole["rule"] - whole["held"])
    assert [x["block"] for x in tests if x["kind"] == "bootstrap"] == [20, study.LONG_BLOCK]


def test_more_trials_deflate_the_ratio_more():
    n = 900
    start = datetime.fromisoformat("2010-01-01T00:00:00+00:00")
    times = tuple((start + timedelta(days=i)).isoformat() for i in range(n))
    rng = np.random.default_rng(6)
    rule = SimpleNamespace(times=times, returns=tuple(rng.normal(0.001, 0.01, n)), bills=(0.0,) * n)
    others = {g: [list(zip(times, rng.normal(m, 0.01, n).tolist(), strict=True)) for m in means]
              for g, means in {"one": (0.0,), "more": (0.0005, -0.0005, 0.0)}.items()}  # fmt: skip
    few, many = study.trial_lines(rule, others, {"few": ["one"], "many": ["one", "more"]})
    assert (few["trials"], many["trials"]) == (2, 5)
    assert many["dsr"] < few["dsr"]


def test_years_and_paths_compound_the_returns():
    days = _days(400)
    books = {"rule": np.full(400, 0.001)}
    years = study.year_lines(books, days)
    assert [y["year"] for y in years] == [2008, 2009]
    assert math.isclose(years[0]["rule"], 1.001**366 - 1)
    flags = np.ones((400, 2), dtype=bool)
    path = study.path_lines(books, flags, days)
    assert path[0]["month"] == "2008-01" and math.isclose(path[0]["rule"], 1.001**31)
    assert path[-1]["held"] == 2 and math.isclose(path[-1]["rule"], 1.001**400)
    assert len(path) == 14


def test_all_contracts_are_ready_when_the_last_has_its_window():
    times = tuple(_days(10))
    closes = {"A": dict.fromkeys(times, 1.0), "B": dict.fromkeys(times[4:], 1.0)}
    assert study.ready(SimpleNamespace(times=times, closes=closes), ["A", "B"], 3) == 7
