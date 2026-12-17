"""A portfolio whose weights switch with a market regime (#3126).

A portfolio with ``weighting: regime`` gives a ``regime`` block. The block has a condition
(``when``) in the rule grammar of every strategy. It also names the ticker whose bars clock
the condition, and the series that the condition reads. It gives two sets of weights:
``then``, which is in force while the condition holds, and ``otherwise``. YAML reads the keys
``on`` and ``off`` as true and false, so the block doesn't use them.

The registry reads the condition as a strategy that holds its ticker while the condition
holds (:func:`read`). So the condition sees only what was published before each decision.
It uses the same feed and the same publication lags as any rule (``docs/soundness.md``).

A noisy condition can flip often, and each flip trades. :class:`Switch` keeps a new state
for at least ``hold`` of the portfolio's acts before it can change again.

A block can give ``blend`` in place of ``when`` (#3274). A blend is a node of the rule grammar
whose value is the weight ``b`` on ``then``. The portfolio holds ``b × then + (1 − b) ×
otherwise``. The registry reads the blend as the ``scale`` of a strategy that holds its
ticker. A scale is clipped to [0, 1] (:mod:`open_familyoffice.regimes.scale`). So the
signal's target on its ticker is ``b``. A blend has no switch, so it takes no ``hold``.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, read_fields

REGIME = "regime"  # the weighting whose weights switch with a condition
BLEND = "blend"  # the block's key for a weight on then, in place of a condition (#3274)
HORIZON = "daily"  # the condition's bars, when the block gives no horizon
ON_SHARE, SWITCHES = "regime on share", "regime switches"  # a record keeps both (:func:`summary`)


@dataclass(frozen=True)
class Regime:
    """A portfolio's switching rule.

    Attributes:
        signal: The condition, as a strategy that holds its ticker while the condition holds.
        hold: The fewest acts that the portfolio keeps a state before it can change it. It
            is 1 for a blend.
        on: Each strategy's weight while the condition holds, by its id.
        off: Each strategy's weight while the condition doesn't hold, by its id.
        forced: Readings that a study gives in place of the condition, by the time, or None
            to read the condition. The registry never sets them. A random control uses them
            to move the same switches to other times (``papers/regime-switching-portfolios``).
            A blend's readings are its weights on ``on``.
        blend: True when the signal gives a weight on ``on`` in [0, 1], and False when it
            gives a condition that a :class:`Switch` follows (#3274).
    """

    signal: Any  # a units.Strategy; units imports this module, so the type isn't imported
    hold: int
    on: dict[str, float]
    off: dict[str, float]
    forced: Mapping[datetime, float] | None = None
    blend: bool = False

    def hashed(self) -> dict[str, Any]:
        """What a record's fingerprint hashes, beside the condition's own fingerprint.

        Returns:
            The hold and the two states' weights, and ``blend`` for a blend only. So the
            fingerprint of a switch is the same as before blends.
        """
        return {"hold": self.hold, "on": self.on, "off": self.off,
                **({"blend": True} if self.blend else {})}  # fmt: skip


def _weights(path: Path, name: str, value: Any, held: Sequence[str]) -> dict[str, float]:
    """One state's weights, after a check of each strategy and of their sum.

    Args:
        path: The portfolio's file, for the error.
        name: ``then`` or ``otherwise``.
        value: The parsed weights.
        held: The ids of the portfolio's strategies.

    Returns:
        Each held strategy's weight, with 0 for a strategy that the state doesn't name.

    Raises:
        RegistryError: The weights aren't a mapping, name a strategy that the portfolio
            doesn't hold, are below 0, or don't sum to 1.
    """
    if not isinstance(value, dict) or not value:
        raise RegistryError(f"{path}: regime {name} is not a mapping of strategies to weights")
    if stray := sorted(set(value) - set(held)):
        raise RegistryError(f"{path}: regime {name} names {', '.join(stray)}, "
                            "which the portfolio doesn't hold")  # fmt: skip
    for sid, w in value.items():
        if isinstance(w, bool) or not isinstance(w, int | float) or w < 0:
            raise RegistryError(f"{path}: regime {name} gives {sid} {w!r}: give 0 or more")
    if not math.isclose(sum(value.values()), 1.0):
        raise RegistryError(f"{path}: regime {name} sums to {sum(value.values()):g}, not 1")
    return {sid: float(value.get(sid, 0.0)) for sid in held}


def read(path: Path, f: Mapping[str, Any], held: Sequence[str],
         strategy: Callable[[Path, Any], Any]) -> Regime | None:  # fmt: skip
    """A portfolio's ``regime`` block, or None when it gives none.

    Args:
        path: The portfolio's file.
        f: Its fields.
        held: The ids of its strategies.
        strategy: The registry's reader of one strategy (``units._strategy``).

    Returns:
        The regime, whose signal has the id ``<portfolio>-regime``, or None.

    Raises:
        RegistryError: The block is given without the regime weighting, or the weighting
            without the block. Or it gives both or neither of ``when`` and ``blend``, or a
            blend with a hold. Or a field is missing or wrong, or the condition breaks the
            rule grammar.
    """
    if ("regime" in f) != (f.get("weighting") == REGIME):
        raise RegistryError(f"{path}: a regime block goes with the {REGIME} weighting, "
                            "and only with it")  # fmt: skip
    if "regime" not in f:
        return None
    r = read_fields(path, f["regime"], {"ticker", "then", "otherwise"},
                    {"when", "blend", "datasets", "parameters", "hold", "horizon"})  # fmt: skip
    if ("when" in r) == (BLEND in r):
        raise RegistryError(f"{path}: a regime gives a when or a {BLEND}: give one of them")
    if BLEND in r and "hold" in r:
        raise RegistryError(f"{path}: a regime {BLEND} has no switch, so it takes no hold")
    hold = r.get("hold", 1)
    if isinstance(hold, bool) or not isinstance(hold, int) or hold < 1:
        raise RegistryError(f"{path}: the regime's hold is {hold!r}: give 1 act or more")
    # A blend is the scale of a holding of the ticker, so the signal's target is the blend.
    reads = {"scale": r[BLEND]} if BLEND in r else {"when": r["when"]}
    rule = {"score": "price", **reads, "sizing": {"weights": "equal", "side": "long"}}
    try:
        signal = strategy(path.with_name(f"{path.stem}-{REGIME}"), {
            "name": f"The regime of {path.stem}", "description": f"The condition of {path.stem}.",
            "horizon": r.get("horizon", HORIZON), "status": "prelive", "tickers": [r["ticker"]],
            "datasets": r.get("datasets", []), "parameters": r.get("parameters", {}), "rule": rule,
        })  # fmt: skip
    except RegistryError as error:  # it names the condition, not a file
        raise RegistryError(f"{path}: the regime's condition: {error}") from error
    return Regime(signal, hold, _weights(path, "then", r["then"], held),
                  _weights(path, "otherwise", r["otherwise"], held), blend=BLEND in r)  # fmt: skip


def holds(targets: Mapping[str, float]) -> bool:
    """Whether the signal's targets hold anything, which means that its condition holds.

    Args:
        targets: The signal's targets now.

    Returns:
        True when any target isn't 0.
    """
    return any(w != 0 for w in targets.values())


def blended(targets: Mapping[str, float]) -> float:
    """A blend's weight on ``then``: the signal's target, clipped to [0, 1].

    The scale already clips it (:mod:`open_familyoffice.regimes.scale`). The clip here keeps
    the weights in range if the signal's sizing changes.

    Args:
        targets: The signal's targets now, on its one ticker.

    Returns:
        The weight, or 0 when the signal holds nothing.

    Examples:
        >>> [blended(t) for t in ({}, {"SPY": 0.25}, {"SPY": 1.5})]
        [0.0, 0.25, 1.0]
    """
    return min(1.0, max(0.0, sum(targets.values())))


class Switch:
    """The state in force: it follows the condition, and keeps each state for ``hold`` acts.

    Before the first reading, the state is off. The first reading sets the state at once.

    Examples:
        >>> s = Switch(3)
        >>> [s.step(x) for x in (True, False, False, True, False, False, False)]
        [True, True, True, True, False, False, False]
    """

    def __init__(self, hold: int) -> None:
        """Start with no state.

        Args:
            hold: The fewest acts that a state is kept.
        """
        self.hold = hold
        self.state: bool | None = None
        self.kept = 0  # the acts since the state was last set

    def step(self, reading: bool) -> bool:
        """The state at this act, from the condition's reading now.

        Args:
            reading: Whether the condition holds now.

        Returns:
            The state in force.
        """
        self.kept += 1
        if self.state is None or (reading != self.state and self.kept >= self.hold):
            self.state, self.kept = reading, 0
        return self.state


def forced_at(times: Sequence[datetime], forced: Mapping[datetime, float],
              now: datetime) -> float:  # fmt: skip
    """The forced reading in force at ``now``: the last one at or before it.

    Args:
        times: The readings' times, sorted once by the caller.
        forced: The readings, by the time.
        now: The time.

    Returns:
        The reading, or False (0) before the first one.

    Examples:
        >>> from datetime import datetime as d
        >>> f = {d(2026, 1, 2): True, d(2026, 1, 4): False}
        >>> [forced_at(sorted(f), f, d(2026, 1, day)) for day in (1, 2, 3, 4, 5)]
        [False, True, True, False, False]
    """
    i = bisect_right(times, now)
    return forced[times[i - 1]] if i else False


def weights(regime: Regime, on: float) -> dict[str, float]:
    """The weights of one state, or of a blend of the two states.

    Args:
        regime: The regime.
        on: Whether the state is on, or a blend's weight on the on state, in [0, 1].

    Returns:
        Each strategy's weight, by its id: ``on × on weights + (1 − on) × off weights``.

    Examples:
        >>> r = Regime(None, 1, {"a": 1.0, "b": 0.0}, {"a": 0.2, "b": 0.8}, blend=True)
        >>> weights(r, 0.5)
        {'a': 0.6, 'b': 0.4}
    """
    if not regime.blend:
        return dict(regime.on if on else regime.off)
    return {sid: on * w + (1 - on) * regime.off[sid] for sid, w in regime.on.items()}


def summary(states: Mapping[datetime, float]) -> dict[str, float]:
    """A regime portfolio's share of acts in the on state, and its number of switches.

    A blend's state is its weight on the on state. Its on share is the mean weight, and its
    switches are the sum of the changes of the weight, in whole switches (#3274). For a
    switch, whose states are 0 and 1, these are the share and the count of the flips.

    Args:
        states: The state at each act, by the time. It is empty for any other portfolio.

    Returns:
        "regime on share" and "regime switches", or nothing when there are no states.

    Examples:
        >>> from datetime import datetime as d
        >>> summary({d(2026, 1, day): on for day, on in ((1, False), (2, True), (3, True),
        ...                                              (4, False))})
        {'regime on share': 0.5, 'regime switches': 2.0}
        >>> summary({d(2026, 1, 1): 0.25, d(2026, 1, 2): 0.75, d(2026, 1, 3): 0.5})
        {'regime on share': 0.5, 'regime switches': 0.75}
    """
    if not states:
        return {}
    path = [states[t] for t in sorted(states)]
    switches = sum(abs(b - a) for a, b in zip(path, path[1:], strict=False))
    return {ON_SHARE: sum(path) / len(path), SWITCHES: float(switches)}


def signals(portfolios: Iterable[Any]) -> list[Any]:
    """The conditions of the regime portfolios, as strategies, so that their series are read.

    Args:
        portfolios: The portfolios (``units.Portfolio``).

    Returns:
        Each regime portfolio's condition (:attr:`Regime.signal`), in the portfolios' order.
    """
    return [p.regime.signal for p in portfolios if p.regime is not None]
