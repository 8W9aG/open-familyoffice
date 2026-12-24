"""Do the stocks that members of Congress buy beat the market after the filing? (#976, #814).

The design was fixed in the issue's plan, and in this file's first commit, before any price or
return was read. The trials are :data:`TRIALS`: three holds by three weights. Each tests
whether purchases' mean net abnormal return is above zero, one-sided, with standard errors
clustered by filing week. Holm's correction runs across the nine. The sales are the
comparison, and random tickers on the same filing days are the null.

An event is entered at the close of the first trading day after its report's filing date.
Its abnormal return over N trading days is its total return (Yahoo's ``Adj Close``) minus
SPY's over the same days. A round trip costs IBKR Pro Fixed's commission on an order of
:data:`ORDER`, plus :data:`SPREAD` each way.

The prices come from the private pull cache, and the data never leaves this machine. The
paper reports aggregates only, with no result for a named member.
"""

from __future__ import annotations

import bisect
import math
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date

import numpy as np

from open_familyoffice.data.filings.congress import Trade

HOLDS = (20, 60, 120)  # trading days held
WEIGHTS = ("equal", "amount", "member")  # how the events in a trial are weighted
TRIALS = tuple((hold, weight) for hold in HOLDS for weight in WEIGHTS)  # the nine, in order
FIRST = "2014-01-01"  # the first year with parsed trades in either chamber (#1167, #1386)
BENCHMARK = "SPY"
ORDER = 10_000.0  # an order's size in US dollars, for the commission
SPREAD = 0.0005  # half the bid-ask spread, paid on each side of a round trip
SEED = 976
DRAWS = 1000  # random-ticker draws in the null
ALPHA = 0.05  # Holm's family-wise level across TRIALS.
FLOOR = 0.01  # an adjusted close at or below this, in US dollars, is a bad bar (#1386).
PATH_DAYS = 120  # the longest day of the cumulative path in the figure


@dataclass(frozen=True)
class Event:
    """One disclosed stock trade, as the test enters it.

    Attributes:
        ticker: Yahoo's symbol.
        filed: The report's filing date, ISO 8601.
        member: The member's name, as filed. Used only to weight, never reported.
        owner: "self", "spouse", "joint", "child" or the Senate's own word.
        side: "buy" or "sell".
        amount: The amount bracket's midpoint, in US dollars.
        chamber: "house" or "senate", the chamber whose site filed the report.
    """

    ticker: str
    filed: str
    member: str
    owner: str
    side: str
    amount: float
    chamber: str


def symbol(ticker: str) -> str:
    """Yahoo's symbol for a ticker as a report gives it, such as "BRK-B" for "BRK.B".

    Args:
        ticker: The ticker as filed.

    Returns:
        The symbol, in capitals, with each "." or "/" as "-".
    """
    return ticker.strip().upper().replace(".", "-").replace("/", "-")


def events(trades: Iterable[Trade], first: str = FIRST) -> tuple[list[Event], Counter[str]]:
    """The test's events: stock purchases and sales filed on or after ``first``.

    Args:
        trades: The kept trades (``congress.kept``).
        first: The first filing date kept.

    Returns:
        The events, by filing date, and a count of the trades left out by reason.
    """
    out, dropped = [], Counter[str]()
    for t in trades:
        if t.kind != "stock":
            dropped["not a stock"] += 1
        elif t.side not in ("buy", "sell"):
            dropped["an exchange"] += 1
        elif t.report.filed < first:
            dropped["filed before " + first] += 1
        elif not t.ticker.strip():
            dropped["no ticker"] += 1
        else:
            out.append(Event(symbol(t.ticker), t.report.filed, t.report.member, t.owner,
                             t.side, (t.low + t.high) / 2, t.report.chamber))  # fmt: skip
    return sorted(out, key=lambda e: (e.filed, e.ticker)), dropped


def delay(trades: Iterable[Trade], first: str = FIRST) -> dict[str, float]:
    """The days from a stock purchase to its report's filing: the median and quartiles.

    Args:
        trades: The kept trades.
        first: The first filing date counted.

    Returns:
        "q1", "median" and "q3", over purchases with a trade date from 0 to 400 days before
        the filing. A larger gap is a misread date.
    """
    days = []
    for t in trades:
        if t.kind == "stock" and t.side == "buy" and t.report.filed >= first:
            gap = (date.fromisoformat(t.report.filed) - date.fromisoformat(t.traded)).days
            if 0 <= gap <= 400:
                days.append(gap)
    q1, median, q3 = np.percentile(days, [25, 50, 75])
    return {"q1": float(q1), "median": float(median), "q3": float(q3)}


