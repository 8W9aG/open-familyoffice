"""The match, bet and forecast types of the betting replay, and the two-way markets (#3508).

:mod:`betting` replays a rule on these types. A football match has three outcomes: home, draw
and away. Some markets have only two prices (:data:`TWO_WAY`). AFL's head-to-head market has a
home and an away price and no draw price. The outcome indices stay the same in every market:
0 is home, 1 is draw and 2 is away. So a :class:`Forecast` always has three probabilities, and
:attr:`Match.priced` says which outcomes have a price.

**A dead heat.** An AFL match can end level. AFL bookmakers then pay a head-to-head bet as a
dead heat. Half the stake is paid at the price, and the other half is lost. :func:`payoff` gives
this return, and :func:`settle` gives it from a result's index.

**A void bet.** A tennis match can end before its last set, or not start. A bookmaker then voids
some bets and returns the stake (#3930). :meth:`Match.void` says which:

- A walkover is void at every bookmaker.
- At Pinnacle, a retirement or a disqualification leaves the bet standing once one set is
  complete. Before that, the bet is void. This is from its `betting rules
  <https://www.pinnacle.com/en/future/betting-rules>`_, read on 2026-12-24.
- At bet365, a bet is void when the match isn't completed. bet365's own page can't be read by a
  program, so this rests on `Flashscore's table
  <https://www.flashscore.co.uk/betting/guide/tennis-retirement-rules/>`_. bet365 also has an offer
  that pays some of these bets in bet credits, which the replay leaves out.
- Every other bookmaker, and the market average, takes Pinnacle's rule.

Neither page gives the rules of earlier years, so the replay takes today's for every year.

**A decision at the start.** The history of some divisions has closing prices only
(:data:`AT_START`, #3982). A rule on such a division decides in the last hour before the start and
bets at the closing price. So the closing price is the price now, and :func:`from_row` gives it as
the match's ``pre`` price too. A rule then reads the same stage in every division, in the history
and in the upcoming match. :meth:`Match.blind` still removes the closing keys and the result. A bet
at the closing price has no closing line value, because it can't beat the price that it took.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from open_familyoffice.data import atp
from open_familyoffice.data.markets import afl, football

OUTCOMES = ("H", "D", "A")  # home win (0), draw (1), away win (2)
DRAW = 1  # the index of the draw
# The divisions whose head-to-head market has a home and an away price, and no draw price.
TWO_WAY = frozenset({"AFL", atp.DIVISION})
# The divisions whose rules decide at the start of a match, at its closing price (#3982).
AT_START = frozenset({atp.DIVISION})
# The bookmakers that void a bet on a match that isn't completed, however many sets were played.
VOID_UNLESS_COMPLETED = frozenset({"B365"})


@dataclass(frozen=True)
class Match:
    """One match from :mod:`open_familyoffice.data.markets.football`, or an AFL or ATP match.

    Attributes:
        division: Division code, such as ``"E0"``.
        season: Season code, such as ``"2324"``.
        played: Calendar date of the match.
        home: Home team name.
        away: Away team name.
        home_goals: Full-time home goals (points in AFL), or None before the result is known.
        away_goals: Full-time away goals (points in AFL), or None before the result is known.
        odds: Decimal odds keyed ``"<book>.<stage>.<H|D|A>"``. The ``pre`` stage is the price when
            the rule decides.
        home_shots: The home team's scoring shots, which are its goals plus its behinds in AFL.
            None before the result is known, and in a division whose rows don't give them.
        away_shots: The away team's scoring shots, or None.
        ended: How a tennis match ended, such as :data:`atp.RETIRED`. Every match of another sport
            is :data:`atp.COMPLETED`, and so is a match before its result.
        full_sets: The sets of a tennis match that were played to their end.
        best_of: The most sets that a tennis match can have, 3 or 5. None when the row doesn't say,
            and in every other sport. It is known before the match, so :meth:`blind` keeps it. A
            fixture of the paper trade doesn't have it yet.
    """

    division: str
    season: str
    played: date
    home: str
    away: str
    home_goals: int | None
    away_goals: int | None
    odds: Mapping[str, float]
    home_shots: int | None = None
    away_shots: int | None = None
    ended: str = atp.COMPLETED
    full_sets: int = 0
    best_of: int | None = None

    @property
    def key(self) -> tuple[str, str, str]:
        """Match key ``(date_iso, home, away)``."""
        return self.played.isoformat(), self.home, self.away

    @property
    def outcome(self) -> int | None:
        """Outcome index: 0 (home), 1 (draw), 2 (away), or None if unplayed."""
        if self.home_goals is None or self.away_goals is None:
            return None
        if self.home_goals > self.away_goals:
            return 0
        return 1 if self.home_goals == self.away_goals else 2

    @property
    def two_way(self) -> bool:
        """Whether the match's market has no draw price (:data:`TWO_WAY`)."""
        return self.division in TWO_WAY

    @property
    def at_start(self) -> bool:
        """Whether a rule decides on the match at its start (:data:`AT_START`)."""
        return self.division in AT_START

    @property
    def priced(self) -> tuple[int, ...]:
        """The outcome indices that have a price: ``(0, 2)`` in a two-way market, else all."""
        return (0, 2) if self.two_way else (0, 1, 2)

    def void(self, book: str) -> bool:
        """Whether a bookmaker voids a bet on this match and returns the stake.

        Args:
            book: Bookmaker code, such as ``"PS"``.

        Returns:
            True for a walkover, and for a match that ended early by the bookmaker's rule (see
            the module's notes).
        """
        if self.ended == atp.COMPLETED:
            return False
        if self.ended == atp.WALKOVER or book in VOID_UNLESS_COMPLETED:
            return True
        return self.full_sets == 0

    def three_way(self, book: str, stage: str) -> tuple[float, float, float] | None:
        """Three-way decimal odds ``(H, D, A)`` for ``book`` and ``stage``, or None.

        Args:
            book: Bookmaker code, such as ``"PS"`` or ``"Avg"``.
            stage: Odds stage, ``football.PRE`` or ``football.CLOSING``.

        Returns:
            ``(o_home, o_draw, o_away)``, or None if any price is missing or ``<= 1``.
        """
        vals = self._prices(book, stage, (0, 1, 2))
        return None if vals is None else (vals[0], vals[1], vals[2])

    def quote(self, book: str, stage: str) -> tuple[float, ...] | None:
        """The decimal odds of each outcome in :attr:`priced`, for ``book`` and ``stage``.

        Args:
            book: Bookmaker code.
            stage: Odds stage.

        Returns:
            ``(o_home, o_draw, o_away)``, or ``(o_home, o_away)`` in a two-way market. None if
            any of them is missing or ``<= 1``.
        """
        return self._prices(book, stage, self.priced)

    def _prices(self, book: str, stage: str, outcomes: tuple[int, ...]) -> tuple[float, ...] | None:
        """The prices of ``outcomes``, or None if any is missing, not finite or ``<= 1``.

        Args:
            book: Bookmaker code.
            stage: Odds stage.
            outcomes: The outcome indices.

        Returns:
            The prices, in the order of ``outcomes``, or None.
        """
        vals = [self.odds.get(f"{book}.{stage}.{OUTCOMES[o]}") for o in outcomes]
        if any(v is None or not math.isfinite(v) or v <= 1.0 for v in vals):
            return None
        return tuple(float(v) for v in vals)  # type: ignore[arg-type]

    def blind(self) -> Match:
        """Pre-match view: the result cleared, and only ``*.pre.*`` odds kept.

        Returns:
            A copy of this match with goals and scoring shots set to None, closing odds removed,
            and the fields that say how a tennis match ended at their defaults.
        """
        pre = {k: v for k, v in self.odds.items() if f".{football.PRE}." in k}
        return Match(self.division, self.season, self.played, self.home, self.away, None, None, pre,
                     best_of=self.best_of)  # fmt: skip


