"""#1987's model: GDELT counts, abnormal counts, HAR features, the walk-forward and scoring."""

import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gdelt_volume_model as gm  # noqa: E402


def test_windows_run_from_each_close_to_the_next_in_new_york_time():
    days = [date(2024, 3, 8), date(2024, 3, 11), date(2024, 3, 12)]  # a weekend, then DST
    spans = gm.windows(days)
    assert len(spans) == 2
    assert spans[0][0].astimezone(UTC) == datetime(2024, 3, 8, 21, tzinfo=UTC)
    assert spans[0][1].astimezone(UTC) == datetime(2024, 3, 11, 20, tzinfo=UTC)
    assert spans[1][1] - spans[1][0] == timedelta(hours=24)
    assert gm.windows(days[:1]) == []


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
