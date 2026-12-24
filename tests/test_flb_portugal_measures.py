"""Tests of the measures of the paper on ``football-flb-calibration-portugal`` (#3169)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import flb_portugal_measures as fm  # noqa: E402

from open_familyoffice.betting import betting  # noqa: E402

DAY = date(2020, 1, 4)


def _match(pre=None, closing=None, avg=None, goals=(2, 0), played=DAY, book="B365"):
    odds = {}
    for stage, prices, name in (("pre", pre, book), ("closing", closing, book),
                                ("pre", avg, "Avg")):  # fmt: skip
        for o, price in zip("HDA", prices or (), strict=False):
            odds[f"{name}.{stage}.{o}"] = price
    return betting.Match("P1", "1920", played, "Porto", "Boavista", goals[0], goals[1], odds)


def _placed(odds=1.5, won=True, closing=None, **kw):
    base = {"played": DAY, "season": "1920", "team": "Porto", "home": True, "odds": odds,
            "book": "B365", "booksum": 1.02, "q": 0.6, "won": won, "closing": closing,
            "average": None, "closing_best": None}  # fmt: skip
    return fm.Placed(**{**base, **kw})


def test_profit_pays_the_odds_less_the_stake_on_a_win_and_loses_the_stake_otherwise():
    assert fm.profit(1.8, True) == pytest.approx(0.8)
    assert fm.profit(1.8, False) == -1.0
    assert _placed(2.0, won=True).pnl == pytest.approx(1.0)


def test_best_closing_takes_the_highest_closing_price_or_none():
    m = _match(pre=(1.5, 4.0, 6.0), closing=(1.6, 4.0, 5.0))
    ps = {"PS.closing.H": 1.7, "PS.closing.D": 3.9, "PS.closing.A": 5.5}
    m = betting.Match(m.division, m.season, m.played, m.home, m.away, 2, 0, {**m.odds, **ps})
    assert fm.best_closing(m, 0) == 1.7
    assert fm.best_closing(m, 2) == 5.5
    assert fm.best_closing(_match(pre=(1.5, 4.0, 6.0)), 0) is None


def test_placed_reads_the_bet_its_margin_free_probability_and_its_other_prices():
    m = _match(pre=(1.5, 4.0, 6.0), closing=(1.6, 4.0, 5.0), avg=(1.45, 3.9, 5.8))
    booksum = 1 / 1.5 + 1 / 4.0 + 1 / 6.0
    p = fm.placed(m, betting.Bet(0, 1.0, "B365", 1.5), (0.6, 0.25, 0.15))
    assert (p.team, p.home, p.won, p.book, p.odds) == ("Porto", True, True, "B365", 1.5)
    assert p.booksum == pytest.approx(booksum)
    assert p.q == pytest.approx(1 / 1.5 / booksum)
    assert (p.closing, p.average, p.closing_best) == (0.6, 1.45, 1.6)
    away = fm.placed(m, betting.Bet(2, 1.0, "B365", 6.0), None)
    assert (away.team, away.home, away.won, away.closing) == ("Boavista", False, False, None)
    assert away.q == pytest.approx(1 / 6.0 / booksum)
    assert away.average == 5.8


def test_placed_without_an_average_price_has_none():
    p = fm.placed(_match(pre=(1.5, 4.0, 6.0)), betting.Bet(0, 1.0, "B365", 1.5), None)
    assert p.average is None


def test_placed_refuses_a_match_with_no_best_prices():
    with pytest.raises(ValueError, match="no best prices"):
        fm.placed(_match(), betting.Bet(0, 1.0, "B365", 1.5), None)


def test_summary_gives_the_mean_its_spread_and_its_t_statistic():
    got = fm.summary([0.5, -1.0, 0.5, 0.5])
    sd = math.sqrt(sum((x - 0.125) ** 2 for x in (0.5, -1.0, 0.5, 0.5)) / 3)
    assert got == pytest.approx({"count": 4, "roi": 0.125, "sd": sd, "t": 0.125 / (sd / 2)})


def test_summary_of_too_few_or_equal_bets_has_no_t_statistic():
    assert fm.summary([]) == {"count": 0, "roi": None, "sd": None, "t": None}
    assert fm.summary([0.5]) == {"count": 1, "roi": 0.5, "sd": None, "t": None}
    assert fm.summary([0.5, 0.5])["t"] is None


def test_group_adds_the_share_that_won_and_names_the_line():
    got = fm.group("home", [_placed(2.0, True), _placed(2.0, False)], "book")
    assert (got["experiment"], got["group"], got["won_share"], got["roi"]) == (
        "book",
        "home",
        0.5,
        0.0,
    )
    assert fm.group("none", [])["won_share"] is None


def test_band_of_counts_the_edges_at_or_below_the_value():
    assert [fm.band_of(v, (0.5, 0.6)) for v in (0.4, 0.5, 0.59, 0.6, 0.9)] == [0, 1, 1, 2, 2]


def test_calibration_skips_empty_bands_and_reads_the_closing_subset():
    bets = [_placed(1.25, True, 0.78), _placed(1.25, False, None), _placed(2.5, True, None)]
    low, high = fm.calibration(bets, (0.5, 0.7))
    assert (low["band"], low["count"], low["closed"], low["closing"], low["won_closed"],
            low["z"]) == (0, 1, 0, None, None, None)  # fmt: skip
    assert low["price"] == pytest.approx(0.4)
    assert (high["band"], high["count"], high["won_share"], high["closed"]) == (2, 2, 0.5, 1)
    assert (high["closing"], high["won_closed"]) == (0.78, 1.0)
    assert high["se"] == pytest.approx(0.5 / math.sqrt(2))
    assert high["q"] == pytest.approx(0.6)


def test_gap_z_is_the_won_share_over_the_closing_line_in_standard_errors():
    bets = [
        _placed(closing=0.5, won=True),
        _placed(closing=0.5, won=True),
        _placed(closing=0.5, won=False),
        _placed(closing=0.5, won=True),
    ]
    assert fm.gap_z(bets) == pytest.approx(0.25 / math.sqrt(0.75 * 0.25 / 4))
    assert fm.gap_z([]) is None
    assert fm.gap_z(bets[:2]) is None


def test_at_price_settles_the_bets_that_have_the_other_price():
    bets = [_placed(1.5, True, average=1.4), _placed(1.5, False, average=None)]
    assert fm.at_price(bets, lambda b: b.average) == [pytest.approx(0.4)]


def test_bets_needed_is_the_squared_ratio_of_the_quantiles_to_the_sharpe():
    assert fm.bets_needed(0.1, 1.0) == math.ceil((fm.Z_TEST + fm.Z_POWER) ** 2 * 100)
    assert fm.bets_needed(0.1, 1.0, 1.0, 1.0) == 400


def test_drawdown_is_the_largest_fall_from_the_running_peak():
    assert fm.drawdown([1.0, 1.2, 0.9, 1.3, 1.17]) == pytest.approx(-0.25)
    assert fm.drawdown([1.0, 1.1]) == 0.0


def test_monthly_keeps_the_last_day_of_each_month():
    times = ["2020-01-04T00:00:00+00:00", "2020-01-20T00:00:00+00:00", "2020-02-01T00:00:00+00:00"]
    assert fm.monthly(times, [0.1, 0.0, -0.5], [0.01, 0.0, 0.0]) == [
        ["2020-01-20", 1.1, 1.01], ["2020-02-01", 0.55, 1.01]]  # fmt: skip
    assert fm.monthly(times[:1], [0.1], []) == [["2020-01-04", 1.1, 1.0]]


def test_control_step_bets_its_pick_at_the_best_price_from_the_start():
    early = _match(pre=(1.4, 4.0, 7.0), played=date(2019, 1, 1))
    bare = _match(played=DAY)
    m = _match(pre=(1.4, 4.0, 7.0))
    step = fm.control_step(fm.favourite)
    forecasts, state = step([], [early, bare, m], {"start": DAY})
    assert state is None
    (fc,) = forecasts
    total = 1 / 1.4 + 1 / 4.0 + 1 / 7.0
    assert fc.match_key == m.key
    assert fc.probs == pytest.approx((1 / 1.4 / total, 1 / 4.0 / total, 1 / 7.0 / total))
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 1.4),)


def test_favourite_takes_the_shorter_team_and_the_home_team_on_a_tie():
    best = (("B365", 2.0), ("B365", 3.0), ("B365", 2.0))
    assert fm.favourite(None, best) == [0]
    assert fm.favourite(None, (("B", 3.0), ("B", 3.0), ("B", 2.0))) == [2]


def test_short_takes_each_team_below_the_cut():
    assert fm.short(None, (("B", 1.4), ("B", 4.0), ("B", 1.49))) == [0, 2]
    assert fm.short(None, (("B", fm.SHORT), ("B", 4.0), ("B", 9.0))) == []
