"""Futures in the harness: each fill charged in contracts, and each roll charged (#391).

A futures ticker's price is a point, and one contract is worth its multiplier of points
(``contracts.Contract``). A fill of ``q`` units at price ``p`` is ``q / multiplier``
contracts at ``p × multiplier``. The venue's fee per contract applies to those contracts.

A continuous series moves from one contract to the next at a roll. A holder sells the old
contract and buys the new one. Carver counts that as two trades
(``docs/literature/advanced-futures-trading-strategies.md``). A contract's ``last_trading_day``
gives the roll bars (``futures_rolls.roll_bars``, #2836). Without one, the roll day is
estimated: :data:`LEAD` before the end of the month before each listed contract month.
"""

from __future__ import annotations

import bisect
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice.contracts import ADJUSTMENTS, MONTH_CODES, Contract
from open_familyoffice.costs import CostModel
from open_familyoffice.data.markets.actions import CLOSE, known_at
from open_familyoffice.storage.futures_rolls import roll_bars
from open_familyoffice.store import Bar

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.fees.impact import Impact
    from open_familyoffice.harness import Market

LEAD = timedelta(days=5)  # how long before the end of the month before expiry a roll is taken
PRICE_FIELDS = ("Open", "High", "Low", "Close")  # price fields shifted by a roll adjustment
TRIGGER_FIELDS = {"volume": "Volume", "open interest": "Open Interest"}


@dataclass(frozen=True)
class Maturity:
    """One futures contract in a chain, with its expiry and stored bars (#898).

    Attributes:
        symbol: The contract's symbol, such as ``CLF25``.
        expiry: The contract's expiry date.
        records: The contract's stored JSONL lines, as ``Store.records`` returns them.
    """

    symbol: str
    expiry: date
    records: Sequence[dict[str, Any]]


@dataclass(frozen=True)
class Roll:
    """One roll from a departing contract to the next contract at a bar time (#898).

    Attributes:
        time: The bar time when the active contract switched.
        old: The departing contract's symbol.
        new: The entering contract's symbol.
        old_close: The departing contract's unadjusted close at the roll.
        new_close: The entering contract's unadjusted close at the roll.
    """

    time: datetime
    old: str
    new: str
    old_close: float
    new_close: float


@dataclass(frozen=True)
class Continuous:
    """A point-in-time continuous futures series, built from its contracts (#898).

    Attributes:
        bars: The continuous bars on the active contract's basis, adjusted for rolls by ``t``.
        active: The contract symbol held at each bar time.
        actual: The unadjusted close of the held contract at each bar time.
        rolls: The rolls made on or before ``t``, in time order.
        maturities: Each listed contract's expiry date, by symbol.
        prices: Every listed maturity's unadjusted close at each bar time.
    """

    bars: tuple[Bar, ...]
    active: dict[datetime, str]
    actual: dict[datetime, float]
    rolls: tuple[Roll, ...]
    maturities: dict[str, date]
    prices: dict[datetime, dict[str, float]]


def contracts(m: Market, ticker: str, quantity: float) -> float:
    """A quantity in the units that a ticker's volume counts: contracts for a future (#1069).

    The harness sizes a trade in points, as ``capital / price``. Yahoo counts a future's
    volume in contracts, and one contract is ``multiplier`` points. A ticker that isn't a
    future has no multiplier, and its quantity is unchanged.

    Args:
        m: The market, with each future's multiplier.
        ticker: The ticker.
        quantity: The quantity, in points.

    Returns:
        The quantity over the ticker's multiplier.

    Examples:
        >>> from datetime import UTC, datetime
        >>> from open_familyoffice.harness import Market
        >>> m = Market([datetime(2024, 1, 2, tzinfo=UTC)], {}, {}, {}, multipliers={"HG": 25_000})
        >>> contracts(m, "HG", 50_000.0), contracts(m, "SPY", 50.0)
        (2.0, 50.0)
    """
    return quantity / m.multipliers.get(ticker, 1.0)


