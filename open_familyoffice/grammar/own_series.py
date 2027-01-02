"""The inputs that read a series of the ticker's own on the series' own clock.

``series`` names one series for every ticker. The inputs here name a different one for each
ticker, and are then read as a ``series``:

- ``cot``: the ticker's CFTC Commitments of Traders report (:mod:`cot`).
- ``real_exchange_rate``: the real effective exchange rate of a currency pair's base currency
  (#5079). The ticker names the series in its ``real_exchange_rate`` field. It is the BIS broad
  index, monthly from 1994, which rises when the currency gains real value against its trading
  partners. The input says nothing about the quote currency. So a rule that ranks pairs by it
  needs pairs with one quote currency, such as ``JPYUSD`` and ``EURUSD``.

So in ``return(real_exchange_rate, months)`` the window counts monthly values.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from open_familyoffice.data.macro import cot
from open_familyoffice.units import Registry, Source

REAL = "real_exchange_rate"
OPS = ("series", "cot", REAL)  # the inputs with a clock of their own


def source(registry: Registry, ticker: str) -> Source | None:
    """The real effective exchange rate series that a currency pair names.

    Args:
        registry: The registry.
        ticker: A ticker id.

    Returns:
        The first source of the ticker that the pair's ``real_exchange_rate`` names, or None
        when it names none.
    """
    named = registry.tickers[ticker].real_exchange_rate
    return None if named is None else registry.tickers[named].sources[0]


def sources(registry: Registry, tickers: Iterable[str]) -> list[Source]:
    """The real effective exchange rate series of ``tickers``, each once, in order.

    Args:
        registry: The registry.
        tickers: Ticker ids.

    Returns:
        The series. A ticker that names none adds none.
    """
    return list(dict.fromkeys(s for t in tickers if (s := source(registry, t))))


def fields(data: Any, op: str, args: Mapping[str, Any],
           ticker: str) -> Mapping[str, Any] | None:  # fmt: skip
    """The ``series`` fields that an input of :data:`OPS` reads for a ticker.

    Args:
        data: The rule's data. Only ``real_exchange_rate`` reads its registry.
        op: One of :data:`OPS`.
        args: The input's fields.
        ticker: The reading ticker's id.

    Returns:
        The fields, or None when the ticker names no series for the input.
    """
    if op == "cot":
        return {"dataset": cot.DATASET, "symbol": f"{args['report']}.{ticker}",
                "field": args["field"]}  # fmt: skip
    if op == REAL:
        found = source(data.registry, ticker)
        return None if found is None else {"dataset": found.dataset, "symbol": found.symbol}
    return args
