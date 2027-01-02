"""Tests for football_venue_split_reversion."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)
from open_familyoffice.strategies.football.table.football_venue_split_reversion import (
    Table,
    side,
    splits,
    step,
)

QUOTES = {"PS.pre.H": 2.1, "PS.pre.D": 3.4, "PS.pre.A": 3.6}
PARAMS = {"window": 365, "min_venue_matches": 2, "min_gap": 0.75}


def _match(
    played: date,
    home: str,
    away: str,
    hg: int | None,
    ag: int | None,
    *,
    division: str = "B1",
    odds: dict[str, float] | None = None,
) -> betting.Match:
    return betting.Match(
        division=division,
        season="2324",
        played=played,
        home=home,
        away=away,
        home_goals=hg,
        away_goals=ag,
        odds=QUOTES if odds is None else odds,
    )


def test_splits_computes_excess_and_respects_cutoff_and_min_venue() -> None:
    """Verify exact excess formula, cutoff boundary, missing goals, and min_venue counts."""
    cutoff = date(2024, 1, 1)
    history = [
        # Before cutoff: ignored.
        _match(date(2023, 12, 31), "Alpha", "Beta", 10, 0),
        # Exact cutoff date: included.
        _match(date(2024, 1, 1), "Alpha", "Beta", 3, 0),
        # Missing goals in the middle of history: skipped without stopping earlier matches.
        _match(date(2024, 1, 15), "Alpha", "Beta", None, 1),
        _match(date(2024, 1, 20), "Alpha", "Beta", 1, None),
        _match(date(2024, 2, 1), "Alpha", "Beta", 2, 1),
        _match(date(2024, 3, 1), "Beta", "Alpha", 2, 1),
        _match(date(2024, 4, 1), "Beta", "Alpha", 0, 1),
        # Extra asymmetric matches for Alpha/Beta to make hfa != 1 and excess != 0:
        # Delta (2 home, 1 away -> excluded) vs Gamma (1 home, 2 away -> excluded)
        _match(date(2024, 5, 1), "Delta", "Gamma", 4, 0),
        _match(date(2024, 6, 1), "Delta", "Gamma", 2, 0),
        _match(date(2024, 7, 1), "Gamma", "Delta", 0, 0),
    ]
    # Division diffs sum to 10 over 7 matches (hfa = 10 / 7).
    # Alpha has gd_home = 2.0 and gd_away = 0.0; Beta has 0.0 and -2.0.
    got = splits(history, cutoff, min_venue=2)
    assert set(got.keys()) == {("B1", "Alpha"), ("B1", "Beta")}
    assert got[("B1", "Alpha")] == pytest.approx(1.0 - 10.0 / 7.0)
    assert got[("B1", "Beta")] == pytest.approx(1.0 - 10.0 / 7.0)


def test_splits_isolates_divisions_and_asymmetric_home_away_signs() -> None:
    """Teams in different divisions use their own division's hfa and distinct home/away sums."""
    cutoff = date(2024, 1, 1)
    history = [
        # B1: Home team StrongHome wins 4-0 twice at home, loses 0-2 twice away.
        # Opp AwayTeam wins 2-0 twice at home, loses 0-4 twice away.
        _match(date(2024, 1, 10), "StrongHome", "Opp", 4, 0, division="B1"),
        _match(date(2024, 1, 20), "StrongHome", "Opp", 4, 0, division="B1"),
        _match(date(2024, 2, 10), "Opp", "StrongHome", 2, 0, division="B1"),
        _match(date(2024, 2, 20), "Opp", "StrongHome", 2, 0, division="B1"),
        # F1: Home loses 0-2 twice (negative hfa = -2.0).
        _match(date(2024, 1, 15), "RoadA", "RoadB", 0, 2, division="F1"),
        _match(date(2024, 2, 15), "RoadB", "RoadA", 0, 2, division="F1"),
        # SC2: HomeOnly has 1 home match and 0 away matches -> excluded even at min_venue=1.
        _match(date(2024, 2, 25), "HomeOnly", "AwayOnly", 1, 0, division="SC2"),
    ]
    # B1 has hfa = 3.0 and StrongHome excess = 0.0.
    # F1 has hfa = -2.0 and RoadA excess = 0.0.
    got = splits(history, cutoff, min_venue=1)
    assert set(got.keys()) == {
        ("B1", "StrongHome"),
        ("B1", "Opp"),
        ("F1", "RoadA"),
        ("F1", "RoadB"),
    }
    assert got[("B1", "StrongHome")] == pytest.approx(0.0)
    assert got[("F1", "RoadA")] == pytest.approx(0.0)


