"""The measures of the paper on coherent prediction-market boards (#3785).

The functions here read no file and no network, so the tests can check each one.
``coherent_ladders_study.py`` pulls the data and calls them.

The notation:

- A *ladder* is a list of contracts on one number ``X``, by strike. Contract ``k`` pays when
  ``X > k``. Coherent chances of a ladder fall, or stay level, as the strike rises.
- A *partition* is a list of contracts of which exactly one pays. Its coherent chances sum to 1.
- A quote is a yes bid and a yes ask, in dollars. Its spread is the ask less the bid.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np
from scipy import optimize, stats

FLOOR = 0.01  # the lowest chance that the log score and the log odds read
TICK = 0.01  # dollars: the least spread that a weight reads
WIDEST = 1e3  # the largest scale of a fitted curve, in units of the ladder's range
Trade = dict[str, Any]
Quote = tuple[float | None, float | None]


def usable(bid: float | None, ask: float | None) -> bool:
    """Whether a quote says something: a bid below its ask, and not an empty book.

    Args:
        bid: The best yes bid, or None.
        ask: The best yes ask, or None.
    """
    return bid is not None and ask is not None and bid < ask and (bid > 0 or ask < 1)


def weights(spreads: Sequence[float]) -> np.ndarray:
    """The weight of each quote: one over its squared spread.

    Args:
        spreads: The spreads, in dollars.
    """
    return 1 / np.maximum(np.asarray(spreads, dtype=float), TICK) ** 2


def falling(values: Sequence[float], weight: Sequence[float] | None = None) -> np.ndarray:
    """The closest non-increasing sequence, by pooling adjacent violators.

    It minimises the weighted squared distance. The same sequence minimises the weighted sum
    of any Bregman divergence, such as the Kullback–Leibler divergence of each contract.

    Args:
        values: The values, by rising strike.
        weight: The weight of each value, or None for equal weights.
    """
    w = np.ones(len(values)) if weight is None else np.asarray(weight, dtype=float)
    blocks: list[list[float]] = []  # each block's mean, weight and length
    for value, one in zip(values, w, strict=True):
        blocks.append([float(value), float(one), 1])
        while len(blocks) > 1 and blocks[-2][0] < blocks[-1][0]:
            m2, w2, n2 = blocks.pop()
            m1, w1, n1 = blocks.pop()
            blocks.append([(m1 * w1 + m2 * w2) / (w1 + w2), w1 + w2, n1 + n2])
    return np.concatenate([np.full(int(n), m) for m, _, n in blocks])


def divide(values: Sequence[float]) -> np.ndarray:
    """Each value over their total: the KL projection of a partition onto a sum of 1.

    Args:
        values: The values, with a positive total.
    """
    v = np.asarray(values, dtype=float)
    return v / v.sum()


def simplex(values: Sequence[float], weight: Sequence[float]) -> np.ndarray:
    """The closest chances that sum to 1 and are not negative, by weighted squared distance.

    Args:
        values: The values of a partition.
        weight: The weight of each value.
    """
    v, w = np.asarray(values, dtype=float), np.asarray(weight, dtype=float)
    kept = np.ones(len(v), dtype=bool)
    while True:  # drop each contract whose chance would be negative, and solve again
        shift = (v[kept].sum() - 1) / (1 / w[kept]).sum()
        p = np.where(kept, v - shift / w, 0.0)
        if (p >= 0).all():
            return p
        kept &= p > 0


def shifted(values: Sequence[float]) -> np.ndarray:
    """The chances that sum to 1 after one common shift of every log odds.

    Args:
        values: The values of a partition.
    """
    x = logit(values)
    move = optimize.brentq(lambda s: expit(x + s).sum() - 1, -20, 20)
    return expit(x + move)


def logit(p: Sequence[float] | np.ndarray) -> np.ndarray:
    """The log odds, with the chances clipped to ``[FLOOR, 1 - FLOOR]``.

    Args:
        p: The chances.
    """
    q = np.clip(np.asarray(p, dtype=float), FLOOR, 1 - FLOOR)
    return np.log(q / (1 - q))


def expit(x: np.ndarray) -> np.ndarray:
    """The chance of each log odds.

    Args:
        x: The log odds.
    """
    return 1 / (1 + np.exp(-x))


def curve(strikes: Sequence[float], values: Sequence[float],
          weight: Sequence[float]) -> np.ndarray:  # fmt: skip
    """The chances of the Normal distribution that fits a ladder best, by weighted squares.

    Args:
        strikes: The strikes, rising, at least two.
        values: The coherent value of each contract.
        weight: The weight of each value.
    """
    k = np.asarray(strikes, dtype=float)
    v, root = np.asarray(values, dtype=float), np.sqrt(np.asarray(weight, dtype=float))
    x = (k - k[0]) / (k[-1] - k[0])  # so that one starting point suits every ladder
    root = root / root.max()
    middle = float(x[np.argmin(np.abs(v - 0.5))])

    def miss(t: np.ndarray) -> np.ndarray:
        """The weighted misses at a mean and a log scale.

        Args:
            t: The mean and the log of the scale.
        """
        return root * (stats.norm.cdf((t[0] - x) / math.exp(t[1])) - v)

    bounds = ([-10, math.log(1e-3)], [10, math.log(WIDEST)])
    fits = [optimize.least_squares(miss, [middle, math.log(s)], bounds=bounds)
            for s in (0.05, 0.3)]  # fmt: skip
    best = min(fits, key=lambda f: f.cost).x
    return stats.norm.cdf((best[0] - x) / math.exp(best[1]))


def touch(strike: float, spot: float, scale: float) -> float:
    """The chance that a price with no drift touches a strike before the end.

    Args:
        strike: The strike.
        spot: The price now.
        scale: The standard deviation of the log price at the end, above 0.
    """
    return min(1.0, 2 * float(stats.norm.cdf(-abs(math.log(strike / spot)) / scale)))


def blend(price: np.ndarray, anchor: np.ndarray, share: float) -> np.ndarray:
    """A weighted mean of two chances' log odds, as chances.

    Args:
        price: The chances from the prices.
        anchor: The outside chances.
        share: The weight of the outside chances, from 0 to 1.
    """
    return expit((1 - share) * logit(price) + share * logit(anchor))


def losses(chances: Sequence[float], paid: Sequence[int]) -> tuple[float, float]:
    """A board's mean Brier score and mean logarithmic loss.

    Args:
        chances: Each contract's chance.
        paid: 1 when the contract paid, else 0.
    """
    p, y = np.asarray(chances, dtype=float), np.asarray(paid, dtype=float)
    q = np.clip(p, FLOOR, 1 - FLOOR)
    log = -(y * np.log(q) + (1 - y) * np.log(1 - q))
    return float(np.mean((p - y) ** 2)), float(np.mean(log))


def interval(values: Sequence[float], draws: int, seed: int) -> tuple[float, float, float]:
    """The mean of the events' values, with a 95% interval from resampled events.

    Args:
        values: One value an event.
        draws: The resamples.
        seed: The seed.
    """
    v = np.asarray(values, dtype=float)
    picks = np.random.default_rng(seed).integers(0, len(v), (draws, len(v)))
    low, high = np.quantile(v[picks].mean(axis=1), [0.025, 0.975])
    return float(v.mean()), float(low), float(high)


def crossings(bids: Sequence[float], asks: Sequence[float]) -> list[tuple[int, int, float]]:
    """The pairs of strikes whose quotes lock in a profit before fees.

    Yes on the lower strike and no on the higher one pay at least 1 together. They cost
    ``ask(low) + 1 - bid(high)``, so they lock in ``bid(high) - ask(low)``.

    Args:
        bids: The yes bids, by rising strike.
        asks: The yes asks, by rising strike.

    Returns:
        The lower contract, the higher contract and the locked profit, for each such pair.
    """
    n = len(bids)
    return [(i, j, bids[j] - asks[i]) for i in range(n) for j in range(i + 1, n)
            if bids[j] > asks[i]]  # fmt: skip


def _trade(chance: float, cost: float, won: float, most: float, *legs: tuple[int, str]) -> Trade:
    """One purchase, held to its payout.

    Args:
        chance: The fair value of what it pays, in dollars.
        cost: Its price with the fees.
        won: What it paid.
        most: The most that it can pay.
        legs: Its contracts, each with the side bought. The first one names the trade.
    """
    return {"legs": legs, "edge": float(chance - cost), "cost": float(cost),
            "profit": float(won - cost), "most": most}  # fmt: skip


def singles(fair: Sequence[float], bids: Sequence[float], asks: Sequence[float],
            paid: Sequence[int], gap: float, fee: Callable[[float], float]
            ) -> list[Trade]:  # fmt: skip
    """The single contracts that a taker buys when the fair chance beats the cost by a gap.

    Args:
        fair: Each contract's fair chance.
        bids: The yes bids.
        asks: The yes asks.
        paid: 1 when the contract paid, else 0.
        gap: The least edge after the fee, in dollars.
        fee: The taker fee of one contract at a price.
    """
    out = []
    for i, p in enumerate(fair):
        for side, chance, price, won in (("yes", p, asks[i], paid[i]),
                                         ("no", 1 - p, 1 - bids[i], 1 - paid[i])):  # fmt: skip
            if 0 < price < 1:  # nobody sells at 1
                cost = price + fee(price)
                if chance - cost >= gap:
                    out.append(_trade(chance, cost, won, 1, (i, side)))
    return out


def verticals(fair: Sequence[float], bids: Sequence[float], asks: Sequence[float],
              paid: Sequence[int], gap: float, fee: Callable[[float], float]
              ) -> list[Trade]:  # fmt: skip
    """The spreads between neighbouring strikes that a taker buys, in either direction.

    A long spread is yes on strike ``i`` and no on strike ``i + 1``. It pays 2 when the number
    falls between them, and 1 otherwise. A short spread is no on ``i`` and yes on ``i + 1``. It
    pays 0 when the number falls between them, and 1 otherwise.

    Args:
        fair: Each contract's fair chance, by rising strike.
        bids: The yes bids.
        asks: The yes asks.
        paid: 1 when the contract paid, else 0.
        gap: The least edge after both fees, in dollars.
        fee: The taker fee of one contract at a price.
    """
    out = []
    for i in range(len(fair) - 1):
        j = i + 1
        inside, hit = fair[i] - fair[j], paid[i] - paid[j]
        for sides, a, b, sign in ((("yes", "no"), asks[i], 1 - bids[j], 1),
                                        (("no", "yes"), 1 - bids[i], asks[j], -1)):  # fmt: skip
            if 0 < a < 1 and 0 < b < 1:
                cost, value = a + b + fee(a) + fee(b), 1 + sign * inside
                if value - cost >= gap:
                    out.append(_trade(value, cost, 1 + sign * hit, 2 if sign > 0 else 1,
                                      (i, sides[0]), (j, sides[1])))  # fmt: skip
    return out


def standing(trade: Trade, before: Sequence[Quote], after: Sequence[Quote]) -> bool:
    """Whether every leg of a trade can still be bought at its price or better.

    Args:
        trade: The trade.
        before: Each contract's bid and ask at the decision.
        after: Each contract's bid and ask later.
    """
    for i, side in trade["legs"]:
        (bid, ask), (bid2, ask2) = before[i], after[i]
        if (ask2 is None or ask2 > ask) if side == "yes" else (bid2 is None or bid2 < bid):
            return False
    return True