def fill(model: CostModel, price: float, quantity: float, spread: float,
         multiplier: float, *, maker: bool = False, impact: float = 0.0) -> float:  # fmt: skip
    """The cost of one fill, counted in contracts for a future.

    Args:
        model: The venue's cost model.
        price: The price of one unit, a point for a future.
        quantity: The units filled.
        spread: The quoted spread at the fill, in price.
        multiplier: The currency that one point is worth, or 1 for anything else.
        maker: Whether the fill rested on the book at its limit (#439).
        impact: The price impact, as a share of the price (``impact.Impact.share``, #699).

    Returns:
        The cost, as ``model.charge`` gives it, on contracts.
    """
    return model.charge(price * multiplier, quantity / multiplier, maker=maker,
                        spread=spread * multiplier, impact=impact)  # fmt: skip


def roll_days(months: Iterable[str], first: date, last: date) -> set[date]:
    """The estimated roll days between two dates, one before each listed contract month.

    Args:
        months: The contract months, as month codes (``contracts.MONTH_CODES``).
        first: The first day.
        last: The last day.

    Returns:
        Each day :data:`LEAD` before the end of the month before a contract month.
    """
    found = set()
    for year in range(first.year, last.year + 2):
        for code in months:
            month = MONTH_CODES.index(code) + 1
            day = date(year, month, 1) - timedelta(days=1) - LEAD
            if first <= day <= last:
                found.add(day)
    return found


def setup(contracts: Mapping[str, Any], first: date,
          last: date) -> tuple[dict[str, float], dict[str, set[date]]]:  # fmt: skip
    """Each futures ticker's multiplier, and its estimated roll days in a run.

    Args:
        contracts: Each futures ticker's ``contracts.Contract``.
        first: The run's first day.
        last: The run's last day.

    Returns:
        The multipliers and the roll days, by ticker.
    """
    multipliers = {t: float(c.multiplier) for t, c in contracts.items()}
    return multipliers, {t: roll_days(c.months, first, last) for t, c in contracts.items()}


def roll_trade_cost(
    model: CostModel,
    quantity: float,
    roll: Roll,
    spread_rate: float,
    multiplier: float,
    impacts: tuple[float, float] = (0.0, 0.0),
) -> float:
    """The cost of one contract roll: exit the departing contract and enter the next (#898).

    Args:
        model: The venue's cost model.
        quantity: The units held of the future.
        roll: The realized roll with both contracts' actual closes.
        spread_rate: The proportional bid/ask spread.
        multiplier: The currency that one point is worth.
        impacts: The price impact of the exit and of the entry, each as a share of its
            price (``impact.Impact.share``, #3492).

    Returns:
        The cost of both fills, in currency.
    """
    legs = zip((roll.old_close, roll.new_close), impacts, strict=True)
    return sum(fill(model, price, quantity, spread_rate * price, multiplier, impact=share)
               for price, share in legs)  # fmt: skip


def period_close(m: Market, ticker: str, end: datetime) -> float:
    """The closing price earned on the contract held into ``end`` (#898).

    On a roll bar, the holder earned the departing contract's move up to the roll, not the
    price jump into the entering contract.

    Args:
        m: The market.
        ticker: The ticker id.
        end: The period's end time.

    Returns:
        The departing contract's close on a roll bar, else the ticker's close at ``end``.
    """
    roll = m.roll_events.get(ticker, {}).get(end)
    return roll.old_close if roll is not None else m.closes[ticker][end]


