"""Tests of the measures and the study of the paper on the CDX index's lead (#4598)."""

# Reads data: papers/cdx-lead-credit-funds

from __future__ import annotations

import io
import json
import math
import sys
import zipfile
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cdx_lead_figures as figures  # noqa: E402
import cdx_lead_measures as cm  # noqa: E402
import cdx_lead_study as study  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "papers" / "cdx-lead-credit-funds" / "results.jsonl"


def _walk(seed: int, sessions: int = 80) -> np.ndarray:
    steps = np.random.default_rng(seed).normal(0, 1e-4, (sessions, cm.MINUTES + 1))
    return 100 * np.exp(np.cumsum(steps, axis=1))


def _later(prices: np.ndarray, minutes: int) -> np.ndarray:
    out = np.roll(prices, minutes, axis=1)
    out[:, :minutes] = prices[:, :1]
    return out


def test_a_session_keeps_the_last_price_and_ends_with_its_last_bar():
    prices = cm.session({0: (10.0, 11.0), 2: (12.0, 13.0)})
    assert prices[:4].tolist() == [10.0, 11.0, 11.0, 13.0]
    assert np.isnan(prices[4:]).all()
    assert np.isnan(cm.session({})).all()


def test_the_index_price_is_the_median_of_the_last_trades_by_then():
    prices = cm.index_prices([-5.0, 1.0, 1.5, 3.0], [100.0, 104.0, 101.0, 90.0])
    assert np.isnan(prices[1])  # two trades only
    assert prices[2] == 101.0
    assert prices[3] == 101.0  # the median of 104, 101 and 90
    assert prices[61] == 101.0  # the oldest of the three is 60 minutes old
    assert np.isnan(prices[62])


def test_a_sampled_price_is_the_funds_at_the_indexs_last_trade():
    prices = np.arange(cm.MINUTES + 1, dtype=float)[None, :]
    last = np.full_like(prices, 7.8)
    last[0, :3] = [np.nan, -4.0, 0.5]
    out = cm.sampled(prices, last)[0]
    assert np.isnan(out[:2]).all()
    assert out[2] == 0.5
    assert out[3] == pytest.approx(7.8)


def test_the_early_share_is_zero_when_two_markets_move_at_once_and_high_when_one_is_late():
    prices = _walk(8)
    same = cm.early_share(prices, prices, prices, 5, 100, 1)
    assert same["share"] == same["control"] == pytest.approx(0.0, abs=0.05)
    assert same["low"] == same["high"] == 0.0
    late = cm.early_share(_later(prices, 2), prices, prices, 5, 100, 1)
    assert late["share"] == pytest.approx(2 / 3, abs=0.1)
    assert 0.5 < late["low"] < late["share"] - late["control"] < late["high"] < 0.9


def test_a_move_is_in_basis_points_and_stops_at_the_close():
    prices = np.full((1, cm.MINUTES + 1), 100.0)
    prices[0, 60] = 101.0
    assert cm.move(prices, 0, 60)[0] == pytest.approx(1e4 * math.log(1.01))
    assert np.isnan(cm.move(prices, 0, cm.MINUTES + 1)).all()


def test_hourly_columns_with_and_without_a_delay():
    lead, target, other = _walk(1, 3), _walk(2, 3), _walk(3, 3)
    late = cm.hourly(lead, target, 15, [other])
    assert late.shape == (3, len(cm.SLOTS), 6)
    assert late[:, 0, 0] == pytest.approx(cm.move(lead, 0, 60))
    assert late[:, 0, 1] == pytest.approx(cm.move(target, 75, 135))
    assert late[:, 0, 2] == pytest.approx(cm.move(target, 0, 60))
    assert late[:, 0, 3] == pytest.approx(cm.move(target, 60, 75))
    assert late[:, 0, 5] == pytest.approx(cm.move(other, 60, 75))
    assert cm.hourly(lead, target, 0).shape == (3, len(cm.SLOTS), 3)


