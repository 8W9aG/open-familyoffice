"""Kalshi's and Polymarket's event contracts as a strategy sees them, and how they are read.

A contract is one market of a series, such as one threshold of one month's CPI release. It
holds its trades, and its payout once settled. :func:`load` reads each contract of a series
from the store, where ``prediction_series.pull`` put them. :mod:`event_replay` replays a
strategy on them (#1496).

A Polymarket market has two outcomes, such as Up and Down. Here its first outcome is
:data:`YES` and its second is :data:`NO`, and its payout is the first outcome's (#1752).

A contract strategy can also read signals: the series that its spec's ``datasets`` names,
such as FRED's GDPNow nowcast. At each decision, ``step`` gets each signal's bars as they
were known then. They are in ``params[SIGNALS]``, by each signal's :class:`Source`
(:func:`signal_records`, :class:`SignalFeed`). An hourly strategy gets a signal's hourly bars,
such as Bitcoin's from Coinbase, each from the end of its hour.
"""

from __future__ import annotations

import bisect
import functools
import importlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import MappingProxyType
from typing import Any

from open_familyoffice.data.markets import kalshi, polymarket, polymarket_wallets
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.fomc import SCHEDULED
from open_familyoffice.prediction_series import PAYOUT
from open_familyoffice.records import known_times
from open_familyoffice.schedule import DAILY
from open_familyoffice.store import Bar, Store
from open_familyoffice.strategies import bars_of
from open_familyoffice.units import PREDICTION, Registry, Source, Strategy

YES, NO = "yes", "no"  # the two sides of a contract
FEE_VENUE = "kalshi"  # the costs.VENUES key of a series whose ticker names no fees
# The datasets of Polymarket's trades: without and with the taker's wallet (#3041).
POLYMARKETS = (polymarket.DATASET, polymarket_wallets.DATASET)
DATASETS = (kalshi.DATASET, *POLYMARKETS)  # the venues that the replay reads
# The share of each matched trade that reverts on-chain, by dataset (#1752). None at Kalshi.
HAIRCUTS = dict.fromkeys(POLYMARKETS, polymarket.REVERT_HAIRCUT)
SIGNALS = "signals"  # the key of the signals' bars in the params that step gets
# The key of the payouts known at a decision in the params that step gets (#3041): each
# contract that settled by then, by its market id (event_replay.replay).
SETTLED = "settled"
_STRATEGIES = Path(__file__).parent / "strategies"  # root folder of strategy modules


