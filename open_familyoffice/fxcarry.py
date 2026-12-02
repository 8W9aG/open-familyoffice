"""The carry of a currency pair: what a held pair earns beside its spot move (#1081).

A position in a pair, such as long ``USDJPY``, is a forward, or a spot position that is rolled
each day. It holds the base currency and owes the quote currency. So each day it earns the base
currency's short rate and pays the quote currency's. Over a period of d days, a long position
earns (base − quote) / 100 × d / :data:`BASIS`, and a short position pays it.

Each pair names its two rate series in the registry (``Ticker.rates``). Each rate is read as
it was known at the period's start (:func:`cash.known_rates`), from FRED's vintages. ALFRED's
first vintage of the OECD's rates is 2013-06-04. A value from before then counts from its
estimated first release (:mod:`vintages`, #1130), which is a model of the past, not a record.
A period with either rate unknown earns no carry, and :func:`check` warns about it.

A forward posts no capital. So :func:`harness.simulate` keeps a pair out of the share of
capital that is invested. The book's cash still earns the bill rate on the pair's notional.
The pair pays no margin and no borrow fee.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from open_familyoffice.cash import days, known_rates
from open_familyoffice.evaluation import WARNING, Check
from open_familyoffice.pairs import FX
from open_familyoffice.units import Registry, Source

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Market
    from open_familyoffice.runs import Run

# The days in a year of a short rate: the money-market convention of the US dollar and the
# euro. The yen and sterling use 365, which changes the carry by less than 1.5% of the gap.
BASIS = 360


def sources(registry: Registry, tickers: Iterable[str]) -> list[Source]:
    """The rate series of each currency pair among ``tickers``, each once, in order.

    Args:
        registry: The registry.
        tickers: Ticker ids.

    Returns:
        Each pair's base rate series, then its quote rate series.
    """
    found = [registry.tickers[r].sources[0] for t in tickers
             if (rates := registry.tickers[t].rates) is not None
             for r in (rates.base, rates.quote)]  # fmt: skip
    return list(dict.fromkeys(found))


def returns(registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]], ticker: str,
            times: Sequence[datetime]) -> dict[datetime, float]:  # fmt: skip
    """A long position's carry in each period, as a share of its notional, by the period's end.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        ticker: A currency pair.
        times: The run's times, in order.

    Returns:
        The carry of each period when both rates were known at its start. A pair that names
        no rates has none.
    """
    rates = registry.tickers[ticker].rates
    if rates is None:
        return {}
    srcs = [registry.tickers[r].sources[0] for r in (rates.base, rates.quote)]
    base, quote = (known_rates(records.get(src, ()), times, src.dataset) for src in srcs)
    return {end: (base[end] - quote[end]) / 100 * days(start, end) / BASIS
            for start, end in pairwise(times) if end in base and end in quote}  # fmt: skip


def carried(m: Market, registry: Registry,
            records: Mapping[Source, Sequence[dict[str, Any]]]) -> Market:  # fmt: skip
    """The market with the carry of each of its currency pairs (``Market.carry``).

    Args:
        m: The market.
        registry: The registry.
        records: Each series' stored lines.

    Returns:
        The market. Every pair has an entry, even one with no carry known, so that
        :func:`harness.simulate` treats it as a forward.
    """
    pairs = [t for t in m.closes if registry.tickers[t].market == FX]
    return replace(m, carry={t: returns(registry, records, t, m.times) for t in pairs})


def check(m: Market, run: Run) -> tuple[Check, ...]:
    """Whether each currency pair that the run held earned its carry. It doesn't change the verdict.

    Args:
        m: The run's market.
        run: The run.

    Returns:
        No check for a run with no pair in its market. Otherwise one check, passed when every
        held period of a pair had both its rates known.
    """
    if not m.carry:
        return ()
    held, missed = Counter[str](), Counter[str]()
    for end, weights in zip(m.times[1:], run.held, strict=False):
        for pair in m.carry.keys() & weights.keys():
            held[pair] += 1
            missed[pair] += end not in m.carry[pair]
    gaps = [f"{p} in {missed[p]:,} of its {held[p]:,} held periods" for p in sorted(missed)
            if missed[p]]  # fmt: skip
    reason = ("each pair held earns its base rate less its quote rate" if not gaps else
              "no carry, because a rate wasn't known yet, for " + ", ".join(gaps))  # fmt: skip
    return (Check("FX carry", not gaps, f"{WARNING} (#1081): {reason}"),)
