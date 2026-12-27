"""The trading rules of Shanghai's A shares, for a foreign holder through Stock Connect (#1547).

A ticker's ``a_share`` field names its board (:data:`BOARDS`). These rules follow from it:

- **Price limits.** A stock can't trade more than the board's limit away from the close before.
  A stock that closes at its upper limit has buyers in the queue and few sellers. So a purchase
  doesn't fill at that close, and a sale doesn't fill at a close at the lower limit
  (:func:`halted`). The limit counts from the ex-dividend reference price. That is the close
  before less the dividend. The rules are 3.3.13, 3.3.17, 4.3.2 and 6.6 of the SSE Trading
  Rules, 2026 revision.
- **Suspensions.** A suspended stock doesn't trade for days or months. Yahoo gives a flat bar with
  a volume of 0, or no bar. Nothing fills on such a day.
- **No short sale and no hourly strategy.** The model is long only (:func:`refuse_short`). A share
  bought today can't be sold until the next trading day, so :func:`check` refuses an hourly
  strategy.
- **Access.** An individual abroad can buy the main board's eligible stocks. The STAR Market's
  are for institutional professional investors only (:data:`ELIGIBILITY`). So a STAR
  ticker needs ``tradable: false``. No one abroad could trade through the link before
  :data:`CONNECT`, so :func:`access` warns about an earlier start.

An order that doesn't fill waits for the next bar, as one that the volume cap cuts does
(``fills.capped``). Two things are left out. The limit of 5% on a stock under a risk warning isn't
modelled, and no ticker here is one. An order at the limit may fill in part, which daily bars
don't show, so the model is on the cautious side.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date, datetime
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any

from open_familyoffice.costs import currency
from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.fields import RegistryError, choice

if TYPE_CHECKING:  # units and the harness import this module, so their types are for checks
    from open_familyoffice.evaluation.evaluation import Check
    from open_familyoffice.evaluation.harness import Market
    from open_familyoffice.store.store import Bar
    from open_familyoffice.units import Registry, Source, Strategy

MAIN, STAR = "main", "star"
BOARDS = {MAIN: 0.10, STAR: 0.20}  # each board's daily price limit, as a share of the price
CURRENCY, VENUE = "CNY", "ibkr-stock-connect"  # the currency, and the key of costs.VENUES
CONNECT = date(2014, 11, 17)  # the first day of trading through Shanghai-Hong Kong Stock Connect
ELIGIBILITY = "https://english.sse.com.cn/access/stockconnect/eligibility/"
BUY, SELL = 1, -1  # the side of an order
BOTH = frozenset({BUY, SELL})
# A limit price is rounded to CNY 0.01, so a limit move can be off the limit by half of that.
# This is over 0.2% of the price only below CNY 2.50, and Yahoo's closes are adjusted for splits.
NEAR = 0.002
SAME = 1e-4  # a close this near the day's high or low, as a share of it, is at it

Halts = dict[datetime, frozenset[int]]  # the sides that can't trade, by the bar's time


def parse(path: Path, fields: Mapping[str, Any]) -> str | None:
    """A ticker's ``a_share`` field, after a check of the fields that must go with it.

    Args:
        path: The ticker's file, for the error.
        fields: The ticker's fields.

    Returns:
        The board, one of :data:`BOARDS`, or None when the ticker has no such field.

    Raises:
        RegistryError: The ticker isn't an equity in CNY, names its own fees, or is a tradable
            stock of the STAR Market.
    """
    if "a_share" not in fields:
        return None
    board = choice(path, "a_share", fields["a_share"], tuple(BOARDS))
    if (fields["market"], fields["currency"]) != ("equities", CURRENCY):
        raise RegistryError(f"{path}: an a_share is in equities, in {CURRENCY}")
    if "fees" in fields:
        raise RegistryError(f"{path}: an a_share pays the fees of {VENUE}: remove fees")
    if board == STAR and fields.get("tradable", True):
        raise RegistryError(f"{path}: only institutions can buy the STAR Market through Stock "
                            f"Connect ({ELIGIBILITY}): set tradable: false")  # fmt: skip
    return board


def fees(fields: Mapping[str, Any]) -> str | None:
    """The venue whose fees a ticker's fills pay (``Ticker.fees``).

    Args:
        fields: The ticker's fields.

    Returns:
        The one that it names, :data:`VENUE` for an A share, or None for the run's own venue.
    """
    if "a_share" in fields:
        return VENUE
    return str(fields["fees"]) if "fees" in fields else None


def check(registry: Registry, strategy: Strategy) -> None:
    """Check that no hourly strategy holds an A share.

    Args:
        registry: The registry.
        strategy: The strategy.

    Raises:
        RegistryError: An hourly strategy holds one. It could sell a share on the day it bought
            it, which the exchange doesn't allow.
    """
    held = [t for t in strategy.tickers if registry.tickers[t].a_share is not None]
    if held and strategy.horizon == "hourly":
        raise RegistryError(f"strategies/{strategy.id}: it can't be hourly: {', '.join(held)} "
                            "bought today can't be sold today (T+1)")  # fmt: skip


def halted(bars: Sequence[Bar], limit: float) -> dict[date, frozenset[int]]:
    """The trading dates on which one side of a stock couldn't trade at the close.

    Args:
        bars: The stock's daily bars, in time order, on one share basis.
        limit: The board's price limit, as a share of the price.

    Returns:
        :data:`BUY` on each date that closed at the upper limit, which was also the day's high.
        :data:`SELL` on each date that closed at the lower limit, which was also its low. A move
        past the limit is a day with no limit, such as the first after a listing.
    """
    found = {}
    for before, bar in pairwise(b for b in bars if b.values.get("Close", 0.0) > 0):
        close = bar.values["Close"]
        move = close / (before.values["Close"] - bar.values.get("Dividends", 0.0)) - 1
        if abs(abs(move) - limit) > NEAR:
            continue
        extreme = bar.values.get("High" if move > 0 else "Low", close)
        if abs(extreme / close - 1) <= SAME:
            day = trading_date(datetime.fromisoformat(bar.time))
            found[day] = frozenset({BUY if move > 0 else SELL})
    return found


def ruled(m: Market, registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
          at: datetime) -> Market:  # fmt: skip
    """The market with the sides that can't trade in each A share (``Market.halts``).

    It also puts each A share's volume on the run's times. Beside a US ticker, a date's time is
    New York's stamp, the later one (``align.by_day``). The stock's own volume is at Shanghai's.

    Args:
        m: The market.
        registry: The registry.
        records: Each series' stored lines.
        at: When the evaluation is made. Only what was known by then is used.

    Returns:
        The same market when it has no A share.
    """
    boards = {t: b for t in m.closes if (b := registry.tickers[t].a_share) is not None}
    if not boards:
        return m
    from open_familyoffice.data.markets.actions import basis  # it reads the store
    from open_familyoffice.data.markets.fetchers import backfill

    halts, volumes = {}, dict(m.volumes)
    for ticker, board in boards.items():
        source = registry.tickers[ticker].sources[0]
        bars = basis(records[source], at, backfill().get(source.dataset))
        traded = {trading_date(datetime.fromisoformat(b.time)): b.values.get("Volume", 0.0)
                  for b in bars}  # fmt: skip
        sides = halted(bars, BOARDS[board])
        days = {t: trading_date(t) for t in m.times}
        shut = {t: sides.get(d, frozenset()) if traded.get(d) else BOTH for t, d in days.items()}
        halts[ticker] = {t: found for t, found in shut.items() if found}
        volumes[ticker] = {t: traded[d] for t, d in days.items() if d in traded}
    return replace(m, halts=halts, volumes=volumes)


def abroad(m: Market, registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
           at: datetime, base: str = currency.BASE) -> Market:  # fmt: skip
    """The market with its A shares' rules (:func:`ruled`), and its prices in one currency.

    The limits are read first, on the prices in yuan that they apply to.

    Args:
        m: The market.
        registry: The registry.
        records: Each series' stored lines.
        at: When the evaluation is made.
        base: The run's currency (``currency.converted``).

    Returns:
        The same market when it has no A share and every price is in ``base``.
    """
    return currency.converted(ruled(m, registry, records, at), registry, records, at, base)


def refuse_short(halts: Mapping[str, Halts], target: Mapping[str, float]) -> None:
    """Stop a run that holds an A share short.

    Args:
        halts: The market's ``halts``, which has an entry for each A share.
        target: The weights that the run would hold.

    Raises:
        ValueError: The weight of an A share is below 0.
    """
    if short := sorted(t for t in halts if target.get(t, 0.0) < 0):
        raise ValueError(f"{', '.join(short)}: an A share can't be sold short here (#1547)")


def access(m: Market) -> tuple[Check, ...]:
    """A warning when a run holds A shares from before a foreign investor could buy them.

    Args:
        m: The run's market.

    Returns:
        One check, which never changes the verdict, or none for a run with no A share.
    """
    from open_familyoffice.evaluation.evaluation import WARNING, Check

    if not m.halts:
        return ()
    first = trading_date(m.times[0])
    named = ", ".join(sorted(m.halts))
    if first >= CONNECT:
        why = f"the run starts on {first}, after Stock Connect opened on {CONNECT}"
        return (Check("stock connect", True, why),)
    return (Check("stock connect", False, f"{WARNING} (#1547): the run starts on {first}, and an "
                  f"individual abroad couldn't buy {named} before Stock Connect opened on "
                  f"{CONNECT}"),)  # fmt: skip
