"""Index reviews, VIX and weekly option expiries and crypto events, from their rules (#1685).

Each series is in ``macro-calendar``, in the family :data:`FAMILY`, beside #1394's. A
closure on NYSE's calendar moves each event on a session, as it moves ``market.expiry``.
Each rule holds only from the first event that its source gives. An event is known from
:func:`market_calendar.rule_known` of its day. It is never known before its source announced
the rule (:data:`ANNOUNCED`).

- ``market.sp_rebalance`` is S&P DJI's quarterly rebalance, from September 2016. It is after
  the close of the third Friday of March, June, September and December. The rule is from S&P
  DJI's press releases of 1 August 2016 and 4 September 2026. Its methodology PDF refuses
  automated fetches, so earlier years aren't checked. ``moved`` is 1 when a holiday moved it.
- ``market.msci_review`` is MSCI's index review, from November 2007. It is as of the close of
  the last business day of February, May, August and November. The source is MSCI's GIMI
  methodology of February 2020, sections 3.4.1 and 3.4.2. ``semiannual`` is 1 in May and
  November. A review on an early close is left out. MSCI moved such a review (November
  2025), so the rule doesn't give its day.
- ``market.vix_expiry`` is the final settlement of VIX futures and options (CFE Rule
  1202(b)). It is the Wednesday 30 days before the third Friday of the next month. When that
  Wednesday or that Friday is a holiday, it is the session before the Wednesday. Its bar is
  at 09:30 ET, the Special Opening Quotation, an assumed time. It starts after VIX futures
  began on 26 March 2004. ``moved`` is 1 when a holiday moved it.
- ``market.spx_weekly`` is each SPX Weeklys (SPXW) expiry at the session's close. Each
  weekday counts from its first expiry in Cboe's circulars (:data:`WEEKLY`). A holiday on a
  Monday moves its expiry to the next session. A holiday on another weekday moves it to the
  session before. Two expiries on one session are one bar. ``monday`` to ``friday`` are 1
  for the expiries on it. ``moved`` is 1 when a holiday moved one. The third Friday is left
  out, because it is the monthly expiry, ``market.expiry``.
- ``market.russell`` is each event of the Russell US indexes' reconstitution, from 2004
  (:func:`russell_calendar.russell`). ``rank``, ``preliminary``, ``lockdown``, ``recon`` and
  ``ipo`` say which events are on the bar. ``december`` is 1 for the second reconstitution,
  from 2026.
- ``market.deribit_expiry`` is Deribit's BTC option expiry each day at 08:00 UTC. It starts
  on 3 February 2020, when daily options started. ``weekly`` is 1 on a Friday. ``monthly`` is
  1 on the last Friday of a month. ``quarterly`` is 1 on the last Friday of March, June,
  September and December. Deribit has no holidays.
- ``market.btc_halving`` is each bitcoin halving at its block's time (:data:`HALVINGS`). It
  has ``height`` and ``reward``, the new reward in bitcoin. It is known only when the block
  is mined.
- ``market.ahead2`` is one bar for each weekday at 00:00 ET, as ``market.ahead`` is. It
  has the weekdays to the next event of each kind in :data:`AHEAD`. The halvings aren't in
  it, because each is known only when it happens.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, time, timedelta

from open_familyoffice.data.macro import market_calendar
from open_familyoffice.data.macro.market_calendar import (
    QUARTER_ENDS,
    Event,
    countdowns,
    known,
    last_weekday,
    load,
    moment,
    rule_known,
    session_on_or_before,
    third_friday,
)
from open_familyoffice.data.macro.market_rules import (
    VIX_FIRST,
    Firsts,
    announced,
    at_close,
    last_friday,
    months,
    session_on_or_after,
)
from open_familyoffice.data.macro.nyse_calendar import ET, Calendar, read
from open_familyoffice.data.macro.russell_calendar import russell
from open_familyoffice.store.store import Bar

FAMILY = market_calendar.FAMILY  # the family of symbols in macro-calendar

SERIES = ("sp_rebalance", "msci_review", "vix_expiry", "spx_weekly", "russell",
          "deribit_expiry", "btc_halving", "ahead2")  # fmt: skip
# The fields of market.ahead2, each the weekdays to the next event of its kind.
AHEAD = ("sp_rebalance", "msci_review", "vix_expiry", "spx_weekly", "russell_rank",
         "russell_preliminary", "russell_recon", "russell_ipo", "deribit_monthly",
         "deribit_quarterly")  # fmt: skip
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday")

SP_FIRST = date(2016, 9, 1)  # the first month of S&P's rebalance in this series
MSCI_FIRST = date(2007, 11, 1)  # the GIMI methodology's first review
MSCI_MONTHS = (2, 5, 8, 11)
MSCI_SEMIANNUAL = (5, 11)
VIX_AT = time(9, 30)  # the Special Opening Quotation, at the open: an assumed time
DERIBIT_FIRST = date(2020, 2, 3)  # Deribit's first daily BTC option
DERIBIT_AT = time(8)  # in UTC

# Each weekday's first SPXW expiry and the day it was listed, from Cboe's circulars. They are
# IC05-137 (Friday), RG16-024 (Wednesday), RG16-119 (Monday) and C2022041300 (the rest).
WEEKLY = {
    4: (date(2005, 11, 4), date(2005, 10, 28)),
    2: (date(2016, 3, 2), date(2016, 2, 23)),
    0: (date(2016, 8, 22), date(2016, 8, 15)),
    1: (date(2022, 4, 26), date(2022, 4, 18)),
    3: (date(2022, 5, 19), date(2022, 5, 11)),
}

# Each halving's block height, its time (the block header's, in UTC) and the new reward.
HALVINGS = (
    (210_000, datetime(2012, 11, 28, 15, 24, 38, tzinfo=UTC), 25.0),
    (420_000, datetime(2016, 7, 9, 16, 46, 13, tzinfo=UTC), 12.5),
    (630_000, datetime(2020, 5, 11, 19, 23, 43, tzinfo=UTC), 6.25),
    (840_000, datetime(2024, 4, 20, 0, 9, 27, tzinfo=UTC), 3.125),
)


def sp_rebalances(cal: Calendar) -> list[Event]:
    """S&P DJI's quarterly rebalance, at the close of the third Friday's session.

    Args:
        cal: The calendar.

    Returns:
        The events from :data:`SP_FIRST`, with ``moved``.
    """
    firsts = Firsts.of(cal)
    out = []
    for y, m in months(cal, SP_FIRST, QUARTER_ENDS):
        day = third_friday(y, m)
        session = session_on_or_before(cal, day)
        base = max(rule_known(day), announced("sp_rebalance"))
        out.append(at_close(cal, firsts, day, session, base, {"moved": float(session != day)}))
    return [e for e in out if e.day <= cal.end]


def msci_reviews(cal: Calendar) -> list[Event]:
    """MSCI's index reviews, as of the close of the last session of their months.

    Args:
        cal: The calendar.

    Returns:
        The events from :data:`MSCI_FIRST`, with ``semiannual``. A review whose session is an
        early close is left out.
    """
    firsts = Firsts.of(cal)
    out = []
    for y, m in months(cal, MSCI_FIRST, MSCI_MONTHS):
        day = last_weekday(y, m)
        session = session_on_or_before(cal, day)
        if session in cal.early:  # MSCI moved such a review: the rule doesn't give its day
            continue
        values = {"semiannual": float(m in MSCI_SEMIANNUAL)}
        out.append(at_close(cal, firsts, day, session, rule_known(day, MSCI_FIRST.year), values))
    return [e for e in out if e.day <= cal.end]


def vix_expiries(cal: Calendar) -> list[Event]:
    """The final settlement of VIX futures and options, at the open (:data:`VIX_AT`).

    It is the Wednesday 30 days before the third Friday of the next month. When the Wednesday
    or the Friday is a holiday, it is the session before the Wednesday.

    Args:
        cal: The calendar.

    Returns:
        The events after :data:`VIX_FIRST`, with ``moved``, each known when each closure
        that moves it is known.
    """
    firsts = Firsts.of(cal)
    out = []
    for y, m in months(cal, VIX_FIRST, tuple(range(1, 13))):
        friday = third_friday(y + m // 12, m % 12 + 1)
        wednesday = friday - timedelta(days=30)
        if wednesday <= VIX_FIRST or friday > cal.end:
            continue
        moved = wednesday in cal.closed or friday in cal.closed
        session = session_on_or_before(cal, wednesday - timedelta(days=1) if moved else wednesday)
        seen = [max(rule_known(wednesday), announced("vix_expiry"))]
        seen += [known(d, cal.closed[d], firsts.closed) for d in cal.closed
                 if session <= d <= wednesday or d == friday]  # fmt: skip
        out.append(Event(moment(session, VIX_AT), max(seen), {"moved": float(moved)}))
    return out


def spx_weeklies(cal: Calendar) -> list[Event]:
    """Each SPXW expiry, at the session's close, with one bar for each session.

    Args:
        cal: The calendar.

    Returns:
        The events, in time order, with ``monday`` to ``friday`` and ``moved``.
    """
    firsts = Firsts.of(cal)
    found: dict[date, Event] = {}
    day = min(first for first, _ in WEEKLY.values())
    while day <= cal.end:
        weekday = day.weekday()
        if weekday in WEEKLY and day >= WEEKLY[weekday][0] and day != third_friday(
                day.year, day.month):  # fmt: skip
            move = session_on_or_after if weekday == 0 else session_on_or_before
            session = move(cal, day)
            base = max(rule_known(day), moment(WEEKLY[weekday][1], time(0)))
            values = dict.fromkeys(WEEKDAYS, 0.0) | {
                WEEKDAYS[weekday]: 1.0,
                "moved": float(session != day),
            }
            event = at_close(cal, firsts, day, session, base, values)
            if session in found:  # two expiries on one session are one
                was = found[session]
                values = {k: max(v, was.values[k]) for k, v in event.values.items()}
                event = Event(event.at, max(event.known, was.known), values)
            found[session] = event
        day += timedelta(days=1)
    return [found[d] for d in sorted(found) if d <= cal.end]


def deribit_expiries(cal: Calendar) -> list[Event]:
    """Deribit's BTC option expiry each day at 08:00 UTC, from :data:`DERIBIT_FIRST`.

    Args:
        cal: The calendar, for its end only: Deribit has no holidays.

    Returns:
        The events, with ``weekly``, ``monthly`` and ``quarterly``.
    """
    out, day = [], DERIBIT_FIRST
    while day <= cal.end:
        friday = day.weekday() == 4
        last = friday and day == last_friday(day.year, day.month)
        values = {"weekly": float(friday), "monthly": float(last),
                  "quarterly": float(last and day.month in QUARTER_ENDS)}  # fmt: skip
        seen = max(rule_known(day), announced("deribit_expiry"))
        out.append(Event(datetime.combine(day, DERIBIT_AT, tzinfo=UTC), seen, values))
        day += timedelta(days=1)
    return out


def btc_halvings(cal: Calendar) -> list[Event]:
    """Each bitcoin halving at its block's time, known only then (:data:`HALVINGS`).

    Args:
        cal: The calendar, unused: a halving is known only when it happens.

    Returns:
        The events, with ``height`` and ``reward``.
    """
    del cal  # a halving follows no calendar
    return [Event(at, at, {"height": float(height), "reward": reward})
            for height, at, reward in HALVINGS]  # fmt: skip


def kinds(cal: Calendar) -> dict[str, list[Event]]:
    """The events of each field of ``market.ahead2`` (:data:`AHEAD`).

    Args:
        cal: The calendar.

    Returns:
        The events of each field, by its name.
    """
    found = russell(cal)
    deribit = deribit_expiries(cal)
    return {
        "sp_rebalance": sp_rebalances(cal), "msci_review": msci_reviews(cal),
        "vix_expiry": vix_expiries(cal), "spx_weekly": spx_weeklies(cal),
        "russell_rank": [e for e in found if e.values["rank"]],
        "russell_preliminary": [e for e in found if e.values["preliminary"]],
        "russell_recon": [e for e in found if e.values["recon"]],
        "russell_ipo": [e for e in found if e.values["ipo"]],
        "deribit_monthly": [e for e in deribit if e.values["monthly"]],
        "deribit_quarterly": [e for e in deribit if e.values["quarterly"]],
    }  # fmt: skip


EVENTS: Mapping[str, Callable[[Calendar], list[Event]]] = {
    "sp_rebalance": sp_rebalances, "msci_review": msci_reviews, "vix_expiry": vix_expiries,
    "spx_weekly": spx_weeklies, "russell": russell, "deribit_expiry": deribit_expiries,
    "btc_halving": btc_halvings,
}  # fmt: skip
AHEAD_FIRST = VIX_FIRST  # market.ahead2's first day: the first of its kinds' events


def bars(series: str, cal: Calendar, now: datetime) -> list[Bar]:
    """One series' bars: its events that have passed, or the countdown to the next ones.

    Args:
        series: One of :data:`SERIES`.
        cal: The calendar.
        now: The time of the pull.

    Returns:
        The bars, in time order.

    Raises:
        ValueError: The series isn't one of :data:`SERIES`.
    """
    if series not in SERIES:
        names = ", ".join(f"{FAMILY}.{s}" for s in SERIES)
        raise ValueError(f"{FAMILY}.{series} is not one of {names}")
    if series == "ahead2":
        return countdowns(kinds(cal), AHEAD, AHEAD_FIRST, now.astimezone(ET).date())
    return [e.bar() for e in EVENTS[series](cal) if e.at <= now]


def pull(series: str, now: datetime | None = None,
         reader: Callable[[date], Calendar] = read) -> list[Bar]:  # fmt: skip
    """One series of the market family now, this module's or #1394's.

    Args:
        series: One of :data:`SERIES` (:func:`market_calendar.load`, :func:`bars`), or of
            :data:`market_calendar.SERIES` (:func:`market_calendar.pull`).
        now: The time of the pull. The default is now.
        reader: Reads the calendar (:func:`market_calendar.read`).

    Returns:
        The bars. :func:`market_calendar.pull` refuses a series that is in neither.
    """
    if series not in SERIES:
        return market_calendar.pull(series, now, reader)
    now = now or datetime.now(UTC)
    return bars(series, load(now, reader), now)
