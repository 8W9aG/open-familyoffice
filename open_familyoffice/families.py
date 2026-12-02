"""A strategy's family: the units whose trials its deflated Sharpe ratio counts with (#1217).

A revision is a new unit, so the old unit's result stays published (the
``choose-next-experiment`` skill). Its spec names the family's root as ``family``: the first
unit of the family, which has no ``family`` itself. A revision of a revision names the same
root, so a family is one level deep.

``spec.family`` hashes a rule's shape, but it can't find a revision. Of the first 15
revisions, 8 changed the rule's shape, and some units with one shape aren't revisions of each
other. So the field names the family, and the hash stays the trial's identity.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, check_ids


def parse(path: Path, data: Any) -> str | None:
    """A strategy's ``family``, as its file gives it.

    Args:
        path: The strategy's file, for the error.
        data: The parsed ``family`` value, or None when the file has none.

    Returns:
        The root's id, or None.

    Raises:
        RegistryError: The value is not a non-empty string.
    """
    if data is not None and (not isinstance(data, str) or not data):
        raise RegistryError(f"{path}: family must be a strategy id")
    return data


def check(strategies: Mapping[str, Any], strategy: Any) -> None:
    """Check that a strategy's ``family`` names the root of a family.

    Args:
        strategies: Every strategy, by id.
        strategy: The strategy (``units.Strategy``).

    Raises:
        RegistryError: The family names no strategy, the strategy itself, or a strategy that
            is itself in a family.
    """
    if strategy.family is None:
        return
    check_ids("strategies", strategy.id, "family", [strategy.family], strategies)
    where = f"strategies/{strategy.id}: family"
    if strategy.family == strategy.id:
        raise RegistryError(f"{where} names the strategy itself")
    root = strategies[strategy.family].family
    if root is not None:
        raise RegistryError(f"{where} {strategy.family!r} is in family {root!r}: name {root!r}")


def members(strategies: Mapping[str, Any], strategy: Any) -> list[Any]:
    """The other strategies of a strategy's family, in the order of ``strategies``.

    A family is its root and each strategy whose ``family`` names the root. A strategy with no
    ``family`` is the root of its own.

    Args:
        strategies: Every strategy, by id.
        strategy: The strategy (``units.Strategy``).

    Returns:
        The family's strategies other than ``strategy``. None are left for a family of one.
    """
    root = strategy.family or strategy.id
    return [s for s in strategies.values()
            if s.id != strategy.id and root in (s.id, s.family)]  # fmt: skip