def test_whole_drops_missing_rows_and_keeps_the_sessions():
    table = np.arange(12, dtype=float).reshape(2, 2, 3)
    table[0, 1, 2] = np.nan
    rows, groups = cm.whole(table)
    assert rows[:, 0].tolist() == [0.0, 6.0, 9.0]
    assert groups.tolist() == [0, 1, 1]


def _regression(rows: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    z = rows[:, 0] / rows[:, 0].std(ddof=1)
    x = np.column_stack([z, np.ones(len(rows)), rows[:, 2:]])
    beta = np.linalg.solve(x.T @ x, x.T @ rows[:, 1])
    return x, rows[:, 1] - x @ beta, beta


def test_clustered_errors_match_the_textbook_sandwich():
    rows = np.random.default_rng(5).normal(size=(60, 4))
    groups = np.repeat(np.arange(12), 5)
    x, e, beta = _regression(rows)
    bread = np.linalg.inv(x.T @ x)
    scores = np.array([x[groups == g].T @ e[groups == g] for g in range(12)])
    cover = bread @ scores.T @ scores @ bread * 12 / 11 * 59 / 56
    found = cm.clustered(rows, groups)
    assert (found.slope, found.error) == pytest.approx((beta[0], math.sqrt(cover[0, 0])))
    assert (found.freedom, found.count) == (11, 60)


def test_newey_west_errors_match_the_textbook_sandwich():
    rows = np.random.default_rng(6).normal(size=(50, 3))
    x, e, beta = _regression(rows)
    u = x * e[:, None]
    middle = u.T @ u
    for lag in (1, 2):
        cross = u[lag:].T @ u[:-lag]
        middle += (1 - lag / 3) * (cross + cross.T)
    bread = np.linalg.inv(x.T @ x)
    cover = bread @ middle @ bread * 50 / 47
    found = cm.newey_west(rows, lags=2)
    assert (found.slope, found.error) == pytest.approx((beta[0], math.sqrt(cover[0, 0])))


def test_a_fit_line_and_the_choice_of_errors():
    fit = cm.Fit(2.0, 1.0, 1000, 1001)
    line = fit.line()
    assert line["t"] == 2.0
    assert line["p"] == pytest.approx(0.0458, abs=1e-3)
    assert (line["low"], line["high"]) == pytest.approx((0.038, 3.962), abs=1e-3)
    table = np.random.default_rng(7).normal(size=(40, 1, 3))
    assert cm.fit(table) == cm.newey_west(table[:, 0])
    wide = np.random.default_rng(7).normal(size=(40, 2, 3))
    assert cm.fit(wide) == cm.clustered(*cm.whole(wide))


def test_a_lead_is_found_in_the_right_direction():
    lead = _walk(11)
    follower = _later(lead, 30)
    assert cm.fit(cm.hourly(lead, follower, 0)).t > 5
    assert abs(cm.fit(cm.hourly(lead, _walk(12), 0)).t) < 3
    curve = {r["lag"]: r["r"] for r in cm.lag_curve(lead, follower, 5, 60)}
    assert max(curve, key=curve.__getitem__) == 30
    assert curve[30] == pytest.approx(1.0, abs=0.05)
    assert list(curve) == list(range(-60, 61, 5))


def test_the_sign_rule_pays_the_cost_and_skips_a_zero_signal():
    table = np.array([[[1.0, 3.0]], [[-1.0, -1.0]], [[0.0, 50.0]], [[2.0, -2.0]]])
    out = cm.sign_rule(table, 0.5)
    assert out["gross"] == pytest.approx(2 / 3)
    assert out["net"] == pytest.approx(2 / 3 - 0.5)
    error = math.sqrt((7 / 3) ** 2 + (1 / 3) ** 2 + (8 / 3) ** 2) / 3
    assert out["t"] == pytest.approx(2 / 3 / error)
    assert (out["low"], out["high"]) == pytest.approx((2 / 3 - 1.96 * error, 2 / 3 + 1.96 * error),
                                                      abs=1e-3)  # fmt: skip
    assert (out["trades"], out["won"]) == (3, pytest.approx(2 / 3))
    assert out["even"] == pytest.approx(0.5 / (4 / 3 / np.std([1, -1, 0, 2], ddof=1)))


def test_shuffled_outcomes_give_the_tests_size_and_power():
    table = cm.hourly(_walk(21), _walk(22), 15)
    slopes, errors = cm.shuffled(table, 200, 1)
    assert np.array_equal(slopes, cm.shuffled(table, 200, 1)[0])
    assert cm.power(slopes, errors, 0.0, 0.05, 79) < 0.12
    least = cm.smallest(slopes, errors, 0.05, 79)
    assert cm.power(slopes, errors, least, 0.05, 79) >= cm.POWER
    assert cm.power(slopes, errors, 0.9 * least, 0.05, 79) < cm.POWER


def test_own_power_agrees_with_its_smallest_slope():
    fit = cm.Fit(0.0, 0.5, 10_000, 10_001)
    assert cm.own_power(fit, 0.0, 0.05) == pytest.approx(0.05, abs=1e-3)
    assert cm.own_smallest(fit, 0.05) == pytest.approx(0.5 * (1.960 + 0.8416), abs=1e-3)
    assert cm.own_power(fit, cm.own_smallest(fit, 0.05), 0.05) == pytest.approx(0.8, abs=1e-3)


def test_fund_days_keep_the_regular_session():
    row = {"1. open": "10", "4. close": "11"}
    days = study.fund_days([{"2025-01-03 09:30:00": row, "2025-01-03 16:00:00": row},
                            {"2025-01-02 09:29:00": row}])  # fmt: skip
    assert list(days) == ["2025-01-03"]
    assert days["2025-01-03"][:2].tolist() == [10.0, 11.0]
    assert np.isnan(days["2025-01-03"][2])


def _price(start, end, paid="0"):
    return {"1. open": str(start), "4. close": str(end), "7. dividend amount": paid}


def _bar(day, known, **values):
    return {"time": f"{day}T00:00:00+00:00", "values": {"known": known.timestamp(), **values}}


def test_daily_rows_read_the_next_session_and_leave_out_a_late_bar():
    days = {"2025-01-02": _price(99, 100), "2025-01-03": _price(100, 102, "1"),
            "2025-01-06": _price(103, 104), "2025-01-07": _price(104, 105)}  # fmt: skip
    early = datetime(2025, 1, 4, tzinfo=UTC)
    bars = [_bar("2025-01-02", early, change=1.0),  # no session before it
            _bar("2025-01-03", early, change=2.0),
            _bar("2025-01-04", early, change=2.0),  # no session
            _bar("2025-01-06", datetime(2025, 1, 7, 14, 31, tzinfo=UTC), change=1.0),  # late
            _bar("2025-01-06", early),  # a new version, with no change
            _bar("2025-01-07", early, change=1.0)]  # fmt: skip
    dates, rows, late = study.daily_rows(bars, days, days)
    assert (dates, late) == (["2025-01-03"], 1)
    logs = [math.log(104 / 103), math.log(103 / 100), math.log(103 / 102)]
    assert rows[0] == pytest.approx([-2.0, *(1e4 * x for x in (*logs, *logs[1:]))])


COLUMNS = ("Dissemination Identifier", "Original Dissemination Identifier", "Action type",
           "Event type", "Execution Timestamp", "Expiration Date", "Notional amount-Leg 1",
           "Notional currency-Leg 1", "Spread-Leg 1", "Spread notation-Leg 1",
           "Post-priced swap indicator", "Index factor", "Package indicator", "UPI FISN",
           "UPI Underlier Name")  # fmt: skip


def _file(folder, rows):
    lines = [",".join(COLUMNS)]
    for i, (clock, price, factor) in enumerate(rows):
        lines.append(f"{i},,NEWT,TRAD,2025-01-03T{clock}Z,2029-12-20,1000000,USD,{price},1,"
                     f"false,{factor},FALSE,NA/CDS Corp Idx,CDX.NA.HY")  # fmt: skip
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("day.csv", "\n".join(lines))
    path = folder / "2025_01_03.zip"
    path.write_bytes(buffer.getvalue())
    return path


def test_an_index_day_keeps_one_version_and_counts_from_the_open(tmp_path):
    path = _file(tmp_path, [("14:20:00", 107.0, 1), ("14:31:30", 107.5, 1), ("15:00:00", 99, 0.99)])
    assert study.index_day(path) == ("2025-01-03", [-10.0, 1.5], [107.0, 107.5])
    assert study.index_day(_file(tmp_path, [])) == ("2025-01-03", [], [])


@pytest.fixture
def data():
    sessions = 60
    days = [date.fromordinal(date(2025, 3, 25).toordinal() + i).isoformat() for i in range(30)]
    days += [date.fromordinal(date(2025, 11, 1).toordinal() + i).isoformat() for i in range(30)]
    generator = np.random.default_rng(3)
    daily = {f: generator.normal(size=(sessions, 1, 4)) for f in study.FUNDS}
    daily |= {f"{f} with SPY": generator.normal(size=(sessions, 1, 6)) for f in ("HYG", "JNK")}
    index = _walk(31, sessions)
    last = np.tile(np.arange(cm.MINUTES + 1, dtype=float), (sessions, 1))
    return study.Data(days, index, index, last,
                      {f: _walk(40 + i, sessions) for i, f in enumerate(study.FUNDS)},
                      daily, days, 2)  # fmt: skip


def test_the_study_lines_cover_each_test_and_each_diagnostic(data, monkeypatch):
    monkeypatch.setattr(study, "DRAWS", 20)
    lines = study.main_lines(data)
    main, power = lines[::2], lines[1::2]
    assert [(x["horizon"], x["fund"]) for x in main] == [
        (h, f) for h in ("hour", "day") for f in study.FUNDS]  # fmt: skip
    assert all(x["holm"] >= x["p"] for x in main)
    assert all(p["even"] == m["rule"]["even"] for p, m in zip(power, main, strict=True))
    assert all(p["curve"][10][2] == pytest.approx(0.8, abs=0.01) for p in power)
    runs = study.diagnostic_lines(data)
    hyg = [x for x in runs if x["fund"] == "HYG"]
    assert [x["delay"] for x in hyg if x["run"] == "delay"] == list(study.DELAYS)
    counts = {(x["run"], x["horizon"]): x["count"] for x in hyg}
    assert counts["first half", "day"] == counts["second half", "day"] == 30
    assert counts["without April 2025", "day"] == 37
    assert not [x for x in runs if x["fund"] == "SPY" and x["run"] in ("with SPY", "SPY leads")]


def test_the_control_curve_is_one_at_lag_zero_when_the_index_trades_each_minute(data):
    lines = study.curve_lines(data)
    assert len(lines) == 18
    control = next(x for x in lines if x.get("lead") == "control")
    assert [x["fund"] for x in lines if x["experiment"] == "early"] == [
        f for f in study.FUNDS for _ in range(2)]  # fmt: skip
    lines = [x for x in lines if x["experiment"] == "lags"]
    assert next(r["r"] for r in control["rows"] if r["lag"] == 0) == pytest.approx(1.0)
    calm = next(x for x in lines if x["sample"] != "all")
    assert calm["rows"][12]["count"] < lines[0]["rows"][12]["count"]


def test_the_sample_line(data):
    line = study.sample_line(data)
    assert (line["sessions"], line["daily"], line["late"], line["age"]) == (60, 60, 2, 0.0)
    assert line["priced"] == 1.0
    assert line["bound"] == pytest.approx(2.638, abs=1e-3)


def test_the_figures_draw_each_fund():
    lines = [json.loads(x) for x in RESULTS.read_text(encoding="utf-8").splitlines()]
    for draw in figures.FIGURES.values():
        assert "HYG" in draw(lines)
