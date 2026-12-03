"""Kalshi's event contracts as a strategy sees them, and how they are read (part of #1496).

A contract is one market of a series, such as one threshold of one month's CPI release. It
holds its trades, and its payout once settled. :func:`load` reads each contract of a series
from the store, where ``prediction_series.pull`` put them. :mod:`event_replay` replays a
strategy on them.
"""

from __future__ import annotations

import bisect
import functools
import importlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice import kalshi
from open_familyoffice.prediction_series import PAYOUT
from open_familyoffice.store import Store
from open_familyoffice.units import PREDICTION, Registry, Source, Strategy

YES, NO = "yes", "no"  # the two sides of a contract


@dataclass(frozen=True)
class Trade:
    """One trade of a contract.

    Attributes:
        time: When it traded.
        price: The yes price in dollars. The no price is 1 less this.
        size: The contracts traded.
        yes_taker: True when the taker bought yes, False when the taker bought no.
    """

    time: datetime
    price: float
    size: float
    yes_taker: bool

    def side_price(self, side: str) -> float:
        """The price of one contract of a side at this trade.

        Args:
            side: :data:`YES` or :data:`NO`.

        Returns:
            The yes price for yes, and 1 less it for no.
        """
        return self.price if side == YES else 1.0 - self.price


@dataclass(frozen=True)
class Contract:
    """One market of a series, such as one threshold of one month's CPI release.

    Attributes:
        market: The venue's id of the market.
        series: The series' symbol, such as ``KXCPI``.
        opened: When it opened.
        closes: When it closes, or closed.
        trades: Its trades, in time order.
        payout: What one yes contract paid, or None while it isn't settled.
        settled: When it settled, or None while it isn't settled.
    """

    market: str
    series: str
    opened: datetime
    closes: datetime
    trades: tuple[Trade, ...]
    payout: float | None
    settled: datetime | None

    @functools.cached_property
    def times(self) -> list[datetime]:
        """The times of its trades, in order, for a binary search.

        Returns:
            The times.
        """
        return [t.time for t in self.trades]

    def known(self, at: datetime) -> Contract:
        """The contract as it was known at ``at``: its trades by then, and no payout.

        Args:
            at: The time of the decision.

        Returns:
            A copy with the trades up to ``at`` and no payout.
        """
        kept = bisect.bisect_right(self.times, at)
        return replace(self, trades=self.trades[:kept], payout=None, settled=None)

    def last(self, at: datetime) -> Trade | None:
        """The last trade at or before ``at``.

        Args:
            at: The time.

        Returns:
            The trade, or None when there was none by then.
        """
        kept = bisect.bisect_right(self.times, at)
        return self.trades[kept - 1] if kept else None


@dataclass(frozen=True)
class Order:
    """A strategy's order to buy one side of a contract.

    Attributes:
        market: The contract's market id.
        side: :data:`YES` or :data:`NO`.
        stake: The share of the bankroll to spend on it, before fees.
        limit: None to buy as a taker. Else the price of one contract of the side at which
            the order rests on the book as a maker (:func:`contract_fills.fill`).
        hold: None to hold to settlement. Else the days after the order's last fill at which
            the replay starts to sell the position (:func:`contract_fills.sell`).
    """

    market: str
    side: str
    stake: float
    limit: float | None = None
    hold: float | None = None


@dataclass(frozen=True)
class Sell:
    """A strategy's order to sell all that it holds of a contract, before settlement.

    The replay sells as a taker from the time of the decision (:func:`contract_fills.sell`).
    A sell of a contract that isn't held does nothing.

    Attributes:
        market: The contract's market id.
    """

    market: str


StepFn = Callable[
    [datetime, Sequence[Contract], Mapping[str, Any], Any], tuple[Sequence[Order | Sell], Any]
]


def daily_closes(contract: Contract, at: datetime, count: int) -> list[float]:
    """A contract's daily closes: the last traded yes price at or before each 00:00 UTC.

    A day with no trade carries the last close forward. A day before the first trade has no
    close.

    Args:
        contract: The contract, as known at ``at``.
        at: The time of the decision. The newest close is at the last 00:00 UTC at or before it.
        count: The most closes to give.

    Returns:
        Up to ``count`` closes, the oldest first.
    """
    day = datetime(at.year, at.month, at.day, tzinfo=UTC)
    closes = []
    for k in range(count):
        last = contract.last(day - timedelta(days=k))
        if last is None:
            break
        closes.append(last.price)
    return closes[::-1]


def is_contracts(registry: Registry, strategy: Strategy) -> bool:
    """Whether a strategy trades prediction-market contracts, not price bars.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        True when each of its tickers is in the prediction markets market.
    """
    return bool(strategy.tickers) and all(
        registry.tickers[t].market == PREDICTION for t in strategy.tickers
    )


def series_of(registry: Registry, strategy: Strategy) -> list[Source]:
    """The series that a contract strategy trades: each ticker's first source.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series.

    Raises:
        ValueError: A series isn't Kalshi's, which the replay doesn't model yet.
    """
    found = [registry.tickers[t].sources[0] for t in strategy.tickers]
    for s in found:
        if s.dataset != kalshi.DATASET:
            raise ValueError(f"{s.dataset}/{s.symbol}: the contract replay reads only Kalshi")
    return found


def _when(text: str) -> datetime:
    """A bar's time as a datetime in UTC.

    Args:
        text: The ISO 8601 time.

    Returns:
        The time, in UTC when it had no zone.
    """
    t = datetime.fromisoformat(text)
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def load(store: Store, sources: Sequence[Source], at: datetime) -> list[Contract]:
    """Each contract of each series that opened by ``at``, with all its bars up to ``at``.

    Args:
        store: The store with each series' membership and each market's bars.
        sources: The series.
        at: The end of the run. No bar after it is read.

    Returns:
        The contracts, in the order that they opened.
    """
    found = []
    for source in sources:
        for bar in store.bars(source):
            opened = _when(bar.time)
            if opened > at:
                break
            for market, closes in bar.values.items():
                bars = [b for b in store.bars(Source(source.dataset, market))
                        if _when(b.time) <= at]  # fmt: skip
                trades = tuple(
                    Trade(
                        _when(b.time),
                        b.values[kalshi.PRICE],
                        b.values[kalshi.SIZE],
                        b.values[kalshi.YES_TAKER] == 1.0,
                    )  # fmt: skip
                    for b in bars
                    if kalshi.PRICE in b.values
                )
                paid = next((b for b in bars if PAYOUT in b.values), None)
                found.append(Contract(
                    market, source.symbol, opened, datetime.fromtimestamp(closes, UTC), trades,
                    paid.values[PAYOUT] if paid else None, _when(paid.time) if paid else None,
                ))  # fmt: skip
    return sorted(found, key=lambda c: (c.opened, c.market))


def step_for(strategy: Strategy) -> StepFn | None:
    """The ``step`` function of a contract strategy's module in ``strategies/``.

    Args:
        strategy: The strategy.

    Returns:
        Its ``step``, or None when it has no module.
    """
    name = strategy.id.replace("-", "_")
    try:
        module: Any = importlib.import_module(f"open_familyoffice.strategies.{name}")
    except ModuleNotFoundError:
        return None
    fn: StepFn | None = getattr(module, "step", None)
    return fn
