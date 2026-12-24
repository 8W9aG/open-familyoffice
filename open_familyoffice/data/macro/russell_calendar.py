"""The Russell US indexes' reconstitution events, from FTSE Russell's rules (#1685).

The first source is FTSE Russell's construction and methodology (v7.4, November 2026). The
others are its history of ground-rule updates and "Four decades of Russell reconstitution"
(May 2024). :func:`russell` gives ``market.russell`` (:mod:`market_events`).
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta

from open_familyoffice.data.macro.market_calendar import (
    Event,
    last_weekday,
    moment,
    rule_known,
    session_on_or_before,
    third_friday,
)
from open_familyoffice.data.macro.market_rules import Firsts, announced, at_close, last_friday
from open_familyoffice.data.macro.nyse_calendar import Calendar

RUSSELL = ("rank", "preliminary", "lockdown", "recon", "ipo", "december")
RUSSELL_FIRST = 2004  # the first year of market.russell
RUSSELL_LISTS_AT = time(18)  # the preliminary lists come after the close: an assumed time

# Russell's rank days from 2017 to 2022, when no rule gave them (FTSE Russell's schedules).
RANK_DAYS = (date(2017, 5, 12), date(2018, 5, 11), date(2019, 5, 10), date(2020, 5, 8),
             date(2021, 5, 7), date(2022, 5, 6))  # fmt: skip


def russell_june(year: int) -> date:
    """The day of June's reconstitution in a year, from the rule that held then.

    To 2006, it is the last Friday of June. From 2007, it is the Friday before when the last
    Friday falls on the 28th, 29th or 30th. From 2013, that holds only for the 29th or 30th.
    "Four decades of Russell reconstitution" dates that last change to 2013.

    Args:
        year: The year, from 2004.

    Returns:
        The Friday.
    """
    friday = last_friday(year, 6)
    late = 29 if year >= 2013 else 28  # the first day of June that moves it a week earlier
    if year >= 2007 and friday.day >= late:
        friday -= timedelta(days=7)
    return friday


class Russell:
    """The events of the Russell US indexes' reconstitution, built one year at a time.

    Attributes:
        cal: The calendar.
        firsts: The first years of its rules.
        out: The events so far.
    """

    def __init__(self, cal: Calendar) -> None:
        """Start with no events.

        Args:
            cal: The calendar.
        """
        self.cal, self.firsts = cal, Firsts.of(cal)
        self.out: list[Event] = []

    def close(self, day: date, base: datetime, **flags: float) -> None:
        """Add an event at the close of the session on or before a day.

        Args:
            day: The rule's day.
            base: When the rule's day is known.
            **flags: The fields of :data:`RUSSELL` that are 1.
        """
        session = session_on_or_before(self.cal, day)
        values = dict.fromkeys(RUSSELL, 0.0) | flags
        self.out.append(at_close(self.cal, self.firsts, day, session, base, values))

    def at(self, day: date, when: time, base: datetime, **flags: float) -> None:
        """Add an event at a time of a day, known from ``base`` or the rule's day.

        Args:
            day: The day.
            when: The time in ET.
            base: When the rule was announced.
            **flags: The fields of :data:`RUSSELL` that are 1.
        """
        values = dict.fromkeys(RUSSELL, 0.0) | flags
        self.out.append(Event(moment(day, when), max(rule_known(day), base), values))

    def june(self, year: int) -> None:
        """Add a year's rank day, lists, lock-down and reconstitution in June.

        Args:
            year: The year.
        """
        june = russell_june(year)
        first = 2004 if year < 2007 else 2007 if year < 2013 else 2013  # its rule's first year
        self.close(june, rule_known(june, first), recon=1.0, ipo=float(year > RUSSELL_FIRST))
        if year <= 2016:
            rank = last_weekday(year, 5)
            self.close(rank, rule_known(rank), rank=1.0)
        elif year >= 2023:
            rank = last_weekday(year, 4)
            self.close(rank, max(rule_known(rank), announced("russell_april")), rank=1.0)
            lists = june - timedelta(weeks=5)
            self.at(lists, RUSSELL_LISTS_AT, announced("russell_april"), preliminary=1.0)
        if year >= 2024:
            self.at(june - timedelta(days=18), time(0), announced("russell_lockdown"),
                    lockdown=1.0)  # fmt: skip

    def december(self, year: int) -> None:
        """Add a year's IPO additions, and from 2026 its events in December.

        Args:
            year: The year.
        """
        for m in (3, 9, 12) if year < 2026 else (3, 9):
            day = third_friday(year, m)
            if date(2004, 9, 1) <= day:
                self.close(day, rule_known(day, RUSSELL_FIRST), ipo=1.0)
        if year >= 2026:
            december = third_friday(year, 12) - timedelta(weeks=1)
            base = announced("russell_december")
            self.close(december, max(rule_known(december), base), recon=1.0, ipo=1.0,
                       december=1.0)  # fmt: skip
            rank = last_weekday(year, 10)
            self.close(rank, max(rule_known(rank), base), rank=1.0, december=1.0)
            lists = december - timedelta(weeks=4)
            self.at(lists, RUSSELL_LISTS_AT, base, preliminary=1.0, december=1.0)
            self.at(december - timedelta(days=11), time(0), base, lockdown=1.0, december=1.0)


def russell(cal: Calendar) -> list[Event]:
    """Each event of the Russell US indexes' reconstitution, from :data:`RUSSELL_FIRST`.

    - ``recon``, after the close: June's (:func:`russell_june`), and from 2026 December's on
      the second Friday of December, known from its announcement. June's has ``ipo`` from
      2005, as December's has.
    - ``rank``, at the close: the last session of May to 2016, of April from 2023, and of
      October from 2026. :data:`RANK_DAYS` gives 2017 to 2022, each known only from the
      day after.
    - ``preliminary``, at :data:`RUSSELL_LISTS_AT` on the fifth Friday before June's
      reconstitution from 2023, and the fourth Friday before December's.
    - ``lockdown``, at 00:00 ET on the Monday three weeks before June's reconstitution from
      2024, and two weeks before December's.
    - ``ipo``, after the close of the third Friday of March and September from September
      2004, and of December to 2025.

    Args:
        cal: The calendar.

    Returns:
        The events, in time order, each with the fields of :data:`RUSSELL`.
    """
    built = Russell(cal)
    for year in range(RUSSELL_FIRST, cal.end.year + 1):
        built.june(year)
        built.december(year)
    for rank in RANK_DAYS:  # no rule gave these, so each is known only from the day after
        built.close(rank, moment(rank + timedelta(days=1), time(0)), rank=1.0)
    return sorted((e for e in built.out if e.day <= cal.end), key=lambda e: e.at)
