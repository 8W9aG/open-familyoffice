"""The event study of the soccer loss effect, out of sample (#1912).

Edmans, García and Norli (2007) regress a country's daily return on its own lag, three world
returns and day dummies. The world returns are at t − 1, t and t + 1. They call it model 1.
The residual on the first trading day after a match is the match's abnormal return. #1912
registered the same test from 2005, with one change. The fit uses the days before each event
only, never later days. This module holds the pure steps. ``scripts/soccer_study.py`` reads
the prices and runs them.

- :func:`events`: each win or loss of a team in a cup, from
  :mod:`open_familyoffice.data.markets.cups`.
- :func:`series`: an instrument's log returns on its trading days, with the world's.
- :func:`design`: model 1's rows.
- :func:`abnormal`: the residual on one day, from a fit on the earlier days.
- :func:`summary`: the mean abnormal return, pooled and by date portfolio, with a one-sided
  test.
- :func:`trades`: the gross return of each trade of the two registered strategies, at the
  times that their rule acts (``open_familyoffice/rules/cup_reads.py``).
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
from scipy import stats

from open_familyoffice.data.markets import cups

START = date(2005, 1, 1)  # the first match of the registered test: after the paper's sample
MIN_FIT = 250  # the fewest earlier days that a fit needs
HOLIDAYS = 5  # model 1's holiday dummies: 1 to 5 weekdays with no trading before the day
WEEKDAYS = 4  # model 1's day dummies: Monday to Thursday
SPAN = 10  # the most days between two trading days, as over a long holiday such as Golden Week
LOCAL = timedelta(hours=14)  # added to a bar's UTC time, it gives the market's own date
WIN, LOSS = cups.WIN, cups.LOSS
NEW_YORK = ZoneInfo("America/New_York")  # a US fund's daily bar starts at 00:00 here


@dataclass(frozen=True)
class Event:
    """One win or loss of a national team in a cup."""

    team: str
    day: date  # the match's date at the venue
    result: float  # WIN or LOSS
    elimination: bool
    cup: str


@dataclass(frozen=True)
class Series:
    """An instrument's log returns on its trading days, with the world's on the same days."""

    days: tuple[date, ...]  # each return's trading day, from the second close on
    returns: tuple[float, ...]
    world: tuple[float, ...]  # the world index's log return over the same span


def events(matches: Sequence[cups.Match], teams: Iterable[str], start: date = START) -> list[Event]:
    """Each win and loss of ``teams`` in the cups from ``start``. A draw is no event.

    Args:
        matches: Every match of the cups (``cups.parse``).
        teams: The teams to keep.
        start: The first match date to keep.

    Returns:
        The events, by date, then team.
    """
    wanted = set(teams)
    out = []
    for edition in cups.editions(matches):
        for side in cups.sides(edition):
            got = cups.result(side)
            if side.team in wanted and side.match.day >= start and got and got[0] != cups.DRAWN:
                out.append(Event(side.team, side.match.day, got[0], side.elimination,
                                 side.match.cup))  # fmt: skip
    return sorted(out, key=lambda e: (e.day, e.team))


def local_day(time: str) -> date:
    """The market's own date of a daily bar that Yahoo stamps at the market's midnight.

    Take a market between UTC−10 and UTC+14. Its bar at local midnight is between 14 hours
    before and 10 hours after that midnight in UTC. So 14 hours after its UTC time is on its
    date.

    Args:
        time: The bar's time, ISO 8601 in UTC.

    Returns:
        The date.

    Examples:
        >>> local_day("2024-06-19T15:00:00+00:00")  # 00:00 in Tokyo on 20 June
        datetime.date(2024, 6, 20)
        >>> local_day("2024-06-20T04:00:00+00:00")  # 00:00 in New York on 20 June
        datetime.date(2024, 6, 20)
        >>> local_day("2024-12-19T11:00:00+00:00")  # 00:00 in Auckland on 20 December
        datetime.date(2024, 12, 20)
    """
    return (datetime.fromisoformat(time) + LOCAL).date()


def series(closes: Mapping[date, float], world: Mapping[date, float]) -> Series:
    """An instrument's log returns, with the world's over the same spans.

    The world's level on a day is its last close on or before that day.

    Args:
        closes: The instrument's closes, by its trading day.
        world: The world index's closes, by its trading day.

    Returns:
        The returns from the instrument's second close on. A day before the world's first
        close is left out.
    """
    world_days = sorted(world)

    def at(day: date) -> float | None:
        """The world's last close on or before a day.

        Args:
            day: The day.

        Returns:
            The close, or None before the world's first close.
        """
        i = bisect.bisect_right(world_days, day)
        return world[world_days[i - 1]] if i else None

    days = sorted(closes)  # a return needs the world's close on or before both of its days
    out_days, out_r, out_w = [], [], []
    for before, day in zip(days, days[1:], strict=False):
        a, b = at(before), at(day)
        if a is None or b is None:
            continue
        out_days.append(day)
        out_r.append(math.log(closes[day] / closes[before]))
        out_w.append(math.log(b / a))
    return Series(tuple(out_days), tuple(out_r), tuple(out_w))


def gap(before: date, day: date) -> int:
    """The weekdays strictly between two trading days: the holidays before ``day``.

    Args:
        before: The trading day before.
        day: The trading day.

    Returns:
        The count.

    Examples:
        >>> gap(date(2024, 6, 14), date(2024, 6, 17))  # Friday to Monday: no holiday
        0
        >>> gap(date(2024, 12, 24), date(2024, 12, 27))  # over 25 and 26 December
        2
    """
    return sum(1 for k in range(1, (day - before).days)
               if (before + timedelta(days=k)).weekday() < 5)  # fmt: skip


def design(s: Series) -> tuple[np.ndarray, np.ndarray, list[date]]:
    """Model 1's rows: from the second return to the one before the last.

    Each row has a constant and the instrument's return the day before. Then it has the
    world's return the day before, on the day and the day after. Last, it has a dummy for
    each of Monday to Thursday, and one for each count of 1 to 5 holidays before the day.

    Args:
        s: The instrument's returns.

    Returns:
        The rows, the returns that they explain, and each row's day.
    """
    rows, ys, days = [], [], []
    for t in range(1, len(s.days) - 1):
        day = s.days[t]
        weekday = [1.0 if day.weekday() == k else 0.0 for k in range(WEEKDAYS)]
        held = min(gap(s.days[t - 1], day), HOLIDAYS)
        holiday = [1.0 if held == k else 0.0 for k in range(1, HOLIDAYS + 1)]
        rows.append([1.0, s.returns[t - 1], s.world[t - 1], s.world[t], s.world[t + 1],
                     *weekday, *holiday])  # fmt: skip
        ys.append(s.returns[t])
        days.append(day)
    return np.array(rows), np.array(ys), days


def event_day(days: Sequence[date], match: date) -> int | None:
    """The index of the first trading day after a match's date, as in the paper.

    The trading day before it must be on or before the match's date, and at most
    :data:`SPAN` days before the event day. So a match before the first close, or in a gap
    of the data, has no event day.

    Args:
        days: The trading days, in order.
        match: The match's date.

    Returns:
        The index, or None when no trading day qualifies.

    Examples:
        >>> days = [date(2024, 6, 18), date(2024, 6, 19), date(2024, 6, 20)]
        >>> event_day(days, date(2024, 6, 19))
        2
        >>> event_day(days, date(2024, 6, 17)) is None  # before the first day
        True
        >>> event_day(days, date(2024, 6, 20)) is None  # no trading day after it
        True
    """
    i = bisect.bisect_right(days, match)
    if i == 0 or i == len(days) or (days[i] - days[i - 1]).days > SPAN:
        return None
    return i


def abnormal(x: np.ndarray, y: np.ndarray, fit: np.ndarray, t: int) -> float | None:
    """The residual of row ``t`` from model 1 fitted on the earlier rows that ``fit`` keeps.

    Args:
        x: The rows (:func:`design`).
        y: The returns that they explain.
        fit: For each row, whether it is a day with no event, which a fit may use.
        t: The row of the event.

    Returns:
        The abnormal return, or None with fewer than :data:`MIN_FIT` earlier days to fit.
    """
    keep = fit[:t]
    if int(keep.sum()) < MIN_FIT:
        return None
    beta = np.linalg.lstsq(x[:t][keep], y[:t][keep], rcond=None)[0]
    return float(y[t] - x[t] @ beta)


def _test(values: Sequence[float], side: float) -> dict[str, float | int]:
    """The mean of ``values`` with its standard error, t and one-sided p.

    Args:
        values: The values.
        side: The sign that the alternative expects: −1 for a fall, 1 for a rise.

    Returns:
        ``n``, ``mean``, ``se``, ``t`` and ``p``. With fewer than 2 values, ``se``, ``t`` and
        ``p`` are NaN.
    """
    n = len(values)
    mean = float(np.mean(values)) if n else math.nan
    if n < 2:
        return {"n": n, "mean": mean, "se": math.nan, "t": math.nan, "p": math.nan}
    se = float(np.std(values, ddof=1) / math.sqrt(n))
    t = mean / se if se > 0 else math.nan
    p = float(stats.t.sf(side * t, n - 1)) if se > 0 else math.nan
    return {"n": n, "mean": mean, "se": se, "t": t, "p": p}


def summary(found: Sequence[tuple[date, float]], side: float) -> dict[str, object]:
    """The abnormal returns' mean, pooled and by date portfolio, with one-sided tests.

    A date portfolio is the mean of the abnormal returns on one trading day, as in the
    paper's Table IV A. It treats the countries that share a day as one observation, so their
    correlation on that day doesn't inflate the t-statistic.

    Args:
        found: Each event's trading day and abnormal return.
        side: −1 when the alternative is a fall, 1 when it is a rise.

    Returns:
        ``pooled`` and ``dates``, each from :func:`_test`.
    """
    by: dict[date, list[float]] = {}
    for day, value in found:
        by.setdefault(day, []).append(value)
    portfolios = [float(np.mean(v)) for _, v in sorted(by.items())]
    return {"pooled": _test([v for _, v in found], side), "dates": _test(portfolios, side)}


def opens(day: date) -> float:
    """The time of a US fund's daily bar: 00:00 in New York on its day.

    Args:
        day: The trading day.

    Returns:
        The time, in POSIX seconds.

    Examples:
        >>> opens(date(2024, 6, 20))  # 04:00 UTC on 20 June
        1718856000.0
    """
    return datetime.combine(day, datetime.min.time(), NEW_YORK).timestamp()


def trades(closes: Mapping[date, float], sides: Iterable[cups.Side],
           ) -> dict[str, list[tuple[date, float]]]:  # fmt: skip
    """The gross return of each short trade of the two strategies on one US fund.

    Each trade sells at a close and buys back at the next, so its return is minus the fund's
    return over that session. ``both`` acts on the last bar ``d`` on or before the match's
    date, when the match is before the weekday after ``d``. The fixture must be public by
    ``d``'s start. ``loss`` acts on the first bar that starts once a loss is public.

    Args:
        closes: The fund's closes, by trading day.
        sides: Its team's sides of the matches.

    Returns:
        ``both`` and ``loss``: each trade's first day and gross return.
    """
    from open_familyoffice.rules.cup_reads import next_weekday  # the rule's own calendar

    days = sorted(closes)  # a return needs the world's close on or before both of its days
    stamps = [opens(d) for d in days]
    out: dict[str, list[tuple[date, float]]] = {"both": [], "loss": []}

    def session(i: int) -> float:
        """Minus the fund's return from close ``i`` to close ``i + 1``.

        Args:
            i: The index of the first close.

        Returns:
            The short's gross return.
        """
        return 1.0 - closes[days[i + 1]] / closes[days[i]]

    for side in sides:
        match = side.match.day
        i = bisect.bisect_right(days, match) - 1
        if 0 <= i < len(days) - 1 and match < next_weekday(days[i]) \
                and side.announced <= stamps[i]:  # fmt: skip
            out["both"].append((days[i], session(i)))
        got = cups.result(side)
        if got is None or got[0] != LOSS:
            continue
        j = bisect.bisect_left(stamps, side.public)
        if 0 < j < len(days) - 1:  # a loss before the first bar counts at no bar
            out["loss"].append((days[j], session(j)))
    return out


def signal(found: Sequence[tuple[date, float]]) -> dict[str, float | int]:
    """The trades' mean gross return, hit rate and t-statistic.

    Args:
        found: Each trade's day and gross return.

    Returns:
        ``n``, ``mean``, ``hit`` (the share above 0) and ``t``. NaN where no value exists.
    """
    values = [v for _, v in found]
    got = _test(values, 1.0)
    hit = float(np.mean([v > 0 for v in values])) if values else math.nan
    return {"n": got["n"], "mean": got["mean"], "hit": hit, "t": got["t"]}
