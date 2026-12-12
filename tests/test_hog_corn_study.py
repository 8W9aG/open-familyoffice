"""Tests of the study behind the paper on ``hog-corn-ratio-low`` (#2820)."""

from __future__ import annotations

import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import hog_corn_rolls as rolls  # noqa: E402
import hog_corn_study as study  # noqa: E402


def _weekdays(start: date, end: date) -> list[date]:
    """Every weekday from ``start`` to ``end``.

    Args:
        start: The first day.
        end: The last day.
    """
    return [start + timedelta(k) for k in range((end - start).days + 1)
            if (start + timedelta(k)).weekday() < 5]  # fmt: skip


def _line(day: date, open_: float, close: float) -> dict:
    """A stored line of daily bars.

    Args:
        day: The bar's day.
        open_: Its open.
        close: Its close.
    """
    values = {"Open": open_, "High": max(open_, close), "Low": min(open_, close),
              "Close": close, "Adj Close": close, "Volume": 1.0}  # fmt: skip
    return {"time": f"{day.isoformat()}T05:00:00+00:00", "values": values}


def test_a_hog_roll_is_the_bar_after_the_tenth_bar_of_each_contract_month():
    days = _weekdays(date(2024, 1, 1), date(2024, 12, 31))
    found = rolls.hog_rolls(days)
    assert [d.month for d in found] == list(rolls.HOG_MONTHS)
    # August 2024 starts on a Thursday, so its tenth weekday is the 14th.
    assert date(2024, 8, 15) in found
    # A missing bar, as on a holiday, moves the roll a day later.
    assert date(2024, 8, 16) in rolls.hog_rolls([d for d in days if d != date(2024, 8, 5)])


def test_a_month_with_too_few_bars_has_no_hog_roll():
    days = _weekdays(date(2024, 2, 1), date(2024, 2, 14))
    assert rolls.hog_rolls(days) == []


def test_a_corn_roll_is_the_first_bar_on_or_after_the_15th_of_each_contract_month():
    days = _weekdays(date(2024, 1, 1), date(2024, 12, 31))
    found = rolls.corn_rolls(days)
    assert [d.month for d in found] == list(rolls.CORN_MONTHS)
    # 15 June 2024 is a Saturday, but June is not a corn month; 15 September 2024 is a Sunday.
    assert date(2024, 9, 16) in found and date(2024, 3, 15) in found
    assert rolls.corn_rolls(_weekdays(date(2024, 3, 1), date(2024, 3, 14))) == []


def test_back_adjustment_takes_out_the_gap_and_keeps_the_roll_days_own_move():
    days = [date(2024, 1, d) for d in (2, 3, 4, 5)]
    lines = [_line(days[0], 10, 10), _line(days[1], 10, 11), _line(days[2], 13.2, 13.86),
             _line(days[3], 14, 14)]  # fmt: skip
    out = rolls.adjusted(lines, [days[2]])
    close = [x["values"]["Close"] for x in out]
    # The gap from 11 to 13.2 is 20%, so each bar before the roll is scaled by 1.2.
    assert math.isclose(close[0], 12) and math.isclose(close[1], 13.2)
    assert math.isclose(out[0]["values"]["High"], 12)
    assert close[2:] == [13.86, 14]  # the roll day and after are unchanged
    assert math.isclose(close[2] / close[1] - 1, 0.05)  # the open-to-close move stays
    assert lines[0]["values"]["Close"] == 10  # the input is not changed
    assert out[0]["time"] == lines[0]["time"]


def test_back_adjustment_compounds_two_rolls_and_skips_a_missing_field():
    days = [date(2024, 1, d) for d in (2, 3, 4)]
    lines = [_line(days[0], 10, 10), _line(days[1], 20, 20), _line(days[2], 10, 10)]
    lines[0]["values"]["Adj Close"] = None
    out = rolls.adjusted(lines, days)  # a roll on the first bar has no gap to take out
    assert math.isclose(out[0]["values"]["Close"], 10 * 2 * 0.5)
    assert out[0]["values"]["Adj Close"] is None


