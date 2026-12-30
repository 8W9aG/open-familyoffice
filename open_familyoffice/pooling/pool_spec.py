"""The ``pool`` block of a shared-pool portfolio: its budget, its sizes and its gates (#3485).

The climb over every kind (:mod:`pooling.climb_pool`) finds more than a list of members. It
also sizes each strategy, shares a budget of capital that can pass 1, and can hold a strategy
only in one regime. A portfolio with ``weighting: shared_pool`` states them in this block::

    pool:
      budget: 3
      sizes: {crypto-trend: 0.4}
      gates: {crypto-trend: calm}
      search: {trials: 9000, variance: 0.2}

In place of a fixed size, a strategy can have a target volatility a year in ``risks``. Its size
is then the target over its own past volatility, as known on each day
(:mod:`pooling.past_sizes`, #3668). ``warm_up`` is the days of record that it needs first::

    pool:
      risks: {crypto-trend: 0.02}
      warm_up: 365

That volatility is of daily returns. With ``risk_days: 30``, it is of returns summed over 30
calendar days, which shows the risk that a lagged price hides from one day (#4820).

``first`` names the strategies that the pool serves before the others when its capital is short.
A strategy with many positions pays a minimum commission on each one at each cut (#4859)::

    pool:
      first: [closed-end-funds]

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

from open_familyoffice.fields import LIVE, RegistryError, read_fields
from open_familyoffice.storage import yaml_text
from open_familyoffice.weightings import SHARED_POOL

MOST = 10.0  # the largest budget: the highest cap that the climb runs (#3483)

# The no-trade band: the largest rise in a sleeve's multiplier, as a share of the multiplier,
# that the pool doesn't make (#3506). A size from past volatility also moves only when it is
# this far from the size in use (#3668).
BAND = 0.05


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
        risks: The target volatility a year of a strategy that has no fixed size, by its id.
        warm_up: The days after its first position before such a strategy has a size.
        risk_days: The calendar days over which the past volatility sums the returns, or None
            for the volatility of daily returns.
        first: The strategies that share the free capital before the others, sorted.
    """

    budget: float = 1.0
    sizes: dict[str, float] = field(default_factory=dict)
    gates: dict[str, str] = field(default_factory=dict)
    rules: dict[str, Any] = field(default_factory=dict)
    trials: int = 1
    variance: float = 0.0
    inside: dict[str, tuple[bool, ...]] = field(default_factory=dict)
    risks: dict[str, float] = field(default_factory=dict)
    warm_up: int = 0
    risk_days: int | None = None
    first: tuple[str, ...] = ()

    def hashed(self) -> dict[str, Any]:
        """What the block adds to the portfolio's fingerprint.

        Returns:
            The budget, the sizes, the gates, each gate's rule and the search. So a
            change to a regime's rule changes the fingerprint of each portfolio that it gates.
            The risks, the warm-up, the risk's days and the first strategies go in only when
            they are set, so that the other portfolios keep their fingerprints.
        """
        return {"budget": self.budget, "sizes": self.sizes, "gates": self.gates,
                "rules": self.rules,
                "search": [self.trials, self.variance],
                **({"risks": self.risks, "warm_up": self.warm_up}
                   if self.risks else {}),
                **({"risk_days": self.risk_days} if self.risk_days else {}),
                **({"first": list(self.first)} if self.first else {})}  # fmt: skip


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
    known = {r["id"]: r for r in yaml_text.parse(file.read_text())["regimes"]}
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


