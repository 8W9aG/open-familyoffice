"""Tests for the high-away-share English football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import football_high_away_share_england as fha

PARAMS = {"min_matches": 4, "recent": 2, "min_seasons": 2, "min_gap": 0.02}
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _season(code: str, start: date, away_wins: int, matches: int = 4) -> list[betting.Match]:
    """``matches`` played E3 matches in ``code``; the first ``away_wins`` are away wins.

    The other matches are home wins, except the last, which is a draw when it is not an away
    win. A draw counts as played but not as an away win.
    """

    def goals(i: int) -> tuple[int, int]:
        if i < away_wins:
            return (0, 1)
        return (1, 1) if i == matches - 1 else (2, 0)

    return [
        betting.Match("E3", code, start + timedelta(days=i), f"H{i}", f"A{i}", *goals(i), {})
        for i in range(matches)
    ]


def _fixture(season: str, played: date, books: dict | None = None) -> betting.Match:
    return betting.Match(
        "E3", season, played, "Home", "Away", None, None, _odds(BOOKS if books is None else books)
    )


def _history(recent_away_wins: tuple[int, int]) -> list[betting.Match]:
    """Two earlier seasons with an away share of 0.25, then two recent seasons."""
    return (
        _season("9798", date(1997, 8, 1), 1)
        + _season("9899", date(1998, 8, 1), 1)
        + _season("9900", date(1999, 8, 1), recent_away_wins[0])
        + _season("0001", date(2000, 8, 1), recent_away_wins[1])
    )


def test_read_counts_away_wins_once_and_not_draws_or_unplayed_matches() -> None:
    records = fha.AwayRecords()
    history = [_fixture("9798", date(1997, 7, 31)), *_history((2, 3))]
    records.read(history[:6])
    records.read(history)  # the second call reads only the new matches
    assert records.away_won[("E3", "9798")] == 1
    assert records.away_won[("E3", "9900")] == 2
    assert records.away_won[("E3", "0001")] == 3
    assert records.played[("E3", "9798")] == 4
    assert records.home_won[("E3", "9798")] == 2  # the parent's counts still run
    assert records.seen == len(history)


def test_a_season_never_read_has_no_away_share() -> None:
    assert fha.AwayRecords().away_share("E3", "0102", 1) is None


@pytest.mark.parametrize(("min_matches", "share"), [(4, 0.75), (5, None)])
def test_a_season_with_too_few_matches_has_no_away_share(
    min_matches: int, share: float | None
) -> None:
    records = fha.AwayRecords()
    records.read(_history((2, 3)))
    assert records.away_share("E3", "0001", min_matches) == share


@pytest.mark.parametrize(
    ("recent", "gap", "bet"),
    [
        ((2, 2), 0.02, True),  # 0.5 against 0.25: far above
        ((1, 1), 0.02, False),  # 0.25 against 0.25: no rise
        ((2, 1), 0.125, True),  # 0.375 against 0.25: exactly the gap above
        ((2, 1), 0.126, False),  # less than the gap above
        ((0, 0), 0.02, False),  # below the earlier mean
    ],
)
def test_the_signal_needs_the_recent_mean_above_the_earlier_mean(
    recent: tuple[int, int], gap: float, bet: bool
) -> None:
    records = fha.AwayRecords()
    records.read(_history(recent))
    params = {**PARAMS, "min_gap": gap}
    assert fha.signal(_fixture("0102", date(2001, 8, 1)), records, params) is bet


def test_the_recent_mean_reads_every_recent_season_not_only_the_last() -> None:
    records = fha.AwayRecords()
    records.read(_history((0, 3)))  # recent mean 0.375; the last season alone is 0.75
    assert fha.signal(_fixture("0102", date(2001, 8, 1)), records, PARAMS) is True
    params = {**PARAMS, "min_gap": 0.2}
    assert fha.signal(_fixture("0102", date(2001, 8, 1)), records, params) is False
    one = {**params, "recent": 1, "min_seasons": 3}
    assert fha.signal(_fixture("0102", date(2001, 8, 1)), records, one) is True


def test_no_signal_without_enough_seasons_recent_shares_or_earlier_shares() -> None:
    fixture = _fixture("0102", date(2001, 8, 1))
    records = fha.AwayRecords()
    assert fha.signal(fixture, records, PARAMS) is False  # no season read
    records.read(_season("0001", date(2000, 8, 1), 3))
    assert fha.signal(fixture, records, {**PARAMS, "min_seasons": 0}) is False  # one season
    two = fha.AwayRecords()
    two.read(_history((2, 2))[8:])  # only the two recent seasons: no earlier mean
    assert fha.signal(fixture, two, {**PARAMS, "min_seasons": 0}) is False
    records = fha.AwayRecords()
    records.read(_history((2, 2)))
    assert fha.signal(fixture, records, {**PARAMS, "min_seasons": 3}) is False
    short = fha.AwayRecords()
    short.read(_history((2, 2))[:-1])  # the last season has 3 matches
    assert fha.signal(fixture, short, PARAMS) is False
    sparse = fha.AwayRecords()
    sparse.read(_season("9697", date(1996, 8, 1), 0, matches=3) + _history((2, 2)))
    assert fha.signal(fixture, sparse, {**PARAMS, "min_seasons": 3}) is False
    assert fha.signal(fixture, sparse, PARAMS) is True  # the season with no share is skipped


def test_the_forecast_bets_the_away_team_at_the_best_price_only_with_the_signal() -> None:
    high, normal = fha.AwayRecords(), fha.AwayRecords()
    high.read(_history((2, 2)))
    normal.read(_history((1, 1)))
    fixture = _fixture("0102", date(2001, 8, 1), {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)})
    total = 0.45 + 0.28125 + 0.25
    probs = (0.45 / total, 0.28125 / total, 0.25 / total)
    bet = fha.forecast(fixture, high, PARAMS)
    assert bet is not None
    assert bet.match_key == ("2001-08-01", "Home", "Away")
    assert bet.probs == pytest.approx(probs)
    assert bet.bets == (betting.Bet(2, 1.0, "B365", 4.0),)
    none = fha.forecast(fixture, normal, PARAMS)
    assert none is not None
    assert none.probs == pytest.approx(probs)
    assert none.match_key == ("2001-08-01", "Home", "Away")
    assert none.bets == ()


def test_a_fixture_without_odds_has_no_forecast() -> None:
    records = fha.AwayRecords()
    records.read(_history((2, 2)))
    assert fha.forecast(_fixture("0102", date(2001, 8, 1), {}), records, PARAMS) is None


def test_step_keeps_its_records_and_drops_fixtures_without_odds() -> None:
    history = _history((2, 2))
    fixtures = [_fixture("0102", date(2001, 8, 1)), _fixture("0102", date(2001, 8, 1), {})]
    found, records = fha.step(history[:14], fixtures, PARAMS)
    assert [len(fc.bets) for fc in found] == [0]  # the last season read has too few matches
    found, again = fha.step(history, fixtures, PARAMS, records)
    assert again is records
    assert [len(fc.bets) for fc in found] == [1]