def test_held_rows_list_every_row_of_each_spell():
    assert study.held_rows([[2, 4], [7, 7]]).tolist() == [2, 3, 4, 7]


def test_column_reads_one_column_of_a_runs_series():
    run = {"series": [["t0", 0.1, 0.2], ["t1", 0.3, 0.4]]}
    assert study.column(run, 2).tolist() == [0.2, 0.4]


def test_each_row_belongs_to_the_quarter_of_the_row_before_it():
    days = [date(2024, 3, 28), date(2024, 3, 29), date(2024, 4, 1), date(2024, 4, 2),
            date(2024, 7, 1), date(2024, 7, 2)]  # fmt: skip
    assert study.quarter_of(date(2024, 11, 5)) == "2024Q4"
    assert study.blocks(days) == [("2024Q1", 1, 2), ("2024Q2", 3, 4), ("2024Q3", 5, 5)]


def _record() -> dict:
    """A small record with the keys that the study reads."""
    metrics = {"dsr": 0.98, "costs": 0.1, "turnover": 0.01, "mean gross exposure": 0.5,
               "beta, benchmark": 0.6, "beta, market": 0.0, "capital efficiency": 0.2,
               "exposure null p-value": 0.01, "time in market": 0.5}  # fmt: skip
    checks = [{"name": "bad tick", "passed": False,
               "reason": "a warning (#439): HE bar 2024-01-04T05:00:00+00:00 moved +9%"},
              {"name": "bad tick", "passed": False, "reason": "a warning with no day"},
              {"name": "tax", "passed": True, "reason": "uk"}]  # fmt: skip
    split = {"split": "2024-01-03", "before": {"periods": 2}, "after": {"periods": 2}}
    return {"run": "2026-12-12T00:00:00+00:00", "periods": 4, "verdict": "paper trade",
            "metrics": metrics, "factors": {}, "out of sample": split, "checks": checks,
            "trades": [[1, 2]]}  # fmt: skip


def test_the_record_line_copies_the_record_and_names_the_failed_checks():
    days = [date(2024, 1, d) for d in (2, 3, 4, 5)]
    line = study.record_line(_record(), days)
    assert line["verdict"] == "paper trade" and line["start"] == "2024-01-02"
    assert line["checks failed"] == ["bad tick"] and line["suspect ticks"] == 2
    assert study.suspect_days(_record()) == [date(2024, 1, 4)]


def test_a_variant_line_gives_both_series_and_a_harness_runs_verdict():
    days = [date(2024, 1, d) for d in (2, 3, 4, 5)]
    rule, hogs = np.array([0.01, 0.02, -0.01, 0.03]), np.array([0.0, 0.01, -0.02, 0.01])
    bills = np.zeros(4)
    raw = study.variant_line("raw", _record(), rule, hogs, bills, days)
    assert raw["verdict"] == "paper trade" and raw["spells"] == 1
    assert raw["checks failed"] == ["bad tick"]
    assert math.isclose(raw["mean excess"], 0.0125)
    assert math.isclose(raw["rule"]["total"], float(np.prod(1 + rule) - 1))
    adjusted = study.variant_line("returns adjusted", _record(), rule, hogs, bills, days)
    assert "verdict" not in adjusted and adjusted["hogs"] == raw["hogs"]


def test_run_lines_give_each_spells_return_raw_and_adjusted_and_its_roll_days():
    days = [date(2024, 1, d) for d in (2, 3, 4, 5)]
    rule = np.array([0.0, 0.1, 0.1, 0.0])
    series = {"rule": rule, "returns adjusted": np.array([0.0, 0.1, 0.0, 0.0])}
    rolled = np.array([False, False, True, False])
    (line,) = study.run_lines([[1, 2]], series, days, rolled)
    assert line["start"] == "2024-01-03" and line["end"] == "2024-01-04"
    assert line["rolls"] == 1 and line["days"] == 2
    assert math.isclose(line["raw"], 0.21) and math.isclose(line["adjusted"], 0.1)
    assert math.isclose(line["share of log return"], 1.0)


