"""Tests of the measures and figures of the paper on ``iyr-ief-lending-standards`` (#4891)."""

# Reads data: backtests, units, papers/iyr-ief-lending-standards

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import iyr_lending_figures as figures  # noqa: E402
import iyr_lending_study as study  # noqa: E402
import lending_model as lm  # noqa: E402

DAYS = [f"20{y:02d}-{m:02d}-{d:02d}T05:00:00+00:00" for y in range(5, 25) for m in range(1, 13)
        for d in (5, 15, 25)]  # fmt: skip


def _series(seed: int, mean: float = 0.002) -> list[float]:
    """Random returns on ``DAYS``."""
    rng = random.Random(seed)
    return [rng.gauss(mean, 0.02) for _ in DAYS]


def _row(squeeze: bool, iyr: float, ief: float, start: str = "2012-01-03",
         gap: float = 0.0) -> dict:  # fmt: skip
    """One quarter's row."""
    return {"start": start, "squeeze": squeeze, "iyr": iyr, "ief": ief, "log gap": gap}


def test_kept_holds_the_span_and_drops_each_window_with_its_ends():
    times = [f"2020-0{m}-01T05:00:00+00:00" for m in range(1, 8)]
    got = study.kept(times, ("2020-02-01", "2020-06-01"), [("2020-03-01", "2020-04-01")])
    assert got.tolist() == [False, True, False, False, True, True, False]


def test_span_line_gives_each_ratio_and_the_gap_on_the_days_kept():
    bills = [0.0001] * len(DAYS)
    runs = {k: _series(i) for i, k in enumerate(study.NAMES)}
    runs["mix"] = runs["rule"]
    label, span, left_out = study.SPANS[3]
    got = study.span_line(DAYS, runs, bills, 36.0, (label, span, left_out))
    keep = np.flatnonzero(study.kept(DAYS, span, left_out))
    assert (got["span"], got["days"]) == ("without both", len(keep)) and len(keep) < len(DAYS)
    want = lm.excess_sharpe([runs["iyr"][i] for i in keep], [0.0001] * len(keep), 36.0)
    assert got["sharpe"]["iyr"] == pytest.approx(want)
    assert got["gaps"]["mix"]["gap"] == 0
    assert set(got["gaps"]) == set(study.AGAINST)


def test_quarter_rows_compound_each_fund_over_bills_and_mark_the_episodes():
    times = ["2008-01-02T05:00:00+00:00", "2008-01-03T05:00:00+00:00", "2012-01-03T05:00:00+00:00"]
    got = study.quarter_rows(times, [0.1, 0.1, -0.5], [0.0, 0.02, 0.0], [0.01, 0.0, 0.0],
                             [(0, 2), (2, 3)], [True, False])  # fmt: skip
    assert got[0]["iyr"] == pytest.approx(1.21 - 1.01) and got[0]["ief"] == pytest.approx(0.01)
    assert got[0]["log gap"] == pytest.approx(math.log(1.02 / 1.21))
    assert [(r["squeeze"], r["episode"]) for r in got] == [(True, True), (False, False)]


def test_surveyed_reads_the_survey_of_the_quarter_before_the_decision():
    values = {"2011-07-01": -1.0, "2011-10-01": 5.0, "2012-01-01": 4.0, "2012-04-01": 9.0}
    rows = [_row(True, 0, 0, "2012-01-03"), _row(False, 0, 0, "2012-04-03"),
            _row(True, 0, 0, "2012-07-03")]  # fmt: skip
    got = study.surveyed(rows, values)
    assert [(r["survey before"], r["survey"]) for r in got] == [(-1.0, 5.0), (5.0, 4.0), (4.0, 9.0)]


def test_surveyed_refuses_a_state_that_the_surveys_do_not_give():
    values = {"2011-07-01": -1.0, "2011-10-01": 5.0, "2012-01-01": 4.0}
    with pytest.raises(ValueError, match="state of 2012-01-01"):
        study.surveyed([_row(False, 0, 0, "2012-01-03")], values)


def test_first_values_keep_the_earliest_vintage():
    lines = [json.dumps({"time": f"{day}T00:00:00+00:00", "values": {"known": k, "value": v}})
             for day, k, v in (("2019-01-01", 9.0, 3.0), ("2019-01-01", 5.0, 2.0),
                               ("2019-01-01", 7.0, 4.0), ("2019-04-01", 8.0, 1.0))]  # fmt: skip
    assert study.first_values(lines) == {"2019-01-01": 2.0, "2019-04-01": 1.0}


def test_state_line_splits_the_quarters_and_tests_the_fall():
    rows = [_row(False, 0.04, 0.0), _row(False, 0.02, 0.01), _row(True, -0.03, 0.02),
            _row(True, -0.01, 0.0)]  # fmt: skip
    got = study.state_line(rows, "x")
    assert got["calm"]["iyr"] == pytest.approx({"mean": 0.03, "se": 0.01, "quarters": 2})
    assert got["squeeze"]["ief less iyr"]["mean"] == pytest.approx(0.03)
    assert got["iyr fall"]["mean"] == pytest.approx(0.05)
    assert got["iyr fall"]["t"] == pytest.approx(0.05 / math.hypot(0.01, 0.01))


