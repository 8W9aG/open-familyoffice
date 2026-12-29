"""The ``offering`` operator: a book of hedged shorts in issuers that sell rights (#4813).

In a rights offering, an issuer sells new shares to its holders below the market price. The
issuer's final prospectus names a record date and an expiry date. This operator sells the
issuer's stock short at a session's close soon after the later of the filing and the record date.
It buys the stock back at the close of the expiry date, or of the last weekday before it.

Each short has a hedge: a long position in each fund of ``to``. The hedge's sizes come from one
regression of the stock's returns on the funds' returns, on the bars before the short opens. No
size is below 0. The hedge keeps those sizes until the short closes.

The book holds at most ``slots`` shorts. An offer that opens while the book is full is left out.
A share is hard to borrow while its issuer sells rights. So the harness charges each short the
yearly ``fee`` in that time (:mod:`costs.offer_fees`). The rule itself doesn't read the fee.

A rule has no memory, so the operator plays every offer again at each reading. It reads only
what was filed by then. Each hedge is kept for the rest of the run, and worked out once.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import numpy as np
from scipy.optimize import nnls

from open_familyoffice.data.filings import rights_offerings
from open_familyoffice.grammar.peer_groups import DAY, _changes
from open_familyoffice.rules.bartime import acting
from open_familyoffice.rules.interpreter_context import Context, Node, Short
from open_familyoffice.rules.tracks import _extend_track
from open_familyoffice.storage.symbol_windows import symbols, window

if TYPE_CHECKING:  # the registry checks its rules with this module
    from open_familyoffice.units import Registry

Read = Callable[[Node, Context, int], float]
Sizer = Callable[[Mapping[str, Any], Context, int, Read], list[float] | None]
Book = Callable[[Mapping[str, Any], Context, Read], dict[str, float]]
DATASET = "sec-edgar"  # a ticker's source here has its issuer's CIK
COUNTS = ("wait", "least", "slots", "samples", "few", "span")  # whole numbers, at least 1
CLIP = 0.2  # the largest change of the stock that the regression reads, up or down


Terms = tuple[int, int, int, int]  # an issuer's CIK, and a filing's, a record and an expiry day


@dataclass(frozen=True)
class Offer:
    """One rights offering of a ticker's issuer, as known at a reading.

    The days are counted from 1 January 1970, in UTC.
    """

    ticker: str
    known: int  # the later of the first prospectus's day and the record date
    expiry: int  # the rights' last day, from the newest prospectus


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check the numbers and the funds that an ``offering`` node names (:func:`check_book`).

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.
    """
    check_book(args, parameters, f"{where}.offering", COUNTS)


def check_book(args: Mapping[str, Any], parameters: Mapping[str, Any], at: str,
               counts: Sequence[str]) -> None:  # fmt: skip
    """Check the numbers and the funds of a book of hedged shorts.

    Args:
        args: The node's fields.
        parameters: The strategy's parameters.
        at: The node's place in the rule, for the error.
        counts: The fields that are whole numbers.

    Raises:
        SpecError: A count is not a whole number of at least 1. Or ``share`` isn't above 0 and
            at most 1, ``fee`` isn't above 0, or ``few`` is over ``samples``. Or ``to`` holds a
            node other than ``ticker``.
    """
    from open_familyoffice.rules.spec import SpecError

    for name in counts:
        number = float(parameters[args[name]])
        if not (number.is_integer() and number >= 1):
            raise SpecError(f"{at}.{name}: a whole number, at least 1")
    if not 0 < float(parameters[args["share"]]) <= 1:
        raise SpecError(f"{at}.share: above 0, and at most 1")
    if float(parameters[args["few"]]) > float(parameters[args["samples"]]):
        raise SpecError(f"{at}.few: at most samples")
    if float(parameters[args["fee"]]) <= 0:
        raise SpecError(f"{at}.fee: above 0")
    if any("ticker" not in fund for fund in args["to"]):
        raise SpecError(f"{at}.to: name each fund as ticker(ID)")


def issuers(registry: Registry, tickers: Iterable[str]) -> dict[int, str]:
    """The ticker of each issuer.

    Args:
        registry: The registry.
        tickers: The tickers.

    Returns:
        The ticker, by the issuer's CIK: the symbol of the ticker's ``sec-edgar`` source.
    """
    return {int(window(cik)[0]): ticker for ticker in tickers
            for cik in symbols(registry.tickers[ticker], DATASET)}  # fmt: skip


