"""Each Form 13F filer's opened, closed, increased, cut and amended positions (#3411).

``sec-13f-filers`` (:mod:`holdings`) keeps only a filer's opened and closed positions,
each with the same weight. This dataset reads the same SEC zips and adds three things:

- An *increase* or a *cut* of a position that the filer held in both reports. The test reads
  the position's share of the filer's reported portfolio. This share is the position's dollars
  over the dollars of every row of the report. A share that at least doubled (:data:`FACTOR`)
  is an increase. A share that at most halved is a cut. The test does not read the shares. A
  stock split multiplies every holder's shares, but it does not change the share.
- The *weight* of each event: the position's share of the filer's reported portfolio. For an
  opened position or an increase, it is the share after the event. For a closed position or a
  cut, it is the share before the event.
- An opened position that a NEW HOLDINGS amendment (13F-HR/A) discloses. A filer can ask the
  SEC to keep a position confidential, and an amendment discloses it later. Such a position is
  opened when the filer's original report for the quarter did not hold it. Its weight is its
  dollars over those of the original report and its amendments.

A bar is one event. Its fields:

- :data:`FILER`: the filer's central index key (CIK), as a float.
- :data:`SIGN`: +1 for an opened position or an increase, -1 for a closed one or a cut.
- :data:`KIND`: the kind of event. :data:`OPENED` is an opened or closed position.
  :data:`RESIZED` is an increase or a cut. :data:`AMENDED` is a position that an amendment
  opened.
- :data:`SHARES` and :data:`VALUE`: the shares and US dollars of the position. These are after
  the event, or before it for a closed position or a cut.
- :data:`WEIGHT`: the event's weight, from 0 to 1.

This module reads the original reports as :mod:`holdings` does, with the same quarters
and the same times. An amendment's bar sits at 00:00 UTC on its filing date. It is known from
00:00 UTC on the next day. An amendment gives no bars when its quarter has no original
report. It also gives none when its quarter is more than :data:`KEEP` quarters old.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from labinacan.progress import Progress

from open_familyoffice.data.filings import holdings
from open_familyoffice.data.markets.filers import holdings as fh
from open_familyoffice.store.store import KNOWN, Bar

DATASET = "sec-13f-filer-sizes"  # the dataset's registry id
FILER, SIGN, KIND, SHARES, VALUE, WEIGHT = "filer", "sign", "kind", "shares", "value", "weight"
OPENED, RESIZED, AMENDED = 0.0, 1.0, 2.0  # the kinds of event
FACTOR = 2.0  # an increase at least doubles the share of the portfolio; a cut at least halves it
# The quarters kept for each filer, for its amendments. The SEC keeps a position confidential
# for up to a year, so an amendment comes at most about four quarters late.
KEEP = 6

# Filing date, filer, sign, kind, shares, dollars and weight.
Row = tuple[str, int, float, float, float, float, float]
# A filer's quarter: its positions in the wanted CUSIPs, and the dollars of all its rows.
Quarter = tuple[dict[str, fh.Position], float]


@dataclass
class Built:
    """The bars of each wanted CUSIP, from the zips read up to now.

    Attributes:
        rows: Each CUSIP's rows, in the order of their reports.
        last: Each filer's last reported quarter, YYYY-MM-DD.
        quarters: Each filer's quarters, by the quarter's last day: its original report, with
            the positions that its amendments added.
    """

    rows: dict[str, list[Row]] = field(default_factory=dict)
    last: dict[int, str] = field(default_factory=dict)
    quarters: dict[int, dict[str, Quarter]] = field(default_factory=dict)


_built: dict[tuple[frozenset[str], str], Built] = {}  # by the wanted CUSIPs and the first zip


def clear() -> None:
    """Drop the bars built, so that the next pull reads the zips again."""
    _built.clear()


def _share(position: fh.Position, total: float) -> float:
    """A position's share of a report's dollars.

    Args:
        position: The position's shares and dollars.
        total: The dollars of every row of the report.

    Returns:
        The share, or 0 when the report has no dollars.
    """
    return position[1] / total if total > 0 else 0.0


def _event(old: fh.Position, new: fh.Position, before: float, after: float
           ) -> tuple[float, float, fh.Position, float] | None:  # fmt: skip
    """The event of one position from one quarter to the next, if it is one.

    Args:
        old: The shares and dollars in the quarter before.
        new: The shares and dollars now.
        before: The dollars of the report of the quarter before.
        after: The dollars of the report now.

    Returns:
        The sign, the kind, the position and the weight, or None when it is no event.
    """
    was, now = _share(old, before), _share(new, after)
    if (old[0] > 0) != (new[0] > 0):
        return (1.0, OPENED, new, now) if new[0] > 0 else (-1.0, OPENED, old, was)
    if old[0] <= 0 or was <= 0:
        return None  # held in neither report, or held at no dollars before
    if now >= FACTOR * was:
        return 1.0, RESIZED, new, now
    if now * FACTOR <= was:
        return -1.0, RESIZED, old, was
    return None


def _amend(built: Built, report: fh.Report) -> None:
    """Add the positions that a NEW HOLDINGS amendment opened.

    Args:
        built: The bars so far.
        report: The amendment.
    """
    kept = built.quarters.get(report.filer, {}).get(report.period)
    if kept is None:
        return  # no original report for the quarter
    held, total = kept
    total += report.total
    for cusip in sorted(report.positions):
        position = report.positions[cusip]
        if position[0] <= 0 or held.get(cusip, fh.NONE)[0] > 0:
            continue
        held[cusip] = position
        row = (report.filed, report.filer, 1.0, AMENDED, *position, _share(position, total))
        built.rows.setdefault(cusip, []).append(row)
    built.quarters[report.filer][report.period] = (held, total)


def replay(built: Built, reports: Iterable[fh.Report]) -> None:
    """Add the events of reports to ``built``.

    Args:
        built: The bars so far, with each filer's quarters.
        reports: The reports, in filing order.
    """
    for report in reports:
        if report.amended:
            _amend(built, report)
            continue
        last = built.last.get(report.filer)
        if last is not None and report.period <= last:
            continue  # a second report for a quarter, or an older quarter
        built.last[report.filer] = report.period
        quarters = built.quarters.setdefault(report.filer, {})
        before = quarters.get(last) if last is not None else None
        quarters[report.period] = (dict(report.positions), report.total)
        for stale in sorted(quarters)[:-KEEP]:
            del quarters[stale]
        if last is None or before is None or fh._next_quarter(last) != report.period:
            continue  # no quarter before to compare with
        held, total = before
        for cusip in sorted(set(held) | set(report.positions)):
            old, new = held.get(cusip, fh.NONE), report.positions.get(cusip, fh.NONE)
            if (found := _event(old, new, total, report.total)) is not None:
                sign, kind, (shares, value), weight = found
                row = (report.filed, report.filer, sign, kind, shares, value, weight)
                built.rows.setdefault(cusip, []).append(row)


def build(get: holdings.Get, wanted: frozenset[str], since: str = "") -> Built:
    """The bars of each wanted CUSIP, from the zips whose window ends on or after ``since``.

    Each process reads the zips once for each set of CUSIPs and each first zip.

    Args:
        get: Reads one SEC URL.
        wanted: The CUSIPs, in capitals.
        since: The first window end to read, YYYY-MM-DD, or "" for every zip.

    Returns:
        The bars built.
    """
    files = [(end, url) for end, url in holdings.catalog(get) if end >= since]
    key = (wanted, files[0][0] if files else "")
    if key not in _built:
        built = Built()
        # pragma: no mutate, equivalent: the label only names the bar on the terminal
        label = "13F zips read for the filers' position sizes"  # pragma: no mutate
        progress = Progress(label, len(files))
        for _end, url in files:
            progress.step()
            replay(built, fh.parse_zip(get(url), wanted))
        _built[key] = built
    return _built[key]


def bars(rows: Iterable[Row]) -> list[Bar]:
    """The bars of one CUSIP's rows, a microsecond apart within a day.

    Args:
        rows: Each row's filing date, filer, sign, kind, shares, dollars and weight.

    Returns:
        The bars, in time order: by day, then by filer, then in the order of the reports.
    """
    out: list[Bar] = []
    place: dict[str, int] = {}  # each day's next bar's microseconds
    for filed, filer, sign, kind, shares, value, weight in sorted(rows, key=lambda r: r[:2]):
        n = place.get(filed, 0)
        place[filed] = n + 1
        day = datetime.fromisoformat(filed).replace(tzinfo=UTC)
        known = (day + timedelta(days=1)).timestamp()
        values = {FILER: float(filer), SIGN: sign, KIND: kind, SHARES: shares, VALUE: value,
                  WEIGHT: weight, KNOWN: known}  # fmt: skip
        out.append(Bar((day + n * fh.TICK).isoformat(), values))
    return out


def _registered() -> frozenset[str]:
    """Each CUSIP that a ticker names in this dataset (:func:`holdings.registered`).

    Returns:
        The CUSIPs.
    """
    return fh.registered(DATASET)


def fetch(symbol: str, horizon: str, last: str | None, get: holdings.Get,
          wanted: Callable[[], frozenset[str]] = _registered) -> list[Bar]:  # fmt: skip
    """Pull one security's events: a bar for each.

    Args:
        symbol: The security's 9-character CUSIP, such as ``037833100``.
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last bar, or None for every zip from 2013.
        get: Reads one SEC URL, paced under the SEC's rate limit.
        wanted: Gives the CUSIPs to read together.

    Returns:
        The bars after ``last``, in time order.
    """
    del horizon  # a filing has no horizon
    cusip = holdings._cusip(symbol)
    since = ""
    if last:
        since = (datetime.fromisoformat(last) - fh.OVERLAP).date().isoformat()
    built = build(get, frozenset({cusip, *wanted()}), since)
    out = bars(built.rows.get(cusip, []))
    if last is None:
        return out
    after = datetime.fromisoformat(last)
    return [b for b in out if datetime.fromisoformat(b.time) > after]
