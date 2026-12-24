"""Each strategy's run, read back from its backtest record, on one daily calendar (#3483).

A record (``backtests/<id>.json``) keeps each period's end, its net return, its bill return
and, from #3483, its exposure. That is all that the shared pool of sleeves needs
(:mod:`pooling.sleeve_pool`). So the climb reads every strategy from its record, of every
kind, with no new simulation.

The calendar is one row a day, by the UTC date of a period's end. An hourly strategy's day
adds its hours' returns over the bills, and asks for its largest exposure of the day. So it
holds capital for the whole day, which is the cautious side.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from open_familyoffice.evaluation.evaluation import EXPOSURES

COVER = 0.9  # the least share of the climb's window that a sleeve's dates must span
CONTROLS = ("-hashed", "-random")  # the endings of the ids of controls, which choose at random


@dataclass(frozen=True)
class Sleeve:
    """One strategy's run on its own days.

    Attributes:
        days: The UTC date of each of its periods' ends, as ``YYYY-MM-DD``, in order.
        excess: Each period's net return over the bills.
        exposures: Each period's exposure: its gross weight, or its stake over its bankroll.
        label: Its record's verdict.
    """

    days: tuple[str, ...]
    excess: tuple[float, ...]
    exposures: tuple[float, ...]
    label: str


def from_record(record: Mapping[str, Any]) -> Sleeve | None:
    """A strategy's sleeve, from its backtest record.

    Args:
        record: The record, as ``backtests/<id>.json`` holds it.

    Returns:
        The sleeve, one period a day. None when the record has no series or no exposures,
        as a record before #3483 has.
    """
    series, exposures = record.get("series") or [], record.get(EXPOSURES) or []
    if not series or len(exposures) != len(series):
        return None
    bills = record.get("bills") or [0.0] * len(series)
    days: dict[str, list[float]] = {}
    for (end, net, _bench), bill, used in zip(series, bills, exposures, strict=True):
        day = days.setdefault(str(end)[:10], [0.0, 0.0])
        day[0] += float(net) - float(bill)
        day[1] = max(day[1], float(used))
    order = sorted(days)
    return Sleeve(tuple(order), tuple(days[d][0] for d in order),
                  tuple(days[d][1] for d in order), str(record.get("verdict", "")))  # fmt: skip


def load(folder: Path, ids: Iterable[str]) -> tuple[dict[str, Sleeve], list[str]]:
    """Each strategy's sleeve from its record in ``folder``.

    Args:
        folder: The records' folder, ``backtests/``.
        ids: The strategies' ids.

    Returns:
        Each sleeve, by its id, and the ids left out: with no record, or a record with no
        exposures.
    """
    found: dict[str, Sleeve] = {}
    left: list[str] = []
    for sid in ids:
        path = folder / f"{sid}.json"
        sleeve = from_record(json.loads(path.read_text())) if path.exists() else None
        if sleeve is None:
            left.append(sid)
        else:
            found[sid] = sleeve
    return found, left


def is_control(strategy: str) -> bool:
    """Whether a strategy is a family's control, which chooses at random.

    A control trades by its family's rule, with no skill in the choice. So a climb that can
    choose one would hold luck. The registry names each control by its ending.

    Args:
        strategy: The strategy's id.

    Returns:
        True for a control.

    Examples:
        >>> is_control("insider-copy-hashed"), is_control("insider-copy-skilled")
        (True, False)
    """
    return strategy.endswith(CONTROLS)


def since(sleeve: Sleeve, first: str) -> Sleeve | None:
    """The sleeve from the date ``first`` on.

    Args:
        sleeve: The sleeve.
        first: The first date kept, ``YYYY-MM-DD``.

    Returns:
        The sleeve's days from ``first``, or None when it has none.
    """
    k = next((i for i, d in enumerate(sleeve.days) if d >= first), len(sleeve.days))
    if k == len(sleeve.days):
        return None
    return Sleeve(sleeve.days[k:], sleeve.excess[k:], sleeve.exposures[k:], sleeve.label)


def covers(sleeve: Sleeve, first: str, last: str, share: float = COVER) -> bool:
    """Whether the sleeve's dates span at least ``share`` of the window's.

    A sleeve with a short history would hold cash for the rest of the window. That flattens
    its Sharpe ratio, so the climb compares only sleeves of about the same window.

    Args:
        sleeve: The sleeve.
        first: The window's first day, ``YYYY-MM-DD``.
        last: The window's last day.
        share: The least share of the window that the sleeve must span.

    Returns:
        True when it spans enough of the window.
    """
    window = (date.fromisoformat(last) - date.fromisoformat(first)).days
    own = (date.fromisoformat(min(sleeve.days[-1], last))
           - date.fromisoformat(max(sleeve.days[0], first))).days  # fmt: skip
    return window <= 0 or own >= share * window


def calendar(sleeves: Iterable[Sleeve]) -> list[str]:
    """Every day on which a sleeve's period ends, in order.

    Args:
        sleeves: The sleeves.

    Returns:
        The days.
    """
    return sorted({d for s in sleeves for d in s.days})


def on(sleeve: Sleeve, days: Sequence[str]) -> list[float]:
    """The sleeve's excess return on each day of the calendar: 0 on a day not its own.

    Args:
        sleeve: The sleeve.
        days: The calendar, which holds each of the sleeve's days.

    Returns:
        One excess return a day.
    """
    own = dict(
        zip(sleeve.days, sleeve.excess, strict=True)  # pragma: no mutate, equivalent
    )  # a sleeve has one return a day, so the lengths are the same
    return [own.get(d, 0.0) for d in days]