def terms(time: str, values: Mapping[str, float]) -> Terms:
    """What one prospectus says of its offer, with its days counted from 1 January 1970.

    Args:
        time: The prospectus's acceptance time, ISO 8601.
        values: Its bar's fields.

    Returns:
        The issuer's CIK, the filing day, the record date and the expiry date.
    """
    filed = int(datetime.fromisoformat(time).timestamp() / DAY)
    record, expiry = (int(values[k] / DAY)
                      for k in (rights_offerings.RECORD, rights_offerings.EXPIRY))  # fmt: skip
    return int(values[rights_offerings.FILER]), filed, record, expiry


def prospectuses(ctx: Context) -> list[Terms]:
    """The prospectuses filed by the reading, each read once in a run.

    Args:
        ctx: The reading.

    Returns:
        The :func:`terms` of each, in time order.
    """
    bars = ctx._series_bars(DATASET, rights_offerings.SYMBOL)
    read: Any = lambda new: [terms(b.time, b.values) for b in new]  # noqa: E731
    key = (DATASET, rights_offerings.SYMBOL)
    found: Any = _extend_track(ctx.history, key, bars, read)
    offers: list[Terms] = found
    return offers


def grouped(filed: Iterable[Terms], tickers: Mapping[int, str]) -> list[Offer]:
    """The offers that some prospectuses describe.

    A prospectus that comes while an offer of its issuer is open changes that offer's expiry. Any
    other prospectus starts a new offer.

    Args:
        filed: The prospectuses (:func:`prospectuses`), oldest first.
        tickers: The ticker of each issuer's CIK. Another issuer's prospectus is left out.

    Returns:
        The offers.
    """
    found: dict[str, list[Offer]] = {}
    for issuer, day, record, expiry in filed:
        ticker = tickers.get(issuer)
        if ticker is None:
            continue
        mine = found.setdefault(ticker, [])
        if mine and day <= mine[-1].expiry:
            mine[-1] = replace(mine[-1], expiry=expiry)
        else:
            mine.append(Offer(ticker, max(day, record), expiry))
    return [offer for mine in found.values() for offer in mine]


def weekdays(start: int, end: int) -> int:
    """The weekdays after one day, up to another.

    Args:
        start: The first day, which isn't counted, from 1 January 1970.
        end: The last day, which is counted.

    Returns:
        The count. It is 0 or less when ``end`` is not after ``start``.

    Examples:
        >>> weekdays(4, 8), weekdays(8, 10), weekdays(8, 11)  # days 4 and 11 are Mondays
        (4, 0, 1)
    """
    first, last = (np.datetime64(day + 1, "D") for day in (start, end))
    return int(np.busday_count(first, last))


def entry(stamps: Sequence[float], known: int, wait: int, today: int) -> tuple[int, int] | None:
    """The session at whose close an offer's short opens.

    Args:
        stamps: The times of the ticker's bars, in seconds since 1970, oldest first.
        known: The day that the offer's terms were all known.
        wait: Which session after that day it is: 1 for the first.
        today: The day of the session that the rule acts in, whose bar isn't there yet.

    Returns:
        The index of the last bar before that session, and the session's day. None when the
        session is still ahead, or when the ticker has no bar before it.

    Examples:
        >>> entry([0.0, 86_400.0, 172_800.0], 0, 2, 3)
        (1, 2)
        >>> entry([0.0, 86_400.0], 0, 2, 3), entry([0.0], 0, 2, 3)
        ((1, 3), None)
    """
    place = bisect_left(stamps, (known + 1) * DAY) + wait - 1
    if not 0 < place <= len(stamps):
        return None
    return place - 1, int(stamps[place] / DAY) if place < len(stamps) else today


