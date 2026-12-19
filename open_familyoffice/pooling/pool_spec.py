"""The ``pool`` block of a shared-pool portfolio: its budget, its sizes and its gates (#3485).

The climb over every kind (:mod:`pooling.climb_pool`) finds more than a list of members. It
also sizes each strategy, shares a budget of capital that can pass 1, and can hold a strategy
only in one regime. A portfolio with ``weighting: shared_pool`` states them in this block::

    pool:
      budget: 3
      sizes: {crypto-trend: 0.4}
      gates: {crypto-trend: calm}
      search: {trials: 9000, variance: 0.2}

Each field is optional. A strategy with no size keeps its own, and one with no gate is held in
every regime. A gate names a regime of ``registry/regimes.yaml`` (:mod:`pooling.regimes`).
The search states how many candidate pools the climb scored, and the variance of their Sharpe
ratios a year (:mod:`pooling.search`). A climbed pool must state it.
"""

from __future__ import annotations

import math
from collections.abc import Collection
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from open_familyoffice.fields import RegistryError, read_fields
from open_familyoffice.weightings import SHARED_POOL

MOST = 10.0  # the largest budget: the highest cap that the climb runs (#3483)


@dataclass(frozen=True)
class PoolSpec:
    """A shared pool's budget, sizes and gates.

    Attributes:
        budget: The capital that the pool shares, as a multiple of the portfolio's own.
        sizes: The factor on a strategy's exposures and returns, by its id.
        gates: The one regime in which a strategy is held, by its id.
        rules: Each gate's rule, by its regime's id, for the portfolio's fingerprint.
        trials: The number of candidate pools that the climb scored, or 1 with no search.
        variance: The variance of their Sharpe ratios, a year.
        inside: Whether each period of each gated sleeve is in its regime. The evaluation
            fills it in (``pool_run.labelled``), and the fingerprint leaves it out.
    """

    budget: float = 1.0
    sizes: dict[str, float] = field(default_factory=dict)
    gates: dict[str, str] = field(default_factory=dict)
    rules: dict[str, Any] = field(default_factory=dict)
    trials: int = 1
    variance: float = 0.0
    inside: dict[str, tuple[bool, ...]] = field(default_factory=dict)

    def hashed(self) -> dict[str, Any]:
        """What the block adds to the portfolio's fingerprint.

        Returns:
            The budget, the sizes, the gates, each gate's rule and the search. So a
            change to a regime's rule changes the fingerprint of each portfolio that it gates.
        """
        return {"budget": self.budget, "sizes": self.sizes, "gates": self.gates,
                "rules": self.rules,
                "search": [self.trials, self.variance]}  # fmt: skip


def _number(value: Any, most: float) -> bool:
    """Whether ``value`` is a number above 0 and at most ``most``.

    Args:
        value: The value from the file.
        most: The largest number allowed.

    Returns:
        True when it is. A boolean is no number here.
    """
    return not isinstance(value, bool) and isinstance(value, int | float) and 0 < value <= most


def _by_strategy(path: Path, block: dict[str, Any], name: str,
                 held: Collection[str]) -> dict[str, Any]:  # fmt: skip
    """One of the block's mappings from a held strategy to a value.

    Args:
        path: The portfolio's file.
        block: The block.
        name: The mapping's name.
        held: The portfolio's strategies.

    Returns:
        The mapping, empty when the block has none.

    Raises:
        RegistryError: It isn't a mapping, or it names a strategy that isn't held.
    """
    found = block.get(name, {})
    if not isinstance(found, dict):
        raise RegistryError(f"{path}: the pool's {name} is not a mapping by strategy")
    if loose := sorted(str(s) for s in found if s not in held):
        raise RegistryError(f"{path}: the pool's {name} names {', '.join(loose)}, not held")
    return found


def _rules(path: Path, gates: dict[str, Any]) -> dict[str, Any]:
    """Each gate's rule, from the registry's regimes.

    Args:
        path: The portfolio's file, ``<registry>/portfolios/<id>.yaml``.
        gates: The regime's id of each gated strategy.

    Returns:
        Each regime that a gate names, by its id, without its reason.

    Raises:
        RegistryError: A gate names no regime of the registry.
    """
    if not gates:
        return {}
    file = path.parents[1] / "regimes.yaml"
    known = {r["id"]: r for r in yaml.safe_load(file.read_text())["regimes"]}
    if loose := sorted({str(g) for g in gates.values() if g not in known}):
        raise RegistryError(
            f"{path}: the pool's gates name {', '.join(loose)}, no regime of {file}"
        )
    return {g: {k: v for k, v in known[g].items() if k != "reason"}
            for g in sorted(set(gates.values()))}  # fmt: skip


def _search(path: Path, block: dict[str, Any]) -> tuple[int, float]:
    """The search that found the pool.

    Args:
        path: The portfolio's file.
        block: The block.

    Returns:
        The number of trials and the variance of their Sharpe ratios a year: 1 and 0 when the
        block states no search.

    Raises:
        RegistryError: The trials are not a whole number of 2 or more, or the variance is not
            a number above 0.
    """
    if "search" not in block:
        return 1, 0.0
    s = read_fields(path, block["search"], {"trials", "variance"}, set())
    trials, variance = s["trials"], s["variance"]
    if isinstance(trials, bool) or not isinstance(trials, int) or trials < 2:
        raise RegistryError(f"{path}: the pool's search has {trials!r} trials: give 2 or more")
    if not _number(variance, math.inf):
        raise RegistryError(f"{path}: the variance of the pool's search is not above 0")
    return trials, float(variance)


def read(path: Path, f: dict[str, Any], weighting: str | None,
         held: Collection[str]) -> PoolSpec | None:  # fmt: skip
    """A portfolio's ``pool`` block.

    Args:
        path: The portfolio's file.
        f: Its fields.
        weighting: Its weighting.
        held: Its strategies.

    Returns:
        The block, or None when the portfolio gives none.

    Raises:
        RegistryError: The block comes without the shared_pool weighting, or the budget or a
            size is not a number in its range.
    """
    if "pool" not in f:
        return None
    if weighting != SHARED_POOL:
        raise RegistryError(f"{path}: a pool block goes only with the {SHARED_POOL} weighting")
    block = read_fields(path, f["pool"], set(), {"budget", "sizes", "gates", "search"})
    budget = block.get("budget", 1.0)
    if not _number(budget, MOST):
        raise RegistryError(f"{path}: the pool's budget is {budget!r}: give a number above 0 "
                            f"and at most {MOST:g}")  # fmt: skip
    sizes = _by_strategy(path, block, "sizes", held)
    for sid, size in sizes.items():
        if not _number(size, math.inf):
            raise RegistryError(f"{path}: the pool's size of {sid} is not a number above 0")
    gates = _by_strategy(path, block, "gates", held)
    return PoolSpec(float(budget), {s: float(x) for s, x in sizes.items()}, dict(gates),
                    _rules(path, gates), *_search(path, block))  # fmt: skip
