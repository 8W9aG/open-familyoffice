"""The fee to borrow a share while its issuer sells rights to its holders (#4813).

Many traders sell such a share short, so its fee rises until the rights expire. The repo has no
past fee for each share. So a rule that shorts these issuers states one yearly fee, the ``fee`` of
its ``offering`` node. The harness charges it from the day that an offer's terms are known to
the expiry, on each short in the issuer's shares.

A new stock has options, and they show its own fee (#4865). So the harness charges a short of the
``listing`` operator that fee, and at least the ``fee`` of its node.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping, Sequence
from datetime import datetime
from itertools import product
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.filings import rights_offerings
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.data.markets.options import listing_fees
from open_familyoffice.grammar import listings
from open_familyoffice.grammar.offerings import DATASET, grouped, issuers, terms
from open_familyoffice.grammar.peer_groups import DAY
from open_familyoffice.rules.spec import _found
from open_familyoffice.store.records import known_lines

if TYPE_CHECKING:  # the market imports this module, and the registry reads the market's costs
    from open_familyoffice.units import Registry, Source, Strategy

SERIES = (DATASET, rights_offerings.SYMBOL)
Loan = tuple[int, int, float]  # an offer's first and last day, from 1 January 1970, and its fee


def loans(registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
          strategies: Iterable[Strategy], at: datetime) -> dict[str, list[Loan]]:  # fmt: skip
    """When the shares of each issuer are hard to borrow.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        strategies: The strategies of the run. One whose rule reads no offers and no new listings
            adds nothing.
        at: When the evaluation is made. Only what was known by then is used.

    Returns:
        The offers of each ticker, with the fee of the strategy that shorts it, and the new
        listings, with their own fees.
    """
    found: dict[str, list[Loan]] = {}
    for strategy in strategies:
        for name in sorted(_found(strategy.rule, "offering", "fee")):
            series = next(lines for source, lines in records.items()
                          if (source.dataset, source.symbol) == SERIES)  # fmt: skip
            known = known_lines(list(series), at, BACKFILL[DATASET])
            filed = [terms(time, known[time]["values"]) for time in sorted(known)]
            for offer in grouped(filed, issuers(registry, strategy.tickers)):
                loan = (offer.known, offer.expiry, float(strategy.parameters[name]))
                found.setdefault(offer.ticker, []).append(loan)
        for ticker, loan in listed(registry, records, strategy, at):
            found.setdefault(ticker, []).append(loan)
    return found


def listed(registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
           strategy: Strategy, at: datetime) -> Iterator[tuple[str, Loan]]:  # fmt: skip
    """What each new stock costs to borrow while a ``listing`` rule can be short in it.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        strategy: The strategy. One whose rule reads no new listings gives nothing.
        at: When the evaluation is made.

    Yields:
        Each ticker and its loan.
    """
    lines = {source.symbol: own for source, own in records.items()
             if source.dataset == listing_fees.DATASET}  # fmt: skip
    for least, until in product(*(sorted(_found(strategy.rule, "listing", field))
                                  for field in ("fee", "until"))):  # fmt: skip
        floor, last = float(strategy.parameters[least]), int(strategy.parameters[until])
        for ticker in strategy.tickers:
            for symbol in listings.sources(registry, ticker):
                known = known_lines(list(lines[symbol]), at, listing_fees.DELAY)
                for time, line in known.items():
                    seconds = datetime.fromisoformat(time).timestamp()
                    span = listings.offer(ticker, seconds, line["values"], last)
                    fee = max(floor, line["values"][listing_fees.FEE])
                    yield ticker, (span.known, span.expiry, fee)


def fees(own: Mapping[str, float], hard: Mapping[str, Sequence[Loan]],
         at: datetime) -> dict[str, float]:  # fmt: skip
    """Each ticker's yearly fee to borrow at a time.

    Args:
        own: The fee of each ticker that has its own.
        hard: When a ticker's shares are hard to borrow (:func:`loans`).
        at: The time.

    Returns:
        The fees. During an offer, a ticker pays the higher of its own fee and the offer's.

    Examples:
        >>> from datetime import UTC
        >>> hard = {"A": [(1, 3, 0.2)], "B": [(1, 3, 0.2)]}
        >>> fees({"A": 0.01, "B": 0.3}, hard, datetime(1970, 1, 4, tzinfo=UTC))
        {'A': 0.2, 'B': 0.3}
        >>> fees({"A": 0.01, "B": 0.3}, hard, datetime(1970, 1, 5, tzinfo=UTC))
        {'A': 0.01, 'B': 0.3}
    """
    day, out = int(at.timestamp() / DAY), dict(own)
    for ticker, spans in hard.items():
        for first, last, fee in spans:
            if first <= day <= last:
                out[ticker] = max(out.get(ticker, 0.0), fee)
    return out
