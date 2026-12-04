"""Kalshi's and Polymarket's event contracts as a strategy sees them, and how they are read.

A contract is one market of a series, such as one threshold of one month's CPI release. It
holds its trades, and its payout once settled. :func:`load` reads each contract of a series
from the store, where ``prediction_series.pull`` put them. :mod:`event_replay` replays a
strategy on them (#1496).

A Polymarket market has two outcomes, such as Up and Down. Here its first outcome is
:data:`YES` and its second is :data:`NO`, and its payout is the first outcome's (#1752).

A contract strategy can also read signals. A signal is a ticker of another market that sets
``tradable: false``, such as an economic series. The strategy trades none of it. At each
decision, the replay gives ``step`` each signal's bars as they were known at that time, in
``params[SIGNALS]`` (:func:`signals_of`, :func:`with_signals`).
"""

from __future__ import annotations

import bisect
import functools
import importlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice import kalshi, polymarket
from open_familyoffice.fetchers import BACKFILL
from open_familyoffice.prediction_series import PAYOUT
from open_familyoffice.records import known_lines
from open_familyoffice.store import Bar, Store
from open_familyoffice.units import PREDICTION, Registry, Source, Strategy

YES, NO = "yes", "no"  # the two sides of a contract
FEE_VENUE = "kalshi"  # the costs.VENUES key of a series whose ticker names no fees
DATASETS = (kalshi.DATASET, polymarket.DATASET)  # the venues that the replay reads
# The share of each matched trade that reverts on-chain, by dataset (#1752). None at Kalshi.
HAIRCUTS = {polymarket.DATASET: polymarket.REVERT_HAIRCUT}
SIGNALS = "signals"  # the key of the signals' bars in the params that step gets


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
        settled: When it settled, or None while it isn't settled. At Polymarket, this is
            when UMA resolved it, which can be days after it closes when it is disputed.
        venue: The ``costs.VENUES`` key of the fee that each fill pays.
        haircut: The share of each trade's size that can't fill, because so much of a
            matched trade reverts on-chain (:data:`HAIRCUTS`). 0 at Kalshi.
    """

    market: str
    series: str
    opened: datetime
    closes: datetime
    trades: tuple[Trade, ...]
    payout: float | None
    settled: datetime | None
    venue: str = FEE_VENUE
    haircut: float = 0.0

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
        until: None to fill only for one step after the decision (a day, or an hour for an
            hourly strategy). Else the time at which the order stops filling, such as the
            contract's ``closes``. Until then, the part of the order that is not filled
            stays on the book across the later decision times (:func:`event_replay.replay`).
    """

    market: str
    side: str
    stake: float
    limit: float | None = None
    hold: float | None = None
    until: datetime | None = None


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


def _is_signal(registry: Registry, ticker: str) -> bool:
    """Whether a ticker is a contract strategy's signal: not a contract, and not tradable.

    Args:
        registry: The registry.
        ticker: The ticker's id.

    Returns:
        True when the ticker is outside the prediction markets market and is not tradable.
    """
    t = registry.tickers[ticker]
    return t.market != PREDICTION and not t.tradable


def is_contracts(registry: Registry, strategy: Strategy) -> bool:
    """Whether a strategy trades prediction-market contracts, not price bars.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        True when one or more of its tickers is in the prediction markets market, and each
        of the others is a signal.
    """
    traded = [t for t in strategy.tickers if registry.tickers[t].market == PREDICTION]
    return bool(traded) and all(t in traded or _is_signal(registry, t) for t in strategy.tickers)


def series_of(registry: Registry, strategy: Strategy) -> list[Source]:
    """The series that a contract strategy trades: each contract ticker's first source.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series. A signal is not one of them (:func:`signals_of`).

    Raises:
        ValueError: A series isn't Kalshi's or Polymarket's, which the replay doesn't model.
    """
    found = [registry.tickers[t].sources[0] for t in strategy.tickers
             if registry.tickers[t].market == PREDICTION]  # fmt: skip
    for s in found:
        if s.dataset not in DATASETS:
            raise ValueError(f"{s.dataset}/{s.symbol}: the contract replay reads only "
                             f"{' and '.join(DATASETS)}")  # fmt: skip
    return found


def signals_of(registry: Registry, strategy: Strategy) -> dict[str, Source]:
    """The signals that a contract strategy reads: each signal ticker's first source.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        Each signal's ticker id and its series.
    """
    return {t: registry.tickers[t].sources[0] for t in strategy.tickers
            if _is_signal(registry, t)}  # fmt: skip


