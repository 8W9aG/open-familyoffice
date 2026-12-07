"""#1987's model: GDELT counts, abnormal counts, HAR features, the walk-forward and scoring."""

import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gdelt_overnight_study as gos  # noqa: E402
import gdelt_volume_model as gm  # noqa: E402
import gdelt_volume_study as gvs  # noqa: E402


def test_windows_run_from_each_close_to_the_next_in_new_york_time():
    days = [date(2024, 3, 8), date(2024, 3, 11), date(2024, 3, 12)]  # a weekend, then DST
    spans = gm.windows(days)
    assert len(spans) == 2
    assert spans[0][0].astimezone(UTC) == datetime(2024, 3, 8, 21, tzinfo=UTC)
    assert spans[0][1].astimezone(UTC) == datetime(2024, 3, 11, 20, tzinfo=UTC)
    assert spans[1][1] - spans[1][0] == timedelta(hours=24)
    assert gm.windows(days[:1]) == []


def test_overnight_windows_run_from_close_of_t_to_open_of_next_day_in_new_york_time():
    days = [date(2024, 3, 8), date(2024, 3, 11), date(2024, 3, 12)]  # weekend + spring DST
    spans = gm.overnight_windows(days)
    assert len(spans) == 2
    # Fri 16:00 EST (21:00 UTC) -> Mon 09:30 EDT (13:30 UTC): 64.5h across DST spring-forward
    assert spans[0][0].astimezone(UTC) == datetime(2024, 3, 8, 21, 0, tzinfo=UTC)
    assert spans[0][1].astimezone(UTC) == datetime(2024, 3, 11, 13, 30, tzinfo=UTC)
    # Mon 16:00 EDT (20:00 UTC) -> Tue 09:30 EDT (13:30 UTC): 17.5h = 70 batches
    assert spans[1][0].astimezone(UTC) == datetime(2024, 3, 11, 20, 0, tzinfo=UTC)
    assert spans[1][1].astimezone(UTC) == datetime(2024, 3, 12, 13, 30, tzinfo=UTC)
    assert spans[1][1] - spans[1][0] == timedelta(hours=17, minutes=30)
    assert gm.overnight_windows(days[:1]) == []
    assert gm.overnight_windows([]) == []


def test_overnight_counts_scale_to_per_day_and_drop_thin_overnight_windows():
    days = [date(2024, 1, 2), date(2024, 1, 3)]
    start, end = gm.overnight_windows(days)[0]
    every = [(start + gm.BATCH * k).timestamp() for k in range(1, 71)]  # all 70 overnight batches
    mentions = [(start.timestamp(), 99.0), (every[0], 7.0), (end.timestamp(), 7.0),
                (end.timestamp() + 900, 50.0)]  # fmt: skip
    # Start boundary (16:00) is excluded, end boundary (09:30) is included; 14 over 70 -> 19.2/day.
    assert gm.daily_counts([(start, end)], every, mentions) == [pytest.approx(14 * 96 / 70)]
    # 63 of 70 batches is exactly 90%: passes; 62 of 70 is 88.6%: missing.
    assert gm.daily_counts([(start, end)], every[:63], mentions) == [pytest.approx(14 * 96 / 63)]
    assert gm.daily_counts([(start, end)], every[:62], mentions) == [None]


def _day_window():
    start = datetime(2024, 1, 2, 21, tzinfo=UTC)
    return start, start + timedelta(days=1)


def test_daily_counts_scale_by_served_batches_and_drop_thin_windows():
    start, end = _day_window()
    every = [(start + gm.BATCH * k).timestamp() for k in range(1, 97)]  # all 96 batches
    mentions = [(start.timestamp(), 50.0), (every[0], 2.0), (every[10], 3.0),
                (end.timestamp(), 1.0), (end.timestamp() + 900, 7.0)]  # fmt: skip
    # The bar at the window's start is out, the bar at its end is in.
    assert gm.daily_counts([(start, end)], every, mentions) == [6.0]
    half = every[::2]  # GDELT served 48 of 96 batches: under 90%, so no count
    assert gm.daily_counts([(start, end)], half, mentions) == [None]
    most = every[:87]  # 87 of 96 is 90.6%: the count is scaled up to 96 batches
    assert gm.daily_counts([(start, end)], most, mentions) == [pytest.approx(6 * 96 / 87)]
    assert gm.daily_counts([(start, end)], every[:86], mentions) == [None]  # 89.6%
    assert gm.daily_counts([(start, end)], every, []) == [0.0]


