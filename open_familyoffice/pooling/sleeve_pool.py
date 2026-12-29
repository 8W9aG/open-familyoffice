"""A shared pool of capital for sleeves of every kind: betting, contract and price (#3482).

The price pool (:func:`portfolio_weights.shared_pool`, #1427) reads each strategy's targets
in one run of the harness. A betting or contract sleeve has no targets there. So this pool
reads each sleeve's run alone instead (``betting_portfolios.Replay``), which every kind has:
the end of each of its periods, and its exposure and its return in each.

- **A sleeve's period** covers the calendar's times after the end of its last period, up to
  and including the end of this one. Before its first end and after its last, it holds cash.
- **A request** is made at the first calendar time of a sleeve's period. It is the sleeve's
  exposure over the period, at most the cap. The exposure is set at the start of the period
  (its targets or its stakes), so the request reads no later data.
- **A grant** lasts to the end of the sleeve's period. A placed bet, or a position held for a
  month, can't be cut halfway. So the requests made at a time share the capital that no
  running sleeve holds, pro rata when they ask for more than that. A pool can name sleeves to
  serve first (``PoolSpec.first``). The others then share what those leave (#4859).
- **A multiplier** is a sleeve's capital over its demand. The sleeve then runs at that share
  of the bankroll, as it ran alone on all of it. A sleeve with no exposure in a period asks
  for nothing. It keeps its last multiplier for that period, so that the costs of leaving
  its positions still count.
- **The pool's return** in a period is the bill return, which the whole bankroll earns. Each
  sleeve adds its multiplier times its return over the bills. A sleeve's return over its
  whole period is booked at the period's end.
- **A move of money** in or out of a sleeve that stays in the market pays the charge, as a
  rebalance does in ``betting_portfolios.combine``.
- **A no-trade band** (:data:`BAND`) stops the moves that are too small to be worth a fill.
  A sleeve that stays in keeps its old multiplier when its grant allows that multiplier, up
  to ``BAND`` of it more. A fill can have a fixed part, such as a minimum commission. Without
  the band, a capped sleeve whose exposure changes at each period pays that fixed part at
  each period, for a move near 0 (#3506). A smaller multiplier that the grant forces is
  always made.
- **Ruin** ends the pool. A period's return is at least -100%. After it, the pool holds
  nothing, and each return is 0.

So a sleeve that is seldom in the market holds capital only on its days in the market. A
football rule that bets on a few days is an example. The other sleeves use that capital on
the other days.

The pool combines the runs alone, so trades don't net across sleeves. Each run's costs are
scaled with its size. A move between two venues is free and immediate here; in practice each
venue would need its own balance.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from open_familyoffice.costs import capital
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.pooling.pool_run import applied
from open_familyoffice.pooling.pool_spec import BAND, PoolSpec
from open_familyoffice.portfolio_weights import BUDGET
from open_familyoffice.price_sleeves import PriceSleeve, moving_cost

# The cost of moving money in or out of a sleeve. Its arguments are the sleeve's id, the
# calendar's index and the money moved. Money and cost are shares of the starting bankroll.
Charge = Callable[[str, int, float], float]


@dataclass(frozen=True)
class Pooled:
    """The shared pool's path on the portfolio's calendar.

    Attributes:
        returns: The pool's return in each period, net of the charges.
        exposures: The capital in use in each period: each sleeve's multiplier times its
            exposure, summed.
        path: Each sleeve's multiplier in each period, by its id. It is 0 outside the
            sleeve's dates.
        demands: Each sleeve's exposure in each period, by its id. It is 0 outside its dates.
        scaled: For each period, whether a request made at its start was cut.
    """

    returns: tuple[float, ...]
    exposures: tuple[float, ...]
    path: dict[str, tuple[float, ...]]
    demands: dict[str, tuple[float, ...]]
    scaled: tuple[bool, ...]


def spans(own: Sequence[str], times: Sequence[str]) -> list[int | None]:
    """The sleeve's own period that covers each time of the calendar.

    Args:
        own: The end of each of the sleeve's periods, in order. Each is a time of ``times``.
        times: The calendar, in order.

    Returns:
        For each calendar time, the index of the sleeve's period that holds it, or None
        before the sleeve's first end and after its last.

    Examples:
        >>> spans(["b", "d"], ["a", "b", "c", "d", "e"])
        [None, 0, 1, 1, None]
    """
    out: list[int | None] = []
    k = 0
    for t in times:
        while k < len(own) and own[k] < t:
            k += 1
        # The first period starts at its own end: its start isn't known.
        inside = k < len(own) and (k > 0 or own[k] == t)
        out.append(k if inside else None)
    return out


def grants(asks: Mapping[str, float], free: float,
           first: Collection[str] = ()) -> tuple[dict[str, float], bool]:  # fmt: skip
    """Share the free capital among the requests made at one time.

    Args:
        asks: Each request, by the sleeve's id.
        free: The capital that no running sleeve holds.
        first: The sleeves that share it before the others do.

    Returns:
        Each sleeve's capital, and whether the requests were cut.

    Examples:
        >>> grants({"a": 0.5, "b": 0.25}, 1.0)
        ({'a': 0.5, 'b': 0.25}, False)
        >>> grants({"a": 0.5, "b": 0.5}, 0.5)
        ({'a': 0.25, 'b': 0.25}, True)
        >>> grants({"a": 0.5, "b": 0.5}, 0.75, ["b"])
        ({'b': 0.5, 'a': 0.25}, True)
    """
    if early := {sid: a for sid, a in asks.items() if sid in first}:
        given, short = grants(early, free)
        late = {sid: a for sid, a in asks.items() if sid not in first}
        rest, cut = grants(late, max(free - sum(given.values()), 0.0))
        return given | rest, short or cut
    total = sum(asks.values())
    if total <= free:
        return dict(asks), False
    scale = free / total
    return {sid: a * scale for sid, a in asks.items()}, True


def within(was: float, m: float) -> bool:
    """Whether a new multiplier is inside the no-trade band of the old one (:data:`BAND`).

    Args:
        was: The sleeve's old multiplier.
        m: The multiplier that its new grant gives.

    Returns:
        True when ``m`` is the old multiplier, or more by at most ``BAND`` of it. Then the
        grant holds the old size, and the pool doesn't move money.

    Examples:
        >>> within(0.5, 0.52), within(0.5, 0.53), within(0.5, 0.49)
        (True, False, False)
    """
    return was <= m <= was * (1 + BAND)


Held = dict[str, tuple[int, float, float]]  # each running sleeve: (period, multiplier, capital)


def _start(held: Held, starting: Mapping[str, int], exposures: Mapping[str, Sequence[float]],
           limit: float, charge: Charge | None, j: int, wealth: float,
           budget: float = BUDGET, first: Collection[str] = ()) -> tuple[float, bool]:  # fmt: skip
    """Grant the requests of the sleeves whose periods start at one time, in ``held``.

    Args:
        held: Each running sleeve's period, multiplier and capital. It is changed in place.
        starting: The period that starts now of each sleeve, by its id.
        exposures: Each sleeve's exposure over each of its own periods, by its id.
        limit: The most capital that one sleeve can ask for.
        charge: The cost of moving money in or out of a sleeve, or None.
        j: The calendar's index of the time.
        wealth: The pool's value at the time, as a share of its start.
        budget: The capital that the pool holds.
        first: The sleeves that the pool serves before the others.

    Returns:
        The charges paid, as a share of the starting bankroll, and whether a request was cut.
    """
    before = {sid: held.pop(sid) for sid in starting if sid in held}  # their capital is free
    locked = sum(c for _, _, c in held.values())
    asks = {sid: min(exposures[sid][k], limit) for sid, k in starting.items()}
    wanted = {s: a for s, a in asks.items() if a > 0}  # pragma: no mutate, equivalent: 0 gets 0
    given, cut = grants(wanted, max(budget - locked, 0.0), first)
    paid = 0.0
    for sid, k in starting.items():
        d = exposures[sid][k]
        _, was, had = before.get(sid, (0, 0.0, 0.0))  # pragma: no mutate, equivalent: _ unread
        if d <= 0:  # it leaves its positions at its last size, and holds no capital
            held[sid] = (k, was, 0.0)
            continue
        m = given[sid] / d
        if had > 0 and within(was, m):  # it stays in, and its grant holds its old size
            held[sid] = (k, was, was * d)
            continue
        if charge is not None and had > 0 and m != was:  # it stays in, at a new size
            paid += charge(sid, j, wealth * abs(m - was))
        held[sid] = (k, m, given[sid])
    return paid, cut


def pooled(times: Sequence[str], owns: Mapping[str, Sequence[str]],
           exposures: Mapping[str, Sequence[float]], excess: Mapping[str, Sequence[float]],
           bills: Sequence[float], cap: float | None = None,
           charge: Charge | None = None, budget: float = BUDGET,
           first: Collection[str] = ()) -> Pooled:  # fmt: skip
    """Run the sleeves as one shared pool of capital.

    Args:
        times: The calendar: every time at which a sleeve's period ends, in order.
        owns: Each sleeve's own period ends, by its id. Each is a time of ``times``.
        exposures: Each sleeve's exposure over each of its own periods, by its id.
        excess: Each sleeve's return over the bills at each calendar time, by its id. It is
            not 0 only at the end of one of its own periods (``betting_portfolios.aligned``).
        bills: The bill return of each calendar period.
        cap: The most capital that one sleeve can take, or None for no cap.
        charge: The cost of moving money in or out of a sleeve, or None when every move is
            free.
        budget: The capital that the pool holds: 1, or a cap on capital use (#3483).
        first: The sleeves that the pool serves before the others (#4859).

    Returns:
        The pool's path.
    """
    covers = {sid: spans(own, times) for sid, own in owns.items()}
    limit = budget if cap is None else cap
    held: Held = {}
    wealth = 1.0
    returns: list[float] = []
    used: list[float] = []
    scaled: list[bool] = []
    path: dict[str, list[float]] = {sid: [] for sid in owns}
    demands: dict[str, list[float]] = {sid: [] for sid in owns}
    for j, bill in enumerate(bills):
        now = {sid: k for sid, c in covers.items() if (k := c[j]) is not None}
        if wealth <= 0:  # ruined: the pool holds nothing
            returns.append(0.0)
            used.append(0.0)
            scaled.append(False)
            for sid in owns:
                path[sid].append(0.0)
                demands[sid].append(exposures[sid][now[sid]] if sid in now else 0.0)
            continue
        starting = {sid: k for sid, k in now.items() if sid not in held or held[sid][0] != k}
        for sid in [s for s in held if s not in now]:
            del held[sid]  # past its last date, so its capital is free
        paid, cut = _start(held, starting, exposures, limit, charge, j, wealth, budget, first)
        r = bill + sum(m * excess[sid][j] for sid, (_, m, _) in held.items()) - paid / wealth
        r = max(r, -1.0)  # a loss can't be more than the pool
        wealth *= 1 + r
        returns.append(r)
        used.append(sum(m * exposures[sid][k] for sid, (k, m, _) in held.items()))
        scaled.append(cut)
        for sid in owns:
            k_m = held.get(sid)
            path[sid].append(k_m[1] if k_m else 0.0)
            demands[sid].append(exposures[sid][now[sid]] if sid in now else 0.0)
    return Pooled(tuple(returns), tuple(used), {s: tuple(p) for s, p in path.items()},
                  {s: tuple(d) for s, d in demands.items()}, tuple(scaled))  # fmt: skip


def charges(replays: Mapping[str, Any], times: Sequence[str]) -> Charge:
    """The venue's cost of moving money in or out of each sleeve, on the portfolio's calendar.

    Args:
        replays: Each sleeve's run alone, by its strategy's id.
        times: The portfolio's calendar.

    Returns:
        A charge for ``betting_portfolios.combine`` and :func:`pooled`. A price sleeve pays
        :func:`price_sleeves.moving_cost`.
        A betting or contract sleeve holds cash, so a move costs it nothing.
    """

    def charge(sid: str, k: int, moved: float) -> float:
        """The cost of moving ``moved`` in or out of sleeve ``sid`` at the ``k``-th time.

        Args:
            sid: The sleeve's strategy's id.
            k: The index of the time in the calendar.
            moved: The money moved, as a share of the starting bankroll.

        Returns:
            The cost, as a share of the starting bankroll.
        """
        rep = replays[sid]
        return moving_cost(rep, times[k], moved) if isinstance(rep, PriceSleeve) else 0.0

    return charge


def weighed(replays: Mapping[str, Any], excess: Mapping[str, Sequence[float]],
            times: Sequence[str], bills: Sequence[float], cap: float | None,
            charge: Charge | None, spec: PoolSpec | None = None,
            ) -> tuple[list[float], list[float], dict[str, list[float]],
                       dict[str, Estimate]]:  # fmt: skip
    """The sleeves' runs alone, as one shared pool, with the pool's capital report.

    Args:
        replays: Each sleeve's run alone, by its strategy's id. Each has ``times`` and
            ``exposures``.
        excess: Each sleeve's return over the bills at each calendar time, by its id.
        times: The calendar.
        bills: The bill return of each calendar period.
        cap: The most capital that one sleeve can take, or None for no cap.
        charge: The cost of moving money in or out of a sleeve, or None.
        spec: The portfolio's ``pool`` block, or None for a pool with neither sizes nor gates.

    Returns:
        The pool's returns and exposures, each sleeve's weight in each period, and its
        report: "capital used <id>" for each sleeve (``capital.pool_report``), and "pool scaled
        down", the share of periods in which a request was cut.
    """
    spec = spec or PoolSpec()
    owns = {sid: rep.times for sid, rep in replays.items()}
    covers = {sid: spans(own, times) for sid, own in owns.items()}
    run = applied(spec, owns, covers, {sid: rep.exposures for sid, rep in replays.items()}, excess,
                  charge)  # fmt: skip
    pool = pooled(
        times, owns, run.exposures, run.excess, bills, cap, run.charge, spec.budget, spec.first
    )
    # The cap decides only the report's share of scaled periods, which the next line replaces.
    report = capital.pool_report(pool.path, pool.demands, cap)  # pragma: no mutate
    report[capital.SCALED_DOWN] = Estimate(statistics.fmean(pool.scaled) if pool.scaled else 0.0)
    weights = {}
    for sid, ms in pool.path.items():
        pairs = zip(ms, run.factors[sid], strict=True)  # pragma: no mutate, equivalent: one length
        weights[sid] = [m * f for m, f in pairs]
    return list(pool.returns), list(pool.exposures), weights, report