@dataclass(frozen=True)
class Panel:
    """Prices on the benchmark's trading days.

    Attributes:
        days: The trading days, ISO 8601, ascending.
        tickers: Each column's symbol.
        prices: Adjusted closes, days by tickers, NaN where a ticker has no bar.
        benchmark: The benchmark's adjusted close on each day.
    """

    days: list[str]
    tickers: list[str]
    prices: np.ndarray
    benchmark: np.ndarray

    def entry(self, filed: str) -> int:
        """The index of the first trading day after ``filed``.

        Args:
            filed: A filing date, ISO 8601.

        Returns:
            The index, which is ``len(days)`` when no day follows.
        """
        return bisect.bisect_right(self.days, filed)


def panel(series: dict[str, dict[str, float]], benchmark: str = BENCHMARK) -> Panel:
    """A :class:`Panel` from each symbol's adjusted close by day.

    Args:
        series: Each symbol's closes, as {day: close}. It must hold ``benchmark``.
        benchmark: The symbol whose days are the calendar.

    Returns:
        The panel, with every other symbol as a column. A close at or below :data:`FLOOR`
        is NaN: Yahoo gives some foreign and over-the-counter symbols adjusted closes near
        zero or below it, which would make returns of thousands of percent.
    """
    days = sorted(series[benchmark])
    tickers = sorted(s for s in series if s != benchmark)
    prices = np.full((len(days), len(tickers)), np.nan)
    for j, s in enumerate(tickers):
        prices[:, j] = [series[s].get(d, np.nan) for d in days]
    prices[prices <= FLOOR] = np.nan
    return Panel(days, tickers, prices, np.array([series[benchmark][d] for d in days]))


def cost(price: np.ndarray | float) -> np.ndarray | float:
    """A round trip's cost as a fraction of :data:`ORDER`, at ``price`` a share.

    Args:
        price: The entry price.

    Returns:
        Two IBKR Pro Fixed commissions and two half-spreads, over the order's value.
    """
    shares = ORDER / np.asarray(price, dtype=float)
    commission = np.minimum(np.maximum(0.005 * shares, 1.0), 0.01 * ORDER)
    return 2 * commission / ORDER + 2 * SPREAD


def abnormal(p: Panel, start: int, hold: int, net: bool = True) -> np.ndarray:
    """Every ticker's abnormal return over ``hold`` days from the day ``start``.

    Args:
        p: The panel.
        start: The entry day's index.
        hold: The trading days held.
        net: Whether to take the round trip's cost off.

    Returns:
        One return per ticker, NaN where a ticker has no bar at entry or exit, or where the
        hold runs past the panel's last day.
    """
    if start + hold >= len(p.days):
        return np.full(len(p.tickers), np.nan)
    entry, leave = p.prices[start], p.prices[start + hold]
    market = p.benchmark[start + hold] / p.benchmark[start] - 1
    out = leave / entry - 1 - market
    return out - cost(entry) if net else out


def weights(chosen: Sequence[Event], weight: str) -> np.ndarray:
    """Each event's weight in a trial, before normalising.

    Args:
        chosen: The trial's events.
        weight: One of :data:`WEIGHTS`.

    Returns:
        1 each for "equal", the amount's midpoint for "amount", and one over the member's
        count of events for "member", so that each member counts once.

    Raises:
        ValueError: ``weight`` isn't one of :data:`WEIGHTS`.
    """
    if weight == "equal":
        return np.ones(len(chosen))
    if weight == "amount":
        return np.array([e.amount for e in chosen])
    if weight == "member":
        count = Counter(e.member for e in chosen)
        return np.array([1 / count[e.member] for e in chosen])
    raise ValueError(f"no weight {weight!r}: one of {WEIGHTS}")


def week(day: str) -> str:
    """The ISO week of a day, the test's cluster.

    Args:
        day: A date, ISO 8601.

    Returns:
        The year and week, such as "2020-W07".
    """
    y, w, _ = date.fromisoformat(day[:10]).isocalendar()
    return f"{y}-W{w:02d}"


def clustered(r: np.ndarray, w: np.ndarray, groups: Sequence[str]) -> tuple[float, float]:
    """A weighted mean and its standard error, clustered by group.

    Args:
        r: The returns.
        w: Their weights.
        groups: Each return's cluster.

    Returns:
        The mean, and its standard error with the small-sample factor G / (G - 1). The
        error is NaN with fewer than two clusters.
    """
    share = w / w.sum()
    mean = float(share @ r)
    sums: dict[str, float] = defaultdict(float)
    for g, u in zip(groups, share * (r - mean), strict=True):
        sums[g] += float(u)
    n = len(sums)
    if n < 2:
        return mean, math.nan
    return mean, math.sqrt(n / (n - 1) * sum(s * s for s in sums.values()))


def one_sided(mean: float, se: float) -> float:
    """The one-sided p-value that a mean is above zero, from the normal.

    Args:
        mean: The estimate.
        se: Its standard error.

    Returns:
        P(Z >= mean / se).
    """
    return 0.5 * math.erfc(mean / se / math.sqrt(2))