def test_trailing_mean_reads_only_earlier_days_with_a_value():
    values = [1.0, None, 3.0, 5.0, 7.0]
    assert gm.trailing_mean(values, window=3, least=2) == [None, None, None, 2.0, 4.0]
    assert gm.trailing_mean(values, window=2, least=1) == [None, 1.0, 1.0, 3.0, 4.0]


def test_abnormal_is_the_log_ratio_to_the_trailing_mean_above_the_floor():
    counts = [2.0] * gm.WINDOW + [8.0, None]
    out = gm.abnormal(counts)
    assert out[: gm.LEAST] == [None] * gm.LEAST
    assert out[gm.LEAST] == pytest.approx(0.0)
    assert out[gm.WINDOW] == pytest.approx(math.log(9 / 3))
    assert out[-1] is None
    thin = [0.5] * gm.WINDOW + [3.0]
    assert gm.abnormal(thin)[-1] is None
    assert gm.abnormal(thin, floor=0.5)[-1] == pytest.approx(math.log(4 / 1.5))


def test_parkinson_is_the_squared_log_range_over_four_ln_2():
    assert gm.parkinson(110.0, 100.0) == pytest.approx(math.log(1.1) ** 2 / (4 * math.log(2)))
    assert gm.parkinson(100.0, 100.0) is None
    assert gm.parkinson(100.0, 0.0) is None
    assert gm.parkinson(90.0, 100.0) is None


def test_har_gives_the_day_the_week_and_the_month_only_with_a_full_month():
    values = [float(i) for i in range(30)]
    out = gm.har(values)
    assert out[: gm.MONTH - 1] == [None] * (gm.MONTH - 1)
    assert out[gm.MONTH - 1] == (21.0, 19.0, 10.5)
    assert out[29] == (29.0, 27.0, 18.5)
    gap = [*values[:25], None, *values[26:]]
    assert gm.har(gap)[29] is None and gm.har(gap)[24] == out[24]


def test_walk_forward_fits_only_earlier_days_and_recovers_the_coefficients():
    rng = np.random.default_rng(1)
    days = np.repeat(np.arange(100), 5)
    x = rng.normal(size=(500, 2))
    y = 1.0 + 2.0 * x[:, 0] - 0.5 * x[:, 1]
    forecast, fits = gm.walk_forward(days, x, y, first=40, step=21)
    assert np.isnan(forecast[days < 40]).all() and not np.isnan(forecast[days >= 40]).any()
    assert [f.start for f in fits] == [40, 61, 82]
    assert [f.rows for f in fits] == [200, 305, 410]
    assert fits[0].coefficients == pytest.approx((1.0, 2.0, -0.5))
    assert fits[0].variance == pytest.approx(0.0, abs=1e-20)
    np.testing.assert_allclose(forecast[days >= 40], y[days >= 40])
    # A target that jumps from day 61 on is unseen by the fit of the block from 40.
    jump = y + 10.0 * (days >= 61)
    seen, _ = gm.walk_forward(days, x, jump, first=40, step=21)
    np.testing.assert_allclose(seen[(days >= 40) & (days < 61)], y[(days >= 40) & (days < 61)])
    with pytest.raises(ValueError, match="rows to fit"):
        gm.walk_forward(days, x, y, first=0)


def test_walk_forward_skips_a_block_with_no_rows():
    days = np.array([0, 1, 2, 3, 30, 31])
    x = np.arange(6.0).reshape(-1, 1)
    forecast, fits = gm.walk_forward(days, x, 2 * x[:, 0], first=3, step=5)
    assert [f.start for f in fits] == [3, 28]
    assert forecast[-1] == pytest.approx(10.0)


