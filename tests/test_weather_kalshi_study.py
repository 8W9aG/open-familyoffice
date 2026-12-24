"""Tests of the study behind the paper on GFS forecasts and Kalshi's daily highs (#3119)."""

from __future__ import annotations

import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import weather_kalshi_measures as wm  # noqa: E402
import weather_kalshi_results as wr  # noqa: E402
import weather_kalshi_study as study  # noqa: E402

from open_familyoffice.costs.costs import VENUES  # noqa: E402


def test_bucket_reads_each_strike_kind() -> None:
    """Greater pays above its floor, less below its cap, between at both ends."""
    assert wm.bucket({"strike_type": "greater", "floor_strike": 71}) == (72, wm.UNBOUNDED)
    assert wm.bucket({"strike_type": "less", "cap_strike": 64}) == (-wm.UNBOUNDED, 63)
    assert wm.bucket({"strike_type": "between", "floor_strike": 70, "cap_strike": 71}) == (70, 71)
    assert wm.bucket({"strike_type": "custom"}) is None
    assert wm.bucket({"strike_type": None, "yes_sub_title": "91° or higher"}) == (91, wm.UNBOUNDED)
    assert wm.bucket({"yes_sub_title": None}) is None


def test_titled_reads_each_subtitle_form() -> None:
    """The 2021 and 2022 subtitles give the same ranges as the strike fields."""
    assert wm.titled("91° or higher") == (91, wm.UNBOUNDED)
    assert wm.titled("90.5° or above") == (91, wm.UNBOUNDED)
    assert wm.titled("64.5° or lower") == (-wm.UNBOUNDED, 64)
    assert wm.titled("63° or below") == (-wm.UNBOUNDED, 63)
    assert wm.titled("86° to 87°") == (86, 87)
    assert wm.titled("86 to 87º") == (86, 87)
    assert wm.titled("90°") == (90, 90)
    assert wm.titled("<64°") == (-wm.UNBOUNDED, 63)
    assert wm.titled(">90°") == (91, wm.UNBOUNDED)
    assert wm.titled("90.5°") is None
    assert wm.titled("hot") is None
    assert wm.titled("1, 2, 3") is None
    assert wm.pays((70, 71), 71) and wm.pays((70, 71), 70)
    assert not wm.pays((70, 71), 72) and not wm.pays((70, 71), 69)


def test_climate_day_is_local_standard_time() -> None:
    """Noon in Chicago's standard time is 18:00 UTC in summer as in winter."""
    assert wm.at_local(date(2024, 7, 1), 12, -6) == datetime(2024, 7, 1, 18, tzinfo=UTC)


def test_daily_highs_keep_only_whole_days() -> None:
    """A day with 24 hours gives its maximum; a day with a gap gives nothing."""
    hours = [f"2024-01-01T{h:02d}:00" for h in range(5, 24)]
    hours += [f"2024-01-02T{h:02d}:00" for h in range(0, 5)]
    values: list[float | None] = [float(k) for k in range(24)]
    assert wm.daily_highs(hours, values, -5) == {date(2024, 1, 1): 23.0}
    values[3] = None
    assert wm.daily_highs(hours, values, -5) == {}


def test_error_model_reads_only_the_past_window() -> None:
    """The model needs FEWEST errors, ends LAG days before, and spans WINDOW days."""
    day = date(2024, 6, 1)
    errors = {day - timedelta(k): float(k % 3) for k in range(wm.LAG, wm.LAG + wm.FEWEST)}
    model = wm.error_model(errors, day)
    assert model is not None
    assert model[0] == pytest.approx(np.mean(list(errors.values())))
    assert wm.error_model({**errors, day - timedelta(1): 1e6}, day) == model
    assert wm.error_model(dict(list(errors.items())[1:]), day) is None
    old = {day - timedelta(wm.LAG + wm.WINDOW + k): 1.0 for k in range(wm.FEWEST)}
    assert wm.error_model(old, day) is None
    edge = {day - timedelta(wm.LAG + wm.WINDOW - 1): 50.0, **errors}
    assert wm.error_model(edge, day)[0] > model[0]