@dataclass(frozen=True)
class Trade:
    """One trade of a contract.

    Attributes:
        time: When it traded.
        price: The yes price in dollars. The no price is 1 less this.
        size: The contracts traded.
        yes_taker: True when the taker bought yes, False when the taker bought no.
        wallet: The taker's wallet id (``polymarket_wallets.wallet_id``), or None when the
            dataset doesn't give it.
    """

    time: datetime
    price: float
    size: float
    yes_taker: bool
    wallet: float | None = None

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
        events: The times of its series' scheduled events, such as the CPI releases, in order.
            A taker's order is cancelled at the first one after its decision (#2852).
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
    events: tuple[datetime, ...] = ()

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

    def cut(self, after: datetime, end: datetime) -> datetime:
        """When a taker's order made at ``after`` stops: ``end``, or an earlier event (#2852).

        Args:
            after: The time of the decision.
            end: When the order stops if no event comes first.

        Returns:
            ``end``, or the first scheduled event after ``after`` when that is earlier.
        """
        i = bisect.bisect_right(self.events, after)
        return min(end, self.events[i]) if i < len(self.events) else end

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
        ValueError: A series isn't Kalshi's or Polymarket's, which the replay doesn't model.
    """
    found = [registry.tickers[t].sources[0] for t in strategy.tickers]
    for s in found:
        if s.dataset not in DATASETS:
            raise ValueError(f"{s.dataset}/{s.symbol}: the contract replay reads only "
                             f"{' and '.join(DATASETS)}")  # fmt: skip
    return found


Signals = Mapping[Source, Sequence[dict[str, Any]]]  # each signal's stored lines


def signal_records(store: Store, strategy: Strategy) -> dict[Source, list[dict[str, Any]]]:
    """Each signal's stored lines, for :class:`SignalFeed`.

    Args:
        store: The store with each signal's series.
        strategy: The strategy. Its signals are the series that its ``datasets`` names, at the
            bars that its horizon reads (:func:`strategies.bars_of`).

    Returns:
        Each signal's series and lines.
    """
    return {s: store.records(s, bars_of(s, strategy.horizon)) for s in strategy.datasets}


class SignalFeed:
    """The signals' bars as they were known at each decision, for decisions in time order.

    A line is known from its ``known`` time, such as a FRED vintage's. A line with none is
    known from its ``seen_at``. A back-filled line can be known earlier: at its own time plus
    its dataset's delay (``fetchers.backfill``). This is :func:`records.known_times`' rule. For
    each time, the line that became known last wins.

    A replay decides at thousands of hours, and an hourly series has about 100,000 lines. So
    the feed sorts the lines once, by when they became known. Each decision then adds only the
    lines that are new since the last one.
    """

    def __init__(self, records: Signals, bars: str = DAILY) -> None:
        """Sort each signal's lines by when they became known.

        Args:
            records: Each signal's lines, from :func:`signal_records`.
            bars: The bars of the strategy's horizon (``schedule.bar_horizon``). They choose
                each dataset's delay: an hourly Coinbase bar is known an hour after its start,
                and a daily one a day after it.
        """
        delays = backfill(bars)
        self._waiting = {  # the newest first, so that pop() gives the next line
            source: sorted(known_times(list(lines), delays.get(source.dataset)),
                           key=lambda pair: pair[0])[::-1]
            for source, lines in records.items()
        }  # fmt: skip
        self._times: dict[Source, list[str]] = {s: [] for s in records}
        self._bars: dict[Source, list[Bar]] = {s: [] for s in records}

    def params(self, params: Mapping[str, Any], at: datetime) -> Mapping[str, Any]:
        """The params that ``step`` gets at ``at``: the spec's, with each signal as known then.

        Args:
            params: The spec's parameters.
            at: The time of the decision. It can't be before the last call's.

        Returns:
            ``params`` itself when there is no signal. Else a copy with :data:`SIGNALS`: each
            signal's series and its bars known at ``at``, in time order.
        """
        if not self._waiting:
            return params
        cutoff = at.timestamp()
        for source, waiting in self._waiting.items():
            times, bars = self._times[source], self._bars[source]
            while waiting and waiting[-1][0] <= cutoff:
                line = waiting.pop()[1]
                bar = Bar(line["time"], line["values"])
                k = bisect.bisect_left(times, bar.time)
                if k < len(times) and times[k] == bar.time:
                    bars[k] = bar  # a revision
                else:
                    times.insert(k, bar.time)
                    bars.insert(k, bar)
        # A copy of each list, so that a step that changes one can't change a later decision.
        return {**params, SIGNALS: {s: list(bars) for s, bars in self._bars.items()}}


class SettledFeed:
    """The payouts known at each decision, for decisions in time order (#3041).

    A contract's payout is known from its ``settled`` time, and not before. A strategy that
    ranks traders by their record, such as a copy-trading rule, reads them.
    """

    def __init__(self, contracts: Sequence[Contract]) -> None:
        """Sort the settled contracts by when they settled.

        Args:
            contracts: The contracts, with their payouts (:func:`load`).
        """
        done = [(c.settled, c.market, c.payout) for c in contracts
                if c.settled is not None and c.payout is not None]  # fmt: skip
        self._waiting = sorted(done, key=lambda d: d[0])[::-1]  # the newest first, for pop()
        self._known: dict[str, float] = {}
        self._view = MappingProxyType(self._known)

    def params(self, params: Mapping[str, Any], at: datetime) -> Mapping[str, Any]:
        """The params that ``step`` gets at ``at``, with :data:`SETTLED`.

        Args:
            params: The params so far, such as :meth:`SignalFeed.params`' result.
            at: The time of the decision. It can't be before the last call's.

        Returns:
            A copy of ``params`` with :data:`SETTLED`: each payout known at ``at``, by its
            market id. It is a read-only view, which later decisions add to.
        """
        while self._waiting and self._waiting[-1][0] <= at:
            _, market, payout = self._waiting.pop()
            self._known[market] = payout
        return {**params, SETTLED: self._view}


def with_signals(params: Mapping[str, Any], records: Signals, at: datetime,
                 bars: str = DAILY) -> Mapping[str, Any]:  # fmt: skip
    """The params that ``step`` gets at one decision, from a new :class:`SignalFeed`.

    Args:
        params: The spec's parameters.
        records: Each signal's lines, from :func:`signal_records`.
        at: The time of the decision.
        bars: The bars of the strategy's horizon, as :class:`SignalFeed` takes them.

    Returns:
        The params, from :meth:`SignalFeed.params`.
    """
    return SignalFeed(records, bars).params(params, at)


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


def events_of(registry: Registry, strategies: Sequence[Strategy]) -> dict[Source, Source]:
    """The series of scheduled events of each series that the strategies trade (#2852).

    Args:
        registry: The registry.
        strategies: The contract strategies.

    Returns:
        Each series' event series: the first source of the ticker that its ``events`` names.
    """
    tickers = [registry.tickers[t] for s in strategies for t in s.tickers]
    return {t.sources[0]: registry.tickers[t.events].sources[0] for t in tickers if t.events}


def event_times(store: Store, registry: Registry,
                strategies: Sequence[Strategy]) -> dict[Source, tuple[datetime, ...]]:  # fmt: skip
    """The times of the scheduled events of each series that the strategies trade (#2852).

    A bar whose :data:`~open_familyoffice.fomc.SCHEDULED` value is 0 is not scheduled.

    Args:
        store: The store with each event series, from :func:`events_of`.
        registry: The registry.
        strategies: The contract strategies.

    Returns:
        Each series' event times, in order. A series with no event series is not in it.

    Raises:
        ValueError: The store holds no bars of an event series, so no event would cut a fill.
    """
    found = {}
    for series, events in events_of(registry, strategies).items():
        if not (bars := store.bars(events)):
            raise ValueError(f"no bars in {store.root} for {events.dataset}/{events.symbol}")
        found[series] = tuple(_when(b.time) for b in bars if b.values.get(SCHEDULED, 1.0))
    return found


def _trade(dataset: str, bar: Bar) -> Trade:
    """A trade bar as a :class:`Trade`, in the yes price and the taker's side.

    A Kalshi bar gives the yes price and the taker's side. A Polymarket bar gives the price of
    the outcome traded, whether the taker bought or sold it, and the outcome's index. Its book
    is one book for both outcomes: a bid for the second at p is an ask for the first at 1 - p.
    So a taker who sold the second outcome bought the first, as at Kalshi. A bar of
    ``polymarket-wallets`` also gives the taker's wallet.

    Args:
        dataset: The bar's dataset.
        bar: The trade's bar.

    Returns:
        The trade.
    """
    v = bar.values
    if dataset not in POLYMARKETS:
        return Trade(_when(bar.time), v[kalshi.PRICE], v[kalshi.SIZE], v[kalshi.YES_TAKER] == 1.0)
    first = v[polymarket.OUTCOME] == 0.0
    price = v[kalshi.PRICE] if first else 1.0 - v[kalshi.PRICE]
    return Trade(_when(bar.time), price, v[kalshi.SIZE], first == (v[polymarket.BUY] == 1.0),
                 v.get(polymarket_wallets.WALLET))  # fmt: skip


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
         venues: Mapping[Source, str] | None = None,
         events: Mapping[Source, tuple[datetime, ...]] | None = None
         ) -> list[Contract]:  # fmt: skip
    """Each contract of each series that opened by ``at``, with all its bars up to ``at``.

    Args:
        store: The store with each series' membership and each market's bars.
        sources: The series.
        at: The end of the run. No bar after it is read.
        venues: Each series' fee venue, from :func:`venues_of`. A series with none pays
            :data:`FEE_VENUE`.
        events: Each series' scheduled event times, from :func:`event_times`. A series with
            none has no events, so no event cancels its orders.

    Returns:
        The contracts, in the order that they opened.
    """
    found = []
    for source in sources:
        cuts = (events or {}).get(source, ())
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
                    cuts,
                ))  # fmt: skip
    return sorted(found, key=lambda c: (c.opened, c.market))


def step_for(strategy: Strategy) -> StepFn | None:
    """The ``step`` function of a contract strategy's module in ``strategies/``.

    Searches ``open_familyoffice/strategies/`` and its subpackages so contract
    strategies can live in topic subpackages (#1518, #2163).

    Args:
        strategy: The strategy.

    Returns:
        Its ``step``, or None when it has no module.
    """
    name = strategy.id.replace("-", "_")
    found = next(_STRATEGIES.rglob(f"{name}.py"), None)
    if found is None:
        return None
    rel = ".".join(found.relative_to(_STRATEGIES).with_suffix("").parts)
    module: Any = importlib.import_module(f"open_familyoffice.strategies.{rel}")
    fn: StepFn | None = getattr(module, "step", None)
    return fn