Signals = Mapping[str, tuple[str, Sequence[dict[str, Any]]]]  # ticker: (dataset, stored lines)


def signal_records(
    store: Store, signals: Mapping[str, Source]
) -> dict[str, tuple[str, list[dict[str, Any]]]]:
    """Each signal's dataset and stored lines, for :func:`with_signals`.

    Args:
        store: The store with each signal's series.
        signals: Each signal's ticker id and series, from :func:`signals_of`.

    Returns:
        Each signal's ticker id, with its series' dataset and lines.
    """
    return {t: (s.dataset, store.records(s)) for t, s in signals.items()}


def with_signals(params: Mapping[str, Any], records: Signals, at: datetime) -> Mapping[str, Any]:
    """The params that ``step`` gets at ``at``: the spec's, with each signal as known at ``at``.

    A line is known from its ``known`` time, such as a FRED vintage's. A line with none is
    known from its ``seen_at``. A back-filled line can be known earlier: at its own time plus
    its dataset's delay (``fetchers.BACKFILL``). This is :func:`records.known_lines`' rule.

    Args:
        params: The spec's parameters.
        records: Each signal's dataset and lines, from :func:`signal_records`.
        at: The time of the decision.

    Returns:
        ``params`` itself when there is no signal. Else a copy with :data:`SIGNALS`: each
        signal's ticker id and its bars known at ``at``, in time order.
    """
    if not records:
        return params
    found = {}
    for ticker, (dataset, lines) in records.items():
        known = known_lines(list(lines), at, BACKFILL.get(dataset))
        found[ticker] = [Bar(t, known[t]["values"]) for t in sorted(known)]
    return {**params, SIGNALS: found}


def venues_of(registry: Registry, strategies: Sequence[Strategy]) -> dict[Source, str]:
    """The fee venue of each series that the strategies trade: its ticker's ``fees``.

    Args:
        registry: The registry.
        strategies: The contract strategies.

    Returns:
        Each series' ``costs.VENUES`` key, for each ticker that names one. :func:`load`
        gives a series with none :data:`FEE_VENUE`.
    """
    tickers = [registry.tickers[t] for s in strategies for t in s.tickers]
    return {t.sources[0]: t.fees for t in tickers if t.fees}


def _trade(dataset: str, bar: Bar) -> Trade:
    """A trade bar as a :class:`Trade`, in the yes price and the taker's side.

    A Kalshi bar gives the yes price and the taker's side. A Polymarket bar gives the price of
    the outcome traded, whether the taker bought or sold it, and the outcome's index. Its book
    is one book for both outcomes: a bid for the second at p is an ask for the first at 1 - p.
    So a taker who sold the second outcome bought the first, as at Kalshi.

    Args:
        dataset: The bar's dataset.
        bar: The trade's bar.

    Returns:
        The trade.
    """
    v = bar.values
    if dataset != polymarket.DATASET:
        return Trade(_when(bar.time), v[kalshi.PRICE], v[kalshi.SIZE], v[kalshi.YES_TAKER] == 1.0)
    first = v[polymarket.OUTCOME] == 0.0
    price = v[kalshi.PRICE] if first else 1.0 - v[kalshi.PRICE]
    return Trade(_when(bar.time), price, v[kalshi.SIZE], first == (v[polymarket.BUY] == 1.0))


def _when(text: str) -> datetime:
    """A bar's time as a datetime in UTC.

    Args:
        text: The ISO 8601 time.

    Returns:
        The time, in UTC when it had no zone.
    """
    t = datetime.fromisoformat(text)
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def load(store: Store, sources: Sequence[Source], at: datetime,
         venues: Mapping[Source, str] | None = None) -> list[Contract]:  # fmt: skip
    """Each contract of each series that opened by ``at``, with all its bars up to ``at``.

    Args:
        store: The store with each series' membership and each market's bars.
        sources: The series.
        at: The end of the run. No bar after it is read.
        venues: Each series' fee venue, from :func:`venues_of`. A series with none pays
            :data:`FEE_VENUE`.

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
                trades = tuple(_trade(source.dataset, b) for b in bars if kalshi.PRICE in b.values)
                paid = next((b for b in bars if PAYOUT in b.values), None)
                found.append(Contract(
                    market, source.symbol, opened, datetime.fromtimestamp(closes, UTC), trades,
                    paid.values[PAYOUT] if paid else None, _when(paid.time) if paid else None,
                    (venues or {}).get(source, FEE_VENUE), HAIRCUTS.get(source.dataset, 0.0),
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