def roll_cost(model: CostModel, units: Mapping[str, float], m: Market, start: datetime,
              end: datetime, impact: Impact | None = None) -> float:  # fmt: skip
    """The cost of the rolls in a period: two fills of each position held through a roll.

    Each of the two fills adds the units held to the ticker's order on the roll's day, and pays
    the price impact of that order (#3492). A realized roll fills at ``end``, and an estimated
    roll at ``start``. The series' volume is the continuous contract's, so both legs are
    charged against it.

    Args:
        model: The venue's cost model.
        units: The units held of each ticker.
        m: The market, with each futures ticker's multiplier and roll schedule: its roll
            bars by a stated rule (#2836), or its estimated roll days.
        start: The period's start, whose price and spread such a roll takes.
        end: The period's end.
        impact: The run's price impact, with each day's order so far, or None for no impact.

    Returns:
        The cost, in currency.
    """

    def share(ticker: str, at: datetime, held: float) -> float:
        return impact.share(ticker, at, held) if impact is not None else 0.0

    total = 0.0
    for ticker, events in m.roll_events.items():
        held = abs(units.get(ticker, 0.0))
        roll = events.get(end)
        if held and roll is not None:
            rate = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0)
            legs = share(ticker, end, held), share(ticker, end, held)
            total += roll_trade_cost(model, held, roll, rate, m.multipliers[ticker], legs)
    for ticker in sorted({*m.rolls, *m.roll_bars}):
        held, bars = abs(units.get(ticker, 0.0)), m.roll_bars.get(ticker, [])
        k = bisect.bisect_right(bars, start)  # a stated rule's first roll bar after start
        days = (start.date() < d <= end.date() for d in m.rolls.get(ticker, ()))
        if held and start in m.closes[ticker] and (k < len(bars) and bars[k] <= end or any(days)):
            price = m.closes[ticker][start]
            spread = m.spreads[ticker].get(start.strftime("%Y-%m"), 0.0) * price
            total += sum(fill(model, price, held, spread, m.multipliers[ticker],
                              impact=share(ticker, start, held)) for _ in range(2))  # fmt: skip
    return total


def priced(m: Market, contracts: Mapping[str, Any],
           times: Mapping[str, Sequence[datetime]] | None = None) -> Market:  # fmt: skip
    """The market with each futures ticker's multiplier and roll days in the run (#2836).

    Args:
        m: The market.
        contracts: Each ticker's ``contracts.Contract``, or None for a ticker that isn't one.
        times: Each future's own bar times, in order (``futures_rolls.own_times``, #2836).

    Returns:
        The market, with ``multipliers``, and a stated rule's ``roll_bars``, else ``rolls``.
    """
    found, times = {t: c for t, c in contracts.items() if c is not None}, times or {}
    multipliers, rolls = setup(found, m.times[0].date(), m.times[-1].date())
    bars = {t: [times[t][i] for i in roll_bars(times[t], c)] for t, c in found.items()
            if c.last_trading_day is not None and t in times}  # fmt: skip
    rolls = {t: days for t, days in rolls.items() if t not in bars}
    return replace(m, multipliers=multipliers, rolls=rolls, roll_bars=bars)


def with_series(
    m: Market, series: Mapping[str, Continuous], contracts: Mapping[str, Contract]
) -> Market:
    """Attach point-in-time contract series to a market for trade and roll pricing (#898).

    Trades price on each bar's actual held contract, and realized rolls replace estimated
    roll days for those tickers.

    Args:
        m: The market.
        series: Each futures ticker's point-in-time :class:`Continuous` series.
        contracts: Each futures ticker's :class:`contracts.Contract`.

    Returns:
        The market with actual closes, multipliers and contract roll events set.
    """
    closes = dict(m.closes)
    multipliers = dict(m.multipliers)
    rolls = {t: d for t, d in m.rolls.items() if t not in series}
    roll_events = dict(m.roll_events)
    for ticker, cont in series.items():
        closes[ticker] = dict(cont.actual)
        multipliers[ticker] = float(contracts[ticker].multiplier)
        roll_events[ticker] = {r.time: r for r in cont.rolls}
    return replace(m, closes=closes, multipliers=multipliers, rolls=rolls, roll_events=roll_events)


