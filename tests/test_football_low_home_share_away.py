"""Tests for the low-home-share away football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football import football_low_home_share_away as flh

PARAMS = {"min_matches": 4, "min_seasons": 2, "min_gap": 0.03}
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}


def _odds(books: dict[str, tuple[float, float, float]]) -> dict[str, float]:
    return {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}


def _season(code: str, start: date, home_wins: int, matches: int = 4) -> list[betting.Match]:
    """``matches`` played D1 matches in ``code``; the first ``home_wins`` are home wins."""
    return [
        betting.Match(
            "D1",
            code,
            start + timedelta(days=i),
            f"H{i}",
            f"A{i}",
            *((2, 0) if i < home_wins else (0, 1)),
            {},
        )  # fmt: skip
        for i in range(matches)
    ]


def _fixture(season: str, played: date, books: dict | None = None) -> betting.Match:
    return betting.Match(
        "D1", season, played, "Home", "Away", None, None, _odds(BOOKS if books is None else books)
    )


def _history(last_home_wins: int) -> list[betting.Match]:
    """Two earlier seasons with a home share of 0.5, then a last season, all of 4 matches."""
    return (
        _season("9899", date(1998, 8, 1), 2)
        + _season("9900", date(1999, 8, 1), 2)
        + _season("0001", date(2000, 8, 1), last_home_wins)
    )


def test_read_orders_seasons_by_first_match_and_counts_home_wins() -> None:
    records = flh.Records()
    history = _history(1)
    records.read(history[:5])
    records.read(history)  # the second call reads only the new matches
    assert records.order["D1"] == ["9899", "9900", "0001"]
    assert records.played[("D1", "9899")] == 4
    assert records.home_won[("D1", "9899")] == 2
    assert records.home_won[("D1", "0001")] == 1
    assert records.seen == len(history)


def test_an_unplayed_match_adds_its_season_but_no_count() -> None:
    records = flh.Records()
    records.read([_fixture("0102", date(2001, 8, 1)), *_season("0102", date(2001, 8, 2), 1)])
    assert records.order["D1"] == ["0102"]
    assert records.played[("D1", "0102")] == 4  # the matches after the unplayed one count


def test_a_season_never_read_has_no_share() -> None:
    assert flh.Records().share("D1", "0102", 1) is None


@pytest.mark.parametrize(("min_matches", "share"), [(4, 0.25), (5, None)])
def test_a_season_with_too_few_matches_has_no_share(min_matches: int, share: float | None) -> None:
    records = flh.Records()
    records.read(_history(1))
    assert records.share("D1", "0001", min_matches) == share


def test_before_is_every_earlier_season_or_all_seasons_for_a_new_one() -> None:
    records = flh.Records()
    records.read(_history(1))
    assert records.before(_fixture("9900", date(1999, 9, 1))) == ["9899"]
    assert records.before(_fixture("0102", date(2001, 8, 1))) == ["9899", "9900", "0001"]
    other = betting.Match("E0", "0102", date(2001, 8, 1), "Home", "Away", None, None, {})
    assert records.before(other) == []


@pytest.mark.parametrize(
    ("last_home_wins", "gap", "bet"),
    [
        (1, 0.03, True),  # 0.25 against 0.5: far below
        (2, 0.03, False),  # 0.5 against 0.5: no fall
        (1, 0.25, True),  # exactly the gap below
        (1, 0.26, False),  # less than the gap below
    ],
)
def test_the_signal_needs_the_last_share_below_the_earlier_mean(
    last_home_wins: int, gap: float, bet: bool
) -> None:
    records = flh.Records()
    records.read(_history(last_home_wins))
    params = {**PARAMS, "min_gap": gap}
    assert flh.signal(_fixture("0102", date(2001, 8, 1)), records, params) is bet


def test_no_signal_without_seasons_a_last_share_or_enough_earlier_shares() -> None:
    records = flh.Records()
    fixture = _fixture("0102", date(2001, 8, 1))
    assert flh.signal(fixture, records, PARAMS) is False  # no season read
    records.read(_history(1))
    assert flh.signal(fixture, records, {**PARAMS, "min_seasons": 3}) is False
    short = flh.Records()
    short.read(
        _season("9899", date(1998, 8, 1), 2)
        + _season("9900", date(1999, 8, 1), 2)
        + _season("0001", date(2000, 8, 1), 0, matches=3)
    )
    assert flh.signal(fixture, short, PARAMS) is False  # the last season has too few matches
    sparse = flh.Records()
    sparse.read(
        _season("9899", date(1998, 8, 1), 2, matches=3)
        + _season("9900", date(1999, 8, 1), 2)
        + _season("0001", date(2000, 8, 1), 0)
    )
    assert flh.signal(fixture, sparse, PARAMS) is False  # one earlier season has no share
    assert flh.signal(fixture, sparse, {**PARAMS, "min_seasons": 1}) is True


def test_the_forecast_bets_the_away_team_at_the_best_price_only_with_the_signal() -> None:
    low, normal = flh.Records(), flh.Records()
    low.read(_history(1))
    normal.read(_history(2))
    fixture = _fixture("0102", date(2001, 8, 1), {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)})
    total = 0.45 + 0.28125 + 0.25
    probs = (0.45 / total, 0.28125 / total, 0.25 / total)
    bet = flh.forecast(fixture, low, PARAMS)
    assert bet is not None
    assert bet.match_key == ("2001-08-01", "Home", "Away")
    assert bet.probs == pytest.approx(probs)
    assert bet.bets == (betting.Bet(2, 1.0, "B365", 4.0),)
    none = flh.forecast(fixture, normal, PARAMS)
    assert none is not None
    assert none.probs == pytest.approx(probs)
    assert none.match_key == ("2001-08-01", "Home", "Away")
    assert none.bets == ()


def test_a_fixture_without_odds_has_no_forecast() -> None:
    records = flh.Records()
    records.read(_history(1))
    assert flh.forecast(_fixture("0102", date(2001, 8, 1), {}), records, PARAMS) is None


def test_step_keeps_its_records_and_drops_fixtures_without_odds() -> None:
    history = _history(1)
    fixtures = [_fixture("0102", date(2001, 8, 1)), _fixture("0102", date(2001, 8, 1), {})]
    found, records = flh.step(history[:6], fixtures, PARAMS)
    assert [len(fc.bets) for fc in found] == [0]  # the last season read has too few matches
    found, again = flh.step(history, fixtures, PARAMS, records)
    assert again is records
    assert [len(fc.bets) for fc in found] == [1]
