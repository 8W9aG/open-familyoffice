"""Tests of the measures of the paper on ``football-price-beats-reference-equal`` (#3173)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import price_beats_reference_measures as pm  # noqa: E402
import price_beats_reference_study as ps  # noqa: E402

from open_familyoffice.betting import betting  # noqa: E402

DAY = date(2020, 1, 4)  # a Saturday


def _bet(odds=2.0, won=True, reference=0.52, closing=None, average=None, **kw):
    base = {"sleeve": "s", "played": DAY, "season": "1920", "division": "E0", "outcome": 0,
            "odds": odds, "book": "IW", "won": won, "reference": reference, "closing": closing,
            "average": average}  # fmt: skip
    return pm.Placed(**{**base, **kw})


def test_a_bet_pays_the_odds_and_promises_its_edge_over_the_reference_and_the_close():
    b = _bet(2.0, won=True, reference=0.55, closing=0.53)
    assert b.pnl == pytest.approx(1.0)
    assert _bet(2.0, won=False).pnl == -1.0
    assert b.promised == pytest.approx(0.10)
    assert b.clv == pytest.approx(0.06)
    assert _bet(closing=None).clv is None


def test_interval_is_the_mean_with_a_95_percent_interval_or_none_for_one_bet():
    found = pm.interval([1.0, -1.0, 1.0, -1.0])
    half = 1.96 * found["sd"] / 2.0
    assert found["roi"] == 0.0
    assert (found["low"], found["high"]) == pytest.approx((-half, half))
    assert pm.interval([1.0]) == {"count": 1, "roi": 1.0, "sd": None, "t": None, "low": None,
                                  "high": None}  # fmt: skip


def test_group_reads_profit_promise_closing_value_and_the_average_price():
    bets = [_bet(2.0, True, 0.55, closing=0.53, average=1.9),
            _bet(3.0, False, 0.36, closing=None, average=None)]  # fmt: skip
    line = pm.group("g", bets, "book")
    assert (line["experiment"], line["group"], line["count"]) == ("book", "g", 2)
    assert line["roi"] == pytest.approx(0.0)
    assert line["won_share"] == 0.5
    assert line["mean_odds"] == pytest.approx(2.5)
    assert line["promised"] == pytest.approx((0.10 + 0.08) / 2)
    assert (line["closed"], line["clv"], line["clv_positive"]) == (1, pytest.approx(0.06), 1.0)
    assert (line["averaged"], line["average_roi"]) == (1, pytest.approx(0.9))


def test_group_of_no_bets_has_none_for_each_mean():
    line = pm.group("empty", [])
    assert line["count"] == 0
    assert all(line[k] is None for k in ("roi", "won_share", "mean_odds", "promised", "clv",
                                         "clv_positive", "average_roi"))  # fmt: skip


def test_band_of_counts_the_edges_at_or_below_the_value():
    assert pm.band_of(1.2, (1.5, 2.0)) == 0
    assert pm.band_of(1.5, (1.5, 2.0)) == 1
    assert pm.band_of(9.0, (1.5, 2.0)) == 2


def test_banded_puts_each_bet_in_its_band_and_drops_bets_with_no_value():
    bets = [_bet(1.4), _bet(1.6, won=False), _bet(3.0, closing=None)]
    lines = pm.banded(bets, lambda b: b.clv if b.closing else b.odds if b.odds < 2 else None,
                      (1.5,), "odds band")  # fmt: skip
    assert [(x["band"], x["count"]) for x in lines] == [(0, 1), (1, 1)]
    assert lines[1]["mean"] == pytest.approx(1.6)
    assert lines[0]["experiment"] == "odds band"


def test_slope_recovers_a_line_and_refuses_too_few_points():
    xs = [0.0, 1.0, 2.0, 3.0]
    found = pm.slope(xs, [1.0 + 2.0 * x for x in xs])
    assert found["slope"] == pytest.approx(2.0)
    assert found["intercept"] == pytest.approx(1.0)
    assert found["se"] == pytest.approx(0.0)
    noisy = pm.slope(xs, [0.0, 1.0, 1.0, 3.0])
    assert noisy["slope"] == pytest.approx(0.9)
    assert noisy["se"] == pytest.approx(math.sqrt(0.35 / 5.0))
    assert pm.slope([1.0, 2.0], [1.0, 2.0])["slope"] is None
    assert pm.slope([1.0, 1.0, 1.0], [1.0, 2.0, 3.0])["slope"] is None


def test_match_days_counts_bets_on_each_date():
    sunday = date(2020, 1, 5)
    tuesday = date(2020, 1, 7)
    bets = [_bet() for _ in range(20)] + [_bet(played=sunday), _bet(played=tuesday)]
    found = pm.match_days(bets)
    assert (found["dates"], found["most"], found["busiest"]) == (3, 20, "2020-01-04")
    assert found["mean"] == pytest.approx(22 / 3)
    assert found["median"] == 1
    assert found["p95"] == 20
    assert found["share_20"] == pytest.approx(20 / 22)
    assert found["weekend"] == pytest.approx(2 / 3)


def test_episode_dates_the_largest_fall_and_its_recovery():
    times = [f"2020-01-0{k}T00:00:00+00:00" for k in range(1, 7)]
    found = pm.episode(times, [0.1, -0.5, 0.2, 0.0, 1.0, -0.1])
    assert found["depth"] == pytest.approx(-0.5)
    assert (found["peak"], found["trough"], found["recovered"]) == ("2020-01-01", "2020-01-02",
                                                                     "2020-01-05")  # fmt: skip
    never = pm.episode(times[:3], [0.0, -0.2, 0.1])
    assert never["recovered"] is None
    assert never["peak"] == "2020-01-01"


def test_shuffled_keeps_the_returns_and_counts_the_deeper_orders():
    returns = [0.1, -0.1, 0.1, -0.1, -0.1, 0.1]
    found = pm.shuffled(returns, 50, 1)
    assert found["recorded"] == pytest.approx(0.88209 / 1.1 - 1.0)
    assert len(found["drawdowns"]) == 50
    assert found["drawdowns"] == sorted(found["drawdowns"])
    assert 0.0 < found["deeper"] <= 1.0
    assert found["median"] <= 0.0
    assert pm.shuffled(returns, 50, 1) == found


def test_yearly_compounds_each_calendar_year():
    times = ["2020-12-31T00:00:00+00:00", "2021-01-01T00:00:00+00:00",
             "2021-06-01T00:00:00+00:00"]  # fmt: skip
    rows = pm.yearly(times, [0.1, 0.1, -0.5], [0.01, 0.0, 0.01])
    assert [r["year"] for r in rows] == [2020, 2021]
    assert rows[0]["return"] == pytest.approx(0.1)
    assert rows[1]["return"] == pytest.approx(1.1 * 0.5 - 1.0)
    assert rows[1]["bills"] == pytest.approx(0.01)


def test_keeper_keeps_each_bet_with_its_reference_close_and_average():
    odds = {"Avg.pre.H": 1.9, "Avg.pre.D": 3.5, "Avg.pre.A": 4.0,
            "PS.closing.H": 2.0, "PS.closing.D": 3.4, "PS.closing.A": 3.9}  # fmt: skip
    m = betting.Match("E0", "1920", DAY, "Home", "Away", 1, 0, odds)
    bare = betting.Match("E1", "1920", DAY, "A", "B", 0, 0, {})

    def step(_history, upcoming, _params, state=None):
        found = [betting.Forecast(u.key, (0.5, 0.3, 0.2), (betting.Bet(0, 1.0, "IW", 2.1),))
                 for u in upcoming]  # fmt: skip
        return found, state

    kept: list[pm.Placed] = []
    wrapped = ps.keeper("s", step, {m.key: m, bare.key: bare}, kept)
    forecasts, _ = wrapped([], [m, bare], {}, None)
    assert len(forecasts) == 2
    first, second = kept
    assert (first.sleeve, first.division, first.book, first.odds, first.won) == (
        "s",
        "E0",
        "IW",
        2.1,
        True,
    )
    assert first.reference == 0.5
    assert first.average == 1.9
    assert first.closing == pytest.approx(betting._closing_probs(m)[0])
    assert (second.closing, second.average, second.won) == (None, None, False)


def test_expected_drawdown_is_the_long_record_limit_of_magdon_ismail_and_atiya():
    found = pm.expected_drawdown(math.e**0.1 - 1.0, 0.2, 25.0)
    log_depth = (0.04 / 0.1) * (0.63519 + 0.5 * math.log(25.0) + math.log(0.5))
    assert found["log_depth"] == pytest.approx(log_depth)
    assert found["depth"] == pytest.approx(1.0 - math.exp(-log_depth))
    assert found["scale"] == pytest.approx(0.01 * 25.0 / 0.08)