def holm(p: Sequence[float], alpha: float = ALPHA) -> list[bool]:
    """Holm's step-down test: which hypotheses are rejected at family-wise ``alpha``.

    Args:
        p: The p-values.
        alpha: The family-wise level.

    Returns:
        Whether each hypothesis is rejected, in the order of ``p``.
    """
    order = sorted(range(len(p)), key=lambda i: p[i])
    out = [False] * len(p)
    for rank, i in enumerate(order):
        if p[i] > alpha / (len(p) - rank):
            break
        out[i] = True
    return out


class Returns:
    """Each event's abnormal return at one hold, with each entry day's returns computed once.

    Args:
        p: The panel.
        hold: The trading days held.
        net: Whether to take each round trip's cost off.
    """

    def __init__(self, p: Panel, hold: int, net: bool = True) -> None:
        self.p, self.hold, self.net = p, hold, net
        self.column = {s: j for j, s in enumerate(p.tickers)}
        self._rows: dict[int, np.ndarray] = {}

    def row(self, start: int) -> np.ndarray:
        """Every ticker's return from the day ``start`` (:func:`abnormal`).

        Args:
            start: The entry day's index.

        Returns:
            One return per ticker, NaN where it has none.
        """
        if start not in self._rows:
            self._rows[start] = abnormal(self.p, start, self.hold, self.net)
        return self._rows[start]

    def of(self, chosen: Sequence[Event]) -> tuple[list[Event], np.ndarray]:
        """The events that have a return, and their returns.

        Args:
            chosen: The events.

        Returns:
            The kept events, in order, and one return each.
        """
        kept, out = [], []
        for e in chosen:
            j = self.column.get(e.ticker)
            r = math.nan if j is None else float(self.row(self.p.entry(e.filed))[j])
            if math.isfinite(r):
                kept.append(e)
                out.append(r)
        return kept, np.array(out)


def side(returns: Returns, chosen: Sequence[Event], weight: str) -> dict[str, float]:
    """One side's weighted mean, its clustered error and its one-sided p-value.

    Args:
        returns: The returns at the trial's hold.
        chosen: The side's events.
        weight: One of :data:`WEIGHTS`.

    Returns:
        "n", "mean", "se" and "p" (one-sided, above zero).
    """
    kept, r = returns.of(chosen)
    mean, se = clustered(r, weights(kept, weight), [week(e.filed) for e in kept])
    return {"n": len(kept), "mean": mean, "se": se, "p": one_sided(mean, se)}


def difference(a: dict[str, float], b: dict[str, float]) -> dict[str, float]:
    """The difference of two sides' means, with a two-sided p-value.

    The error treats the sides as independent, which ignores filing weeks they share.

    Args:
        a: The first side (:func:`side`).
        b: The second.

    Returns:
        "mean", "se" and "p" of ``a`` minus ``b``.
    """
    mean, se = a["mean"] - b["mean"], math.hypot(a["se"], b["se"])
    return {"mean": mean, "se": se, "p": math.erfc(abs(mean / se) / math.sqrt(2))}


def null(returns: Returns, kept: Sequence[Event], rng: np.random.Generator,
         draws: int = DRAWS) -> np.ndarray:  # fmt: skip
    """Random tickers' returns in place of each event's, drawn on the event's own entry day.

    Each draw replaces each event's ticker with one drawn at random, with replacement, from
    the tickers that have a return from that day.

    Args:
        returns: The returns at the trial's hold.
        kept: The events that have a return (:meth:`Returns.of`).
        rng: The generator, seeded with :data:`SEED`.
        draws: How many draws.

    Returns:
        The drawn returns, draws by events, in the order of ``kept``.
    """
    out = np.empty((draws, len(kept)))
    by_day: dict[int, list[int]] = defaultdict(list)
    for i, e in enumerate(kept):
        by_day[returns.p.entry(e.filed)].append(i)
    for start, index in sorted(by_day.items()):
        pool = returns.row(start)
        pool = pool[np.isfinite(pool)]
        out[:, index] = pool[rng.integers(0, len(pool), (draws, len(index)))]
    return out


def against(observed: float, drawn: np.ndarray) -> float:
    """The share of draws at or above the observed value, counting the observed one.

    Args:
        observed: The trial's value.
        drawn: The null's values.

    Returns:
        (1 + draws at or above) / (1 + draws).
    """
    return float((1 + np.sum(drawn >= observed)) / (1 + len(drawn)))


def path(p: Panel, chosen: Sequence[Event], days: int = PATH_DAYS) -> list[float]:
    """The mean cumulative abnormal return, before costs, on each day from entry.

    Only events with a return at ``days`` count, so each day has the same events.

    Args:
        p: The panel.
        chosen: The events.
        days: The last day.

    Returns:
        The equal-weighted mean on each day from 0 to ``days``.
    """
    kept, _ = Returns(p, days, net=False).of(chosen)
    return [float(Returns(p, d, net=False).of(kept)[1].mean()) for d in range(days + 1)]
