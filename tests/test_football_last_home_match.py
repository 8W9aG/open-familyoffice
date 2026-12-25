"""Tests for the last-home-match football strategy."""

from __future__ import annotations

from datetime import date, timedelta

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import football_last_home_match as flh

BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
DAY = date(2024, 5, 11)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = DAY,
    season: str = "2324",
    division: str = "P1",
    books: dict[str, tuple[float, float, float]] = BOOKS,
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


def _round_robin(size: int, skip: set[tuple[str, str]] | None = None) -> list[betting.Match]:
    """Every home match of a double round robin of ``size`` teams, less those in ``skip``."""
    teams = [f"T{i}" for i in range(size)]
    pairs = [(h, a) for h in teams for a in teams if h != a and (h, a) not in (skip or set())]
    start = DAY - timedelta(days=len(pairs) + 1)
    return [_match(h, a, (1, 1), start + timedelta(days=i)) for i, (h, a) in enumerate(pairs)]


def test_the_records_count_teams_and_home_matches_in_each_division_and_season() -> None:
    records = flh.Records()
    records.read(
        [
            _match("A", "B", (2, 0), DAY - timedelta(days=14)),
            _match("B", "A", None, DAY - timedelta(days=7)),
            _match("A", "C", (0, 0), DAY - timedelta(days=3)),
            _match("A", "B", (1, 0), season="2223"),
            _match("A", "B", (1, 0), division="F2"),
        ]
    )
    assert records.teams[("P1", "2324")] == {"A", "B", "C"}
    assert records.homes[("P1", "2324", "A")] == 2
    # A fixture with no result still counts: it is in the schedule.
    assert records.homes[("P1", "2324", "B")] == 1
    assert ("P1", "2324", "C") not in records.homes
    assert records.homes[("P1", "2223", "A")] == 1
    assert records.homes[("F2", "2324", "A")] == 1
    assert records.seen == 5


def test_history_is_read_once() -> None:
    records = flh.Records()
    history = [_match("A", "B", day=DAY - timedelta(days=7))]
    records.read(history)
    records.read(history)
    assert records.homes[("P1", "2324", "A")] == 1
    history.append(_match("A", "C", day=DAY - timedelta(days=3)))
    records.read(history)
    assert records.homes[("P1", "2324", "A")] == 2
    assert records.seen == 2


def test_the_last_home_match_is_the_one_after_size_less_two() -> None:
    size = flh.MIN_TEAMS
    records = flh.Records()
    records.read(_round_robin(size, skip={("T0", "T1"), ("T2", "T1"), ("T2", "T3")}))
    # T0 played size - 2 home matches: its next home match is its last.
    assert records.last_home(_match("T0", "T1", None))
    # T2 played size - 3: one more home match is still to come after this one.
    assert not records.last_home(_match("T2", "T1", None))
    # T4 played all its size - 1 home matches.
    assert not records.last_home(_match("T4", "T1", None))
    # Another season or division has no matches read.
    assert not records.last_home(_match("T0", "T1", None, season="2425"))
    assert not records.last_home(_match("T0", "T1", None, division="F2"))


def test_a_division_smaller_than_the_least_size_is_never_bet() -> None:
    records = flh.Records()
    records.read(_round_robin(flh.MIN_TEAMS - 1, skip={("T0", "T1")}))
    assert not records.last_home(_match("T0", "T1", None))
    # The first round: two teams were seen, and a team with no home match has size - 2 = 0.
    early = flh.Records()
    early.read([_match("A", "B", day=DAY - timedelta(days=1))])
    assert not early.last_home(_match("C", "D", None))


def test_step_backs_only_the_home_team_in_its_last_home_match() -> None:
    history = _round_robin(flh.MIN_TEAMS, skip={("T0", "T1"), ("T2", "T3"), ("T2", "T4")})
    no_prices = _match("T5", "T6", None, books={})
    upcoming = [_match("T0", "T1", None), _match("T2", "T3", None), no_prices]
    forecasts, state = flh.step(history, upcoming, {"unit_stake": 0.01}, None)
    assert [fc.match_key for fc in forecasts] == [upcoming[0].key, upcoming[1].key]
    assert [fc.bets for fc in forecasts] == [(betting.Bet(0, 1.0, "WH", 2.1),), ()]
    assert state.seen == len(history)


def test_step_reads_its_state() -> None:
    state = flh.Records()
    state.teams[("P1", "2324")] = {f"T{i}" for i in range(flh.MIN_TEAMS)}
    state.homes[("P1", "2324", "T0")] = flh.MIN_TEAMS - 2
    forecasts, records = flh.step([], [_match("T0", "T1", None)], {}, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(0, 1.0, "WH", 2.1),)]