def test_side_boundaries_and_missing_teams() -> None:
    """Verify exact >= and <= thresholds and missing-team handling."""
    excess = {("B1", "H"): 0.5, ("B1", "A"): 0.25, ("B1", "NegH"): -0.5, ("B1", "NegA"): -0.25}
    assert side(_match(date(2024, 4, 1), "H", "A", None, None), excess, 0.75) == AWAY
    assert side(_match(date(2024, 4, 1), "NegH", "NegA", None, None), excess, 0.75) == HOME
    assert side(_match(date(2024, 4, 1), "H", "NegA", None, None), excess, 0.75) is None
    assert side(_match(date(2024, 4, 1), "Unknown", "A", None, None), excess, 0.75) is None
    assert side(_match(date(2024, 4, 1), "H", "Unknown", None, None), excess, 0.75) is None


def test_step_empty_quarterly_refresh_and_unpriced_fixture() -> None:
    """Verify empty upcoming, quarterly caching, quarter rollover, and unpriced filtering."""
    forecasts, table = step([], [], PARAMS)
    assert forecasts == []
    assert table == Table()

    # Build Q1 history where TeamA has high positive excess and TeamB has high positive excess:
    # Add League neutral matches so hfa = 0.0, while TeamA/TeamB win at home and lose away.
    history = [
        _match(date(2024, 1, 5), "TeamA", "TeamC", 3, 0),
        _match(date(2024, 1, 12), "TeamA", "TeamC", 3, 0),
        _match(date(2024, 1, 19), "TeamC", "TeamA", 2, 0),
        _match(date(2024, 1, 26), "TeamC", "TeamA", 2, 0),
        # TeamC/TeamD away wins pull division hfa down so TeamA/TeamC have positive excess.
        _match(date(2024, 2, 2), "TeamD", "TeamE", 0, 5),
        _match(date(2024, 2, 9), "TeamE", "TeamD", 0, 5),
    ]
    # Division hfa is 0.0, so TeamA and TeamC each have excess +2.5.
    # Combined gap is +5.0 >= 0.75, so the rule bets AWAY on TeamC.
    q2_match = _match(date(2024, 4, 1), "TeamA", "TeamC", None, None)
    unpriced = _match(date(2024, 4, 1), "TeamA", "TeamC", None, None, odds={})
    fcs, state_q2 = step(history, [q2_match, unpriced], PARAMS)
    assert len(fcs) == 1
    assert len(fcs[0].bets) == 1
    assert fcs[0].bets[0].outcome == AWAY
    assert state_q2.quarter == 4 * 2024 + 1

    # Later in the same quarter (Q2), table stays cached even if history changes completely.
    fcs_same, state_same = step(
        [], [_match(date(2024, 6, 15), "TeamA", "TeamC", None, None)], PARAMS, state_q2
    )
    assert state_same is state_q2
    assert len(fcs_same[0].bets) == 1
    assert fcs_same[0].bets[0].outcome == AWAY

    # Next quarter (Q3) rebuilds from history; with empty history, no bets are placed.
    fcs_q3, state_q3 = step(
        [], [_match(date(2024, 7, 1), "TeamA", "TeamC", None, None)], PARAMS, state_q2
    )
    assert state_q3.quarter == 4 * 2024 + 2
    assert fcs_q3[0].bets == ()
