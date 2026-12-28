"""CME futures' expiries, notice days and rolls, and SPY's weekly expiries (#1723).

Each series is in ``macro-calendar``, in the market family (:mod:`market_events`). CME's site
refuses automated readers. So the rules come from CME's filings with the CFTC, on cftc.gov,
and each rule below names its filing.

- ``market.futures_expiry`` is the last trading day of each contract, from :data:`FIRST`. A
  bar has a field for each future in :data:`FUTURES`, 1 when a contract of it expires then.
  ES and NQ expire at 09:30 ET, when their index's special opening quotation is set
  (rule030416cmedcm003). The others are at 16:00 ET, later than each one's own last minute.
- ``market.futures_notice`` is each first notice day at 00:00 ET, the last business day
  before the contract month (:data:`NOTICE`). ``market.futures_position`` is the first
  position day, or first intention day, the business day before it (ptc08142617027).
- ``market.futures_roll`` is CME's customary roll day of ES and NQ at 00:00 ET, the Monday
  before the third Friday, with ``rolls`` 1. It starts in September 2022 (:data:`ROLL_FIRST`).
- ``market.btc_futures_expiry`` is the expiry of CME's bitcoin futures at 16:00 London time,
  with ``quarterly``. The source is Rule 35002.F (ptc120117cmedcm001).
- ``market.spy_weekly`` is each weekly expiry of SPY's options, with the fields and the rule
  of ``market.spx_weekly``, from Cboe's notices (:data:`SPY_WEEKLY`).
- ``market.ahead3`` is one bar for each weekday at 00:00 ET from :data:`FIRST`. It has the
  weekdays to the next event of each kind in :data:`AHEAD`, as ``market.ahead`` does.

**Business days.** A business day is a weekday that no rule of NYSE closes
(:func:`business`). An ad hoc closure of NYSE, such as Hurricane Sandy's, doesn't close
CME. So it moves only ES and NQ, which settle to an index of NYSE's stocks. The library's own
CME calendar counts the days on which Globex trades. That includes holidays such as Labor
Day, which are not business days in these rules.

An event is known from :func:`market_calendar.rule_known` of its day, or from when each
closure that moves it is known. LE's first notice day is left out, because the sources
disagree on it. CL's is left out because it comes after the expiry.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from open_familyoffice.data.macro.market_calendar import (
    CLOSE,
    LONDON,
    QUARTER_ENDS,
    Event,
    countdowns,
    first_years,
    known,
    last_weekday,
    moment,
    rule_known,
    session_on_or_before,
    third_friday,
)
from open_familyoffice.data.macro.market_rules import last_friday, months, weeklies
from open_familyoffice.data.macro.nyse_calendar import ET, Calendar
from open_familyoffice.store.store import Bar

FIRST = date(2010, 1, 1)  # near the oldest filings: 2008 for metals and 2009 for currencies
OPENING = time(9, 30)  # the special opening quotation, in ET
EVERY = tuple(range(1, 13))
METALS = (3, 5, 7, 9, 12)  # the contract months of SI, HG, ZC and ZW
EVEN = (2, 4, 6, 8, 10, 12)  # the contract months of GC and LE

ROLL_FIRST = date(2022, 9, 1)  # the first quarter for which every source gives the Monday
ROLL_KNOWN = date(2022, 6, 6)  # CME's notice of the Monday rule, as a secondary source dates it
BTC_FIRST = date(2018, 1, 1)  # the first contract's month
BTC_KNOWN = date(2017, 12, 1)  # the filing's day
BTC_AT = time(16)  # in London
BOXING_DAY = (12, 26)  # the one UK holiday that can be a last Friday and isn't NYSE's

# Each weekday's first SPY expiry and the day it was listed. Wednesday's is from Cboe's
# RG16-137, Monday's from its notice of February 2018, and Tuesday's and Thursday's from
# C2022111002. A first expiry that the notice doesn't give is a week after the listing. The
# press dates Friday's start to June 2010, so it counts from July.
SPY_WEEKLY = {
    4: (date(2010, 7, 2), date(2010, 7, 1)),
    2: (date(2016, 9, 7), date(2016, 8, 30)),
    0: (date(2018, 2, 26), date(2018, 2, 16)),
    1: (date(2022, 11, 15), date(2022, 11, 14)),
    3: (date(2022, 11, 17), date(2022, 11, 16)),
}


def business(cal: Calendar, day: date) -> bool:
    """Whether a day is a business day: a weekday that no rule of NYSE closes.

    Args:
        cal: NYSE's calendar.
        day: The day.

    Returns:
        True for a business day. An ad hoc closure is one.
    """
    return day.weekday() < 5 and cal.closed.get(day) is None


def back(cal: Calendar, day: date, count: int) -> date:
    """The business day that is a count of business days before a day.

    Args:
        cal: NYSE's calendar.
        day: The day.
        count: The count. With 0, it is the last business day on or before ``day``.

    Returns:
        The business day.
    """
    while not business(cal, day):
        day -= timedelta(days=1)
    for _ in range(count):
        day -= timedelta(days=1)
        while not business(cal, day):
            day -= timedelta(days=1)
    return day


def before(year: int, month: int) -> date:
    """The last calendar day before a month.

    Args:
        year: The year.
        month: The month.

    Returns:
        The day.
    """
    return date(year, month, 1) - timedelta(days=1)


def crude_anchor(year: int, month: int) -> date:
    """The 25th of the month before a contract month, from which CL's rule counts.

    Args:
        year: The contract's year.
        month: The contract's month.

    Returns:
        The day.
    """
    return before(year, month).replace(day=25)


def third_wednesday(year: int, month: int) -> date:
    """The third Wednesday of a month.

    Args:
        year: The year.
        month: The month.

    Returns:
        The day.
    """
    first = date(year, month, 1)
    return first + timedelta(days=(2 - first.weekday()) % 7 + 14)


@dataclass(frozen=True)
class Rule:
    """A future's last trading day in each contract month.

    Attributes:
        months: The contract months.
        anchor: The day from which the rule counts, by the contract's year and month.
        count: The business days back from the anchor's business day (:func:`back`).
        index: Whether the future settles to an index at NYSE's open. Then its last day is
            NYSE's last session on or before the anchor, and an ad hoc closure moves it.
    """

    months: tuple[int, ...]
    anchor: Callable[[int, int], date]
    count: int = 0
    index: bool = False


# Each future's rule. The filings are rule030416cmedcm003 (ES, NQ), ptc122315cbotdcm002 (ZN),
# rul111412nymex001 (CL, Rule 200102.F), rul062013nymexandcomex003 (metals, Rule 7A05),
# ptc082020cmedcm001 (LE, Rule 10102.H) and rul101509cme002 (6E). The CFTC's own rules give
# corn's (17 CFR Part 20), and brokers' pages give wheat the same one.
# ``euro`` is 6E: a field can't start with a digit.
FUTURES: Mapping[str, Rule] = {
    "es": Rule(QUARTER_ENDS, third_friday, index=True),
    "nq": Rule(QUARTER_ENDS, third_friday, index=True),
    "zn": Rule(QUARTER_ENDS, last_weekday, 7),
    "cl": Rule(EVERY, crude_anchor, 3),
    "gc": Rule(EVEN, last_weekday, 2),
    "si": Rule(METALS, last_weekday, 2),
    "hg": Rule(METALS, last_weekday, 2),
    "zc": Rule(METALS, lambda y, m: date(y, m, 14)),
    "zw": Rule(METALS, lambda y, m: date(y, m, 14)),
    "le": Rule(EVEN, last_weekday),
    "euro": Rule(QUARTER_ENDS, third_wednesday, 2),
}
NOTICE = ("zn", "gc", "si", "hg", "zc", "zw")  # the futures with a first notice day
AHEAD = (*(f"{name}_expiry" for name in FUTURES), *(f"{name}_notice" for name in NOTICE),
         "futures_roll", "btc_futures_expiry", "spy_weekly")  # fmt: skip


def counted(cal: Calendar, day: date, count: int, at: time) -> tuple[datetime, datetime]:
    """The time of a business day counted back from a day, and when it is known.

    Args:
        cal: NYSE's calendar.
        day: The day from which the count goes back.
        count: The business days back (:func:`back`).
        at: The event's time, in ET.

    Returns:
        The event's time, and :func:`rule_known` of ``day``, or when the last closure from
        the event's day to ``day`` is known, if that is later.
    """
    found = back(cal, day, count)
    return moment(found, at), max(rule_known(day), *moved_by(cal, found, day, adhoc=False))


def moved_by(cal: Calendar, start: date, end: date, *, adhoc: bool) -> list[datetime]:
    """When each closure from one day to another is known.

    Args:
        cal: NYSE's calendar.
        start: The first day.
        end: The last day.
        adhoc: Whether NYSE's ad hoc closures count too.

    Returns:
        The times. The first is :func:`rule_known` of ``start``, so the list is never empty.
    """
    first = first_years(cal.closed)
    return [rule_known(start)] + [known(d, name, first) for d, name in cal.closed.items()
                                  if start <= d <= end and (adhoc or name is not None)]  # fmt: skip


def expiry(cal: Calendar, rule: Rule, year: int, month: int) -> tuple[datetime, datetime]:
    """The time of a contract's expiry, and when it is known.

    Args:
        cal: NYSE's calendar.
        rule: The future's rule.
        year: The contract's year.
        month: The contract's month.

    Returns:
        The time and the known time.
    """
    day = rule.anchor(year, month)
    if not rule.index:
        return counted(cal, day, rule.count, CLOSE)
    session = session_on_or_before(cal, day)
    seen = max(rule_known(day), *moved_by(cal, session, day, adhoc=True))
    return moment(session, OPENING), seen


def merged(cal: Calendar, names: tuple[str, ...],
           found: list[tuple[str, tuple[datetime, datetime]]]) -> list[Event]:  # fmt: skip
    """Events of several futures, with one bar for each time.

    Args:
        cal: NYSE's calendar.
        names: The futures, each a field of every bar.
        found: Each event's future, time and known time.

    Returns:
        The events from :data:`FIRST` to the calendar's end, in time order. A field is 1 when
        the event is its future's. A bar is known when all of its events are.
    """
    out: dict[datetime, Event] = {}
    for name, (at, seen) in found:
        was = out.get(at, Event(at, seen, dict.fromkeys(names, 0.0)))
        out[at] = Event(at, max(seen, was.known), was.values | {name: 1.0})
    return [out[at] for at in sorted(out) if FIRST <= out[at].day <= cal.end]


def contracts(cal: Calendar, name: str) -> list[tuple[int, int]]:
    """The contract months of a future from :data:`FIRST` to the calendar's end.

    Args:
        cal: NYSE's calendar.
        name: The future, in :data:`FUTURES`.

    Returns:
        Each contract's year and month, in time order.
    """
    return months(cal, FIRST, FUTURES[name].months)


def expiries(cal: Calendar) -> list[Event]:
    """Each future's last trading days.

    Args:
        cal: NYSE's calendar.

    Returns:
        The events, with a field for each future in :data:`FUTURES`.
    """
    return merged(cal, tuple(FUTURES), [
        (name, expiry(cal, rule, y, m))
        for name, rule in FUTURES.items() for y, m in contracts(cal, name)])  # fmt: skip


def notices(cal: Calendar, count: int = 0) -> list[Event]:
    """Each future's first notice days, at 00:00 ET.

    Args:
        cal: NYSE's calendar.
        count: The business days before the notice day. With 1, the first position days.

    Returns:
        The events, with a field for each future in :data:`NOTICE`.
    """
    return merged(cal, NOTICE, [
        (name, counted(cal, before(y, m), count, time(0)))
        for name in NOTICE for y, m in contracts(cal, name)])  # fmt: skip


def positions(cal: Calendar) -> list[Event]:
    """Each future's first position days, the business day before its first notice day.

    Args:
        cal: NYSE's calendar.

    Returns:
        The events (:func:`notices`).
    """
    return notices(cal, 1)


def rolls(cal: Calendar) -> list[Event]:
    """CME's customary roll days of ES and NQ: the Monday before the third Friday.

    Args:
        cal: NYSE's calendar, for its end. No holiday falls on such a Monday.

    Returns:
        The events from :data:`ROLL_FIRST`, with ``rolls``.
    """
    days = [third_friday(y, m) - timedelta(days=4)
            for y, m in months(cal, ROLL_FIRST, QUARTER_ENDS)]  # fmt: skip
    return [Event(moment(day, time(0)), max(rule_known(day), moment(ROLL_KNOWN, time(0))),
                  {"rolls": 1.0}) for day in days if day <= cal.end]  # fmt: skip


def btc_expiries(cal: Calendar) -> list[Event]:
    """The expiries of CME's bitcoin futures, at 16:00 London time.

    Each is the last Friday of the month. A holiday in the UK or the US on that Friday
    moves it to the last day before that is a business day in both.

    Args:
        cal: NYSE's calendar.

    Returns:
        The events from :data:`BTC_FIRST`, with ``quarterly``.
    """
    out = []
    for y, m in months(cal, BTC_FIRST, EVERY):
        friday = last_friday(y, m)
        boxing = (friday.month, friday.day) == BOXING_DAY
        _, seen = counted(cal, friday, int(boxing), BTC_AT)
        day = back(cal, friday, int(boxing))
        out.append(Event(moment(day, BTC_AT, LONDON), max(seen, moment(BTC_KNOWN, time(0))),
                         {"quarterly": float(m in QUARTER_ENDS)}))  # fmt: skip
    return [e for e in out if e.day <= cal.end]


def spy_weeklies(cal: Calendar) -> list[Event]:
    """Each weekly expiry of SPY's options, at the session's close.

    Args:
        cal: NYSE's calendar.

    Returns:
        The events (:func:`market_rules.weeklies`), from :data:`SPY_WEEKLY`.
    """
    return weeklies(cal, SPY_WEEKLY)


EVENTS: Mapping[str, Callable[[Calendar], list[Event]]] = {
    "futures_expiry": expiries, "futures_notice": notices, "futures_position": positions,
    "futures_roll": rolls, "btc_futures_expiry": btc_expiries, "spy_weekly": spy_weeklies,
}  # fmt: skip
SERIES = (*EVENTS, "ahead3")


def kinds(cal: Calendar) -> dict[str, list[Event]]:
    """The events of each field of ``market.ahead3`` (:data:`AHEAD`).

    Args:
        cal: NYSE's calendar.

    Returns:
        The events of each field, by its name.
    """
    ends, notice = expiries(cal), notices(cal)
    return {
        **{f"{n}_expiry": [e for e in ends if e.values[n]] for n in FUTURES},
        **{f"{n}_notice": [e for e in notice if e.values[n]] for n in NOTICE},
        "futures_roll": rolls(cal), "btc_futures_expiry": btc_expiries(cal),
        "spy_weekly": spy_weeklies(cal),
    }  # fmt: skip


def bars(series: str, cal: Calendar, now: datetime) -> list[Bar]:
    """One series' bars: its events that have passed, or the countdown to the next ones.

    Args:
        series: One of :data:`SERIES`.
        cal: NYSE's calendar.
        now: The time of the pull.

    Returns:
        The bars, in time order.
    """
    if series == "ahead3":
        return countdowns(kinds(cal), AHEAD, FIRST, now.astimezone(ET).date())
    return [e.bar() for e in EVENTS[series](cal) if e.at <= now]