def _risks(path: Path, f: dict[str, Any], block: dict[str, Any],
           held: Collection[str]) -> tuple[dict[str, float], int]:  # fmt: skip
    """The target volatilities of the strategies that the pool sizes from their past (#3668).

    Args:
        path: The portfolio's file.
        f: Its fields.
        block: The block.
        held: The portfolio's strategies.

    Returns:
        The target volatility a year by strategy, and the warm-up in days: none and 0 when the
        block states no risks.

    Raises:
        RegistryError: A risk is not a number above 0 and at most 1, or its strategy has a
            size too. The warm-up is not a whole number above 0, or it comes without risks.
            Or the portfolio is live: its paper trade can't size a member from its past.
    """
    risks = _by_strategy(path, block, "risks", held)
    if not risks:
        if "warm_up" in block:
            raise RegistryError(f"{path}: the pool's warm_up goes only with risks")
        return {}, 0
    for sid, risk in risks.items():
        if not _number(risk, 1.0):
            raise RegistryError(f"{path}: the pool's risk of {sid} is {risk!r}: give a "
                                "volatility a year above 0 and at most 1")  # fmt: skip
    if both := sorted(set(risks) & set(block.get("sizes", {}))):
        raise RegistryError(f"{path}: the pool gives {', '.join(both)} a size and a risk")
    warm_up = block.get("warm_up")
    if isinstance(warm_up, bool) or not isinstance(warm_up, int) or warm_up < 1:
        raise RegistryError(f"{path}: the pool's warm_up is {warm_up!r}: give whole days above 0")
    if f.get("status") == LIVE:
        raise RegistryError(f"{path}: a pool with risks can't be {LIVE}: the paper trade reads "
                            "only paper records, which have no past to size from")  # fmt: skip
    return {sid: float(x) for sid, x in risks.items()}, warm_up


def _risk_days(path: Path, block: dict[str, Any], warm_up: int) -> int | None:
    """The calendar days over which the past volatility sums the returns.

    Args:
        path: The portfolio's file.
        block: The block.
        warm_up: The warm-up in days, or 0 when the block states no risks.

    Returns:
        The days, or None when the block doesn't give them.

    Raises:
        RegistryError: The days come without risks. Or they are not a whole number of 2 or
            more and below the warm-up, so that the first size has more than one window.
    """
    if "risk_days" not in block:
        return None
    if not warm_up:
        raise RegistryError(f"{path}: the pool's risk_days goes only with risks")
    days = block["risk_days"]
    if isinstance(days, bool) or not isinstance(days, int) or not 2 <= days < warm_up:
        raise RegistryError(f"{path}: the pool's risk_days is {days!r}: give whole days, 2 or "
                            "more and below the warm_up")  # fmt: skip
    return days


def _first(path: Path, block: dict[str, Any], held: Collection[str]) -> tuple[str, ...]:
    """The strategies that the pool serves before the others (#4859).

    Args:
        path: The portfolio's file.
        block: The block.
        held: The portfolio's strategies.

    Returns:
        Their ids, sorted, or none when the block doesn't name any.

    Raises:
        RegistryError: The block doesn't give a list of one or more held strategies, each
            named once. Or it names every strategy, which would change nothing.
    """
    if "first" not in block:
        return ()
    found = block["first"]
    if not isinstance(found, list) or not found or len(set(map(str, found))) < len(found):
        raise RegistryError(f"{path}: the pool's first is {found!r}: list strategies, each once")
    if loose := sorted(str(s) for s in found if s not in held):
        raise RegistryError(f"{path}: the pool's first names {', '.join(loose)}, not held")
    if len(found) == len(held):
        raise RegistryError(f"{path}: the pool's first names every strategy: leave one out")
    return tuple(sorted(found))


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
        RegistryError: The block comes without the shared_pool weighting, or the budget, a
            size or a risk is not a number in its range.
    """
    if "pool" not in f:
        return None
    if weighting != SHARED_POOL:
        raise RegistryError(f"{path}: a pool block goes only with the {SHARED_POOL} weighting")
    block = read_fields(path, f["pool"], set(), {"budget", "sizes", "gates", "search",
                                                "risks", "warm_up", "risk_days",
                                                "first"})  # fmt: skip
    budget = block.get("budget", 1.0)
    if not _number(budget, MOST):
        raise RegistryError(f"{path}: the pool's budget is {budget!r}: give a number above 0 "
                            f"and at most {MOST:g}")  # fmt: skip
    sizes = _by_strategy(path, block, "sizes", held)
    for sid, size in sizes.items():
        if not _number(size, math.inf):
            raise RegistryError(f"{path}: the pool's size of {sid} is not a number above 0")
    gates = _by_strategy(path, block, "gates", held)
    risks, warm_up = _risks(path, f, block, held)
    return PoolSpec(float(budget), {s: float(x) for s, x in sizes.items()}, dict(gates),
                    _rules(path, gates), *_search(path, block), risks=risks,
                    warm_up=warm_up, risk_days=_risk_days(path, block, warm_up),
                    first=_first(path, block, held))  # fmt: skip
