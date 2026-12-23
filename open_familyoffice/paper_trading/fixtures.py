"""An Odds API quote as the blind match that a betting rule decides on (#3252)."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from open_familyoffice.data import atp, odds_api
from open_familyoffice.data.markets import afl, football
from open_familyoffice.sports.matches import OUTCOMES, TWO_WAY, Match

AVERAGE = "Avg"  # football-data's code of the market average, which fixture() gives a quote


def season(kickoff: datetime) -> str:
    """football-data's code of the season of a kick-off, such as "2627" for 2026/27.

    Args:
        kickoff: The kick-off.

    Returns:
        The code. A season starts on 1 July.
    """
    start = kickoff.year if kickoff.month >= 7 else kickoff.year - 1
    return f"{start % 100:02d}{(start + 1) % 100:02d}"


def fixture(row: Mapping[str, Any], division: str) -> Match:
    """A quote's row as a blind match, with football-data's codes where a bookmaker has one.

    Args:
        row: A row of the odds table (:func:`odds_api.quotes`).
        division: The division's code.

    Returns:
        The match, with no goals, and each price keyed ``<book>.pre.<H|D|A>``. A bookmaker that
        football-data has is keyed by its code (:data:`odds_api.BOOKS`), and any other by its
        Odds API key, which no rule reads. The market average (:func:`odds_api.average`) is
        keyed ``Avg``, as football-data's, when enough bookmakers quote the match (#3594). A
        price that the quote doesn't have, such as AFL's draw, has no key. An AFL quote's teams
        get AFL Tables' names (:func:`afl.team`), so that the match joins the history (#3508).
        An ATP quote gets the sides of the ATP rows (:func:`atp.quote`), and the calendar year as
        its season (#3930).
    """
    if division == atp.DIVISION:
        row = atp.quote(row)
    kickoff = datetime.fromisoformat(row["kickoff"])
    found = {}
    for key, prices in row["books"].items():
        book = odds_api.BOOKS.get(key, key)
        # odds_api.quotes() keeps three prices for each bookmaker, so a mutant of strict is
        # equivalent.
        for outcome, price in zip(OUTCOMES, prices, strict=True):  # pragma: no mutate
            if price is not None:
                found[f"{book}.{football.PRE}.{outcome}"] = float(price)
    two_way = division in TWO_WAY
    if mean := odds_api.average(row["books"], two_way=two_way):
        # Both have three items, so a mutant of strict is equivalent.
        for outcome, price in zip(OUTCOMES, mean, strict=True):  # pragma: no mutate
            if price is not None:
                found[f"{AVERAGE}.{football.PRE}.{outcome}"] = price
    home, away = row["home"], row["away"]
    if division == afl.DIVISION:
        home, away = afl.team(home) or home, afl.team(away) or away
    code = str(kickoff.year) if division == atp.DIVISION else season(kickoff)
    return Match(division, code, kickoff.astimezone(UTC).date(), home, away,
                         None, None, found)  # fmt: skip