def test_chance_sums_to_one_over_a_partition() -> None:
    """The chances of ranges that cover every high sum to one."""
    model = (1.0, 2.5)
    spans = [(-wm.UNBOUNDED, 63), (64, 65), (66, 67), (68, wm.UNBOUNDED)]
    total = sum(wm.chance(s, 65.0, model) for s in spans)
    assert total == pytest.approx(1.0)
    assert wm.chance((66, 67), 65.0, model) > wm.chance((64, 65), 65.0, model)


def test_quote_at_takes_the_latest_recent_candle() -> None:
    """The last candle at or before the time counts, unless it is older than STALE."""
    hours = {100: (0.1, 0.2), 200: (0.3, 0.4), 400: (0.5, 0.6)}
    assert wm.quote_at(hours, 300, 1000) == (0.3, 0.4)
    assert wm.quote_at(hours, 400, 1000) == (0.5, 0.6)
    assert wm.quote_at(hours, 300, 99) == (None, None)
    assert wm.quote_at(hours, 300, 100) == (0.3, 0.4)
    assert wm.quote_at({}, 300) == (None, None)


def test_candles_read_both_field_names() -> None:
    """Old and new candles give the same bid and ask."""
    old = {"end_period_ts": 7, "yes_bid": {"close": "0.1"}, "yes_ask": {"close": "0.2"}}
    new = {"end_period_ts": 8, "yes_bid": {"close_dollars": "0.3"}, "yes_ask": {}}
    assert study._candles([old, new]) == {"7": [0.1, 0.2], "8": [0.3, None]}
    end = datetime(2026, 10, 1, tzinfo=UTC)
    assert study._closed({"close_time": "2026-10-01T00:00:00Z"}) == end


def test_quotes_and_scores() -> None:
    """A quote is two-sided only inside (0, 1); scores match their definitions."""
    assert wm.mid(0.2, 0.3) == pytest.approx(0.25)
    assert wm.two_sided(0.2, 0.3)
    assert not wm.two_sided(0.0, 0.3) and not wm.two_sided(0.2, 1.0)
    assert not wm.two_sided(None, 0.3) and not wm.two_sided(0.3, 0.3)
    assert wm.brier([0.8, 0.2], [1, 0]) == pytest.approx(0.04)
    assert wm.log_score([0.5], [1]) == pytest.approx(math.log(2))
    assert wm.log_score([0.0], [1]) == pytest.approx(-math.log(wm.FLOOR))
    assert wm.logit([0.5])[0] == pytest.approx(0.0)


def test_logistic_recovers_a_known_slope() -> None:
    """Data drawn with slope 1 and no intercept give about that, with small errors."""
    rng = np.random.default_rng(0)
    x = rng.normal(size=4000)
    y = (rng.random(4000) < 1 / (1 + np.exp(-x))).astype(int)
    fit = wm.logistic([x], y.tolist(), list(range(4000)))
    assert fit["coef"][1] == pytest.approx(1.0, abs=0.15)
    assert abs(fit["coef"][0]) < 0.15
    assert 0 < fit["se"][1] < 0.1


def test_calibration_bands() -> None:
    """Each band holds its chances; the top band holds 1; empty bands are dropped."""
    rows = wm.calibration([0.02, 0.04, 1.0, 0.97], [0, 1, 1, 1])
    assert [(r["low"], r["n"]) for r in rows] == [(0.0, 2), (0.95, 2)]
    assert rows[0]["paid"] == pytest.approx(0.5)
    assert rows[0]["se"] == pytest.approx(math.sqrt(0.25 / 2))


def test_take_buys_the_side_with_the_edge() -> None:
    """Yes at the ask, no at one minus the bid, nothing inside the gap, net of the fee."""
    fee = VENUES["kalshi"].fee
    yes = wm.take(0.6, 0.4, 0.45, 1, 0.1, fee)
    assert yes["side"] == "yes" and yes["price"] == 0.45
    assert yes["fee"] == pytest.approx(fee(0.45, 100, False) / 100)
    assert yes["profit"] == pytest.approx(1 - 0.45 - yes["fee"])
    no = wm.take(0.2, 0.35, 0.4, 1, 0.1, fee)
    assert no["side"] == "no" and no["price"] == pytest.approx(0.65)
    assert no["profit"] == pytest.approx(-0.65 - no["fee"])
    assert wm.take(0.42, 0.4, 0.45, 1, 0.1, fee) is None


