"""The policy decisions of five central banks other than the Fed, as point-in-time events (#1399).

The banks are the ECB, the Bank of England, the Bank of Japan, the Bank of Canada and the
Reserve Bank of Australia (:data:`BANKS`). Each is a family of two series in
``macro-calendar``, in the shape of the FOMC's (:mod:`fomc`):

- ``<bank>.decision`` is each policy decision, at the time it was announced, with
  ``scheduled`` 1 or 0.
- ``<bank>.ahead`` is one bar for each weekday, at 00:00 in the bank's zone. Its ``days`` is
  the number of weekdays to the next scheduled decision known on that day. It is 1 on the
  eve and 0 on the day. It is :data:`fomc.NONE_KNOWN` when no decision is known. A rule
  can't see a bar whose time is still to come. So this series lets a rule act on the eve.

A scheduled decision is known from 00:00 on 1 January of its year, in the bank's zone. An
FOMC meeting is known the same way (:func:`known`). When the bank changed its schedule
after then, the decision is known from the day after the change. Each bank publishes its
schedule months before the year, but its pages don't record the day. An unscheduled
decision is at 00:00 of its day, unless the source gives its time. It is known only from
00:00 of the day after it. A decision whose known time is not before its own time is unscheduled.

A third series, ``<bank>.rate``, is the rate that each decision set (:mod:`banks.rates`).

:mod:`central_bank_pages` reads and parses each bank's pages. This module turns the
decisions into bars. It reads the pages once an hour, however many symbols a pull asks for.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from open_familyoffice.data.macro.fomc import NONE_KNOWN, weekdays
from open_familyoffice.store.store import KNOWN, Bar

ECB, BOE, BOJ, BOC, RBA = "ecb", "boe", "boj", "boc", "rba"
BANKS = (ECB, BOE, BOJ, BOC, RBA)  # the families of symbols in macro-calendar
SERIES = ("decision", "ahead")  # the series of each family that this module makes
RATE = "rate"  # the third, which banks/rates.py makes (#1624)
ZONES = {
    ECB: ZoneInfo("Europe/Berlin"), BOE: ZoneInfo("Europe/London"), BOJ: ZoneInfo("Asia/Tokyo"),
    BOC: ZoneInfo("America/Toronto"), RBA: ZoneInfo("Australia/Sydney"),
}  # fmt: skip


@dataclass(frozen=True)
class Decision:
    """One policy decision.

    Attributes:
        day: The day it was announced, in the bank's zone.
        at: The time it was announced, in the bank's zone, or None when the source gives no
            time for an unscheduled decision. Then the bar is at 00:00 of its day.
        scheduled: Whether it was on the bank's schedule before its year began.
        changed: The day of the last notice before the decision that changed the bank's
            schedule, or None. Then a scheduled decision is known only from the day after it.
    """

    day: date
    at: time | None
    scheduled: bool
    changed: date | None = None


def moment(bank: str, day: date, at: time) -> datetime:
    """A day and a time in a bank's zone, as an aware datetime.

    Args:
        bank: The bank, one of :data:`BANKS`.
        day: The day.
        at: The time.

    Returns:
        The moment.
    """
    return datetime.combine(day, at, tzinfo=ZONES[bank])


def known(bank: str, decision: Decision) -> datetime:
    """When a decision became known: from its schedule, or from the day after it.

    Args:
        bank: The bank.
        decision: The decision.

    Returns:
        00:00 on 1 January of its year, or 00:00 on the day after the last change of the
        schedule before it, for a scheduled decision. 00:00 on the day after it for an
        unscheduled one.
    """
    if not decision.scheduled:
        return moment(bank, decision.day + timedelta(days=1), time(0))
    start = date(decision.day.year, 1, 1)
    if decision.changed is not None:
        start = max(start, decision.changed + timedelta(days=1))
    return moment(bank, start, time(0))


def at(bank: str, decision: Decision) -> datetime:
    """When a decision was announced: at its time, or at 00:00 of its day when it has none.

    Args:
        bank: The bank.
        decision: The decision.

    Returns:
        The moment.
    """
    return moment(bank, decision.day, decision.at or time(0))


def ahead_of_time(bank: str, decision: Decision) -> bool:
    """Whether a decision was scheduled and known before it was announced.

    Args:
        bank: The bank.
        decision: The decision.

    Returns:
        True for a scheduled decision whose schedule was known before its time.
    """
    return decision.scheduled and known(bank, decision) < at(bank, decision)


def decisions(bank: str, found: Iterable[Decision]) -> list[Bar]:
    """Each decision as a bar, at its time, with ``scheduled`` and when it was known.

    Two decisions on one day are one bar, the later. A scheduled decision can be not known
    before its time, such as when a change of the schedule moved it to that day. Then its
    ``scheduled`` is 0.

    Args:
        bank: The bank.
        found: Its decisions.

    Returns:
        The bars, in time order.
    """
    out: dict[date, Bar] = {}
    for d in sorted(found, key=lambda d: at(bank, d)):
        scheduled = ahead_of_time(bank, d)
        seen = known(bank, d) if scheduled else moment(bank, d.day + timedelta(days=1), time(0))
        values = {"scheduled": float(scheduled), KNOWN: seen.timestamp()}
        out[d.day] = Bar(at(bank, d).astimezone(UTC).isoformat(), values)
    return [out[day] for day in sorted(out)]


def ahead(bank: str, found: Iterable[Decision], until: date) -> list[Bar]:
    """For each weekday, the weekdays to the next scheduled decision known on that day.

    A bar is at 00:00 in the bank's zone, from the first decision's day to ``until``. A
    decision counts on a day only when it was known by 00:00 that day (:func:`known`). An
    unscheduled decision never counts. The bars have no ``KNOWN`` field: each is known at its
    own time, as ``fomc.ahead`` is.

    Args:
        bank: The bank.
        found: Its decisions.
        until: The last day.

    Returns:
        The bars, in time order, each with ``days``.
    """
    every = sorted(found, key=lambda d: d.day)
    if not every:
        return []
    ahead_of = [(d.day, known(bank, d)) for d in every if ahead_of_time(bank, d)]
    out, i, day = [], 0, every[0].day
    while day <= until:
        while i < len(ahead_of) and ahead_of[i][0] < day:
            i += 1
        if day.weekday() < 5:
            start = moment(bank, day, time(0))
            target = next((d for d, seen in ahead_of[i:] if seen <= start), None)
            days = NONE_KNOWN if target is None else weekdays(day, target)
            out.append(Bar(start.astimezone(UTC).isoformat(), {"days": float(days)}))
        day += timedelta(days=1)
    return out


def check(bank: str, series: str) -> None:
    """Refuse a bank or a series that macro-calendar doesn't have.

    Args:
        bank: The bank.
        series: The series.

    Raises:
        ValueError: The bank isn't one of :data:`BANKS`, or the series one of :data:`SERIES`.
    """
    if bank not in BANKS or series not in SERIES:
        names = ", ".join(f"{b}.{s}" for b in BANKS for s in (*SERIES, RATE))
        raise ValueError(f"{bank}.{series} is not one of {names}")


def bars(bank: str, series: str, found: Iterable[Decision], now: datetime) -> list[Bar]:
    """One series of a bank: its decisions that have passed, or its countdown.

    Only decisions whose time has passed are kept as ``decision`` bars, because a decision
    still to come could move. ``ahead`` reads the ones to come as well.

    Args:
        bank: The bank, one of :data:`BANKS`.
        series: ``decision`` or ``ahead``.
        found: The bank's decisions, past and to come.
        now: The time of the pull.

    Returns:
        The bars. :func:`check` refuses a bank or a series that is unknown.
    """
    check(bank, series)
    found = list(found)
    if series == "ahead":
        return ahead(bank, found, now.astimezone(ZONES[bank]).date())
    return [bar for bar in decisions(bank, found) if datetime.fromisoformat(bar.time) <= now]


Read = Callable[[str], list[Decision]]  # reads one bank's decisions from its pages
_CACHE: dict[str, dict[str, list[Decision]]] = {}  # each bank's decisions, by the hour read


def load(bank: str, read: Read, now: datetime) -> list[Decision]:
    """A bank's decisions, read once an hour however many symbols a pull asks for.

    Args:
        bank: The bank.
        read: Reads one bank's decisions.
        now: The time of the pull.

    Returns:
        The decisions.
    """
    hour = now.strftime("%Y-%m-%dT%H")
    if hour not in _CACHE:
        _CACHE.clear()
        _CACHE[hour] = {}
    if bank not in _CACHE[hour]:
        _CACHE[hour][bank] = read(bank)
    return _CACHE[hour][bank]


def pull(bank: str, series: str, read: Read, now: datetime | None = None) -> list[Bar]:
    """One series' bars now (:func:`load`, :func:`bars`).

    Args:
        bank: The bank, such as "ecb".
        series: ``decision`` or ``ahead``.
        read: Reads one bank's decisions (:func:`central_bank_pages.read`).
        now: The time of the pull. The default is now.

    Returns:
        The bars. :func:`check` refuses a bank or a series that is unknown.
    """
    check(bank, series)
    now = now or datetime.now(UTC)
    return bars(bank, series, load(bank, read, now), now)
