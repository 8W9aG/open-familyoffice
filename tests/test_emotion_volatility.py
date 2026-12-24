"""#2266's model and study: emotion scores in news windows, their jumps, and the 16 trials."""

import json
import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import emotion_volatility_model as em  # noqa: E402
import emotion_volatility_study as evs  # noqa: E402
import gdelt_volume_study as gvs  # noqa: E402

from open_familyoffice.data.macro.emotions import EMOTIONS, jump  # noqa: E402

T0 = datetime(2024, 1, 1, tzinfo=UTC)


def test_read_batches_keeps_the_last_record_of_a_time_and_fills_missing_fields(tmp_path):
    path = tmp_path / "X@hourly.jsonl"
    rows = [
        {"time": "2024-01-01T00:15:00+00:00", "values": {"mentions": 2.0, "words": 100.0}},
        {"time": "2024-01-01T00:00:00+00:00", "values": {"mentions": 1.0, "wna joy": 3.0}},
        {"time": "2024-01-01T00:15:00+00:00", "values": {"mentions": 5.0, "words": 50.0}},
    ]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    times, columns = em.read_batches(path)
    assert times == [T0.timestamp(), (T0 + timedelta(minutes=15)).timestamp()]
    assert columns["mentions"] == [1.0, 5.0]
    assert columns["words"] == [0.0, 50.0]
    assert columns["wna joy"] == [3.0, 0.0]
    assert set(columns) == set(em.FIELDS)


def test_fields_hold_every_dimension_that_an_emotion_reads():
    assert {d for dims in EMOTIONS.values() for d in dims} == set(em.DIMENSIONS)
    assert em.FIELDS[:2] == ("mentions", "words")


def test_window_sums_take_a_batch_at_the_end_but_not_at_the_start():
    times = [(T0 + timedelta(minutes=15 * k)).timestamp() for k in range(4)]
    columns = {"words": [1.0, 2.0, 4.0, 8.0], "mentions": [1.0, 1.0, 1.0, 1.0]}
    windows = [
        (T0, T0 + timedelta(minutes=30)),
        (T0 + timedelta(minutes=30), T0 + timedelta(hours=2)),
    ]
    sums = em.window_sums(windows, times, columns)
    assert sums == [{"words": 6.0, "mentions": 2.0}, {"words": 8.0, "mentions": 1.0}]
    assert em.window_sums([], times, columns) == []


def test_window_scores_are_words_per_thousand_and_none_without_words_or_a_count():
    sums = [
        {"words": 500.0, "wna negative-fear": 1.0, "wna panic": 2.0, "liwc anxiety": 2.0},
        {"words": 0.0, "wna negative-fear": 0.0, "wna panic": 0.0, "liwc anxiety": 0.0},
        {"words": 500.0, "wna negative-fear": 1.0, "wna panic": 0.0, "liwc anxiety": 0.0},
    ]
    assert em.window_scores(sums, "fear", [1.0, 1.0, None]) == [10.0, None, None]


def test_emotion_jumps_measure_each_score_against_the_scored_windows_before_it():
    scores = [1.0, None, 3.0, 2.0, None, 5.0]
    out = em.emotion_jumps(scores, window=3)
    assert out[:5] == [0.0] * 5  # no score, or fewer than 3 scored windows before it
    assert out[5] == pytest.approx(jump([1.0, 3.0, 2.0], 5.0))
    assert out[5] == pytest.approx(3.0)


def test_emotion_jumps_read_only_the_last_window_of_scores_and_zero_a_flat_past():
    assert em.emotion_jumps([9.0, 1.0, 2.0, 3.0], window=2)[3] == pytest.approx(
        jump([1.0, 2.0], 3.0)
    )
    assert em.emotion_jumps([2.0, 2.0, 2.0, 7.0], window=3) == [0.0] * 4


def test_combine_adds_each_field_window_by_window():
    a = [{"words": 1.0, "x": 2.0}, {"words": 3.0, "x": 0.0}]
    b = [{"words": 10.0, "x": 1.0}, {"words": 0.0, "x": 4.0}]
    assert em.combine([a, b]) == [{"words": 11.0, "x": 3.0}, {"words": 3.0, "x": 4.0}]


def test_count_in_base_moves_the_first_added_column_into_the_baseline():
    base, extra = np.array([[1.0, 2.0, 3.0]]), np.array([[4.0, 5.0]])
    b, e = em.count_in_base(base, extra)
    assert b.tolist() == [[1.0, 2.0, 3.0, 4.0]]
    assert e.tolist() == [[5.0]]


def test_trials_are_sixteen_one_per_emotion_and_window_then_two_on_the_market():
    assert len(evs.NAMES) == len(set(evs.NAMES)) == 2 * len(EMOTIONS) + 2
    assert evs.NAMES[0] == "anger-overnight-qlike"
    assert evs.NAMES[len(EMOTIONS)] == "anger-close-qlike"
    assert evs.NAMES[-2:] == [evs.SPY_TRIAL, evs.VIX_TRIAL]