def test_qlike_is_zero_at_a_perfect_forecast_and_punishes_low_forecasts_more():
    rv = np.array([1.0, 1.0, 1.0])
    loss = gm.qlike(rv, np.array([1.0, 0.5, 2.0]))
    assert loss[0] == 0.0
    assert loss[1] == pytest.approx(2 - math.log(2) - 1)
    assert loss[1] > loss[2] > 0


def test_daily_means_average_the_tickers_of_each_day():
    days, means = gm.daily_means([3, 1, 3, 1, 2], np.array([1.0, 2.0, 3.0, 4.0, 5.0]))
    assert days == [1, 2, 3] and means == [3.0, 5.0, 2.0]


def test_one_sided_p_is_small_when_the_augmented_loss_is_lower():
    assert gm.one_sided(0.0) == pytest.approx(0.5)
    assert gm.one_sided(-1.6448536) == pytest.approx(0.05, abs=1e-6)
    assert gm.one_sided(1.6448536) == pytest.approx(0.95, abs=1e-6)


def test_holm_steps_down_and_stops_at_the_first_failure():
    assert gm.holm({"a": 0.01, "b": 0.02, "c": 0.04}) == {"a": True, "b": True, "c": True}
    assert gm.holm({"a": 0.01, "b": 0.03, "c": 0.04}) == {"a": True, "b": False, "c": False}
    assert gm.holm({"a": 0.02, "b": 0.001}) == {"a": True, "b": True}
    assert gm.holm({"a": 0.06, "b": 0.001}) == {"a": False, "b": True}
    assert gm.holm({"a": 0.2}) == {"a": False}


def test_terciles_rank_each_day_by_its_own_trailing_counts():
    days = [0, 0, 0, 1, 1, 1]
    trailing = np.array([5.0, 1.0, 3.0, 30.0, 10.0, 20.0])
    base = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    aug = base - 0.5
    out = gm.terciles(days, trailing, base, aug)
    assert out["low"] == {"rows": 2, "base": 3.5, "augmented": 3.0}  # rows 1 and 4
    assert out["middle"] == {"rows": 2, "base": 4.5, "augmented": 4.0}  # rows 2 and 5
    assert out["high"] == {"rows": 2, "base": 2.5, "augmented": 2.0}  # rows 0 and 3


def test_clark_west_adjusted_subtracts_forecast_noise_from_mse_difference():
    y = np.array([1.0, 2.0, 0.0])
    base = np.array([0.0, 1.0, 0.0])
    aug = np.array([0.5, 1.5, 0.5])
    # Row 0: (0.5)^2 - (1)^2 - (0.5)^2 = -1.0; Row 1: -1.0; Row 2: 0.25 - 0 - 0.25 = 0.0.
    np.testing.assert_allclose(gm.clark_west_adjusted(y, base, aug), [-1.0, -1.0, 0.0])


def test_score_overnight_adds_clark_west_only_when_mse_transform_is_given():
    rng = np.random.default_rng(7)
    n_days = 100
    days = [date(2024, 1, 1) + timedelta(days=i) for i in range(n_days + 1)]
    row_days = list(np.repeat(np.arange(n_days), 4))
    tickers = ["AAA", "BBB", "CCC", "DDD"] * n_days
    base = rng.normal(size=(len(row_days), 3))
    extra = rng.normal(size=(len(row_days), 1))
    target = 0.5 + 0.3 * base[:, 0] + 0.4 * extra[:, 0] + rng.normal(scale=0.3, size=len(row_days))
    p = gvs.Panel(row_days, tickers, base, extra, target, np.full(len(row_days), 5.0))
    qlike_recs = gos.score_overnight(
        "overnight-volatility-qlike",
        p,
        days,
        first=40,
        loss=gvs.variance_qlike,
        names=["overnight count"],
    )
    assert "cw_statistic" not in qlike_recs[0]
    mse_recs = gos.score_overnight(
        "overnight-volume-mse",
        p,
        days,
        first=40,
        loss=gvs.squared,
        names=["overnight count"],
        mse_transform=(lambda y: y, gos._identity_pred),
    )
    assert mse_recs[0]["cw_statistic"] > -mse_recs[0]["statistic"]
    assert 0.0 <= mse_recs[0]["cw_p_one_sided"] < 0.01
    var_mse_recs = gos.score_overnight(
        "overnight-volatility-mse",
        p,
        days,
        first=40,
        loss=gvs.variance_mse,
        names=["overnight count"],
        mse_transform=(np.exp, gos._variance_pred),
    )
    assert var_mse_recs[0]["cw_statistic"] > 0


