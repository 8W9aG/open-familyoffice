"""A shared pool's sizes and gates, applied to its sleeves' runs (#3485).

The portfolio's ``pool`` block states them. The evaluation uses them in two steps:

- The function :func:`labelled` finds whether each gate is open on each day.
- The function :func:`applied` scales each sleeve by its size. It empties a sleeve in each
  period outside its regime.

**A gate that shuts sells the positions.** The climb moves money for free. A real pool
pays to leave a price strategy, and to enter it again. So each switch pays the cost of moving
the whole sleeve, while the strategy itself holds a position. A sleeve of bets or contracts
holds cash between its orders, so a switch costs it nothing.

**A size from past volatility changes** (:mod:`pooling.past_sizes`, #3668). Each change pays the
cost of the money that it moves, by the same rule. The first size after the warm-up pays too.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from open_familyoffice.pooling import past_sizes, regimes
from open_familyoffice.pooling.sleeves import Sleeve

if TYPE_CHECKING:  # sleeve_pool reads this module
    from open_familyoffice.pooling.pool_spec import PoolSpec
    from open_familyoffice.pooling.sleeve_pool import Charge
    from open_familyoffice.store.store import Store


def labelled(spec: PoolSpec, replays: Mapping[str, Any], store: Store) -> PoolSpec:
    """The block with each gated sleeve's labels: whether each of its periods is in its regime.

    The label is the climb's (:mod:`pooling.regimes`). It reads the values known by 00:00 UTC
    on the sleeve's day before. There is one label a day, so an hourly sleeve keeps it all day.

    Args:
        spec: The portfolio's ``pool`` block.
        replays: Each sleeve's run alone, by its strategy's id.
        store: The store, with each regime's series.

    Returns:
        The block, with ``inside`` filled in for each gated sleeve.

    Raises:
        ValueError: The store has no values of a regime's series. The gate would then stay
            shut, and the sleeve would hold cash with no error.
    """
    inside = {}
    for sid, gate in spec.gates.items():
        regime = regimes.parse(gate, spec.rules[gate])
        series = regimes.points(store.bars(regime.source))
        if not series.times:
            raise ValueError(f"the store has no {regime.source.dataset}/{regime.source.symbol}, "
                             f"which the gate {gate!r} of {sid} reads")  # fmt: skip
        own = [t[:10] for t in replays[sid].times]
        days = tuple(sorted(set(own)))
        cutoffs = regimes.starts(Sleeve(days, (), (), ""))  # pragma: no mutate, reads days only
        pairs = zip(days, cutoffs, strict=True)  # pragma: no mutate, equivalent: one length
        by_day = {d: regimes.holds(regime, series, c) for d, c in pairs}
        inside[sid] = tuple(by_day[d] for d in own)
    return replace(spec, inside=inside)


@dataclass(frozen=True)
class Applied:
    """The sleeves as the pool holds them.

    Attributes:
        exposures: Each sleeve's exposure in each of its own periods, sized and gated.
        excess: Each sleeve's return over the bills at each calendar time, sized and gated,
            less the cost of each switch of its gate and each change of its size.
        factors: Each sleeve's factor at each calendar time: its size, or 0 outside its regime.
        charge: The cost of a change of a sleeve's multiplier, on its sized money, or None.
    """

    exposures: dict[str, list[float]]
    excess: dict[str, list[float]]
    factors: dict[str, list[float]]
    charge: Charge | None


def own_sizes(spec: PoolSpec, sid: str, ends: Sequence[str], cover: Sequence[int | None],
              exposures: Sequence[float], excess: Sequence[float]) -> list[float]:  # fmt: skip
    """A sleeve's size in each of its own periods, before its gate.

    Args:
        spec: The portfolio's ``pool`` block.
        sid: The sleeve's strategy's id.
        ends: The end of each of the sleeve's periods.
        cover: The sleeve's own period at each calendar time.
        exposures: The sleeve's exposure in each of its own periods.
        excess: The sleeve's return over the bills at each calendar time.

    Returns:
        Its fixed size in each period, or its sizes from its past volatility when the block
        gives it a risk.
    """
    if sid not in spec.risks:
        return [spec.sizes.get(sid, 1.0)] * len(exposures)
    pairs = zip(cover, excess, strict=True)  # pragma: no mutate, equivalent: one length
    # A return is booked at its period's end, the last time that the period covers.
    own = {k: x for k, x in pairs if k is not None}
    return past_sizes.sizes(spec.risks[sid], spec.warm_up, ends, exposures, list(own.values()),
                            spec.risk_days)  # fmt: skip


def applied(spec: PoolSpec, owns: Mapping[str, Sequence[str]],
            covers: Mapping[str, Sequence[int | None]],
            exposures: Mapping[str, Sequence[float]], excess: Mapping[str, Sequence[float]],
            charge: Charge | None) -> Applied:  # fmt: skip
    """The sleeves, sized and gated.

    Args:
        spec: The portfolio's ``pool`` block, with its labels (:func:`labelled`).
        owns: The end of each of each sleeve's own periods.
        covers: Each sleeve's own period at each calendar time (``sleeve_pool.spans``).
        exposures: Each sleeve's exposure in each of its own periods.
        excess: Each sleeve's return over the bills at each calendar time.
        charge: The cost of moving money in or out of a sleeve, or None.

    Returns:
        The sleeves as the pool holds them.

    Raises:
        ValueError: A gated sleeve has no labels.
    """
    if bare := sorted(set(spec.gates) - set(spec.inside)):
        raise ValueError(f"no regime labels for {', '.join(bare)}: evaluate the portfolio "
                         "with mixed_portfolios.evaluate_mixed")  # fmt: skip
    asks, earned, factors = {}, {}, {}
    for sid, own in exposures.items():
        sizes = own_sizes(spec, sid, owns[sid], covers[sid], own, excess[sid])
        inside = spec.inside.get(sid, (True,) * len(own))
        opened = zip(sizes, inside, strict=True)  # pragma: no mutate, equivalent: one length
        held = [size if i else 0.0 for size, i in opened]
        asked = zip(own, held, strict=True)  # pragma: no mutate, equivalent: one length
        asks[sid] = [x * f for x, f in asked]
        factors[sid] = [0.0 if k is None else held[k] for k in covers[sid]]
        gains = zip(excess[sid], factors[sid], strict=True)  # pragma: no mutate, one length
        earned[sid] = [x * f for x, f in gains]
        for j, (was, now) in enumerate(pairwise(covers[sid])):
            if charge and was is not None and now is not None and held[was] != held[now]:
                at = j + 1 if held[now] else j  # what it enters or resizes, or what it leaves
                earned[sid][j + 1] -= charge(sid, at, abs(held[now] - held[was]))

    if charge is None:
        return Applied(asks, earned, factors, None)

    def sized(sid: str, j: int, moved: float) -> float:
        """The cost of changing a sleeve's multiplier by ``moved``, on its sized money.

        Args:
            sid: The sleeve's strategy's id.
            j: The calendar's index of the time.
            moved: The change of the multiplier, times the pool's wealth.

        Returns:
            The cost, as a share of the starting bankroll.
        """
        return charge(sid, j, moved * factors[sid][j])

    return Applied(asks, earned, factors, sized)