def _pick_expiry(ordered: Sequence[Maturity], live: list[int], day: date, lead: int) -> int:
    """The nearest live contract with more than ``lead`` days to expiry, or the nearest live.

    Args:
        ordered: Maturities sorted by expiry date.
        live: Indices of live contracts at ``day``.
        day: The bar's calendar date.
        lead: Days before expiry that trigger a roll.

    Returns:
        Index into ``ordered``.
    """
    for i in live:
        if (ordered[i].expiry - day).days > lead:
            return i
    return live[0]


def _pick_contract(
    ordered: Sequence[Maturity],
    known: Mapping[str, Mapping[datetime, dict[str, float]]],
    cur: int | None,
    ts: datetime,
    trigger: str,
    lead: int,
) -> int | None:
    """The active contract index at ``ts``, rolling forward only when the trigger fires.

    Args:
        ordered: Maturities sorted by expiry date.
        known: Each symbol's known bar values by bar time.
        cur: The active contract index from the bar before, or None.
        ts: The current bar time.
        trigger: One of ``volume``, ``open interest`` or ``days before expiry``.
        lead: Days before expiry for ``days before expiry``.

    Returns:
        The active contract index at ``ts``, or None if no live contract has a bar.
    """
    live = [i for i, m in enumerate(ordered) if ts in known[m.symbol] and ts.date() <= m.expiry]
    if not live:
        return None
    if cur is None:
        if trigger == "days before expiry":
            return _pick_expiry(ordered, live, ts.date(), lead)
        field = TRIGGER_FIELDS[trigger]
        return max(live, key=lambda i: known[ordered[i].symbol][ts].get(field, 0.0))
    # Only later maturities may become active so a volume dip never rolls backward.
    later = [i for i in live if i > cur]
    if cur not in live:
        return later[0] if later else None
    if not later:
        return cur
    if trigger == "days before expiry":
        if (ordered[cur].expiry - ts.date()).days <= lead:
            return _pick_expiry(ordered, later, ts.date(), lead)
        return cur
    field = TRIGGER_FIELDS[trigger]
    best = max(later, key=lambda i: known[ordered[i].symbol][ts].get(field, 0.0))
    if known[ordered[best].symbol][ts].get(field, 0.0) > known[ordered[cur].symbol][ts].get(
        field, 0.0
    ):
        return best
    return cur


def _adjust_bars(
    raw: Sequence[tuple[datetime, dict[str, float]]],
    rolls: Sequence[Roll],
    adjustment: str,
) -> tuple[Bar, ...]:
    """Back-adjust past OHLC prices in one backward pass for rolls already made.

    Args:
        raw: Unadjusted ``(time, values)`` pairs in chronological order.
        rolls: Realized rolls on or before the read time, in chronological order.
        adjustment: One of ``ratio``, ``difference`` or ``none``.

    Returns:
        The adjusted bars in chronological order.

    Raises:
        ValueError: A ratio adjustment encounters a non-positive departing close.
    """
    if adjustment == "none":
        return tuple(Bar(ts.isoformat(), dict(vals)) for ts, vals in raw)
    out: list[Bar] = []
    factor, offset, idx = 1.0, 0.0, len(rolls) - 1
    # Walk backward once so every roll adjusts all earlier bars in O(N + R) time.
    for ts, vals in reversed(raw):
        while idx >= 0 and rolls[idx].time > ts:
            roll = rolls[idx]
            if adjustment == "ratio":
                if roll.old_close <= 0:
                    raise ValueError(
                        f"roll from {roll.old} has non-positive close {roll.old_close}"
                    )
                factor *= roll.new_close / roll.old_close
            else:
                offset += roll.new_close - roll.old_close
            idx -= 1
        scaled = {
            k: (v * factor if adjustment == "ratio" else v + offset) if k in PRICE_FIELDS else v
            for k, v in vals.items()
        }
        out.append(Bar(ts.isoformat(), scaled))
    out.reverse()
    return tuple(out)