def season(kickoff: datetime, division: str) -> str:
    """The season of a kick-off, as the division's match table writes it.

    Args:
        kickoff: The kick-off.
        division: The division's code.

    Returns:
        football-data's code, such as "2627" for 2026/27. A football season starts on 1 July. An
        AFL or ATP season is one year, such as "2027", as its match rows have it (#3509).
    """
    if division in (afl.DIVISION, atp.DIVISION):
        return str(kickoff.year)
    start = kickoff.year if kickoff.month >= 7 else kickoff.year - 1
    return f"{start % 100:02d}{(start + 1) % 100:02d}"


def settle(outcome: int, result: int | None, price: float, two_way: bool) -> float:
    """The return on one unit staked on ``outcome`` at ``price``, given the match's result.

    Args:
        outcome: The outcome index of the bet.
        result: The outcome index of the result, or None before it is known.
        price: The bet's decimal odds.
        two_way: Whether the market has no draw price (:data:`TWO_WAY`).

    Returns:
        ``price - 1`` for a win. ``price / 2 - 1`` for a dead heat: a two-way match that ended
        level, which pays half the stake at the price. ``-1`` for a loss.
    """
    if result == outcome:
        return price - 1.0
    if two_way and result == DRAW:
        return price / 2.0 - 1.0
    return -1.0