def test_clustered_mean() -> None:
    """One cluster gives no error; equal clusters give the usual error of their sums."""
    one = wm.clustered_mean([1.0, 2.0], ["a", "a"])
    assert one["mean"] == 1.5 and math.isnan(one["t"])
    found = wm.clustered_mean([1.0, 1.0, -1.0, 3.0], ["a", "a", "b", "b"])
    assert found["clusters"] == 2 and found["mean"] == pytest.approx(1.0)
    assert found["se"] == pytest.approx(0.0) and math.isnan(found["t"])
    spread = wm.clustered_mean([1.0, 0.0, 2.0], ["a", "b", "c"])
    assert spread["se"] == pytest.approx(np.std([1.0, 0.0, 2.0], ddof=1) / math.sqrt(3))
    assert wm.years([{"day": date(2023, 1, 1)}, {"day": date(2022, 5, 1)}]) == [2022, 2023]


def test_event_day_and_dollars() -> None:
    """Event tickers give their day; candle prices read either field name."""
    assert study.event_day("KXHIGHNY-26OCT15") == date(2026, 10, 15)
    assert study.event_day("KXHIGHNY") is None
    assert study._dollars({"close_dollars": "0.25"}, "close") == 0.25
    assert study._dollars({"close": "0.5"}, "close") == 0.5
    assert study._dollars({"close": None}, "close") is None
    assert study._dollars(None, "close") is None
    assert wr._round({"a": [1.23456789, "x"], "b": (2,)}) == {"a": [1.234568, "x"], "b": [2]}


def _row(
    city: str,
    day: date,
    decision: str,
    bid: float,
    ask: float,
    chance: float,
    paid: int,
    observed: int | None = 70,
) -> dict:
    """One row as :func:`weather_kalshi_study.rows` makes it."""
    return {
        "city": city,
        "day": day,
        "decision": decision,
        "span": (70, 71),
        "bid": bid,
        "ask": ask,
        "forecast": 70.0,
        "chance": chance,
        "paid": paid,
        "observed": observed,
    }


def test_results_cover_every_kind() -> None:
    """The results hold each kind, and the taker rule trades only past the gap."""
    rng = np.random.default_rng(1)
    table = []
    for k in range(200):
        day = date(2023, 1, 1) + timedelta(k)
        for city in ("New York", "Chicago"):
            good = rng.random() < 0.5
            paid = int(rng.random() < (0.8 if good else 0.1))
            bid = 0.2 + 0.2 * rng.random()
            table.append(
                _row(
                    city,
                    day,
                    "day of",
                    bid,
                    bid + 0.1,
                    0.8 if good else 0.1,
                    paid,
                    70 if paid else 75,
                )
            )
            table.append(_row(city, day, "day before", 0.0, 0.4, 0.5, paid, None))
    lines = wr.results(table)
    kinds = {line["kind"] for line in lines}
    assert kinds == {
        "settle check",
        "sample",
        "score",
        "calibration",
        "score by city",
        "regression",
        "taker",
        "trials",
    }
    check = next(line for line in lines if line["kind"] == "settle check")
    assert check["agree"] == 1.0
    takers = [line for line in lines if line["kind"] == "taker"]
    assert {t["decision"] for t in takers} == {"day of"}
    assert all(t["mean"] > 0 for t in takers)
    assert all(t["at mid"]["mean"] > t["before fee"]["mean"] > t["mean"] for t in takers)
    assert next(t for t in takers if t["gap"] == 0.05)["by year"].keys() == {"2023"}
    scores = {
        (s["source"]): s["brier"]
        for s in lines
        if s["kind"] == "score" and s["decision"] == "day of"
    }
    assert scores["forecast"] < scores["price"]
