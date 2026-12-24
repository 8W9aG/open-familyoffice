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

from open_familyoffice.costs.cash import days, known_rates
from open_familyoffice.costs.pairs import FX
from open_familyoffice.evaluation.evaluation import WARNING, Check
from open_familyoffice.schedule import DAILY, HOURLY, due
from open_familyoffice.units import Registry, Source

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.benchmarks import Policy
    from open_familyoffice.evaluation.harness import Market
    from open_familyoffice.evaluation.runs import Run
    from open_familyoffice.rules.interpreter_context import Context

# The days in a year of a short rate: the money-market convention of the US dollar and the
# euro. The yen and sterling use 365, which changes the carry by less than 1.5% of the gap.
BASIS = 360


def rate_sources(registry: Registry, ticker: str) -> tuple[Source, Source] | None:
    """The base and quote rate series that a currency pair names (``Ticker.rates``).

    The harness reads them for the carry that a held pair earns (:func:`returns`). A rule
    reads them with ``carry`` (#1415).

    Args:
        registry: The registry.
        ticker: A ticker id.

    Returns:
        The first source of the base rate's ticker, then that of the quote rate's ticker.
        None when the ticker names no rates.
    """
    rates = registry.tickers[ticker].rates
    if rates is None:
        return None
    return registry.tickers[rates.base].sources[0], registry.tickers[rates.quote].sources[0]


def sources(registry: Registry, tickers: Iterable[str]) -> list[Source]:
    """The rate series of each currency pair among ``tickers``, each once, in order.

    Args:
        registry: The registry.
        tickers: Ticker ids.

    Returns:
        Each pair's base rate series, then its quote rate series.
    """
    found = [src for t in tickers if (pair := rate_sources(registry, t)) for src in pair]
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
    pair = rate_sources(registry, ticker)
    if pair is None:
        return {}
    base, quote = (known_rates(records.get(src, ()), times, src.dataset) for src in pair)
    return {end: (base[end] - quote[end]) / 100 * days(start, end) / BASIS
            for start, end in pairwise(times) if end in base and end in quote}  # fmt: skip


def on_bars(ctx: Context) -> list[float]:
    """The ``carry`` input: the reading ticker's base rate less its quote rate, on its bars.

    A rule reads it to rank currency pairs by their carry (#1415). Each rate is read as a
    ``series`` is read on the ticker's bars (``Context.aligned``). So at each bar, each rate is
    the last value visible then, from the feed's estimated first releases (#1102, #1133).

    Args:
        ctx: The reading.

    Returns:
        The differences in percent a year, oldest first, to the ticker's newest bar. The list
        starts at the first bar where both rates are known. It is empty when the ticker names
        no rates.
    """
    pair = rate_sources(ctx.data.registry, ctx.ticker)
    if pair is None:
        return []
    base, quote = (ctx.aligned({"dataset": s.dataset, "symbol": s.symbol}) for s in pair)
    n = min(len(base), len(quote))  # both lists end at the newest bar
    tails = base[len(base) - n :], quote[len(quote) - n :]
    # Both tails have n values, so strict=True changes no result.
    return [b - q for b, q in zip(*tails, strict=True)]  # pragma: no mutate, equivalent: see above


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


def resized(policy: Policy, carry: Mapping[str, Any], horizon: str | None) -> Policy:
    """Buy and hold's policy, with each currency pair set back to its newest share (#1459).

    A pair posts no capital. The book grows with the bills and the pair's carry, but the
    pair's position grows only with its spot. So the pair's drifted weight falls, and buy and
    hold of USDJPY held about half of the book after 10 years. A rolled forward that is
    resized to the book keeps its notional at the book's value. This policy sets each pair
    back to the newest weight that ``policy`` gave it, at the first time of each period of
    ``horizon``. ``policy`` gives new weights at the start and at each new listing (#4138).
    :func:`harness.simulate` charges each resize as a fill of the pair, at least the FX
    venue's minimum fee (#1189). A forward rolls once a day, so a pair is resized
    at most once a day, also for an hourly horizon.

    Args:
        policy: Buy and hold's policy. It returns ``drifted`` itself when it gives no new
            weights.
        carry: The unfunded tickers: pairs (``Market.carry``) and futures (``Market.multipliers``).
        horizon: How often an unfunded ticker is resized: one of ``schedule.HORIZONS``. None or
            an hourly horizon resizes it once a day.

    Returns:
        The policy.
    """
    every = DAILY if horizon in (None, HOURLY) else horizon
    start: dict[str, float] = {}  # pragma: no mutate, equivalent: the first call sets it
    last: datetime | None = None  # when the pairs were last resized

    def wrapped(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """``policy``'s targets, with each pair at its newest given weight when it is due.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        nonlocal start, last
        targets = policy(now, drifted)
        if targets is not drifted:  # the start, or a new listing: new equal shares (#1422, #4138)
            start, last = {t: w for t, w in targets.items() if t in carry}, now
        elif due(last, every, now):
            last = now
            return targets | {t: start[t] for t in targets.keys() & start.keys()}
        return targets

    return wrapped
