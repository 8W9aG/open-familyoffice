"""The ``listing`` operator: a book of hedged shorts in newly listed stocks (#4865).

A new stock tends to fall in its second hundred days, when the first hopes for its growth meet its
first reports. The dataset ``alpha-vantage-listing-fees`` has one bar for each stock, on its last
session before day 100. This operator sells the stock short at the close of the next session. It
buys the stock back at the close of the first weekday on or after day ``until`` from the listing.

The bar also gives the fee to borrow the share that its options show. The operator leaves out a
stock whose fee is over ``most``, as a trader does who sees the fee before the trade. The harness
charges each short its own fee, and at least ``fee`` a year (:mod:`costs.offer_fees`).

With ``size: drift``, each position moves with its price after it opens, as in the first study
(#4487). With ``size: fixed``, the default, the rule trades it back to ``share``.

The book, its places and its shares are those of ``offering`` (:func:`offerings.played`). The
hedge differs, because a new stock has few bars: it reads changes that overlap.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import TYPE_CHECKING, Any

import numpy as np
from scipy.optimize import nnls

from open_familyoffice.data.markets.options import listing_fees
from open_familyoffice.grammar.offerings import Offer, Read, check_book, played, share_of
from open_familyoffice.grammar.peer_groups import DAY
from open_familyoffice.rules.interpreter_context import Context, Short
from open_familyoffice.storage.symbol_windows import symbols

if TYPE_CHECKING:
    from open_familyoffice.units import Registry

DRIFT = "drift"
SIZES = ("fixed", DRIFT)  # what a position's share does after it opens
COUNTS = ("until", "slots", "samples", "few", "span")  # whole numbers, at least 1


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check the numbers and the funds that a ``listing`` node names.

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: A number breaks a limit of :func:`offerings.check_book`. Or ``until`` isn't
            after day 100, ``most`` isn't above 0, or ``size`` isn't one of :data:`SIZES`.
    """
    from open_familyoffice.rules.spec import SpecError

    at = f"{where}.listing"
    check_book(args, parameters, at, COUNTS)
    if float(parameters[args["until"]]) <= listing_fees.DAY:
        raise SpecError(f"{at}.until: after day {listing_fees.DAY}")
    if float(parameters[args["most"]]) <= 0:
        raise SpecError(f"{at}.most: above 0")
    if args.get("size", SIZES[0]) not in SIZES:
        raise SpecError(f"{at}.size: one of {', '.join(SIZES)}")


def sources(registry: Registry, ticker: str) -> list[str]:
    """The symbols of a ticker's fee.

    Args:
        registry: The registry.
        ticker: The ticker.

    Returns:
        The symbols, which are none for a ticker that isn't a new stock.
    """
    return symbols(registry.tickers[ticker], listing_fees.DATASET)


def offer(ticker: str, seconds: float, values: Mapping[str, float], until: int) -> Offer:
    """The span of a new stock's short.

    Args:
        ticker: The ticker.
        seconds: The time of its bar, in seconds since 1970.
        values: The bar's fields.
        until: The day from the listing that ends the short.

    Returns:
        The span. An end on a weekend moves to the Monday.
    """
    end = np.datetime64(int(values[listing_fees.LISTED] / DAY) + until, "D")
    last = np.busday_offset(end, 0, roll="forward")
    return Offer(ticker, int(seconds / DAY), int(last.astype(int)))


def hedge(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> list[float] | None:
    """The size of each fund of ``to`` that hedges one unit of a new stock.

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
    levels: list[list[float]] = []
    for k in range(samples + span):
        try:
            levels.append([read(node, ctx, back + k) for node in (args["of"], *args["to"])])
        except Short:
            break
    if len(levels) - span < few:
        return None
    logs = np.log(np.array(levels))
    moves = logs[:-span] - logs[span:]
    moves -= moves.mean(axis=0)
    sizes: list[float] = nnls(moves[:, 1:], moves[:, 0])[0].tolist()
    return sizes


def book(args: Mapping[str, Any], ctx: Context, read: Read) -> dict[str, float]:
    """The signed share of each ticker, after every listing known now is played.

    Args:
        args: The operator's fields.
        ctx: The reading.
        read: The interpreter's ``value``.

    Returns:
        The shares of the open shorts, below 0, and of their funds, above 0.
    """
    until, most = int(ctx.number(args["until"])), ctx.number(args["most"])
    offers = []
    for ticker in ctx.tickers:
        for symbol in sources(ctx.data.registry, ticker):
            for bar in ctx._series_bars(listing_fees.DATASET, symbol):
                if bar.values[listing_fees.FEE] <= most:
                    seconds = datetime.fromisoformat(bar.time).timestamp()
                    offers.append(offer(ticker, seconds, bar.values, until))
    return played(args, ctx, read, offers, 1, 1, hedge, args.get("size") == DRIFT)


def listing(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> float:
    """The signed share that the ticker has in the book of new stocks.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset. Only 0, the newest bar, has a book.
        read: The interpreter's ``value``.

    Returns:
        The share, as :func:`offerings.share_of` gives it.
    """
    return share_of(book, args, ctx, back, read)