def test_spell_lines_join_neighbouring_squeezes_and_sum_their_gaps():
    rows = [_row(True, 0, 0, "2012-01-03", 0.1), _row(True, 0, 0, "2012-04-03", 0.2),
            _row(False, 0, 0, "2012-07-03", 9.0), _row(True, 0, 0, "2012-10-02", -0.4)]  # fmt: skip
    got = study.spell_lines(rows)
    assert [(x["start"], x["quarters"]) for x in got] == [("2012-01-03", 2), ("2012-10-02", 1)]
    assert [x["log gap"] for x in got] == pytest.approx([0.3, -0.4])


def test_switch_sharpes_agree_with_the_ratio_of_the_joined_series():
    iyr, ief = _series(1), _series(2, 0.0005)
    segs = [(0, 200), (200, 500), (500, len(DAYS))]
    states = np.array([[True, False, True], [False, False, False]])
    got = study.switch_sharpes(np.array(iyr), np.array(ief), segs, states, 36.0)
    joined = lm.timed(ief, iyr, segs, [True, False, True])
    zero = [0.0] * len(DAYS)
    assert got[0] == pytest.approx(lm.excess_sharpe(joined, zero, 36.0))
    assert got[1] == pytest.approx(lm.excess_sharpe(iyr, zero, 36.0))


def test_null_lines_place_a_perfect_timing_above_every_other(monkeypatch):
    monkeypatch.setattr(study.le, "REPS", 200)
    segs = [(i * 10, i * 10 + 10) for i in range(12)]
    squeezed = [i in (2, 3, 7) for i in range(12)]
    rng = random.Random(3)
    iyr = np.array([rng.gauss(-0.05 if squeezed[i // 10] else 0.01, 0.01) for i in range(120)])
    shift, order = study.null_lines(iyr, np.zeros(120), segs, squeezed, 36.0, "all")
    assert (shift["null"], shift["size"], shift["p_value"]) == ("shift", 11, 0)
    assert len(shift["values"]) == 11 and "values" not in order
    assert (order["size"], order["sample"]) == (200, "all") and order["p_value"] < 0.05


def test_the_search_finds_only_the_specs_that_read_the_survey(tmp_path):
    (tmp_path / "registry" / "strategies").mkdir(parents=True)
    (tmp_path / "backtests").mkdir()
    for name, symbol in (("a", study.SURVEY), ("b", "DTB3")):
        spec = f"datasets:\n  - {{dataset: fred, symbol: {symbol}}}\n"
        (tmp_path / "registry" / "strategies" / f"{name}.yaml").write_text(spec)
        (tmp_path / "backtests" / f"{name}.json").write_text(json.dumps({"id": name}))
    assert study.survey_records(tmp_path) == {"a": {"id": "a"}}


def _record(seed: int, hold: float) -> dict:
    """A recorded backtest of random returns."""
    return {"verdict": "candidate", "start": DAYS[0], "strategy, net": {"sharpe": 0.5},
            "buy and hold": {"sharpe": hold}, "bills": [0.0] * len(DAYS),
            "series": [[t, r, 0.0] for t, r in zip(DAYS, _series(seed), strict=True)]}  # fmt: skip


def test_the_count_of_trials_lowers_the_deflated_ratio_and_raises_the_p_value():
    records = {"a": _record(1, 0.4), "b": _record(2, 0.2), "c": _record(3, math.nan)}
    lines = study.search_lines(records, _series(1), 0.09)
    searched = [x for x in lines if x["experiment"] == "searched"]
    assert [x["benchmark sharpe"] for x in searched] == [0.4, 0.2, None]
    counts = [x for x in lines if x["experiment"] == "count"]
    assert counts[0]["dsr"] == counts[0]["dsr, funds"] > counts[-1]["dsr"]
    assert counts[1]["p, bonferroni"] == pytest.approx(0.18)
    assert counts[-1]["p, bonferroni"] == 1.0
    assert counts[0]["fund variance"] != counts[0]["variance"]


def test_year_lines_cover_each_calendar_year():
    runs = {k: _series(i) for i, k in enumerate(study.NAMES)}
    got = study.year_lines(DAYS, runs)
    assert [x["year"] for x in got] == list(range(2005, 2025))
    assert got[0]["rule"] == pytest.approx(math.prod(1 + r for r in runs["rule"][:36]) - 1)


def test_paper_trade_lines_give_no_length_to_a_ratio_of_zero_or_less():
    rule = _series(5)
    runs = {"rule": rule, "equal": _series(6, -0.01), "mix": _series(7, -0.01),
            "iyr": [r + 0.001 * (i % 2 + 1) for i, r in enumerate(rule)]}  # fmt: skip
    got = {x["of"]: x for x in study.paper_trade_lines(runs, [0.0] * len(DAYS), 36.0)}
    assert got["less iyr"]["ratio"] < 0 and got["less iyr"]["years"] is None
    assert got["half of it"]["years"] == pytest.approx(4 * got["over bills"]["years"])


def test_record_line_counts_the_bad_ticks_and_keeps_the_other_checks():
    record = json.loads((study.BACKTESTS / f"{study.UNIT}.json").read_text())
    got = study.record_line(record)
    assert got["bad ticks"] + len(got["checks"]) == len(record["checks"])
    assert all(c["name"] != "bad tick" for c in got["checks"])


@pytest.mark.parametrize("draw", figures.FIGURES.values(), ids=lambda d: d.__name__)
def test_each_figure_draws_from_the_recorded_results(draw):
    lines = [json.loads(x) for x in (figures.PAPER / "results.jsonl").read_text().splitlines()]
    path = figures.PAPER / "media" / f"{draw.__name__}.svg"
    assert draw(lines) == path.read_text()
