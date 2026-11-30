"""When a horizon is due: once in each of its calendar periods, in UTC.

The hourly tick (:mod:`open_familyoffice.tick`) asks whether a series needs a pull, or a
strategy needs to act. Each is due once in each period of its horizon: each hour, day, ISO
week, month or quarter. So a daily strategy acts at the first tick of each UTC day, whatever
the time of its last action. A tick that is late or missed doesn't shift the next one.
"""

from __future__ import annotations

from datetime import UTC, datetime

from open_familyoffice.units import HORIZONS

DAILY = "daily"  # the bars of every series, except an hourly unit's
HOURLY = "hourly"  # the bars of an hourly unit's series, which the store keeps apart (#840)
BAR_HORIZONS = (DAILY, HOURLY)  # the horizons that a series' bars can have


def period(when: datetime, horizon: str) -> tuple[int, ...]:
    """The calendar period of ``horizon`` that ``when`` falls in, in UTC.

    Args:
        when: A time with a time zone.
        horizon: One of :data:`open_familyoffice.units.HORIZONS`.

    Returns:
        The period, as a tuple that is equal for two times in the same period.

    Raises:
        ValueError: The horizon isn't one of HORIZONS.
    """
    t = when.astimezone(UTC)
    if horizon == "hourly":
        return (t.year, t.month, t.day, t.hour)
    if horizon == "daily":
        return (t.year, t.month, t.day)
    if horizon == "weekly":
        return tuple(t.isocalendar()[:2])
    if horizon == "monthly":
        return (t.year, t.month)
    if horizon == "quarterly":
        return (t.year, (t.month - 1) // 3)
    raise ValueError(f"{horizon!r} is not one of {', '.join(HORIZONS)}")


def due(last: datetime | None, horizon: str, now: datetime) -> bool:
    """Whether something last done at ``last`` is due again at ``now``.

    Args:
        last: When it was last done, or None if never.
        horizon: How often it is done: one of HORIZONS.
        now: The time of the tick.

    Returns:
        True when it was never done, or was last done in an earlier period.
    """
    return last is None or period(last, horizon) != period(now, horizon)


def finest(horizons: list[str]) -> str:
    """The most frequent of ``horizons``, such as "hourly" of "daily" and "hourly".

    Args:
        horizons: At least one of HORIZONS.

    Returns:
        The horizon that comes last in HORIZONS, which runs from quarterly to hourly.
    """
    return max(horizons, key=HORIZONS.index)


def bar_horizon(horizon: str) -> str:
    """The bars that a unit of this horizon reads: hourly for an hourly one, else daily.

    A daily, weekly, monthly or quarterly unit reads daily bars and acts once in each period
    of its horizon (#836). Only an hourly unit needs hourly bars (#840).

    Args:
        horizon: The unit's horizon (``units.HORIZONS``).

    Returns:
        :data:`HOURLY` or :data:`DAILY`.
    """
    return HOURLY if horizon == HOURLY else DAILY
