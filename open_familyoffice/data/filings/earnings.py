"""Earnings releases and Bernard–Thomas seasonal EPS surprises (#567, #915).

A company furnishes each earnings release on an 8-K under Item 2.02. A release accepted on a
weekday before the 16:00 New York close can move that day's close. A later one, or one on a
weekend, moves the next weekday's close. The rule doesn't know exchange holidays, so a
release before a holiday points at the holiday's date.

At each release, :func:`release_bars` pairs the release with the company's ``eps_diluted_q``
filings from ``sec-xbrl`` as known then (#565). A later restatement doesn't count (#5189). The
seasonal random-walk change is this quarter minus the same quarter a year before. Dividing by
the standard deviation of the prior :data:`SUE_WINDOW` seasonal changes gives SUE (Bernard &
Thomas, 1989).
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from open_familyoffice.store.store import KNOWN, Bar, known_lines

NEW_YORK = ZoneInfo("America/New_York")
CLOSE = time(16)  # the New York close
FRIDAY = 4  # datetime.weekday's number for Friday
FIELDS = ("change", "sue")  # rule fields: raw seasonal EPS change and standardised surprise
EPS_FIELD = "eps_diluted_q"  # quarterly diluted EPS in sec-xbrl (#565)
RELEASE_ITEM = "8-K 2.02"  # Item 2.02 flag in sec-edgar (#567)
RELEASE_CLOSE = "8-K 2.02 close"  # POSIX time of the first reacting New York close (#567)
SUE_WINDOW = 8  # prior seasonal changes used for Bernard & Thomas's denominator
YEAR_DAYS = (350, 380)  # days between matching quarters across calendar and 52/53-week years
# The most days from a quarter's end to its release: the longest time the SEC gives a 10-K. The
# quarter before the one reported ends 90 days or more before the release (#4916).
MAX_REPORT_LAG = 90
# The most days between two period ends that companies file for one quarter (#5189). A 52/53-week
# company's quarter to 2016-05-01 is filed a year later as the quarter to 2016-04-30.
SAME_QUARTER = 14


def first_close(accepted: datetime) -> float:
    """The first New York close after a filing's acceptance time.

    Args:
        accepted: The acceptance time, with its zone.

    Returns:
        The close's time, in seconds since 1970 (UTC).
    """
    local = accepted.astimezone(NEW_YORK)
    day = local.date()
    if local.time() >= CLOSE:
        day += timedelta(days=1)  # too late for this day's close
    while day.weekday() > FRIDAY:
        day += timedelta(days=1)  # a weekend has no close
    return datetime.combine(day, CLOSE, NEW_YORK).timestamp()


def seasonal_changes(eps_bars: Sequence[Bar]) -> list[tuple[date, float]]:
    """Each quarter's seasonal diluted EPS change: this quarter less the same quarter last year.

    Matching quarters fall :data:`YEAR_DAYS` apart, covering calendar quarters and 52/53-week
    fiscal calendars alike.

    Args:
        eps_bars: Quarterly diluted EPS bars (``sec-xbrl/<cik>.eps_diluted_q``), in time order.

    Returns:
        ``(quarter_end, eps - eps_last_year)`` for every quarter with a year-ago match.
    """
    quarters = sorted(
        (date.fromisoformat(b.time[:10]), float(b.values["value"]))
        for b in eps_bars
        if "value" in b.values
    )
    out: list[tuple[date, float]] = []
    for idx, (day, eps) in enumerate(quarters):
        prior = [
            (prev_day, prev_eps)
            for prev_day, prev_eps in quarters[:idx]
            if YEAR_DAYS[0] <= (day - prev_day).days <= YEAR_DAYS[1]
        ]
        if prior:
            _, prev_eps = min(prior, key=lambda pair: abs((day - pair[0]).days - 365))
            out.append((day, eps - prev_eps))
    return out


def surprise(eps_bars: Sequence[Bar], window: int = SUE_WINDOW) -> dict[str, float] | None:
    """Latest seasonal EPS change and Bernard–Thomas SUE from ``eps_bars`` (#915).

    Args:
        eps_bars: Quarterly diluted EPS bars known at the evaluation moment.
        window: Prior seasonal changes whose sample standard deviation scales the change.

    Returns:
        ``{"change": delta}`` plus ``"sue": delta / sd`` when ``window`` prior changes exist
        and vary, or None when no quarter has a year-ago match.

    Raises:
        ValueError: ``window`` is under 2.
    """
    if window < 2:
        raise ValueError(f"window must be at least 2: {window}")
    changes = seasonal_changes(eps_bars)
    if not changes:
        return None
    delta = changes[-1][1]
    out: dict[str, float] = {"change": delta}
    if len(changes) > window:
        sd = statistics.stdev(c for _, c in changes[-window - 1 : -1])
        if sd > 0:
            out["sue"] = delta / sd
    return out


def at_release(
    release: Bar, eps_records: Sequence[dict[str, Any]], window: int = SUE_WINDOW
) -> dict[str, float] | None:
    """Seasonal EPS change and SUE at one 8-K Item 2.02 release using only filings known then.

    Args:
        release: An Item 2.02 bar from ``sec-edgar``.
        eps_records: Raw stored lines of ``sec-xbrl/<cik>.eps_diluted_q`` (with vintages).
        window: Prior seasonal changes for the SUE denominator.

    Returns:
        The surprise values as known at the reacting close, or None when unavailable.
    """
    react_ts = release.values.get(RELEASE_CLOSE)
    if RELEASE_ITEM not in release.values or react_ts is None:
        return None
    accept_day = date.fromisoformat(release.time[:10])
    latest = known_lines(list(eps_records), datetime.fromtimestamp(react_ts, tz=UTC))
    bars = [
        Bar(t, line["values"])
        for t, line in sorted(latest.items())
        if "value" in line["values"] and date.fromisoformat(t[:10]) < accept_day
    ]
    if not bars:
        return None
    if (accept_day - date.fromisoformat(bars[-1].time[:10])).days > MAX_REPORT_LAG:
        return None
    return surprise(bars, window)


def stamped(bars: Sequence[Bar]) -> list[tuple[str, float]]:
    """Each surprise bar's time, as text and in seconds since 1970 (#2354).

    Args:
        bars: Surprise bars from :func:`release_bars`, in time order.

    Returns:
        ``(time, seconds)`` for each bar, in the same order, as ``spincos.days_since`` reads.

    Examples:
        >>> stamped([Bar("1970-01-02T00:00:00+00:00", {"change": 1.0})])
        [('1970-01-02T00:00:00+00:00', 86400.0)]
    """
    return [(b.time, datetime.fromisoformat(b.time).timestamp()) for b in bars]


def _known(bar: Bar) -> float:
    """When a bar became public, in seconds since 1970, or 0 when it doesn't say.

    Args:
        bar: The bar.

    Returns:
        Its :data:`KNOWN`.
    """
    return bar.values.get(KNOWN, 0.0)


def _quarters(eps_bars: Sequence[Bar]) -> dict[date, list[tuple[float, Bar]]]:
    """Each quarter's vintages, under the period end that was filed first (#5189).

    A later filing can give a quarter another period end, :data:`SAME_QUARTER` days or fewer
    away. That is a restatement of the quarter, and not a new one.

    Args:
        eps_bars: Every vintage of each quarter, as :func:`release_bars` takes them.

    Returns:
        Each quarter's end, in time order, with when each vintage became public and its bar.
        The vintages are in the order that they became public, and each bar has the quarter's
        end as its time.
    """
    found: dict[date, list[tuple[float, Bar]]] = {}
    for bar in sorted(eps_bars, key=_known):
        if "value" not in bar.values:
            continue
        day = date.fromisoformat(bar.time[:10])
        end = min(found, key=lambda d: abs((day - d).days), default=day)
        if abs((day - end).days) > SAME_QUARTER:
            end = day
        found.setdefault(end, []).append((_known(bar), Bar(end.isoformat(), bar.values)))
    return dict(sorted(found.items()))


def release_bars(
    edgar_bars: Sequence[Bar], eps_bars: Sequence[Bar], window: int = SUE_WINDOW
) -> list[Bar]:
    """Build one surprise bar per Item 2.02 release, strictly point-in-time (#915).

    Each release pairs with the latest quarter ended within :data:`MAX_REPORT_LAG` days before
    its acceptance date. If the filing is known by the reacting close, the bar uses the reacting
    close timestamp. Otherwise it uses the filing's ``KNOWN`` time so no signal leaks ahead.
    A release whose quarter isn't filed yet has no bar: an older quarter never stands in (#4916).

    A company can restate a quarter later, such as last year's EPS in the next 10-Q. A quarter
    is known from its first vintage, and each bar uses each quarter's newest vintage at the
    bar's own time. So a restatement changes no bar from before it (#5189).

    Args:
        edgar_bars: ``sec-edgar`` bars visible at ``now``.
        eps_bars: Every vintage of ``sec-xbrl/<cik>.eps_diluted_q`` visible at ``now``
            (``feed.Lazy.vintages``). Of two vintages known at one time, the later in the list
            is the newer.
        window: Prior seasonal changes for the SUE denominator.

    Returns:
        Surprise bars with ``change`` (and ``sue`` when available), sorted by time.
    """
    releases = sorted(
        (b for b in edgar_bars if RELEASE_ITEM in b.values and RELEASE_CLOSE in b.values),
        key=lambda b: b.values[RELEASE_CLOSE],
    )
    vintages = _quarters(eps_bars)
    used: set[date] = set()
    out: list[Bar] = []
    # Pair each Item 2.02 release with its matching quarter using only filings known then.
    for rel in releases:
        accept_day = date.fromisoformat(rel.time[:10])
        react_ts = rel.values[RELEASE_CLOSE]
        fresh = [
            day
            for day in vintages
            if 0 < (accept_day - day).days <= MAX_REPORT_LAG and day not in used
        ]
        if not fresh:
            continue
        q_day = fresh[-1]
        at = max(react_ts, vintages[q_day][0][0])
        then = ([b for k, b in vintages[d] if k <= at] for d in vintages if d <= q_day)
        known_eps = [seen[-1] for seen in then if seen]
        vals = surprise(known_eps, window)
        if vals is not None:
            used.add(q_day)
            out.append(Bar(datetime.fromtimestamp(at, tz=UTC).isoformat(), vals))
    return sorted(out, key=lambda b: b.time)