def payoff(match: Match, outcome: int, price: float, book: str) -> float:
    """The return on one unit staked on ``outcome`` at ``price``, once ``match`` is played.

    Args:
        match: The completed match.
        outcome: The outcome index of the bet.
        price: The bet's decimal odds.
        book: The bookmaker's code, which decides whether the bet is void.

    Returns:
        :func:`settle`'s return for the match's result and market, or 0 for a void bet
        (:meth:`Match.void`).
    """
    if match.void(book):
        return 0.0
    return settle(outcome, match.outcome, price, match.two_way)


def two_way_scores(probs: tuple[float, ...]) -> tuple[float, float, float]:
    """A forecast's probabilities, scaled to the two outcomes of a two-way market.

    Args:
        probs: ``(p_home, p_draw, p_away)``.

    Returns:
        ``(p_home, 0, p_away)``, scaled to sum to 1. ``(0.5, 0, 0.5)`` when both are 0.
    """
    total = probs[0] + probs[2]
    if total <= 0:
        return 0.5, 0.0, 0.5
    return probs[0] / total, 0.0, probs[2] / total


@dataclass(frozen=True)
class Bet:
    """One fixed-odds bet placed on a match outcome before kickoff.

    Attributes:
        outcome: Outcome index (0=H, 1=D, 2=A).
        stake: Stake size in units (positive; multiplied by ``unit_stake`` of bankroll).
        bookmaker: Bookmaker code whose pre-match price was taken.
        odds: Decimal pre-match odds on ``outcome``.
    """

    outcome: int
    stake: float
    bookmaker: str
    odds: float


@dataclass(frozen=True)
class Forecast:
    """A strategy's probability forecast and optional bets on one upcoming match.

    Attributes:
        match_key: ``(date_iso, home, away)`` matching an upcoming fixture.
        probs: Predicted ``(p_home, p_draw, p_away)`` summing to 1. In a two-way market the
            replay scores only the home and away probabilities (:func:`two_way_scores`).
        bets: Bets placed on this match before kickoff.
    """

    match_key: tuple[str, str, str]
    probs: tuple[float, float, float]
    bets: tuple[Bet, ...] = ()


def _shots(quarters: Sequence[Sequence[int]] | None) -> int | None:
    """A team's scoring shots in a match, from its score at each quarter.

    Args:
        quarters: The team's ``[goals, behinds]`` at the end of each quarter, cumulative, as
            :func:`afl.rows <open_familyoffice.data.markets.afl.rows>` keeps them. Or None.

    Returns:
        Its goals plus its behinds at the end of the match, or None with no quarters.
    """
    return sum(quarters[-1]) if quarters else None


def _odds(row: Mapping[str, Any]) -> dict[str, float]:
    """A match row's prices, with the price now of a division that decides at the start.

    Args:
        row: Match row dict from :func:`football.read`.

    Returns:
        The row's ``odds``. In a division of :data:`AT_START`, each closing price is also there as
        the bookmaker's ``pre`` price.
    """
    found = dict(row.get("odds") or {})
    if row["division"] in AT_START:
        found |= {k.replace(f".{football.CLOSING}.", f".{football.PRE}."): v
                  for k, v in found.items()
                  if f".{football.CLOSING}." in k}  # fmt: skip
    return found


def from_row(row: Mapping[str, Any]) -> Match:
    """Convert one :mod:`football` match row dict into a :class:`Match`.

    Args:
        row: Match row dict from :func:`football.read`.

    Returns:
        The typed :class:`Match`.
    """
    return Match(str(row["division"]), str(row["season"]), date.fromisoformat(str(row["date"])),
                 str(row["home"]), str(row["away"]), row.get("home_goals"),
                 row.get("away_goals"), _odds(row),
                 _shots(row.get("home_quarters")), _shots(row.get("away_quarters")),
                 str(row.get("ended", atp.COMPLETED)), int(row.get("full_sets", 0)),
                 row.get("best_of"))  # fmt: skip
