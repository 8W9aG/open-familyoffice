"""Fill rules for the harness: volume caps (#383), trade-through limit fills (#439) and holds.

``harness.simulate`` caps each fill at :data:`stress.PARTICIPATION` of its bar's volume (#383).
For maker orders, :func:`limit_fill` fills only when the next bar trades strictly through the
limit, never on a touch (#439).
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.costs.costs import FX_VENUE, VENUES, CostModel
from open_familyoffice.evaluation.evaluation import WARNING, Check
from open_familyoffice.evaluation.stats.stress import PARTICIPATION

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Market
    from open_familyoffice.evaluation.runs import Run

LIMIT_WARNING = f"{WARNING} (#439)"
NEAR = 1e-9  # the gross exposure above a limit that is only rounding, as in strategies.checked
MANY_CUTS = 0.01  # the share of a run's periods from which a ticker's cut fills are reported


def tradable(
    closes: Mapping[str, Mapping[datetime, float]],
    start: datetime,
    end: datetime,
    target: Mapping[str, float],
    *,
    check: bool,
) -> dict[str, float]:
    """Validate a policy's targets and keep only tickers priced at both ends (#1191).

    Args:
        closes: Each market ticker's closes by time.
        start: Period start time, when the policy acted.
        end: Period end time.
        target: Target weights keyed by ticker.
        check: When True, reject non-finite weights and tickers with no closes in the market.

    Returns:
        Targets whose tickers have closes at both ``start`` and ``end``.

    Raises:
        ValueError: ``check`` is True and a ticker has no closes or a weight is non-finite.
    """
    if check:
        for ticker, weight in target.items():
            if not closes.get(ticker):
                raise ValueError(f"{start.isoformat()}: {ticker!r} has no closes in the market")
            if isinstance(weight, bool) or not math.isfinite(weight):
                raise ValueError(
                    f"{start.isoformat()}: weight for {ticker!r} is not finite: {weight!r}"
                )
    return {k: w for k, w in target.items() if {start, end} <= closes[k].keys()}


def capped(m: Market, ticker: str, at: datetime, quantity: float,
           side: float = 0.0) -> tuple[float, float | None]:  # fmt: skip
    """A fill's quantity, at most :data:`stress.PARTICIPATION` of its bar's volume (#383).

    A future's volume counts contracts, so its quantity is compared in contracts (#652).
    ``Market.reported`` gives the ticker's first volume above 0. From that time, a bar of volume
    0 is a bar in which nothing traded, so nothing fills in it (#2646). Before that time, the
    source reports no volume, so nothing is capped. A spot currency pair reports no volume.
    ``futures.priced`` leaves out a provider's future's bars of 0, so they cap nothing (#4191).
    An A share at its price limit fills nothing on one side (``Market.halts``, #1547).

    Args:
        m: The market.
        ticker: The ticker.
        at: The bar's time, when the fill trades.
        quantity: The quantity the policy wants, in points.
        side: 1 for a purchase and -1 for a sale, which only ``Market.halts`` reads.

    Returns:
        The quantity to fill, in points, and the wanted quantity's share of the bar's volume.
        The share is None when the bar has no volume or a volume of 0. Then the quantity is 0
        when the ticker reports volume by ``at``, and the whole quantity when it doesn't.
    """
    if side in m.halts.get(ticker, {}).get(at, ()):
        return 0.0, None
    volume = m.volumes.get(ticker, {}).get(at)
    if volume is None or volume < 0:
        return quantity, None
    if not volume:  # a bar of 0: nothing traded, if the ticker reports volume by now
        first = m.reported.get(ticker)
        reports = first is not None and first < at  # pragma: no mutate, first has a volume, at not
        return (0.0 if reports else quantity), None
    # Futures bar volume is in contracts while quantity is in underlying units (#652).
    capacity = volume * m.multipliers.get(ticker, 1.0)
    return min(quantity, PARTICIPATION * capacity), quantity / capacity


def cut_check(run: Run) -> Check | None:
    """A warning that the volume cap kept the run from the weights that its rule wants (#4191).

    A cut fill waits for the next bar. So the run holds less than the rule wants in that period,
    or more when the rule is selling.

    Args:
        run: The run.

    Returns:
        The check, named ``cut fills``, which never changes the verdict. It names each ticker
        whose fills the cap cut in more than :data:`MANY_CUTS` of the periods, the most first.
        None when there is no such ticker.
    """
    many = [(n, t) for t, n in run.cuts if n > MANY_CUTS * len(run.returns)]
    if not many:
        return None
    named = ", ".join(f"{t} {n:,}" for n, t in sorted(many, key=lambda c: (-c[0], c[1])))
    return Check("cut fills", False, f"{WARNING} (#4191): the volume cap cut fills in many of the "
                 f"{len(run.returns):,} periods, so the run held other weights than its rule "
                 f"wants: {named}")  # fmt: skip


def hold(target: dict[str, float], weights: Mapping[str, float], ticker: str) -> None:
    """Keep ``ticker`` at its drifted weight in ``target``, for an order that makes no trade.

    A maker order that doesn't trade through makes no trade (#439). So does an order at a close
    at or below 0, because no quantity can be sized at such a price (#1069). A ticker that isn't
    held stays out of ``target``.

    Args:
        target: The weights to trade to, which this changes.
        weights: The weights drifted to the bar.
        ticker: The ticker that makes no trade.

    Examples:
        >>> target = {"A": 0.5, "B": 0.5}
        >>> hold(target, {"A": 0.4}, "A")
        >>> hold(target, {"A": 0.4}, "B")
        >>> target
        {'A': 0.4}
    """
    if ticker in weights:
        target[ticker] = weights[ticker]
    else:
        target.pop(ticker, None)


def _stays(held: float, aim: float) -> float:
    """The part of a held position's size that stays as it moves to ``aim``.

    Args:
        held: The weight before the order.
        aim: The weight after it.

    Returns:
        The smaller of the two sizes, or 0 when the position closes or changes its side.

    Examples:
        >>> _stays(0.5, 0.2), _stays(-0.2, -0.5), _stays(0.5, -0.5)
        (0.2, 0.2, 0.0)
    """
    return min(abs(held), abs(aim)) if held * aim > 0 else 0.0  # pragma: no mutate, equivalent: >=


def afford(
    orders: dict[str, float],
    target: dict[str, float],
    weights: Mapping[str, float],
    retry: dict[str, float],
    limit: float,
) -> None:
    """Cut a bar's purchases, all by one factor, so that the gross exposure keeps to ``limit``.

    A sale that the volume cap cut, or a maker sale that did not fill, leaves its position in
    the run. A full purchase beside it would then need cash that the run does not have (#4243).
    A purchase is each part of an order that makes a position larger, long or short. So the
    order that turns a long into a short is a sale, and then a purchase.

    No position is sold to make room, so a book that drifted above ``limit`` stays there
    (#1089). The rest of a purchase waits in ``retry`` while the cap holds back a sale. With no
    such sale, no more cash is on its way, so the rest of the order ends.

    Args:
        orders: Each fill's signed quantity by ticker, which this changes.
        target: The weights after the fills, which this changes.
        weights: The weights drifted to the bar.
        retry: The targets of the fills that the volume cap cut, which this changes.
        limit: The most gross exposure, Σ|w|, that a purchase can take the run to.

    Examples:
        >>> orders, target, retry = {"A": 10.0, "B": 100.0}, {"A": 0.9, "B": 1.0}, {"A": 0.0}
        >>> afford(orders, target, {"A": 1.0}, retry, 1.0)
        >>> {t: round(w, 9) for t, w in target.items()}, round(orders["B"], 9), retry
        ({'A': 0.9, 'B': 0.1}, 10.0, {'A': 0.0, 'B': 1.0})
    """
    gross = sum(map(abs, target.values()))
    if gross <= limit + NEAR:  # pragma: no mutate, equivalent: < differs at one float
        return
    stays = {t: _stays(weights.get(t, 0.0), w) for t, w in target.items()}
    grown = {t: g for t, w in target.items() if (g := abs(w) - stays[t]) > 0}
    room = limit - sum(stays.values())
    # The share of each purchase that has cash. A room that is only rounding makes no order.
    short_of_cash = room <= NEAR  # pragma: no mutate, equivalent: < differs at one float
    share = 0.0 if short_of_cash else room / sum(grown.values())
    waits = any(_stays(held, retry[t]) < abs(held) for t, held in weights.items() if t in retry)
    for ticker, size in grown.items():
        held, aim = weights.get(ticker, 0.0), target[ticker]
        if waits:
            retry.setdefault(ticker, aim)
        else:
            retry.pop(ticker, None)
        target[ticker] = math.copysign(stays[ticker] + size * share, aim)
        orders[ticker] *= (target[ticker] - held) / (aim - held)
        if not orders[ticker]:
            del orders[ticker]
            hold(target, weights, ticker)


def trades_through(side: float, limit: float, high: float, low: float) -> bool:
    """Whether a bar trades strictly through a resting limit order (#439).

    Highs and lows are noisy, so a limit order that only touches the bar's range may not have
    filled. A buy limit (``side > 0``) fills only when ``low < limit``, never at
    ``low == limit``. A sell limit (``side < 0``) fills only when ``high > limit``, never at
    ``high == limit``.

    Args:
        side: Positive for a buy limit, negative for a sell limit.
        limit: The resting limit price.
        high: The next bar's high price.
        low: The next bar's low price.

    Returns:
        True when the bar trades strictly through ``limit``.

    Raises:
        ValueError: ``side`` is 0, any price isn't finite, or ``low > high``.
    """
    if not math.isfinite(side) or side == 0:
        raise ValueError(f"side must be a finite non-zero number: {side}")
    if not (math.isfinite(limit) and math.isfinite(high) and math.isfinite(low)):
        raise ValueError(f"limit, high and low must be finite: {limit}, {high}, {low}")
    if low > high:
        raise ValueError(f"low {low} exceeds high {high}")
    return low < limit if side > 0 else high > limit


def limit_fill(
    m: Market, ticker: str, at: datetime, side: float, limit: float
) -> tuple[bool, bool]:
    """Whether a resting limit order fills on bar ``at``, or only touches ``limit`` (#439).

    Args:
        m: The market, with each ticker's highs and lows.
        ticker: The ticker.
        at: The next bar's time, whose range decides the fill.
        side: Positive for a buy limit, negative for a sell limit.
        limit: The resting limit price.

    Returns:
        ``(filled, touched_only)``. Missing high or low gives ``(False, False)`` so a bar
        without a range never fills a maker order optimistically.
    """
    high = m.highs.get(ticker, {}).get(at)
    low = m.lows.get(ticker, {}).get(at)
    if high is None or low is None:
        return False, False
    if trades_through(side, limit, high, low):
        return True, False
    touched = low == limit if side > 0 else high == limit
    return False, touched


def limit_check(unfilled: int, touched: int) -> Check:
    """A warning reporting resting limit orders that didn't trade through (#439).

    Args:
        unfilled: How many maker orders didn't fill because the next bar didn't trade through.
        touched: How many of those touched the limit price without trading through it.

    Returns:
        The check, named ``limit fills``. It never changes the verdict.
    """
    if not unfilled:
        return Check(
            "limit fills",
            True,
            f"{LIMIT_WARNING}: every maker order traded through its limit",
        )
    return Check(
        "limit fills",
        False,
        f"{LIMIT_WARNING}: {unfilled} maker orders didn't fill "
        f"({touched} touched the limit without trading through)",
    )


def partial(held: float, moved: float, aim: float) -> float:
    """A ticker's weight after a capped fill: what it held plus what moved, never past its aim.

    Selling out sizes the sale by the units held, whose value can exceed the drifted weight.
    So a capped sale could cross zero, and mark a long-only run short (#1223). The weight
    stays between ``held`` and ``aim``. A deliberate flip from long to short, whose aim is
    past zero, still crosses.

    Args:
        held: The weight before the fill.
        moved: The weight the capped fill moved, with its sign.
        aim: The weight the policy wanted.

    Returns:
        ``held + moved``, kept between ``held`` and ``aim``.
    """
    return min(max(held + moved, min(held, aim)), max(held, aim))


def payer(m: Market, ticker: str, model: CostModel) -> CostModel:
    """The cost model that charges a ticker's fills.

    Args:
        m: The market.
        ticker: The ticker.
        model: The run's cost model.

    Returns:
        The ticker's own venue (#1347), or the FX venue for a currency pair (#1189), or
        ``model``.
    """
    venue = m.fees.get(ticker) or (FX_VENUE if ticker in m.carry else None)
    return VENUES[venue] if venue else model
