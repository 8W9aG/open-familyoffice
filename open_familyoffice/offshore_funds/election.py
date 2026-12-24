"""The deemed-disposal election when an offshore fund becomes a reporting fund (#2915).

SI 2009/3001, reg 48: when a non-reporting fund becomes a reporting fund, a holder can elect
to be treated as follows:

- The holder disposes of the holding at its market value on the disposal date. That date is
  the last day of the fund's last period of account as a non-reporting fund.
- The holder acquires the holding again, for the same amount, on the first day of the
  fund's first period as a reporting fund.

The gain on the deemed disposal is an offshore income gain, taxed in the tax year that
includes the disposal date. The election is allowed only when that gain is above 0
(reg 48(5)). After the election, the holding started while the fund was a reporting fund, so
a later gain is a capital gain.

:func:`elections` finds each election that a holder can make. :func:`matched` gives the UK
gains with the chosen elections. :func:`cheapest` makes an election only where it lowers the
tax, for :func:`open_familyoffice.costs.tax.yearly_tax`.

**Assumptions.**

- The market value of a unit is the fund's last close on or before the disposal date
  (:func:`open_familyoffice.offshore_funds.marks`).
- The trades are matched in separate parts on each side of a disposal date. So a sell in the
  30 days before the date is not matched with a buy after it. The UK's 30-day rule would
  match them.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from datetime import date, timedelta

from open_familyoffice.costs.matching import DRIFT, Gain, Trade, uk_matching
from open_familyoffice.offshore_funds import relabelled

Election = tuple[str, date]  # a fund, and its disposal date


def elections(trades: Sequence[Trade], marks: Mapping[Election, float]) -> list[Election]:
    """Each deemed disposal that the holder can elect, in date order.

    The holder can elect when two things are true. Units of the fund are held at the end of
    the disposal date. The deemed disposal gives a gain above 0 (reg 48(5)).

    Args:
        trades: The trades of every asset.
        marks: The market value of one unit of each fund on each disposal date.

    Returns:
        The elections that the holder can make, by date, then by fund.
    """
    found = []
    for asset, day in sorted(marks, key=lambda e: (e[1], e[0])):
        before = [t for t in trades if t.asset == asset and t.day <= day]
        units = sum(t.quantity for t in before)
        if units <= DRIFT * sum(t.quantity for t in before if t.quantity > 0):
            continue  # nothing is held, but for drift
        # No trade has 0 units, so > 0 and >= 0 select the same buys.
        cost = sum(
            t.quantity * t.price + t.costs for t in before if t.quantity > 0
        )  # pragma: no mutate, equivalent: no 0s
        # The cost that the sells took is their proceeds less their gains.
        sells = [t for t in before if t.quantity < 0]
        taken = sum(-t.quantity * t.price - t.costs for t in sells)
        taken -= sum(g.amount for g in uk_matching(before))
        if units * marks[asset, day] - (cost - taken) > 0:
            found.append((asset, day))
    return found


def matched(trades: Sequence[Trade], chosen: Sequence[Election],
            marks: Mapping[Election, float]) -> list[Gain]:  # fmt: skip
    """The UK gains, with the offshore income gains marked, after the chosen elections.

    Each chosen election splits its fund's trades at the disposal date. The part before the
    date ends with a sell of every unit at the mark: the deemed disposal. The part after it
    starts with a buy of those units at the mark on the next day: the deemed acquisition.

    Args:
        trades: The trades of every asset.
        chosen: The elections to make, from :func:`elections`.
        marks: The market value of one unit of each fund on each disposal date.

    Returns:
        The gains in date order, with each offshore income gain marked
        (:func:`open_familyoffice.offshore_funds.relabelled`).
    """
    cuts: dict[str, list[date]] = {}
    for asset, day in chosen:
        cuts.setdefault(asset, []).append(day)
    parts = [[t for t in trades if t.asset not in cuts]]
    for asset, days in cuts.items():
        rest = [t for t in trades if t.asset == asset]
        carried: list[Trade] = []  # the deemed acquisition at the start of a part
        for day in sorted(days):
            part = carried + [t for t in rest if t.day <= day]
            rest = [t for t in rest if t.day > day]
            units, price = sum(t.quantity for t in part), marks[asset, day]
            parts.append([*part, Trade(asset, day, -units, price)])
            carried = [Trade(asset, day + timedelta(days=1), units, price)]
        parts.append(carried + rest)
    gains = [g for part in parts for g in relabelled(part, uk_matching(part))]
    return sorted(gains, key=lambda g: g.day)


def cheapest(
    trades: Sequence[Trade],
    marks: Mapping[Election, float],
    gains: Sequence[Gain],
    taxes: Callable[[Sequence[Gain]], dict[date, float]],
) -> dict[date, float]:
    """The tax of each year, with each election made only where it lowers the total tax.

    Each election from :func:`elections` is tried in date order, with the elections kept
    before it. It is kept when the tax of all the years together falls.

    Args:
        trades: The trades of every asset.
        marks: The market value of one unit of each fund on each disposal date.
        gains: The UK gains with no election, with the offshore income gains marked.
        taxes: The tax of each tax year, from the gains of every year.

    Returns:
        The tax of each tax year, by the year's first day, after the elections kept.
    """
    best, chosen = taxes(gains), list[Election]()
    for option in elections(trades, marks):
        tried = taxes(matched(trades, [*chosen, option], marks))
        if math.fsum(tried.values()) < math.fsum(best.values()):
            best, chosen = tried, [*chosen, option]
    return best