def test_merge_results_preserves_original_records_and_replaces_overnight_records():
    existing = [
        {"kind": "sample", "last_day": "2026-12-03"},
        {"kind": "test", "trial": "volatility-qlike", "gain": 0.0011},
        {"kind": "overnight_sample", "last_day": "old"},
        {"kind": "test", "trial": "overnight-volatility-qlike", "gain": 0.0},
    ]
    fresh = [
        {"kind": "overnight_sample", "last_day": "2026-12-04"},
        {"kind": "test", "trial": "overnight-volatility-qlike", "gain": 0.005},
    ]
    merged = gos.merge_results(existing, fresh)
    assert merged == [existing[0], existing[1], fresh[0], fresh[1]]
    assert gos.merge_results([], fresh) == fresh


def test_overnight_helpers_summary_ticker_counts_and_score_all():
    days = [date(2024, 1, 1) + timedelta(days=i) for i in range(60)]
    summary = gos._summary(["AAA", "BBB", "CCC"], ["AAA", "BBB"], days[:3], [1.0, None])
    assert summary["kind"] == "overnight_sample"
    assert summary["absent"] == ["CCC"]
    assert summary["missing_windows"] == 1
    assert summary["missing_days"] == ["2024-01-03"]
    assert summary["window_hours"] == "16:00 NY to 09:30 NY"

    rng = np.random.default_rng(11)
    tickers = []
    for name in ("AAA", "BBB", "CCC", "DDD"):
        cnt: list[float | None] = [float(x) for x in rng.uniform(5.0, 20.0, size=59)] + [None]
        abn: list[float | None] = [float(x) for x in rng.normal(size=59)] + [None]
        trl: list[float | None] = [10.0] * 59 + [None]
        var: list[float | None] = [
            float(math.exp(-7.0 + 0.5 * (abn[i - 1] or 0.0) + rng.normal(scale=0.1)))
            for i in range(60)
        ]
        vol: list[float | None] = [
            float(15.0 + 0.4 * (abn[i - 1] or 0.0) + rng.normal(scale=0.1)) for i in range(60)
        ]
        tickers.append(gvs.Ticker(name, cnt, abn, trl, var, vol))
    empty_t = gvs.Ticker("ZZZ", [None] * 60, [None] * 60, [None] * 60, [None] * 60, [None] * 60)
    assert gos._overnight_added(tickers[0], 0) == (tickers[0].abnormal[0],)
    assert gos._overnight_added(empty_t, 0) is None
    counts_rec = gos._ticker_counts([tickers[0], empty_t])
    assert counts_rec["kind"] == "overnight_counts"
    assert counts_rec["tickers"][0]["mean"] > 0.0
    assert counts_rec["tickers"][1] == {"ticker": "ZZZ", "mean": 0.0}

    records = gos._score_all(tickers, days, first=35)
    tests = {r["trial"]: r for r in records if r["kind"] == "test"}
    assert set(tests) == set(gos.FORWARD)
    verdict = next(r for r in records if r["kind"] == "overnight_verdict")
    assert set(verdict["holm"]) == set(gos.FORWARD)
    assert "cw_statistic" in tests["overnight-volatility-mse"]
    assert "cw_statistic" in tests["overnight-volume-mse"]
    assert "cw_statistic" not in tests["overnight-volatility-qlike"]
