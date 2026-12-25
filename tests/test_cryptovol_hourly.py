"""Tests of the measures and helpers of the paper on ``crypto-vol-managed-hourly`` (#2404)."""

# Reads data: backtests/crypto-vol-managed-hourly.json, units

from __future__ import annotations

import math
import statistics
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cryptovol_hourly_experiments as he  # noqa: E402
import cryptovol_hourly_model as hm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402


def _hours(n, start=datetime(2016, 1, 1, 1, tzinfo=UTC)):
    return [(start + timedelta(hours=i)).isoformat() for i in range(n)]


def _run(times, returns, gross=0.5):
    n = len(returns)
    return Run(times=tuple(times), returns=tuple(returns), turnover=0.01, costs=0.0, trades=(),
               short=False, held=tuple({"A": gross} for _ in range(n)),
               bills=tuple([0.00001] * n))  # fmt: skip


def test_to_days_compounds_the_24_bars_stamped_on_each_day():
    times = ["2016-01-01T23:00:00+00:00", "2016-01-02T00:00:00+00:00",
             "2016-01-02T01:00:00+00:00", "2016-01-02T02:00:00+00:00"]  # fmt: skip
    days, rs = hm.to_days(times, [0.1, 0.1, -0.5, 0.2])
    assert days == ["2016-01-01", "2016-01-02"]
    assert rs == pytest.approx([0.1, 1.1 * 0.5 * 1.2 - 1])


def test_day_closes_keep_the_last_close_of_each_day_and_skip_missing_bars():
    times = ["2016-01-01T22:00:00+00:00", "2016-01-01T23:00:00+00:00",
             "2016-01-02T00:00:00+00:00", "2016-01-02T01:00:00+00:00"]  # fmt: skip
    assert hm.day_closes(times, [1.0, 2.0, None, 4.0]) == {"2016-01-01": 2.0, "2016-01-02": 4.0}


def test_qlike_is_zero_for_a_perfect_forecast_and_punishes_a_low_one_more():
    assert hm.qlike(2.0, 2.0) == pytest.approx(0.0)
    assert hm.qlike(2.0, 1.0) > hm.qlike(2.0, 4.0) > 0  # the same factor, under and over


def _closes(n, seed=0, vols=None):
    rng = np.random.default_rng(seed)
    sd = np.full(n, 0.01) if vols is None else np.asarray(vols)
    return list(100 * np.cumprod(1 + rng.normal(0, 1, n) * sd))


def test_forecast_rows_read_only_the_past_and_score_the_next_week():
    n = 24 * 120
    times, closes = _hours(n, datetime(2016, 1, 1, 0, tzinfo=UTC)), _closes(n)
    rows = hm.forecast_rows(times, closes, hours=168, days=30, step=168)
    hourly = [b / a - 1 for a, b in zip(closes[:-1], closes[1:], strict=True)]
    first = rows[0]
    i = times.index(first["time"])
    assert first["hourly"] == pytest.approx(statistics.variance(hourly[i - 168 : i]) * 8760)
    assert first["week"] == pytest.approx(sum(r * r for r in hourly[i : i + 168]) * 8760 / 168)
    # The daily forecast reads only days that are over by the forecast's hour.
    days = hm.day_closes(times[: i + 1], closes[: i + 1])
    done = [d for d in sorted(days) if d <= first["time"][:10]]
    if first["time"][11:19] != "23:00:00":
        done = done[:-1]
    level = [days[d] for d in done][-31:]
    daily = [b / a - 1 for a, b in zip(level[:-1], level[1:], strict=True)]
    assert first["daily"] == pytest.approx(statistics.variance(daily) * 365)
    assert all(b["time"] > a["time"] for a, b in zip(rows[:-1], rows[1:], strict=True))
    assert rows[-1]["quarter"] is None  # fewer than 90 days follow


def test_forecast_rows_skip_missing_bars_and_wait_for_the_daily_window():
    n = 24 * 60
    times, closes = _hours(n, datetime(2016, 1, 1, 0, tzinfo=UTC)), _closes(n)
    closes[200] = None
    rows = hm.forecast_rows(times, closes, hours=168, days=30, step=24)
    assert rows
    assert all(r["time"] >= "2016-01-31" for r in rows)  # 30 complete days first


def test_forecast_rows_give_the_quarter_when_90_days_follow():
    n = 24 * 200
    times, closes = _hours(n, datetime(2016, 1, 1, 0, tzinfo=UTC)), _closes(n)
    rows = hm.forecast_rows(times, closes, hours=168, days=10, step=168)
    assert rows[0]["quarter"] is not None
    assert rows[-1]["quarter"] is None


