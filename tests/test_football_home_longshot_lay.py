"""Tests for the rule that lays the home longshot by backing the draw and the away team."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_home_longshot_lay as fhl

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.15, 0.25 and 0.6.
PINNACLE = (1.0 / 0.15 / 1.03, 1.0 / 0.25 / 1.03, 1.0 / 0.6 / 1.03)


def _match(
    books: dict[str, Prices], division: str = "P1", played: date = date(2024, 1, 6)
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", played, "Home", "Away", None, None, odds)


def test_the_lay_pays_the_same_on_the_draw_and_the_away_win() -> None:
    bets = fhl.lay(PINNACLE)
    assert [b.outcome for b in bets] == [fhl.DRAW, fhl.AWAY]
    assert all(b.bookmaker == "PS" for b in bets)
    assert sum(b.stake for b in bets) == pytest.approx(1.0)
    draw, away = bets
    assert draw.odds == PINNACLE[1] and away.odds == PINNACLE[2]
    assert draw.stake * draw.odds == pytest.approx(away.stake * away.odds)
    # The stakes are in proportion to the probabilities 0.25 and 0.6.
    assert draw.stake == pytest.approx(0.25 / 0.85)


def test_a_home_longshot_is_laid_at_pinnacles_price() -> None:
    match = _match({"PS": PINNACLE, "B365": (6.0, 4.0, 1.6)})
    fc = fhl.forecast(match, 0.2)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.probs == pytest.approx((0.15, 0.25, 0.6))
    assert fc.bets == fhl.lay(PINNACLE)


def test_a_home_team_at_or_over_the_ceiling_is_not_laid() -> None:
    assert (fc := fhl.forecast(_match({"PS": PINNACLE}), 0.14)) is not None
    assert fc.bets == ()
    # Implied probabilities 0.25, 0.25 and 0.5 sum to 1, so the fair home probability is 0.25.
    assert (at := fhl.forecast(_match({"PS": (4.0, 4.0, 2.0)}), 0.25)) is not None
    assert at.bets == () and at.probs == pytest.approx((0.25, 0.25, 0.5))
    assert (over := fhl.forecast(_match({"PS": (4.0, 4.0, 2.0)}), 0.26)) is not None
    assert over.bets == fhl.lay((4.0, 4.0, 2.0))


def test_an_away_longshot_is_not_laid() -> None:
    assert (fc := fhl.forecast(_match({"PS": PINNACLE[::-1]}), 0.2)) is not None
    assert fc.bets == ()


def test_no_bet_without_pinnacle_or_from_its_stale_date() -> None:
    without = fhl.forecast(_match({"B365": (6.0, 4.0, 1.6)}), 0.2)
    assert without is not None and without.bets == ()
    stale = fhl.forecast(_match({"PS": PINNACLE}, played=date(2025, 7, 23)), 0.2)
    assert stale is not None and stale.bets == ()
    before = fhl.forecast(_match({"PS": PINNACLE}, played=date(2025, 7, 22)), 0.2)
    assert before is not None and before.bets == fhl.lay(PINNACLE)


def test_no_forecast_when_no_bookmaker_has_all_three_prices() -> None:
    assert fhl.forecast(_match({}), 0.2) is None


def test_step_forecasts_each_priced_fixture_and_reads_max_home() -> None:
    priced = _match({"PS": PINNACLE}, division="E3")
    forecasts, state = fhl.step([], [priced, _match({})], {"max_home": 0.2})
    assert state is None
    assert [fc.bets for fc in forecasts] == [fhl.lay(PINNACLE)]
    assert fhl.step([], [priced], {"max_home": 0.1})[0][0].bets == ()
    assert fhl.step([], [priced], {})[0][0].bets == fhl.lay(PINNACLE)
