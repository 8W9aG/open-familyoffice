"""Paper trading of a prediction-market strategy in the hourly tick (#1755).

A price strategy gives target shares of its tickers. A contract strategy gives a list of
orders instead (:mod:`event_contracts`). Each order names a contract, a side, a stake, a
limit and a hold. A sale names a position to sell. The tick records the orders so:

- **Decide.** The strategy decides at the times of the backtest's replay. These are each
  00:00 UTC, or each hour for an hourly strategy (:func:`event_replay.step_of`). The tick
  runs at minute 7 of each hour, after its pulls. So it decides once for the newest such
  time. It gives the step the contracts open at that time, with their trades by then
  (:meth:`Contract.known`). The tick keeps no ``state`` between decisions, so it gives the
  step None. No contract strategy uses its ``state``.
- **Mark and settle.** The tick replays every decision in the ledger through
  :func:`event_replay.replay`, the backtest's own replay. So the fills at later trades, the
  marks at the last trade, the sales and the settlements at the payout have one
  definition. The paper record and the backtest differ only by what the strategy decided.
- **Record.** The ledger line is ``{"at", "orders", "returns"}``. ``orders`` is the decision
  (:func:`encode`). ``returns`` holds the paper account's new daily periods, each as ``[end,
  return, bill, capital in use]`` (#3485). A period is new when it ends after the first decision
  and after the newest period in the ledger. The site has the ledgers but not the trades
  (``scripts/store_from_volume.py``). So it joins these periods into the paper part
  (:func:`part_of`).

No real money moves.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, replace
from datetime import UTC, datetime
from typing import Any

from open_familyoffice.betting import betting, event_replay
from open_familyoffice.betting.event_contracts import Contract, Order, Sell, StepFn
from open_familyoffice.contract_replay.feeds import with_signals
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.paper_trading import closing, kalshi_books
from open_familyoffice.schedule import DAILY, bar_horizon
from open_familyoffice.site import tearsheet
from open_familyoffice.site.tearsheet import PAPER_TITLE, Part, part
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry, Strategy

KIND = "strategies"  # the ledger kind of a contract strategy
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)  # the grid's origin: each 00:00 UTC and each hour


def decision_time(store: Store, s: Strategy, now: datetime) -> datetime | str:
    """The newest decision time of the backtest's replay at or before ``now``, if not acted on.

    Args:
        store: The store.
        s: The strategy.
        now: The tick's time.

    Returns:
        The time: the last 00:00 UTC, or the last hour for an hourly strategy. Or "not due"
        when the strategy acted at that time already.
    """
    every = event_replay.step_of(s.horizon)
    at = now - (now - EPOCH) % every
    last = store.last_action(KIND, s.id)
    return "not due" if last is not None and last >= at else at


def encode(order: Order | Sell) -> dict[str, Any]:
    """An order or a sale as a ledger entry.

    Args:
        order: The order or the sale.

    Returns:
        An order's fields, with ``until`` in ISO 8601, or ``{"market", "sell": True}`` for a
        sale.
    """
    if isinstance(order, Sell):
        return {"market": order.market, "sell": True}
    entry = asdict(order)
    if order.until is not None:
        entry["until"] = order.until.isoformat()
    return entry


def decode(entry: Mapping[str, Any]) -> Order | Sell:
    """A ledger entry as the order or the sale that :func:`encode` wrote.

    Args:
        entry: The entry.

    Returns:
        The order or the sale. An entry from before ``until`` existed has no ``until``.
    """
    if entry.get("sell"):
        return Sell(entry["market"])
    until = entry.get("until")
    return Order(**{**entry, "until": datetime.fromisoformat(until) if until else None})


def orders_step(ledger: Sequence[Mapping[str, Any]]) -> StepFn:
    """A ``step`` that gives the orders that the ledger recorded at each time, and no others.

    Args:
        ledger: The strategy's ledger lines, each with ``at`` and ``orders``.

    Returns:
        The step. It ignores the contracts, the parameters and the state.
    """
    recorded = {datetime.fromisoformat(line["at"]): [decode(e) for e in line["orders"]]
                for line in ledger}  # fmt: skip

    def step(at: datetime, _open: Sequence[Contract], _params: Mapping[str, Any],
             state: Any) -> tuple[list[Order | Sell], Any]:  # fmt: skip
        """The orders recorded at ``at``.

        Args:
            at: The time of the decision.
            _open: The open contracts, unused.
            _params: The parameters, unused.
            state: Passed back unchanged.

        Returns:
            ``(orders, state)``.
        """
        return recorded.get(at, []), state

    return step


def periods(
    ledger: Sequence[Mapping[str, Any]],
    contracts: Sequence[Contract],
    s: Strategy,
    at: datetime,
    bill_records: Sequence[dict[str, Any]] = (),
) -> list[list[Any]]:
    """The paper account's daily periods that the ledger doesn't have yet, up to ``at``.

    Args:
        ledger: The strategy's ledger lines before this decision.
        contracts: The strategy's contracts, with their trades up to ``at``.
        s: The strategy.
        at: The time of this decision.
        bill_records: The bill rate's stored lines, for idle cash, or none.

    Returns:
        Each period as ``[end, return, bill, capital in use]``. Each ends after the first
        decision and after the newest period in the ledger. The bill is 0 with no rate
        known. There are none when the ledger is empty,
        or when the replay has no contract or too few days yet.
    """
    if not ledger:
        return []
    first = datetime.fromisoformat(ledger[0]["at"])
    ends = [datetime.fromisoformat(line["returns"][-1][0]) for line in ledger if line["returns"]]
    after = max([first, *ends])
    # A contract that closed by the first decision can't be bought, and the replay need not run
    # through it.
    tradable = [c for c in contracts if c.closes > first]  # pragma: no mutate, equivalent: >=
    try:
        rep = event_replay.replay(tradable, orders_step(ledger), s.parameters, at, bill_records,
                                  every=event_replay.step_of(s.horizon))  # fmt: skip
    except ValueError:  # no contract, or too few days yet
        return []
    bills = rep.bills or (0.0,) * len(rep.returns)
    # Each has one row per return, so a mutant of strict is equivalent.
    rows = zip(rep.times, rep.returns, bills, rep.exposures, strict=True)  # pragma: no mutate
    return [[t, r, b, x] for t, r, b, x in rows if datetime.fromisoformat(t) > after]  # fmt: skip


def act(registry: Registry, store: Store, s: Strategy, now: datetime,
        find: Callable[[Strategy], StepFn | None] | None = None) -> str:  # fmt: skip
    """Let one live contract strategy decide for its newest decision time, and record it.

    Args:
        registry: The registry.
        store: The store, with the strategy's series and their markets.
        s: The strategy.
        now: The tick's time.
        find: Finds the strategy's ``step``. None means :func:`event_replay.step_for`.

    Returns:
        What happened: "acted", "not due", "no code", or the error.
    """
    at = decision_time(store, s, now)
    if isinstance(at, str):
        return at
    step = (find or event_replay.step_for)(s)
    if step is None:
        return "no code"
    try:
        sources = event_replay.series_of(registry, s)
        contracts = event_replay.load(
            store,
            sources,
            at,
            event_replay.venues_of(registry, [s]),
            event_replay.event_times(store, registry, [s]),
        )
        visible = [c.known(at) for c in contracts if c.opened <= at < c.closes]
        signals = event_replay.signal_records(store, s)
        params = with_signals(s.parameters, signals, at, bar_horizon(s.horizon))
        chosen, _ = step(at, visible, params, None)
        ledger = store.ledger(KIND, s.id)
        # DAILY is the default of records(), so a mutant that drops it is equivalent.
        bills = store.records(RISK_FREE, DAILY)  # pragma: no mutate
        done = periods(ledger, contracts, s, at, bills)
    except Exception as error:  # noqa: BLE001 (one strategy mustn't stop the tick)
        return f"error: {type(error).__name__}: {error}"[:300]
    store.act_contracts(KIND, s.id, at, [encode(o) for o in chosen], done)
    store.acted(KIND, s.id, at)
    return "acted"


def part_of(ledger: Sequence[Mapping[str, Any]]) -> Part | None:
    """The paper part of a contract strategy, from its ledger's periods, against cash.

    Args:
        ledger: The strategy's ledger lines.

    Returns:
        The part, or None with too few periods.
    """
    rows = [(row[0], row[1], row[2]) for line in ledger for row in line.get("returns", [])]
    return part(PAPER_TITLE, rows, (), [b for _, _, b in rows])


def paper(registry: Registry, kind: str, unit: Any, store: Store, model: CostModel) -> Part | None:
    """A unit's paper part: a contract or betting strategy's from its periods, others' from targets.

    Args:
        registry: The registry.
        kind: "strategies" or "portfolios".
        unit: The unit.
        store: The store, with the unit's ledger and the bill rate.
        model: The cost model of a price unit's paper part (:func:`tearsheet.paper`).

    Returns:
        The part, or None with too few periods or actions.
    """
    ledger = store.ledger(kind, unit.id)
    # A betting strategy's ledger has periods too (paper_trading.betting, #3252).
    if kind == KIND and betting.is_betting(registry, unit):
        found = part_of(ledger)
        if found is None:
            return None
        # The bets at the close and their CLV, beside the return (#3307), and at Kalshi (#3725).
        divisions = [registry.tickers[t].sources[0].symbol for t in unit.tickers]
        rows = [row for d in divisions for row in kalshi_books.read_rows(store.root, d)]
        more = (*closing.numbers(ledger), *kalshi_books.numbers(ledger, rows))
        return replace(found, numbers=(*found.numbers, *more))
    if kind == KIND and event_replay.is_contracts(registry, unit):
        return part_of(ledger)
    if getattr(unit, "pool", None) is not None:  # its periods, from its members' (#3485)
        return part_of(ledger)
    return tearsheet.paper(ledger, model, store.records(RISK_FREE))