def test_compare_prefers_the_forecast_that_follows_a_change_in_volatility():
    # Volatility steps between calm and wild every ten weeks. The last week sees the step a
    # week after it happens; 60 days of daily bars see it late.
    n = 24 * 7 * 60
    vols = [0.004 if (i // (24 * 70)) % 2 else 0.02 for i in range(n)]
    times, closes = _hours(n, datetime(2016, 1, 1, 0, tzinfo=UTC)), _closes(n, 1, vols)
    rows = hm.forecast_rows(times, closes, hours=168, days=60, step=168)
    got = hm.compare(rows, "week", 4)
    assert got["n"] == len(rows)
    assert got["hourly"]["qlike"] < got["daily"]["qlike"]
    assert got["hourly"]["r2"] > got["daily"]["r2"]
    assert got["gap"] < 0 and got["gap_t"] < -2
    assert 0.5 < got["hourly_wins"] <= 1


def test_compare_drops_rows_with_no_quarter_or_a_flat_window():
    rows = [{"hourly": 0.5, "daily": 0.4, "week": 0.6, "quarter": None},
            {"hourly": 0.0, "daily": 0.4, "week": 0.6, "quarter": 0.5},
            {"hourly": 0.5, "daily": 0.4, "week": 0.6, "quarter": 0.5},
            {"hourly": 0.3, "daily": 0.5, "week": 0.2, "quarter": 0.4},
            {"hourly": 0.7, "daily": 0.6, "week": 0.9, "quarter": 0.8}]  # fmt: skip
    got = hm.compare(rows, "quarter", 1)
    assert got["n"] == 3
    loss = [hm.qlike(0.5, 0.5) - hm.qlike(0.5, 0.4), hm.qlike(0.4, 0.3) - hm.qlike(0.4, 0.5),
            hm.qlike(0.8, 0.7) - hm.qlike(0.8, 0.6)]  # fmt: skip
    assert got["gap"] == pytest.approx(statistics.fmean(loss))
    proxy, f = np.array([0.5, 0.4, 0.8]), np.array([0.5, 0.3, 0.7])
    assert got["hourly"]["mse"] == pytest.approx(float(((proxy - f) ** 2).mean()))


def test_variance_ratios_find_the_noise_of_hourly_reversals():
    n = 24 * 400
    times = _hours(n, datetime(2016, 1, 1, 0, tzinfo=UTC))
    rng = np.random.default_rng(3)
    true = 100 * np.cumprod(1 + rng.normal(0, 0.004, n))
    bounce = true * (1 + 0.004 * np.where(np.arange(n) % 2, 1, -1))  # a bid-ask bounce
    rows = hm.variance_ratios(times, list(bounce))
    assert [r["year"] for r in rows] == ["2016", "2017"]
    assert all(r["ratio"] < 0.8 for r in rows)
    clean = hm.variance_ratios(times, list(true))
    assert all(0.8 < r["ratio"] < 1.2 for r in clean)
    assert clean[0]["ratio"] == pytest.approx(clean[0]["daily_vol"] / clean[0]["hourly_vol"])


def test_variance_ratios_skip_a_year_with_too_few_days_and_missing_bars():
    times = _hours(24 * 40, datetime(2016, 12, 20, 0, tzinfo=UTC))
    closes: list[float | None] = list(_closes(24 * 40))
    closes[5] = None
    rows = hm.variance_ratios(times, closes)
    assert [r["year"] for r in rows] == []  # 12 days in 2016 and 29 in 2017


def test_week_rows_read_the_window_before_each_iso_week():
    times = _hours(24 * 21, datetime(2016, 1, 4, 0, tzinfo=UTC))  # a Monday
    book = [0.001 * ((i * 7) % 5 - 2) for i in range(len(times))]
    exposure = [0.5 + i / 10_000 for i in range(len(times))]
    rows = hm.week_rows(times, book, exposure, hours=24)
    assert [r["week"] for r in rows] == ["2016-01-11", "2016-01-18"]
    a = times.index("2016-01-11T00:00:00+00:00")
    assert rows[0]["prior_vol"] == pytest.approx(
        statistics.stdev(book[a - 24 : a]) * math.sqrt(8760)
    )
    assert rows[0]["next_return"] == pytest.approx(math.prod(1 + r for r in book[a : a + 168]) - 1)
    assert rows[0]["exposure"] == exposure[a]
    ranks = hm.week_ranks(rows)
    assert set(ranks) == {"rank_prior_next_vol", "rank_prior_next_return"}


def test_by_year_compounds_each_year_and_gives_its_volatility():
    days = ["2016-12-30", "2016-12-31", "2017-01-01"]
    got = hm.by_year(days, {"a": [0.1, -0.1, 0.05]})
    assert [r["year"] for r in got] == ["2016", "2017"]
    assert got[0]["a"]["return"] == pytest.approx(1.1 * 0.9 - 1)
    assert got[0]["a"]["volatility"] == pytest.approx(
        statistics.stdev([0.1, -0.1]) * math.sqrt(365)
    )
    assert math.isnan(got[1]["a"]["volatility"])


def _unit():
    return units.load().strategies[he.UNIT]


def test_version_changes_only_what_it_is_given():
    unit = _unit()
    same = he.version(unit)
    assert same.parameters == unit.parameters and same.horizon == unit.horizon
    other = he.version(unit, window=24, horizon="daily", buffer=0.0, target=0.5)
    assert other.parameters["vol_window"] == 24 and other.horizon == "daily"
    assert other.parameters["buffer"] == 0.0 and other.parameters["target_vol"] == 0.5
    book = he.version(unit, book=True)
    assert "target_volatility" not in book.rule["sizing"]
    assert "target_volatility" in unit.rule["sizing"]


def test_specs_cover_the_grid_once_without_the_registered_cell():
    unit = _unit()
    got = he.specs(unit)
    names = [name for name, _, _ in got]
    assert len(names) == len(set(names))
    assert "grid-hourly-168-net" not in names
    assert "grid-quarterly-2160-net" in names and "grid-quarterly-2160-gross" in names
    assert len([n for n in names if n.startswith("grid-")]) == 2 * (
        len(he.HORIZONS) * len(he.WINDOWS) - 1)  # fmt: skip
    assert [n for n in names if n.startswith("buffer-")] == [
        "buffer-0.0",
        "buffer-0.1",
        "buffer-0.5",
    ]
    old = dict((n, k) for n, k, _ in got)["before-2401"]["target"]
    assert old == pytest.approx(0.40 * math.sqrt(8760 / 1764))
    assert dict((n, g) for n, _, g in got)["rule-gross"] is True


def test_grid_line_measures_the_run_on_the_shared_days_only():
    times = _hours(24 * 10, datetime(2016, 1, 1, 1, tzinfo=UTC))
    rs = [float(x) for x in np.random.default_rng(4).normal(0.0001, 0.003, len(times))]
    run = _run(times, rs)
    run = Run(**{**run.__dict__, "held": tuple({"A": 0.5 if t < "2016-01-05" else 0.9}
                                                for t in times)})  # fmt: skip
    days = ["2016-01-03", "2016-01-04", "2016-01-05", "2016-01-06"]
    got = he.grid_line("x", run, days, [0.0001] * 4)
    whole = dict(zip(*hm.to_days(times, rs), strict=True))
    want = he.cm.risk([whole[d] for d in days], [0.0001] * 4, dd_se=False)
    assert got["name"] == "x" and got["excess_sharpe"] == pytest.approx(want["excess_sharpe"])
    assert got["mean_gross"] == pytest.approx(0.7)  # two days at 0.5 and two at 0.9
    assert got["start"] == "2016-01-03" and got["end"] == "2016-01-06"


def _parent(days, returns):
    return {"series": [[f"{d}T00:00:00+00:00", r, 0.0] for d, r in zip(days, returns, strict=True)],
            "bills": [0.0001] * len(days)}  # fmt: skip


def _runs(times, n):
    rng = np.random.default_rng(5)
    names = ("rule-net", "rule-gross", "equal-net", "btc-hold", "before-2401",
             "grid-quarterly-2160-net", "book-gross")  # fmt: skip
    return {k: _run(times, list(rng.normal(0.0002, 0.005, n))) for k in names}


def test_daily_runs_keep_the_shared_whole_days():
    times = _hours(24 * 30, datetime(2016, 1, 1, 5, tzinfo=UTC))
    runs = _runs(times, len(times))
    pdays = [f"2015-12-{d:02d}" for d in range(28, 32)] + [f"2016-01-{d:02d}" for d in range(1, 41)
                                                           if d <= 31]  # fmt: skip
    days, daily, bills = he.daily_runs(runs, _parent(pdays, [0.01] * len(pdays)))
    assert days[0] == "2016-01-02" and days[-1] == "2016-01-30"  # not the part days
    assert daily["parent-net"] == [0.01] * len(days)
    whole = dict(zip(*hm.to_days(times, runs["rule-net"].returns), strict=True))
    assert daily["rule-net"] == [whole[d] for d in days]
    assert set(daily) == {"parent-net", "rule-net", "rule-gross", "equal-net", "btc-hold",
                          "before-2401", "quarterly-hourly-bars"}  # fmt: skip
    assert bills == [0.0001] * len(days)


def _daily(n=900, seed=7):
    rng = np.random.default_rng(seed)
    days = [(datetime(2016, 1, 2) + timedelta(days=i)).date().isoformat() for i in range(n)]
    names = ("rule-net", "rule-gross", "parent-net", "quarterly-hourly-bars", "equal-net",
             "btc-hold", "before-2401")  # fmt: skip
    daily = {k: list(rng.normal(0.003, 0.03, n)) for k in names}
    daily["rule-gross"] = [r + 0.0002 for r in daily["rule-net"]]
    return days, daily, [0.0001] * n


def test_compare_lines_measure_each_run_and_test_each_null():
    days, daily, bills = _daily()
    lines = he.compare_lines(days, daily, bills)
    assert {x["name"] for x in lines if x["experiment"] == "run"} == set(daily)
    gaps = [x for x in lines if x["experiment"] == "sharpe_gap"]
    assert [x["against"] for x in gaps] == list(he.NULLS)
    assert all(0 <= x["p_value"] <= 1 and x["se"] > 0 for x in gaps)
    assert len([x for x in lines if x["experiment"] == "spanning"]) == len(he.NULLS)


def test_split_lines_cut_at_2018_and_sum_the_quarterly_gaps():
    days, daily, bills = _daily()
    lines = he.split_lines(days, daily, bills)
    before, after = (x for x in lines if x["experiment"] == "split")
    assert before["days"] + after["days"] == len(days)
    assert before["days"] == sum(d <= he.SPLIT for d in days)
    gaps = next(x for x in lines if x["experiment"] == "gaps")
    assert gaps["total"] == pytest.approx(gaps["sides"]["before"] + gaps["sides"]["after"])
    ratio = math.prod(1 + r for r in daily["rule-net"]) / math.prod(
        1 + r for r in daily["parent-net"]
    )
    assert gaps["total"] == pytest.approx(math.log(ratio))
    years = next(x for x in lines if x["experiment"] == "years")
    assert [r["year"] for r in years["rows"]] == ["2016", "2017", "2018"]


def test_cost_line_compares_the_rule_before_and_after_costs():
    days, daily, bills = _daily()
    times = _hours(48)
    runs = {"rule-net": _run(times, [0.0] * 48)}
    got = he.cost_line(runs, days, daily, bills)
    assert got["days"] == len(days)
    ex = [[r - x for r, x in zip(daily[k], bills, strict=True)] for k in ("rule-gross", "rule-net")]
    assert got["sharpe_share"] == pytest.approx(he.cm.cost_share(*ex)["sharpe_share"])
    gross = he.cm.risk(daily["rule-gross"], bills, dd_se=False)
    assert got["gross_sharpe"] == pytest.approx(gross["excess_sharpe"])
    assert got["cost_a_year"] == pytest.approx(0.0002 * 365)


def test_week_lines_split_the_weeks_into_thirds():
    times = _hours(24 * 7 * 30, datetime(2017, 9, 4, 0, tzinfo=UTC))
    rng = np.random.default_rng(2)
    runs = {"book-gross": _run(times, list(rng.normal(0, 0.01, len(times)))),
            "rule-net": _run(times, [0.0] * len(times))}  # fmt: skip
    lines = he.week_lines(runs, 168)
    assert lines[0]["experiment"] == "weeks" and lines[0]["n"] == 29
    assert 0 < lines[0]["after_n"] < 29
    assert [x["tertile"] for x in lines[1:]] == [1, 2, 3]


def test_record_line_and_paper_trade_line_read_the_record_and_the_results():
    record = he.te.recorded(he.UNIT)
    got = he.record_line(record, 1e-8)
    assert got["verdict"] == record["verdict"] and got["replication_error"] == 1e-8
    assert got["periods"] == record["periods"]
    lines = [{"experiment": "run", "name": "rule-net", "excess_sharpe": 0.8, "periods": 3650},
             {"experiment": "split", "window": "after", "rule-net": {"excess_sharpe": 0.5}},
             {"experiment": "sharpe_gap", "against": "parent-net", "gap": -0.3,
              "se": 0.15}]  # fmt: skip
    trade = he.paper_trade_line(lines)
    assert trade["years"] == pytest.approx(he.cm.paper_trade_years(0.8))
    assert trade["years_after"] == pytest.approx(he.cm.paper_trade_years(0.5))
    assert trade["years_gap"] == pytest.approx(
        he.cm.paper_trade_years(0.3 / (0.15 * math.sqrt(10)))
    )


def test_week_rows_skip_a_week_of_one_hour():
    times = _hours(24 * 7 * 2 + 1, datetime(2016, 1, 4, 0, tzinfo=UTC))  # ends on a Monday's 00:00
    book = [0.001 * ((i * 3) % 7 - 3) for i in range(len(times))]
    rows = hm.week_rows(times, book, [1.0] * len(times), hours=24)
    assert times[-1] == "2016-01-18T00:00:00+00:00"
    assert [r["week"] for r in rows] == ["2016-01-11"]  # the week of 2016-01-18 has one hour
