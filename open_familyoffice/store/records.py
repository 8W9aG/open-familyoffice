"""Visibility and latest-value rules for stored observation lines.

Each observation file holds append-only JSON lines ``{"time", "values", "seen_at"}``.
These helpers decide when each line became public (:func:`public`, :func:`known_times`,
:func:`known_lines`) and which line is each timestamp's latest value (:func:`latest_values`).
:func:`line_text` writes one line, and :func:`parsed_lines` reads a file's text.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timedelta
from typing import Any

KNOWN = "known"  # a value's field that says when it became public, in seconds since 1970


def public(line: dict[str, Any]) -> float:
    """When a line became public, with no back-fill delay: its :data:`KNOWN`, or its ``seen_at``.

    Args:
        line: A series' line (``Store.records``).

    Returns:
        The time, in seconds since 1970.
    """
    # Avoid parsing seen_at when KNOWN is already present on high-volume series.
    known = line["values"].get(KNOWN)
    if known is not None:
        return float(known)
    return float(datetime.fromisoformat(line["seen_at"]).timestamp())


def known_times(records: list[dict[str, Any]],
                delay: timedelta | None = None) -> list[tuple[float, dict[str, Any]]]:  # fmt: skip
    """Each line with when it became public: the one rule of when a value was public.

    A line with :data:`KNOWN` became public then, as FRED's vintages did (#295). Any other
    line became public at its ``seen_at``. With a back-fill ``delay``, the first line of each
    time became public earlier: at its own time plus ``delay``, if that came first. So a
    series' history from its first pull is visible to a backtest before that pull (#302). A
    later line, a revision, still counts from when it was seen.

    A late bar gets no delay, so it counts from when it was seen (#4181). It is a bar that a
    later pull adds between bars that the series held before that pull: the source had left it
    out. Two kinds of added bar keep the delay. A bar before the first one held extends the
    history to older years. And with a ``delay`` of 0, a bar's own time is when its source
    published it, such as an SEC filing's. A late pull doesn't make that value late.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        delay: How long after its own time a back-filled value was public, or None.

    Returns:
        Each line, in the order written, with the POSIX time when it became public.
    """
    if delay is None:
        return [(public(line), line) for line in records]
    first, out = set(), []
    pull = None  # pragma: no mutate, equivalent: the current pull's seen_at is never empty
    # The earliest and the latest bar so far, and the same before the current pull.
    span = held = (math.inf, -math.inf)
    for line in records:
        if line["seen_at"] != pull:
            pull, held = line["seen_at"], span
        time = line["time"]
        at = public(line)
        if time not in first:
            first.add(time)
            own = datetime.fromisoformat(time).timestamp()
            late = bool(delay) and held[0] < own < held[1]
            if not late and KNOWN not in line["values"]:
                at = min(at, own + delay.total_seconds())
            span = min(span[0], own), max(span[1], own)
        out.append((at, line))
    return out


def known_lines(records: list[dict[str, Any]], when: datetime,
                delay: timedelta | None = None) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Each time's line as it was known at ``when``, by :func:`known_times`' rule.

    For each time, the line that became public last, by ``when``, wins.

    Args:
        records: A series' lines, in the order written (``Store.records``).
        when: The moment of the reading, with a time zone.
        delay: How long after its own time a back-filled value was public, or None.

    Returns:
        Each time that has a line known by ``when``, and that line.
    """
    cutoff = when.timestamp()
    latest: dict[str, tuple[float, dict[str, Any]]] = {}
    for at, line in known_times(records, delay):
        time = line["time"]
        if at <= cutoff and (time not in latest or at >= latest[time][0]):
            latest[time] = (at, line)
    return {t: latest[t][1] for t in latest}


def latest_values(lines: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Each time's latest values from ``lines``: latest :data:`KNOWN` when present, else last line.

    Args:
        lines: A series' records, in the order written.

    Returns:
        Each time mapped to its latest values.
    """
    latest: dict[str, dict[str, float]] = {}
    for line in lines:
        time, values = line["time"], line["values"]
        prev = latest.get(time)
        if prev is not None and values.get(KNOWN, float("inf")) < prev.get(KNOWN, float("-inf")):
            continue
        latest[time] = values
    return latest


def _parsed(line: str, where: str) -> dict[str, Any]:
    """One line's record.

    Args:
        line: The line.
        where: Its file and number, for the error.

    Returns:
        The record.

    Raises:
        ValueError: The line isn't one JSON value.
    """
    try:
        return dict(json.loads(line))
    except json.JSONDecodeError as error:
        raise ValueError(f"{where}: {error}") from error


def parsed_lines(text: str, name: str) -> list[dict[str, Any]]:
    """The records of a JSON-lines file's text, parsed in one call.

    Python shares equal key strings only within one ``json.loads``. With a call for each line,
    each line held its own copy of every key, which took twice the memory (#3944).
    When a line isn't one JSON value, the error names the file and the line (:func:`_parsed`).

    Args:
        text: The file's text, one record a line.
        name: The file's name, for the error.

    Returns:
        The records, in order.
    """
    lines = text.splitlines()
    try:
        rows: list[dict[str, Any]] = json.loads(f"[{','.join(lines)}]")
    except json.JSONDecodeError:
        rows = []
    # The count finds what the commas hide: a line cut in two at a comma parses as one record.
    if len(rows) == len(lines):
        return rows
    return [_parsed(line, f"{name}, line {number}") for number, line in enumerate(lines, 1)]


def line_text(record: dict[str, Any]) -> str:
    """One record as a line of a JSON-lines file, with its newline.

    Args:
        record: The record, such as a series' line.

    Returns:
        The record's JSON, keys sorted, with no NaN or infinity, and a newline.
    """
    # Equivalent mutant: CPython json.dumps treats allow_nan=None as False.
    return json.dumps(record, sort_keys=True, allow_nan=False) + "\n"  # pragma: no mutate