def test_aligned_puts_each_window_at_the_row_that_reads_it():
    assert evs.aligned([1, 2], "overnight", None) == [1, 2, None]
    assert evs.aligned([1, 2], "close", 0.0) == [0.0, 1, 2]
    days = [date(2024, 3, 8), date(2024, 3, 11), date(2024, 3, 12)]
    night, close = evs.spans(days, "overnight"), evs.spans(days, "close")
    assert night[0][1].astimezone(UTC) == datetime(2024, 3, 11, 13, 30, tzinfo=UTC)
    assert close[0][1].astimezone(UTC) == datetime(2024, 3, 11, 20, tzinfo=UTC)


def _ticker(name, n, rng, *, scale=1.0):
    """A synthetic ticker whose variance follows its own past and its emotion."""
    variance = [float(math.exp(rng.normal(-8, 0.5))) * scale for _ in range(n)]
    abnormal = [float(rng.normal()) for _ in range(n)]
    count = [5.0] * n
    return gvs.Ticker(name, count, abnormal, [5.0] * n, variance, [10.0] * n)


def test_score_all_runs_every_trial_and_holm_across_all_sixteen():
    rng = np.random.default_rng(0)
    n = 120
    days = [date(2024, 1, 1) + timedelta(days=k) for k in range(n)]
    tickers = [_ticker(f"T{k}", n, rng) for k in range(4)]
    jumps = {e: {t.id: [float(x) for x in rng.normal(size=n)] for t in tickers} for e in EMOTIONS}
    stocks = {w: (tickers, jumps) for w in evs.WINDOWS}
    spy = _ticker("SPY", n, rng)
    vix = [float(20 + rng.normal()) for _ in range(n)]
    vix[50] = None  # a day FRED lacks
    fear = [float(x) for x in rng.normal(size=n)]
    spy_panel, vix_panel = evs.market_panels(spy, vix, fear)
    assert spy_panel.base.shape[1] == 4 and spy_panel.extra.shape[1] == 1
    assert vix_panel.base.shape[1] == 3 and vix_panel.extra.shape[1] == 1
    assert len(vix_panel.days) < len(spy_panel.days)
    records = evs.score_all(stocks, (spy_panel, vix_panel), days, 60)
    tests = [r for r in records if r["kind"] == "test"]
    assert [r["trial"] for r in tests] == evs.NAMES
    assert tests[0]["tickers"] == 4 and tests[-1]["tickers"] == 1
    market = [r for r in records if r["kind"] == "exploratory" and r["trial"] == evs.VIX_TRIAL]
    assert "terciles" not in market[0]
    fits = [r for r in records if r["kind"] == "fits" and r["trial"] == evs.NAMES[0]]
    assert fits[0]["names"] == ["intercept", "day", "week", "month", "count", "anger jump"]
    verdict = records[-1]
    assert verdict["kind"] == "verdict" and set(verdict["holm"]) == set(evs.NAMES)
    assert verdict["passed"] == sorted(k for k, v in verdict["holm"].items() if v)


def test_stock_panel_drops_a_row_with_no_count_and_keeps_its_jump_beside_the_count():
    rng = np.random.default_rng(1)
    n = 40
    t = _ticker("A", n, rng)
    t.abnormal[30] = None
    p = evs.stock_panel([t], {"A": [float(k) for k in range(n)]})
    assert 30 not in p.days
    assert p.base.shape[1] == 4
    row = p.days.index(31)
    assert p.extra[row, 0] == 31.0
    assert p.base[row, 3] == t.abnormal[31]


def test_market_count_sums_the_tickers_and_keeps_a_missing_window_missing():
    assert evs.market_count([[1.0, None, 2.0], [3.0, None, 0.0]]) == [4.0, None, 2.0]


def test_ticker_windows_give_each_window_its_aligned_counts_and_jumps(tmp_path):
    days = [date(2024, 1, 2) + timedelta(days=k) for k in range(3)]  # Tue to Thu
    start = datetime(2024, 1, 2, 21, tzinfo=UTC)  # 16:00 in New York
    times = [start + timedelta(minutes=15 * k) for k in range(1, 4 * 48)]
    rows = [{"time": t.isoformat(), "values": {"mentions": 1.0, "words": 100.0,
                                                "wna panic": 1.0}} for t in times]  # fmt: skip
    path = tmp_path / "X@hourly.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    served = [t.timestamp() for t in times]
    prices = ([1e-4] * 3, [10.0] * 3)
    out = evs.ticker_windows("X", path, days, served, prices)
    assert set(out) == set(evs.WINDOWS)
    night, jumps, sums, raw = out["overnight"]
    assert night.count[-1] is None and night.count[0] == pytest.approx(96.0)
    assert sums[0]["wna panic"] == 70.0  # 16:00 to 09:30 is 70 batches
    assert jumps["fear"] == [0.0, 0.0, 0.0]  # fewer than 60 scored windows before each
    assert len(raw) == 2
    close = out["close"][0]
    assert close.count[0] is None and close.variance == prices[0]
