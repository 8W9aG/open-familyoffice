"""OPEC's and OPEC+'s ministerial meetings as point-in-time events, with their decisions (#1403).

opec.org refuses automated reads. So its press releases were read once from archive.org's
copies, and :mod:`opec_table` holds what they say. A pull makes no request. The family has
three series in ``macro-calendar``:

- ``opec.meeting`` is each day on which ministers met. ``conference``, ``opec_plus`` and
  ``voluntary`` are 1 for each body that met (:data:`opec_table.BODIES`), else 0. It is
  known from the release that first gave its day, or when it was over if none did.
- ``opec.decision`` is what the meeting decided on production, known only when it was over.
  ``action`` is 1 to raise it, -1 to lower it and 0 to leave it. ``change`` is the size in
  million barrels a day, where the releases give one.
- ``opec.ahead`` is one bar for each weekday at 00:00 in Vienna. Its ``days`` is the number of
  weekdays to the next meeting known then, as in ``fomc.ahead``. A meeting that was moved
  counts on its old day until the notice of the move.

The releases give days and no times. So a meeting, a notice and a decision are each put at
the end of their day in Vienna, 24:00 (:func:`end`). That can be late, but not early. It is
usually 18:00 in New York, after the close of the US stock market.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from open_familyoffice.data.macro import fomc
from open_familyoffice.data.macro.energy.opec_table import BODIES, MEETINGS, WITHDRAWN, Meeting
from open_familyoffice.store.store import KNOWN, Bar

FAMILY = "opec"  # the family of symbols in macro-calendar
MEETING, DECISION, AHEAD = SERIES = ("meeting", "decision", "ahead")
VIENNA = ZoneInfo("Europe/Vienna")


def midnight(day: date) -> datetime:
    """The start of a day in Vienna.

    Args:
        day: The day.

    Returns:
        00:00 of the day.
    """
    return datetime.combine(day, time(0), tzinfo=VIENNA)


def end(day: date) -> datetime:
    """The end of a day in Vienna, when all that happened on it is public.

    Args:
        day: The day.

    Returns:
        00:00 of the day after it.
    """
    return midnight(day + timedelta(days=1))


def _bar(at: datetime, values: dict[str, float]) -> Bar:
    """A bar at a time.

    Args:
        at: The time.
        values: Its fields.

    Returns:
        The bar, with its time in UTC.
    """
    return Bar(at.astimezone(UTC).isoformat(), values)


def meetings(found: tuple[Meeting, ...]) -> list[Bar]:
    """Each day of a meeting as a bar.

    Args:
        found: The meetings.

    Returns:
        One bar for each day, in time order, with a flag for each body and :data:`KNOWN`. A
        day with two bodies is known from the first notice of either.
    """
    days: dict[date, list[Meeting]] = {}
    for m in sorted(found, key=lambda m: m.day):
        days.setdefault(m.day, []).append(m)
    out = []
    for day, held in days.items():
        flags = {body: float(any(m.body == body for m in held)) for body in BODIES}
        known = min(end(m.told or day) for m in held)
        out.append(_bar(end(day), flags | {KNOWN: known.timestamp()}))
    return out


def decisions(found: tuple[Meeting, ...]) -> list[Bar]:
    """Each decision on production as a bar, known at its own time.

    Args:
        found: The meetings. At most one of a day has an ``action``.

    Returns:
        The bars, in time order. ``change`` is left out where the releases give no size.
    """
    out = []
    for m in sorted(found, key=lambda m: m.day):
        if m.action is None:
            continue
        values = {"action": float(m.action)}
        if m.change is not None:
            values["change"] = m.change
        out.append(_bar(end(m.day), values | {KNOWN: end(m.day).timestamp()}))
    return out


def ahead(found: tuple[Meeting, ...], withdrawn: tuple[tuple[date, date, date], ...],
          until: date) -> list[Bar]:  # fmt: skip
    """For each weekday, the weekdays to the next meeting known at its start.

    After the table's newest meetings the count is :data:`fomc.NONE_KNOWN`. The series goes on
    to ``until``, because a rule reads the newest bar, and an old count would look current.

    Args:
        found: The meetings. One with no notice never counts.
        withdrawn: The days that were given up (:data:`opec_table.WITHDRAWN`).
        until: The last day.

    Returns:
        The bars, at 00:00 in Vienna, from the day after the first notice. ``days`` is 1 on the
        eve and 0 on the day.
    """
    plans = [(m.day, m.told, date.max) for m in found if m.told] + list(withdrawn)
    day, out = min(told for _, told, _ in plans) + timedelta(days=1), []
    while day <= until:
        if day.weekday() < 5:
            known = [plan for plan, told, dropped in plans if plan >= day and told < day <= dropped]
            days = fomc.weekdays(day, min(known)) if known else fomc.NONE_KNOWN
            out.append(_bar(midnight(day), {"days": float(days)}))
        day += timedelta(days=1)
    return out


def pull(series: str, last: str | None) -> list[Bar]:
    """One series' bars now.

    Args:
        series: One of :data:`SERIES`.
        last: Unused: the table is read whole, and the store keeps only what is new.

    Returns:
        The bars. A meeting that is not over yet is left out.

    Raises:
        ValueError: The family has no such series.
    """
    del last
    now = datetime.now(UTC)
    if series == AHEAD:
        return ahead(MEETINGS, WITHDRAWN, now.astimezone(VIENNA).date())
    if series not in SERIES:
        names = ", ".join(f"{FAMILY}.{name}" for name in SERIES)
        raise ValueError(f"{FAMILY + '.' + series!r} is not one of {names}")
    over = tuple(m for m in MEETINGS if end(m.day) <= now)
    return meetings(over) if series == MEETING else decisions(over)
