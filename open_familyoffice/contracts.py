"""A future's contract and an option's chain, as a ticker's registry entry gives them.

:mod:`open_familyoffice.units` reads a ticker, and the blocks of a future and an option
with :func:`contract` and :func:`chain`.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, choice, positive, read_fields

MONTH_CODES = "FGHJKMNQUVXZ"  # a future's expiry months, January to December
STYLES = ("american", "european")  # when an option may be exercised
# What decides a future's roll day. "provider" is a source's own rule, which it doesn't state.
TRIGGERS = ("volume", "open interest", "days before expiry", "provider")
# How past prices change at a roll. "none" puts one contract after another, so each roll
# shows as a price jump that no one could trade (#464).
ADJUSTMENTS = ("ratio", "difference", "none")


@dataclass(frozen=True)
class Contract:
    """How a future is specified and rolled. Its ticker is the continuous series of the roll."""

    multiplier: float  # the currency that one point of the price is worth
    months: tuple[str, ...]  # the expiry months, as MONTH_CODES, in calendar order
    roll: str  # the rule that moves the series to the next contract, in words
    trigger: str  # what decides the roll's day, one of TRIGGERS (#464)
    adjustment: str  # how past prices change at a roll, one of ADJUSTMENTS (#464)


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
            trigger or the adjustment isn't one of its choices.
    """
    c = read_fields(path, data, {"multiplier", "months", "roll", "trigger", "adjustment"},
                    set())  # fmt: skip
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
    return Contract(positive(path, "multiplier", c["multiplier"]), ordered, c["roll"],
                    choice(path, "trigger", c["trigger"], TRIGGERS),
                    choice(path, "adjustment", c["adjustment"], ADJUSTMENTS))  # fmt: skip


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