def _known_maturities(
    maturities: Sequence[Maturity],
    spec: Contract,
    t: datetime,
    lead: int,
    delay: timedelta | None,
) -> tuple[list[Maturity], dict[str, dict[datetime, dict[str, float]]]]:
    """Validate continuous-series settings and snapshot each maturity as known at ``t``.

    Args:
        maturities: The individual futures contracts and their stored records.
        spec: The future's :class:`contracts.Contract` stating trigger and adjustment.
        t: The point-in-time read timestamp (must carry a time zone).
        lead: Days before expiry for ``days before expiry`` triggers.
        delay: Back-fill visibility delay passed to :func:`actions.known_at`.

    Returns:
        Maturities sorted by expiry and each symbol's known bar map at ``t``.

    Raises:
        ValueError: No contracts are supplied, ``spec.trigger`` cannot roll individual
            contracts, ``spec.adjustment`` is unknown, or ``lead`` is negative.
    """
    if not maturities:
        raise ValueError("no contracts to build a continuous series from")
    if spec.trigger not in (*TRIGGER_FIELDS, "days before expiry"):
        raise ValueError(f"trigger {spec.trigger!r} cannot roll individual contracts")
    if spec.adjustment not in ADJUSTMENTS:
        raise ValueError(f"unknown adjustment {spec.adjustment!r}")
    if lead < 0:
        raise ValueError(f"lead {lead} is negative")
    ordered = sorted(maturities, key=lambda m: (m.expiry, m.symbol))
    known = {
        m.symbol: {
            bar.time: bar.values for bar in known_at(m.records, t, delay) if CLOSE in bar.values
        }
        for m in ordered
    }
    return ordered, known


def continuous(
    maturities: Sequence[Maturity],
    spec: Contract,
    t: datetime,
    *,
    lead: int = 5,
    delay: timedelta | None = None,
) -> Continuous:
    """Build a future's continuous series as known at ``t``, from its contracts (#898).

    At time ``t``, only bars, volumes and open interest known by ``t`` are visible.
    Only rolls made on or before ``t`` adjust past prices. Adding a later roll never
    changes the bars returned for an earlier ``t``.

    Args:
        maturities: The individual futures contracts and their stored records.
        spec: The future's :class:`contracts.Contract` stating trigger and adjustment.
        t: The point-in-time read timestamp (must carry a time zone).
        lead: Days before expiry for ``days before expiry`` triggers.
        delay: Back-fill visibility delay passed to :func:`actions.known_at`.

    Returns:
        The point-in-time :class:`Continuous` series with actual closes, rolls and maturities.
    """
    ordered, known = _known_maturities(maturities, spec, t, lead, delay)
    times = sorted({ts for table in known.values() for ts in table})
    cur: int | None = None
    last_close: dict[str, float] = {}
    rolls: list[Roll] = []
    active: dict[datetime, str] = {}
    actual: dict[datetime, float] = {}
    prices: dict[datetime, dict[str, float]] = {}
    raw: list[tuple[datetime, dict[str, float]]] = []
    # Step through bars in time order so each roll uses only contracts known then.
    for ts in times:
        picked = _pick_contract(ordered, known, cur, ts, spec.trigger, lead)
        if picked is None:
            continue
        if cur is not None and picked != cur:
            old_sym, new_sym = ordered[cur].symbol, ordered[picked].symbol
            old_close = known[old_sym][ts][CLOSE] if ts in known[old_sym] else last_close[old_sym]
            rolls.append(Roll(ts, old_sym, new_sym, old_close, known[new_sym][ts][CLOSE]))
        cur = picked
        sym = ordered[cur].symbol
        vals = known[sym][ts]
        active[ts], actual[ts] = sym, vals[CLOSE]
        raw.append((ts, vals))
        prices[ts] = {
            m.symbol: known[m.symbol][ts][CLOSE] for m in ordered if ts in known[m.symbol]
        }
        last_close.update(prices[ts])
    return Continuous(
        _adjust_bars(raw, rolls, spec.adjustment),
        active,
        actual,
        tuple(rolls),
        {m.symbol: m.expiry for m in ordered if known[m.symbol]},
        prices,
    )