def hedge(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> list[float] | None:
    """The size of each fund of ``to`` that hedges one unit of the ticker.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset of the last bar to read.
        read: The interpreter's ``value``.

    Returns:
        The sizes, none below 0. None when ``where`` is false or has no value, or when there
        are fewer than ``few`` changes to compare.
    """
    try:
        if not read(args["where"], ctx, back):
            return None
    except Short:
        return None
    samples, few, span = (int(ctx.number(args[k])) for k in ("samples", "few", "span"))
    mine = _changes(args["of"], ctx, back, span, samples, read)
    funds = [_changes(fund, ctx, back, span, samples, read) for fund in args["to"]]
    n = min(map(len, (mine, *funds)))
    if n < few:
        return None
    y = np.clip(mine[:n] - 1, -CLIP, CLIP)
    x = np.column_stack([fund[:n] for fund in funds])
    # Each column of x has a mean of 0, so a constant that is added to y changes no size.
    level = y.mean()  # pragma: no mutate, equivalent: a constant
    sizes: list[float] = nnls(x - x.mean(axis=0), y - level)[0].tolist()  # pragma: no mutate
    return sizes


def book(args: Mapping[str, Any], ctx: Context, read: Read) -> dict[str, float]:
    """The signed share of each ticker, after every offer known now is played.

    Args:
        args: The operator's fields.
        ctx: The reading.
        read: The interpreter's ``value``.

    Returns:
        The shares of the open shorts, below 0, and of their funds, above 0.
    """
    wait, least = (int(ctx.number(args[k])) for k in ("wait", "least"))
    offers = grouped(prospectuses(ctx), issuers(ctx.data.registry, ctx.tickers))
    return played(args, ctx, read, offers, wait, least, hedge)


def played(args: Mapping[str, Any], ctx: Context, read: Read, offers: Iterable[Offer], wait: int,
           least: int, sizer: Sizer, drift: bool = False) -> dict[str, float]:  # fmt: skip
    """The book after each offer is played, the oldest first.

    Args:
        args: The operator's fields. This reads ``slots``, ``share`` and ``to``.
        ctx: The reading.
        read: The interpreter's ``value``.
        offers: The spans of the shorts, for each ticker one after the other.
        wait: Which session after an offer is known opens its short.
        least: The fewest weekdays that a short lasts.
        sizer: Gives the sizes of a short's hedge, such as :func:`hedge`, or None to leave it out.
        drift: Whether each share moves with its price from the opening on, as a position does
            that nobody trades. Otherwise each share stays the same.

    Returns:
        The shares of the open shorts, below 0, and of their funds, above 0.
    """
    slots, plays = int(ctx.number(args["slots"])), []
    for offer in offers:
        mine = replace(ctx, ticker=offer.ticker)
        stamps = mine.priced_stamps()
        today = acting(datetime.fromtimestamp(stamps[-1], UTC), ctx.now)
        now = int(today.timestamp() / DAY)
        found = entry(stamps, offer.known, wait, now)
        if found and weekdays(found[1], offer.expiry) >= least:
            plays.append((found[1], offer.ticker, offer, mine, len(stamps) - 1 - found[0], now))
    # A hedge depends only on the bars before the short opens, so the whole run can keep it.
    kept: Any = ctx.history
    held: list[tuple[Offer, list[float], int, Context, int]] = []
    # An issuer's next offer opens after its last one ends, so no two plays tie.
    for day, ticker, offer, mine, back, now in sorted(plays):
        if sum(weekdays(day, other.expiry) > 0 for other, *_ in held) >= slots:
            continue
        key = (played, id(args), ticker, day)
        if key not in kept:
            kept[key] = sizer(args, mine, back, read)
        if kept[key] is not None:
            held.append((offer, kept[key], now, mine, back))
    share, out = ctx.number(args["share"]), dict[str, float]()
    for offer, sizes, now, mine, back in held:
        if weekdays(now, offer.expiry) > 0:
            # The short opened at the close of the bar after offset back, when that bar is there.
            grown = [read(node, mine, 0) / read(node, mine, max(back - 1, 0)) if drift else 1.0
                     for node in (args["of"], *args["to"])]  # fmt: skip
            out[offer.ticker] = out.get(offer.ticker, 0.0) - share * grown[0]
            # Each fund has one size and one move, so a mutant of strict is equivalent.
            legs = zip(args["to"], sizes, grown[1:], strict=True)  # pragma: no mutate
            for fund, size, by in legs:
                name = fund["ticker"]["id"]
                out[name] = out.get(name, 0.0) + share * size * by
    return out


def offering(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> float:
    """The signed share that the ticker has in the book of offers.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset. Only 0, the newest bar, has a book.
        read: The interpreter's ``value``.

    Returns:
        The share (:func:`share_of`).
    """
    return share_of(book, args, ctx, back, read)


def share_of(shorts: Book, args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> float:
    """The signed share that the ticker has in a book, which is worked out once at a reading.

    Args:
        shorts: Works out the book, such as :func:`book`.
        args: The operator's fields.
        ctx: The reading.
        back: The offset. Only 0, the newest bar, has a book.
        read: The interpreter's ``value``.

    Returns:
        The share: below 0 for a ticker with an open short, above 0 for a fund that hedges
        one, and 0 when it isn't held.

    Raises:
        Short: ``back`` isn't 0.
    """
    if back:
        raise Short
    key: Any = (shorts, id(args))
    found = ctx.arrays.get(key)  # pragma: no mutate, equivalent: a miss works it out again
    if found is None:
        found = ctx.arrays[key] = shorts(args, ctx, read)
    return float(found.get(ctx.ticker, 0.0))