def test_quarterly_sharpe_ratios_are_over_bills_and_nan_with_no_spread():
    held = np.log1p(np.array([0.1, -0.05, 0.2, 0.0]))
    cash = np.log1p(np.zeros(4))
    chosen = np.array([True, True, True, False])
    excess = np.array([0.1, -0.05, 0.2, 0.0])
    expected = excess.mean() / excess.std(ddof=1) * 2
    assert math.isclose(float(study.sharpe_of(chosen, held, cash)), expected)
    assert math.isnan(float(study.sharpe_of(np.zeros(4, dtype=bool), held, cash)))
    spans = [("q1", 0, 1), ("q2", 2, 3)]
    h, c = study.quarter_returns(np.array([0.1, 0.1, 0.0, -0.5]), np.full(4, 0.01), spans)
    assert np.allclose(h, [2 * math.log(1.1), math.log(0.5)])
    assert np.allclose(c, [2 * math.log(1.01)] * 2)


def test_season_draws_keep_the_rules_count_in_each_calendar_quarter(monkeypatch):
    monkeypatch.setattr(study, "DRAWS", 200)
    names = [f"{y}Q{q}" for y in range(2010, 2018) for q in range(1, 5)]
    season = np.array([int(n[-1]) for n in names])
    chosen = season <= 2  # the rule holds every first and second quarter
    # The first half of the year gains and the second loses, so only the season pays.
    held = np.log1p(np.where(season <= 2, 0.05, -0.05) + 0.001 * np.arange(len(names)))
    returns = {"raw": (held, np.zeros(len(names)))}
    lines = {r["draws"]: r for r in study.null_lines(chosen, names, returns)}
    assert lines["any"]["held"] == 16 and lines["any"]["count"] == 200
    assert lines["any"]["at or above"] < 0.05
    assert lines["season"]["at or above"] == 1.0  # every season path is the rule itself
    assert sum(n for _, n in lines["any"]["bins"]) == 200
    seasons = study.season_lines(chosen, names, returns)
    assert [s["held"] for s in seasons] == [8, 8, 0, 0]
    assert seasons[0]["raw held mean"] > 0 > seasons[2]["raw mean"]


def test_quarter_lines_start_at_the_null_start(monkeypatch):
    monkeypatch.setattr(study, "DRAWS", 20)
    days = _weekdays(date(2005, 1, 3), date(2006, 6, 30))
    hogs = np.full(len(days), 0.001)
    rows = np.arange(len(days))[[d.month in (7, 8, 9) and d.year == 2005 for d in days]]
    lines = study.quarter_lines(days, rows, np.zeros(len(days)), hogs, hogs)
    seasons = [r for r in lines if r["kind"] == "season"]
    # From July 2005 to June 2006: one quarter of each season.
    assert [s["quarters"] for s in seasons] == [1, 1, 1, 1]
    assert [r["held"] for r in lines if r["kind"] == "null"] == [1, 1, 1, 1]


def test_roll_lines_count_suspect_moves_on_rolls_and_the_rules_roll_return():
    days = [date(2024, 2, d) for d in (13, 14, 15, 16)]
    hogs_lines = [_line(days[0], 10, 10), _line(days[1], 10, 10), _line(days[2], 11, 11),
                  _line(days[3], 11, 11)]  # fmt: skip
    found = {rolls.HOGS: [days[2]], rolls.CORN: []}
    raw = {"rule": np.array([0.0, 0.0, 0.1, 0.0]), "hogs": np.array([0.0, 0.0, 0.1, 0.0])}
    rolled = np.array([False, False, True, False])
    lines = study.roll_lines(_record(), raw, found, hogs_lines, rolled, np.array([2, 3]))
    head = lines[0]
    assert head["suspect moves"] == 1 and head["suspect moves on rolls"] == 0
    assert head["held rows with a roll"] == 1
    assert math.isclose(head["rule log return on held rolls"], math.log(1.1))
    (february,) = lines[1:]  # only a month with a roll has a line
    assert february["month"] == 2 and february["rolls"] == 1
    assert math.isclose(february["mean gap"], 0.1) and february["share up"] == 1.0
