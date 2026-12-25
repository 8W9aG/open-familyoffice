"""Tests for the COD overreaction football strategy (Wheatcroft, 2020)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import (
    football_cod_overreaction_europe_opponent as opponent,
)
from open_familyoffice.strategies.football.form import (
    football_cod_overreaction_match_favourites as match_favourites,
)
from open_familyoffice.strategies.football.situational import football_cod_overreaction as cod
from open_familyoffice.strategies.football.situational import (
    football_cod_overreaction_contrast as contrast,
)
from open_familyoffice.strategies.football.situational import (
    football_cod_overreaction_deciles as deciles,
)
from open_familyoffice.strategies.football.situational import (
    football_cod_overreaction_favourites as favourites,
)
from open_familyoffice.strategies.football.situational import (
    football_cod_overreaction_season as season,
)
from open_familyoffice.units import Strategy

Prices = tuple[float, float, float]
EVEN = (1 / 3, 1 / 3, 1 / 3)


def _match(
    books: dict[str, Prices],
    home: str = "Home",
    away: str = "Away",
    goals: tuple[int, int] | None = None,
    day: int = 6,
    season: str = "2324",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    hg, ag = goals if goals is not None else (None, None)
    return betting.Match("E0", season, date(2024, 1, day), home, away, hg, ag, odds)


def test_best_prices_take_each_outcome_from_any_individual_book() -> None:
    m = _match({"B365": (2.0, 3.5, 4.0), "WH": (2.1, 3.4, 4.2), "Max": (9.0, 9.0, 9.0)})
    assert cod.best_prices(m) == (2.1, 3.5, 4.2)
    assert cod.best_prices(_match({"Avg": (2.0, 3.0, 4.0)})) is None


def test_cod_is_the_exact_quantile_with_ties_counted_half() -> None:
    # One match at even chances: 0, 1 or 3 points, each 1/3.
    assert cod.cod([(0, EVEN)], 1) == pytest.approx(0.5 / 3)
    assert cod.cod([(1, EVEN)], 1) == pytest.approx(1 / 3 + 0.5 / 3)
    assert cod.cod([(3, EVEN)], 1) == pytest.approx(2 / 3 + 0.5 / 3)
    # Two matches, 1 point in all: totals 0 (1/9) below it, 1 (2/9) equal to it.
    assert cod.cod([(0, EVEN), (1, EVEN)], 2) == pytest.approx(1 / 9 + 0.5 * 2 / 9)


def test_cod_reads_only_the_last_window_matches() -> None:
    # A sure win long ago is outside the window of 1; the last match is a sure defeat taken.
    played = [(3, (0.0, 0.0, 1.0)), (0, (0.0, 0.0, 1.0))]
    assert cod.cod(played, 1) == pytest.approx(0.5)
    assert cod.cod(played, 2) == pytest.approx(1.0)


def test_cod_needs_a_full_priced_window() -> None:
    assert cod.cod([(3, EVEN)], 2) is None
    assert cod.cod([(3, EVEN), (3, None)], 2) is None
    assert cod.cod([(3, None), (3, EVEN)], 1) is not None


def test_record_logs_points_and_chances_for_both_teams() -> None:
    log: cod.Log = {}
    cod.record(log, _match({"B365": (2.0, 4.0, 4.0)}, goals=(0, 1)))
    assert log[("E0", "2324", "Home")] == [(0, (0.5, 0.25, 0.25))]
    assert log[("E0", "2324", "Away")] == [(3, (0.25, 0.25, 0.5))]
    cod.record(log, _match({}, goals=(2, 2)))
    assert log[("E0", "2324", "Home")][-1] == (1, None)
    assert log[("E0", "2324", "Away")][-1] == (1, None)
    cod.record(log, _match({"B365": (2.0, 4.0, 4.0)}))  # no result: not logged
    assert len(log[("E0", "2324", "Home")]) == 2


def test_record_normalises_the_best_prices() -> None:
    log: cod.Log = {}
    cod.record(log, _match({"B365": (2.0, 2.0, 2.0)}, goals=(1, 0)))
    assert log[("E0", "2324", "Home")][0][1] == pytest.approx(EVEN)


def test_a_team_below_alpha_is_backed_at_its_best_price() -> None:
    log: cod.Log = {
        ("E0", "2324", "Home"): [(0, (0.8, 0.1, 0.1))],  # lost as a strong favourite: COD 0.05
        ("E0", "2324", "Away"): [(3, EVEN)],  # won: COD 5/6
    }
    m = _match({"B365": (2.0, 3.5, 4.0), "WH": (2.2, 3.4, 3.8)})
    fc = cod.forecast(m, log, 1, 0.125)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)
    assert fc.match_key == ("2024-01-06", "Home", "Away")
    # The same COD at the cutoff is not backed: the rule is strictly below.
    assert cod.forecast(m, log, 1, 0.05) is not None
    assert cod.forecast(m, log, 1, 0.05).bets == ()  # type: ignore[union-attr]


def test_an_away_team_below_alpha_is_backed() -> None:
    log: cod.Log = {("E0", "2324", "Away"): [(0, (0.8, 0.1, 0.1))]}
    fc = cod.forecast(_match({"B365": (2.0, 3.5, 4.0), "WH": (2.2, 3.4, 3.8)}), log, 1, 0.125)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.0),)


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    fc = cod.forecast(_match({"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}), {}, 1, 0.125)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == ()
    assert cod.forecast(_match({"Avg": (2.0, 3.0, 4.0)}), {}, 1, 0.125) is None


def test_the_log_is_kept_apart_by_season() -> None:
    log: cod.Log = {}
    cod.record(log, _match({"B365": (1.2, 6.0, 9.0)}, goals=(0, 1), season="2223"))
    fc = cod.forecast(_match({"B365": (2.0, 3.5, 4.0)}), log, 1, 0.125)
    assert fc is not None
    assert fc.bets == ()


def test_step_reads_only_new_history_and_the_parameters() -> None:
    lost = _match({"B365": (1.2, 6.0, 9.0)}, goals=(0, 1), day=1)
    fixture = _match({"B365": (2.0, 3.5, 4.0)}, day=8)
    fcs, state = cod.step([lost], [fixture], {"window": 1, "alpha": 0.125})
    assert state[0] == 1
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # The away team won as a longshot: its COD is near 1, and it is not bet.
    assert state[1][("E0", "2324", "Away")][0][0] == 3
    # A lower alpha, read from the parameters, blocks the bet: the home COD is about 0.05.
    strict, _ = cod.step([lost], [fixture], {"window": 1, "alpha": 0.04})
    assert [fc.bets for fc in strict] == [()]
    # A second call reads no match twice.
    _, state = cod.step([lost], [fixture], {"window": 1}, state)
    assert len(state[1][("E0", "2324", "Home")]) == 1
    # The default window of 5 needs more matches, so no bet; fixtures without odds are skipped.
    fcs, _ = cod.step([lost], [fixture, _match({})], {})
    assert [fc.bets for fc in fcs] == [()]


def test_the_europe_revision_loads_the_same_step() -> None:
    """The revision's unit id loads the first trial's ``step``, with no change to the rule."""
    unit = Strategy(
        "football-cod-overreaction-europe",
        "Outside England",
        "The revision on D1, I1, I2, SP1, SP2 and G1.",
        "monthly",
        "prelive",
        ("D1", "I1", "I2", "SP1", "SP2", "G1"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is cod.step


LOW = [(0, (0.8, 0.1, 0.1))]  # lost as a strong favourite: COD 0.05
HIGH = [(3, (0.1, 0.1, 0.8))]  # won as a longshot: COD 0.95
MID = [(1, EVEN)]  # a draw at even chances: COD 0.5
HOME, AWAY = ("E0", "2324", "Home"), ("E0", "2324", "Away")
PRICED = {"B365": (2.0, 3.5, 4.0), "WH": (2.2, 3.4, 3.8)}


def test_contrast_backs_a_low_team_against_a_high_opponent() -> None:
    m = _match(PRICED)
    fc = contrast.forecast(m, {HOME: LOW, AWAY: HIGH}, 1, 0.25)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)
    assert fc.match_key == m.key
    assert fc.probs == cod.forecast(m, {}, 1, 0.25).probs  # type: ignore[union-attr]
    fc = contrast.forecast(m, {HOME: HIGH, AWAY: LOW}, 1, 0.25)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.0),)


def test_contrast_needs_the_opponent_strictly_above_one_minus_alpha() -> None:
    m = _match(PRICED)
    for log in ({HOME: LOW, AWAY: MID}, {HOME: LOW}):  # a middling opponent, or none
        fc = contrast.forecast(m, log, 1, 0.25)
        assert fc is not None
        assert fc.bets == ()
    # At alpha 0.5 the opponent's COD of exactly 0.5 is not above 1 - alpha.
    fc = contrast.forecast(m, {HOME: LOW, AWAY: MID}, 1, 0.5)
    assert fc is not None
    assert fc.bets == ()
    # The team's own COD must still be below alpha.
    fc = contrast.forecast(m, {HOME: MID, AWAY: HIGH}, 1, 0.25)
    assert fc is not None
    assert fc.bets == ()
    assert contrast.forecast(_match({"Avg": (2.0, 3.0, 4.0)}), {}, 1, 0.25) is None


def test_contrast_step_reads_history_once_and_the_parameters() -> None:
    lost = _match({"B365": (1.2, 6.0, 9.0)}, goals=(0, 1), day=1)
    fixture = _match({"B365": (2.0, 3.5, 4.0)}, day=8)
    # Home lost as the favourite (COD 0.05); away won as a longshot (COD 0.95).
    fcs, state = contrast.step([lost], [fixture], {"window": 1})
    assert state[0] == 1
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # An alpha below the home COD, read from the parameters, blocks the bet.
    fcs, _ = contrast.step([lost], [fixture], {"window": 1, "alpha": 0.04})
    assert [fc.bets for fc in fcs] == [()]
    # A second call reads no match twice.
    _, state = contrast.step([lost], [fixture], {"window": 1}, state)
    assert len(state[1][HOME]) == 1
    # The log in the state is kept: it alone gives the bet here.
    fcs, _ = contrast.step([], [fixture], {"window": 1}, (0, {HOME: LOW, AWAY: HIGH}))
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # Against a team with no match yet there is no bet, where the parent rule bets.
    other = _match({"B365": (1.2, 6.0, 9.0)}, away="Other", goals=(0, 1), day=1)
    fcs, _ = contrast.step([other], [fixture], {"window": 1})
    assert [fc.bets for fc in fcs] == [()]
    fcs, _ = cod.step([other], [fixture], {"window": 1, "alpha": 0.25})
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # The default window of 5 needs more matches; fixtures without odds are skipped.
    fcs, _ = contrast.step([lost], [fixture, _match({})], {})
    assert [fc.bets for fc in fcs] == [()]
    assert contrast.ALPHA == 0.25


def test_the_contrast_revision_loads_its_own_step() -> None:
    unit = Strategy(
        "football-cod-overreaction-contrast",
        "Contrast",
        "The revision on ten divisions.",
        "monthly",
        "prelive",
        ("E0",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is contrast.step


QUARTER = [(0, (0.3, 0.2, 0.5))]  # lost with even chances of a defeat: COD 0.25


def test_deciles_give_each_side_its_own_cutoff() -> None:
    m = _match(PRICED)
    # A COD of 0.25 is below the home cutoff of 0.3, but not below the away cutoff of 0.2.
    fc = deciles.forecast(m, {HOME: QUARTER, AWAY: QUARTER}, 1, 0.3, 0.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)
    assert fc.match_key == m.key
    assert fc.probs == cod.forecast(m, {}, 1, 0.3).probs  # type: ignore[union-attr]
    # With the cutoffs the other way round, only the away team is bet.
    fc = deciles.forecast(m, {HOME: QUARTER, AWAY: QUARTER}, 1, 0.2, 0.3)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.0),)
    # Both sides below their cutoffs are both bet; a team without a COD is not.
    fc = deciles.forecast(m, {HOME: LOW, AWAY: LOW}, 1, 0.3, 0.2)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0, 2]
    fc = deciles.forecast(m, {AWAY: LOW}, 1, 0.3, 0.2)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [2]
    # A COD equal to the cutoff is not below it.
    fc = deciles.forecast(m, {HOME: QUARTER, AWAY: QUARTER}, 1, 0.25, 0.25)
    assert fc is not None
    assert fc.bets == ()
    # Each side is held to its own cutoff, even when the other side's cutoff is wider.
    fc = deciles.forecast(m, {HOME: QUARTER, AWAY: QUARTER}, 1, 0.25, 0.3)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [2]
    fc = deciles.forecast(m, {HOME: QUARTER, AWAY: QUARTER}, 1, 0.3, 0.25)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0]
    assert deciles.forecast(_match({"Avg": (2.0, 3.0, 4.0)}), {}, 1, 0.3, 0.2) is None


def test_deciles_step_reads_history_once_and_the_parameters() -> None:
    # Home lost with a 0.5 chance of a defeat: its COD is 0.25, below the default home cutoff.
    # Away won with a 0.3 chance of a win: its COD is 0.75, above the default away cutoff.
    lost = _match({"B365": (1 / 0.3, 1 / 0.2, 1 / 0.5)}, goals=(0, 1), day=1)
    fixture = _match({"B365": (2.0, 3.5, 4.0)}, day=8)
    fcs, state = deciles.step([lost], [fixture], {"window": 1})
    assert state[0] == 1
    assert cod.cod(state[1][HOME], 1) == pytest.approx(0.25)
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # Cutoffs read from the parameters: wide ones bet both teams, narrow ones neither.
    fcs, _ = deciles.step([lost], [fixture], {"window": 1, "alpha_home": 0.99, "alpha_away": 0.99})
    assert [[b.outcome for b in fc.bets] for fc in fcs] == [[0, 2]]
    fcs, _ = deciles.step([lost], [fixture], {"window": 1, "alpha_home": 0.01, "alpha_away": 0.01})
    assert [fc.bets for fc in fcs] == [()]
    # A second call reads no match twice.
    _, state = deciles.step([lost], [fixture], {"window": 1}, state)
    assert len(state[1][HOME]) == 1
    # The log in the state is kept: it alone gives the bet here.
    fcs, _ = deciles.step([], [fixture], {"window": 1}, (0, {HOME: QUARTER, AWAY: HIGH}))
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # The default window of 5 needs more matches, so no bet; fixtures without odds are skipped.
    fcs, _ = deciles.step([lost], [fixture, _match({})], {})
    assert [fc.bets for fc in fcs] == [()]


def test_the_deciles_revision_loads_its_own_step() -> None:
    unit = Strategy(
        "football-cod-overreaction-deciles",
        "Deciles",
        "The paper's home and away cutoffs.",
        "monthly",
        "prelive",
        ("D1",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is deciles.step


def test_favourites_keep_only_bets_at_most_max_odds() -> None:
    m = _match(PRICED)
    # Both teams are below alpha; the home price 2.2 and the away price 4.0 are both above 2.0.
    fc = favourites.forecast(m, {HOME: LOW, AWAY: LOW}, 1, 0.125, 2.0)
    assert fc is not None
    assert fc.bets == ()
    assert fc.match_key == m.key
    assert fc.probs == cod.forecast(m, {}, 1, 0.125).probs  # type: ignore[union-attr]
    # A price equal to the cap is kept; the away price above it is not.
    fc = favourites.forecast(m, {HOME: LOW, AWAY: LOW}, 1, 0.125, 2.2)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)
    # A wide cap keeps both of the parent's bets, and no team above alpha is bet.
    fc = favourites.forecast(m, {HOME: LOW, AWAY: LOW}, 1, 0.125, 10.0)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0, 2]
    fc = favourites.forecast(m, {HOME: MID, AWAY: LOW}, 1, 0.125, 10.0)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [2]
    assert favourites.forecast(_match({"Avg": (2.0, 3.0, 4.0)}), {}, 1, 0.125, 2.0) is None


def test_favourites_step_reads_history_once_and_the_parameters() -> None:
    lost = _match({"B365": (1.2, 6.0, 9.0)}, goals=(0, 1), day=1)
    fixture = _match({"B365": (2.0, 3.5, 4.0)}, day=8)
    # Home lost as the favourite (COD 0.05) and is priced at 2.0, the default cap.
    fcs, state = favourites.step([lost], [fixture], {"window": 1})
    assert state[0] == 1
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # A cap and an alpha read from the parameters block the bet.
    fcs, _ = favourites.step([lost], [fixture], {"window": 1, "max_odds": 1.9})
    assert [fc.bets for fc in fcs] == [()]
    fcs, _ = favourites.step([lost], [fixture], {"window": 1, "alpha": 0.04})
    assert [fc.bets for fc in fcs] == [()]
    # A second call reads no match twice.
    _, state = favourites.step([lost], [fixture], {"window": 1}, state)
    assert len(state[1][HOME]) == 1
    # The log in the state is kept: it alone gives the bet here.
    fcs, _ = favourites.step([], [fixture], {"window": 1}, (0, {HOME: LOW}))
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # The default window of 5 needs more matches, so no bet; fixtures without odds are skipped.
    fcs, _ = favourites.step([lost], [fixture, _match({})], {})
    assert [fc.bets for fc in fcs] == [()]
    assert favourites.MAX_ODDS == 2.0


def test_the_favourites_revision_loads_its_own_step() -> None:
    unit = Strategy(
        "football-cod-overreaction-favourites",
        "Favourites",
        "The revision capped at even money.",
        "monthly",
        "prelive",
        ("E0",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is favourites.step


MID = [(1, (0.5, 0.0, 0.5))]  # drew with no chance of a draw: COD exactly 0.5


def test_season_cod_reads_only_the_matches_before_the_window() -> None:
    # The last match is the month's; the season's COD reads only the one before it.
    assert season.season_cod(HIGH + LOW, 1, 1) == pytest.approx(0.95)
    assert season.season_cod(LOW + HIGH + LOW, 1, 1) == pytest.approx(cod.cod(LOW + HIGH, 2))
    # Too few earlier matches, or an earlier match without prices, give no statistic.
    assert season.season_cod(HIGH + LOW, 1, 2) is None
    assert season.season_cod([(3, None)] + LOW, 1, 1) is None
    # A window longer than the log leaves no earlier match, not the log's first matches.
    assert season.season_cod(HIGH + HIGH + HIGH, 5, 0) == pytest.approx(0.5)
    assert season.season_cod(HIGH, 1, 0) == pytest.approx(0.5)


def test_season_keeps_a_bet_only_after_a_season_that_met_its_odds() -> None:
    m = _match(PRICED)
    # Both teams had a bad month (COD 0.05); only the home team's season before it was good.
    fc = season.forecast(m, {HOME: HIGH + LOW, AWAY: LOW + LOW}, 1, 0.3, 0.2, 0.5, 1)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)
    assert fc.match_key == m.key
    assert fc.probs == cod.forecast(m, {}, 1, 0.3).probs  # type: ignore[union-attr]
    fc = season.forecast(m, {HOME: LOW + LOW, AWAY: HIGH + LOW}, 1, 0.3, 0.2, 0.5, 1)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.0),)
    # A season's COD equal to season_min is kept.
    fc = season.forecast(m, {HOME: MID + LOW, AWAY: MID + LOW}, 1, 0.3, 0.2, 0.5, 1)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0, 2]
    fc = season.forecast(m, {HOME: MID + LOW, AWAY: MID + LOW}, 1, 0.3, 0.2, 0.51, 1)
    assert fc is not None
    assert fc.bets == ()
    # The month's cutoffs are the deciles rule's: a COD of 0.25 is bet at home only.
    fc = season.forecast(m, {HOME: HIGH + QUARTER, AWAY: HIGH + QUARTER}, 1, 0.3, 0.2, 0.5, 1)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == [0]
    # Too few earlier matches: no bet.
    fc = season.forecast(m, {HOME: HIGH + LOW, AWAY: HIGH + LOW}, 1, 0.3, 0.2, 0.5, 2)
    assert fc is not None
    assert fc.bets == ()
    assert season.forecast(_match({"Avg": (2.0, 3.0, 4.0)}), {}, 1, 0.3, 0.2, 0.5, 1) is None


def test_season_step_reads_history_once_and_the_parameters() -> None:
    # Home won as a longshot, then lost as a favourite: a good season, then a bad month.
    won = _match({"B365": (10.0, 10.0, 1.25)}, goals=(1, 0), day=1)
    lost = _match({"B365": (1.25, 10.0, 10.0)}, goals=(0, 1), day=2)
    fixture = _match({"B365": (2.0, 3.5, 4.0)}, day=8)
    params = {"window": 1, "min_prior": 1}
    fcs, state = season.step([won, lost], [fixture], params)
    assert state[0] == 2
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # The away team's season was bad, so a wide away cutoff still does not bet it.
    fcs, _ = season.step([won, lost], [fixture], {**params, "alpha_away": 0.99})
    assert [[b.outcome for b in fc.bets] for fc in fcs] == [[0]]
    # season_min, min_prior and the cutoffs are read from the parameters.
    fcs, _ = season.step([won, lost], [fixture], {**params, "season_min": 0.99})
    assert [fc.bets for fc in fcs] == [()]
    fcs, _ = season.step([won, lost], [fixture], {**params, "min_prior": 2})
    assert [fc.bets for fc in fcs] == [()]
    fcs, _ = season.step([won, lost], [fixture], {**params, "alpha_home": 0.01})
    assert [fc.bets for fc in fcs] == [()]
    # A second call reads no match twice.
    _, state = season.step([won, lost], [fixture], params, state)
    assert len(state[1][HOME]) == 2
    # The log in the state is kept: it alone gives the bets here. The away month's COD of
    # 0.25 is above the default away cutoff of 0.2, and below an away cutoff of 0.3.
    logged = (0, {HOME: HIGH + LOW, AWAY: HIGH + QUARTER})
    fcs, _ = season.step([], [fixture], params, logged)
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    fcs, _ = season.step([], [fixture], {**params, "alpha_away": 0.3}, logged)
    assert [[b.outcome for b in fc.bets] for fc in fcs] == [[0, 2]]
    # The defaults need five earlier matches and a window of 5, so no bet here.
    fcs, _ = season.step([won, lost], [fixture, _match({})], {})
    assert [fc.bets for fc in fcs] == [()]


def test_the_season_revision_loads_its_own_step() -> None:
    unit = Strategy(
        "football-cod-overreaction-season",
        "Season",
        "The deciles rule after a season that met its odds.",
        "monthly",
        "prelive",
        ("D1",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is season.step


def test_opponent_backs_the_other_team_at_its_best_price() -> None:
    m = _match(PRICED)
    # Home is in a bad month, so the away team is backed at its best price, 4.0 at B365.
    fc = opponent.forecast(m, {HOME: LOW, AWAY: MID}, 1, 0.125)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.0),)
    assert fc.match_key == m.key
    assert fc.probs == cod.forecast(m, {}, 1, 0.125).probs  # type: ignore[union-attr]
    # Away is in a bad month, so the home team is backed at its best price, 2.2 at WH.
    fc = opponent.forecast(m, {HOME: MID, AWAY: LOW}, 1, 0.125)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)
    # An opponent with no COD is still backed.
    fc = opponent.forecast(m, {AWAY: LOW}, 1, 0.125)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)


def test_opponent_skips_a_match_with_no_team_or_both_teams_in_a_bad_month() -> None:
    m = _match(PRICED)
    for log in ({HOME: LOW, AWAY: LOW}, {HOME: MID, AWAY: MID}, {}):
        fc = opponent.forecast(m, log, 1, 0.125)
        assert fc is not None
        assert fc.bets == ()
        assert fc.match_key == m.key
        assert fc.probs == cod.forecast(m, {}, 1, 0.125).probs  # type: ignore[union-attr]
    assert opponent.forecast(_match({"Avg": (2.0, 3.0, 4.0)}), {}, 1, 0.125) is None


def test_opponent_step_reads_history_once_and_the_parameters() -> None:
    lost = _match({"B365": (1.2, 6.0, 9.0)}, away="Other", goals=(0, 1), day=1)
    fixture = _match({"B365": (2.0, 3.5, 4.0)}, day=8)
    # Home lost as the favourite (COD 0.05); its opponent, with no match yet, is backed.
    fcs, state = opponent.step([lost], [fixture], {"window": 1})
    assert state[0] == 1
    assert [fc.bets for fc in fcs] == [(betting.Bet(2, 1.0, "B365", 4.0),)]
    # An alpha below the home COD, read from the parameters, blocks the bet.
    fcs, _ = opponent.step([lost], [fixture], {"window": 1, "alpha": 0.04})
    assert [fc.bets for fc in fcs] == [()]
    # A second call reads no match twice.
    _, state = opponent.step([lost], [fixture], {"window": 1}, state)
    assert len(state[1][HOME]) == 1
    # The log in the state is kept: it alone gives the bet here.
    fcs, _ = opponent.step([], [fixture], {"window": 1}, (0, {AWAY: LOW}))
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.0),)]
    # The default window of 5 needs more matches; fixtures without odds are skipped.
    fcs, _ = opponent.step([lost], [fixture, _match({})], {})
    assert [fc.bets for fc in fcs] == [()]


def test_the_opponent_revision_loads_its_own_step() -> None:
    unit = Strategy(
        "football-cod-overreaction-europe-opponent",
        "Opponent",
        "The revision that backs the other team.",
        "monthly",
        "prelive",
        ("D1",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is opponent.step


def test_match_favourites_keep_only_the_shorter_side() -> None:
    # The home price 2.2 is shorter than the away price 4.0: home is the favourite, above 2.0.
    m = _match(PRICED)
    fc = match_favourites.forecast(m, {HOME: LOW, AWAY: LOW}, 1, 0.125)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "WH", 2.2),)
    assert fc.match_key == m.key
    assert fc.probs == cod.forecast(m, {}, 1, 0.125).probs  # type: ignore[union-attr]
    # The away team is the favourite at its best price, across books.
    m = _match({"B365": (3.5, 3.2, 2.4), "WH": (3.6, 3.1, 2.3)})
    fc = match_favourites.forecast(m, {HOME: LOW, AWAY: LOW}, 1, 0.125)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 2.4),)
    # A favourite above alpha is not bet, and the longshot in a bad month is not bet either.
    fc = match_favourites.forecast(m, {HOME: LOW, AWAY: MID}, 1, 0.125)
    assert fc is not None
    assert fc.bets == ()
    # Equal best prices make no favourite, so no bet.
    m = _match({"B365": (2.6, 3.2, 2.6)})
    fc = match_favourites.forecast(m, {HOME: LOW, AWAY: LOW}, 1, 0.125)
    assert fc is not None
    assert fc.bets == ()
    assert match_favourites.forecast(_match({"Avg": (2.0, 3.0, 4.0)}), {}, 1, 0.125) is None


def test_match_favourites_step_reads_history_once_and_the_parameters() -> None:
    lost = _match({"B365": (1.2, 6.0, 9.0)}, goals=(0, 1), day=1)
    fixture = _match({"B365": (2.5, 3.2, 2.9)}, day=8)
    # Home lost as the favourite (COD 0.05), and is the favourite again at 2.5, above 2.0.
    fcs, state = match_favourites.step([lost], [fixture], {"window": 1})
    assert state[0] == 1
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.5),)]
    # An alpha read from the parameters blocks the bet.
    fcs, _ = match_favourites.step([lost], [fixture], {"window": 1, "alpha": 0.04})
    assert [fc.bets for fc in fcs] == [()]
    # A second call reads no match twice.
    _, state = match_favourites.step([lost], [fixture], {"window": 1}, state)
    assert len(state[1][HOME]) == 1
    # The log in the state is kept: it alone gives the bet here.
    fcs, _ = match_favourites.step([], [fixture], {"window": 1}, (0, {HOME: LOW}))
    assert [fc.bets for fc in fcs] == [(betting.Bet(0, 1.0, "B365", 2.5),)]
    # The default window of 5 needs more matches, so no bet; fixtures without odds are skipped.
    fcs, _ = match_favourites.step([lost], [fixture, _match({})], {})
    assert [fc.bets for fc in fcs] == [()]


def test_the_match_favourites_revision_loads_its_own_step() -> None:
    unit = Strategy(
        "football-cod-overreaction-match-favourites",
        "Match favourites",
        "The revision that backs the shorter side.",
        "monthly",
        "prelive",
        ("E0",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is match_favourites.step
