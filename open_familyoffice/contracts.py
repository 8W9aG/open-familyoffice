"""A future's contract and an option's chain, as a ticker's registry entry gives them.

:mod:`open_familyoffice.units` reads a ticker, and the blocks of a future and an option
with :func:`contract` and :func:`chain`.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from open_familyoffice.fields import RegistryError, choice, positive, read_fields

MONTH_CODES = "FGHJKMNQUVXZ"  # a future's expiry months, January to December
STYLES = ("american", "european")  # when an option may be exercised
# What decides a future's roll day. "provider" is a source's own rule, which it doesn't state.
TRIGGERS = ("volume", "open interest", "days before expiry", "provider")
# How past prices change at a roll. "none" puts one contract after another, so each roll
# shows as a price jump that no one could trade (#464).
ADJUSTMENTS = ("ratio", "difference", "none")
# The weekdays that a last trading day can be counted from, Monday first (#2836).
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday")
ORDINALS = ("first", "second", "third", "fourth")  # which of a month's weekdays

if TYPE_CHECKING:
    from open_familyoffice.units import Registry, Strategy


@dataclass(frozen=True)
class LastDay:
    """A future's last trading day in each contract month, counted in the series' bars (#2836).

    A provider's continuous series moves to the next contract on the first bar after this day.
    The bars of the series count the business days, so an exchange holiday doesn't count.
    """

    month: int  # the month of the day: 0 is the contract month, -1 the month before
    # Where the count starts: "start" or "end" of the month, a day of the month (1 to 31),
    # or a weekday such as "third friday".
    anchor: str | int
    # With "start", the day's place among the month's bars, from 1. Otherwise, how many bars
    # the day comes before the anchor's bar. That bar is the month's last bar, or its last
    # bar on or before the day or the weekday.
    bars: int


@dataclass(frozen=True)
class Contract:
    """How a future is specified and rolled. Its ticker is the continuous series of the roll."""

    multiplier: float  # the currency that one point of the price is worth
    months: tuple[str, ...]  # the expiry months, as MONTH_CODES, in calendar order
    roll: str  # the rule that moves the series to the next contract, in words
    trigger: str  # what decides the roll's day, one of TRIGGERS (#464)
    adjustment: str  # how past prices change at a roll, one of ADJUSTMENTS (#464)
    # The last trading day that a provider's series rolls after, which the harness adjusts at.
    last_trading_day: LastDay | None = None


@dataclass(frozen=True)
class Chain:
    """The options on an underlying ticker. A strategy picks its contracts by a rule."""

    underlying: str  # the ticker that the options are on
    style: str  # one of STYLES
    multiplier: float  # how many units of the underlying one contract is for


def contract(path: Path, data: Any) -> Contract:
    """Read a future's ``contract`` block.

    Args:
        path: The ticker's file, for the error.
        data: The block.

    Returns:
        The contract, with its months in calendar order.

    Raises:
        RegistryError: A month isn't a month code or comes twice, the roll is empty, or the
            trigger or the adjustment isn't one of its choices. Or a provider's series is
            adjusted other than by ratio, or has no last trading day to adjust at.
    """
    c = read_fields(path, data, {"multiplier", "months", "roll", "trigger", "adjustment"},
                    {"last_trading_day"})  # fmt: skip
    months = c["months"]
    if not isinstance(months, list) or not months:
        raise RegistryError(f"{path}: months is not a list of month codes")
    if any(m not in MONTH_CODES for m in months):
        raise RegistryError(f"{path}: months {months} are not all of {MONTH_CODES}")
    if len(set(months)) != len(months):
        raise RegistryError(f"{path}: months {months} name a month twice")
    if not isinstance(c["roll"], str) or not c["roll"].strip():
        raise RegistryError(f"{path}: the roll is empty: say how the series rolls")
    # The codes run in alphabetical order too, so a plain sort would give the same order.
    ordered = tuple(sorted(months, key=MONTH_CODES.index))  # pragma: no mutate, equivalent
    trigger = choice(path, "trigger", c["trigger"], TRIGGERS)
    adjustment = choice(path, "adjustment", c["adjustment"], ADJUSTMENTS)
    last = last_day(path, c["last_trading_day"]) if "last_trading_day" in c else None
    # The harness adjusts a provider's series by ratio, at the days of a stated rule (#2836).
    if trigger == "provider" and adjustment != "none" and (last is None or adjustment != "ratio"):
        raise RegistryError(f"{path}: a provider's series is adjusted by ratio only, and needs "
                            "a last_trading_day to find its rolls")  # fmt: skip
    return Contract(positive(path, "multiplier", c["multiplier"]), ordered, c["roll"], trigger,
                    adjustment, last)  # fmt: skip


def last_day(path: Path, data: Any) -> LastDay:
    """Read a future's ``last_trading_day`` block (#2836).

    Args:
        path: The ticker's file, for the error.
        data: The block, with ``month``, ``from`` and ``bars``.

    Returns:
        The rule.

    Raises:
        RegistryError: The month isn't 0 or -1, the anchor isn't "start", "end", a day of
            the month or a weekday such as "third friday", or the count of bars is negative,
            or 0 from the start.
    """
    d = read_fields(path, data, {"month", "from", "bars"}, set())
    month, anchor, bars = d["month"], d["from"], d["bars"]
    if month not in (0, -1) or isinstance(month, bool):
        raise RegistryError(f"{path}: last_trading_day month {month!r} is not 0 or -1")
    if not isinstance(bars, int) or isinstance(bars, bool) or bars < (anchor == "start"):
        raise RegistryError(f"{path}: last_trading_day bars {bars!r} is not a count of bars")
    words = anchor.split() if isinstance(anchor, str) else []
    day = isinstance(anchor, int) and not isinstance(anchor, bool) and 1 <= anchor <= 31
    weekday = len(words) == 2 and words[0] in ORDINALS and words[1] in WEEKDAYS
    if not (day or weekday or anchor in ("start", "end")):
        raise RegistryError(f"{path}: last_trading_day from {anchor!r} is not start, end, a "
                            "day of the month or a weekday such as 'third friday'")  # fmt: skip
    return LastDay(month, anchor, bars)


def hashed(c: Contract) -> dict[str, Any]:
    """The fields of a contract that change a backtest, for its context's hash (#988).

    Args:
        c: The contract.

    Returns:
        Its multiplier, months, trigger and adjustment, and its ``last_trading_day`` only
        when it has one, so a contract without one keeps its hash (#2836).
    """
    out: dict[str, Any] = {"multiplier": c.multiplier, "months": list(c.months),
                           "trigger": c.trigger, "adjustment": c.adjustment}  # fmt: skip
    if (rule := c.last_trading_day) is not None:
        out["last_trading_day"] = {"month": rule.month, "from": rule.anchor, "bars": rule.bars}
    return out


def reads_future(registry: Registry, strategy: Strategy) -> bool:
    """Return whether a strategy trades or reads a future (#2836, #3176).

    A strategy reads a future when a ticker with a contract is one of its tickers or its
    ``reads``. It also reads one when a series in its ``datasets`` is a source of such a
    ticker. A rule's ``series:`` operand on ``HG=F`` is an example. Storage back-adjusts that
    series too, so protocol 10 changed the strategy's returns.

    Args:
        registry: The registry, whose tickers give each contract.
        strategy: The strategy.

    Returns:
        True when the strategy trades or reads a future.
    """
    named = {*strategy.tickers, *strategy.reads}
    read = set(strategy.datasets)
    return any(t.contract is not None and (t.id in named or not read.isdisjoint(t.sources))
               for t in registry.tickers.values())  # fmt: skip


def chain(path: Path, data: Any) -> Chain:
    """Read an option's ``chain`` block.

    Args:
        path: The ticker's file, for the error.
        data: The block.

    Returns:
        The chain.
    """
    c = read_fields(path, data, {"underlying", "style", "multiplier"}, set())
    style = choice(path, "style", c["style"], STYLES)
    return Chain(str(c["underlying"]), style, positive(path, "multiplier", c["multiplier"]))
