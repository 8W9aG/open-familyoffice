"""A daily strategy's return, split into its overnight and intraday parts (#648).

Lou, Polk and Skouras (2019) split each close-to-close return into two parts
(``docs/literature/overnight-intraday-tug-of-war.md``). The intraday part runs from the day's
open to its close. The overnight part runs from the last close to the open. Momentum earns
its return overnight, and value, size and quality earn theirs intraday. So the split shows
when a strategy's edge comes, and whether it is the edge that the paper expects.

- **Each ticker's parts** (:func:`parts`): the intraday return is Close / Open − 1 of one
  bar (:func:`sessions`). Both prices are on that bar's share basis, so a split does not
  change it. The overnight return is (1 + close-to-close with dividends) / (1 + intraday) − 1.
  So the two parts compound to the close-to-close return, and a split or a dividend falls
  overnight, as in the paper.
- **The run's parts** (:func:`run_parts`): the sum of each held weight times its ticker's
  part, before costs and bills. A cost falls at a trade, not in one part of the day.
- **The report** (:func:`report`): each part's mean, and its CAPM alpha against SPY's same
  part, with a Newey–West error (``betas.regression``).

The split is reported. It changes no verdict.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.markets import paydates
from open_familyoffice.data.markets.actions import CLOSE, basis
from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.evaluation.betas import LAGS, regression
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.overnight.opens import AT_CLOSE
from open_familyoffice.schedule import DAILY, bar_horizon

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Market, Records, Run
    from open_familyoffice.units import Registry, Strategy

SPY = "SPY"  # the ticker whose parts the alphas are against, the paper's market
PARTS = ("overnight", "intraday")  # the two parts of a day, in the order of the tuples here
Parts = tuple[float, float]  # a return's overnight part, then its intraday part
Sessions = dict[date, float]  # a ticker's intraday return, by trading date


def sessions(lines: Sequence[dict[str, Any]], at: datetime, delay: timedelta | None) -> Sessions:
    """A ticker's intraday return, Close / Open − 1, on each date that its bar has both.

    Args:
        lines: The ticker's stored lines.
        at: When the evaluation is made. Only what was known by then is used.
        delay: The dataset's back-fill delay, or None.

    Returns:
        The intraday return of each bar with an open and a close above 0, by its trading date.
    """
    out: Sessions = {}
    for bar in basis(lines, at, delay):
        opened, close = bar.values.get("Open", 0.0), bar.values.get(CLOSE, 0.0)
        if opened > 0 and close > 0:
            out[trading_date(datetime.fromisoformat(bar.time))] = close / opened - 1
    return out


def parts(m: Market, ticker: str, start: datetime, end: datetime, intraday: Sessions,
          dividends: float = 0.0) -> Parts | None:  # fmt: skip
    """A ticker's overnight and intraday returns over one period.

    Args:
        m: The market.
        ticker: The ticker.
        start: The period's start, a time of the market.
        end: The period's end, a time of the market.
        intraday: The ticker's intraday returns (:func:`sessions`).
        dividends: The ticker's dividends that went ex in the period, a share.

    Returns:
        The overnight part, then the intraday part. None when the ticker has no intraday
        return on the date of ``end``, or no close above 0 at ``start``, or no close at
        ``end``.

    Examples:
        >>> from datetime import UTC
        >>> from open_familyoffice.evaluation.harness import Market
        >>> a, b = datetime(2024, 1, 2, 21, tzinfo=UTC), datetime(2024, 1, 3, 21, tzinfo=UTC)
        >>> m = Market([a, b], {"X": {a: 100.0, b: 110.0}}, {}, {})
        >>> [round(p, 4) for p in parts(m, "X", a, b, {trading_date(b): 110 / 105 - 1})]
        [0.05, 0.0476]
    """
    first, close = m.closes[ticker].get(start, 0.0), m.closes[ticker].get(end)
    day = intraday.get(trading_date(end))
    if day is None or close is None or first <= 0:
        return None
    return (close + dividends) / first / (1 + day) - 1, day


def run_parts(run: Run, m: Market, intraday: Mapping[str, Sessions]) -> list[Parts | None]:
    """The run's overnight and intraday parts in each period, before costs and bills.

    A period's part is the sum, over the tickers held with a weight other than 0, of the weight
    times the ticker's part. A period is None when a held ticker has no part (:func:`parts`).
    It is also None when a held ticker trades at its futures contract's own prices
    (``m.roll_events``), whose opens come from another series.

    Args:
        run: The run, with the weights held over each period.
        m: Its market, on the run's times.
        intraday: Each ticker's intraday returns (:func:`sessions`).

    Returns:
        One entry for each period of the run.
    """
    ex = paydates.by_bar(m.dividends, m.times)
    out: list[Parts | None] = []
    for (start, end), held in zip(pairwise(m.times), run.held, strict=True):
        night, day = 0.0, 0.0
        for ticker, weight in ((t, w) for t, w in held.items() if w):  # an empty slot is 0
            paid = sum(ex.get(end, {}).get(ticker, {}).values())
            each = (None if ticker in m.roll_events
                    else parts(m, ticker, start, end, intraday.get(ticker, {}), paid))  # fmt: skip
            if each is None:
                out.append(None)
                break
            night, day = night + weight * each[0], day + weight * each[1]
        else:
            out.append((night, day))
    return out


def by_date(m: Market, intraday: Sessions) -> dict[date, Parts]:
    """One ticker's parts on each trading date, from its market alone, such as SPY's.

    Args:
        m: The ticker's own market: one ticker.
        intraday: The ticker's intraday returns (:func:`sessions`).

    Returns:
        The ticker's parts from its close before each date to that date's close, by the
        date. A date with no intraday return is left out.
    """
    (ticker,) = m.closes
    ex = paydates.by_bar(m.dividends, m.times)
    out: dict[date, Parts] = {}
    for start, end in pairwise(m.times):
        paid = sum(ex.get(end, {}).get(ticker, {}).values())
        if (found := parts(m, ticker, start, end, intraday, paid)) is not None:
            out[trading_date(end)] = found
    return out


def spy_parts(registry: Registry, records: Records, at: datetime) -> dict[date, Parts] | None:
    """SPY's parts by trading date, from its daily bars as known at ``at`` (:func:`by_date`).

    Args:
        registry: The registry, with the ticker :data:`SPY`.
        records: Each series' stored lines, SPY's daily bars among them.
        at: When the evaluation is made.

    Returns:
        SPY's parts, or None when the registry has no SPY or the records have fewer than 2
        of its bars.
    """
    from open_familyoffice.evaluation.harness import market  # the harness imports this module

    if SPY not in registry.tickers:
        return None
    source = registry.tickers[SPY].price(DAILY)  # pragma: no mutate, any bars but hourly
    lines, delay = records.get(source, []), BACKFILL.get(source.dataset)
    try:  # by_date walks the market's times only, so the sessions' delay can't change it
        shown = market({SPY: lines}, at, {SPY: delay})
        return by_date(shown, sessions(lines, at, delay))  # pragma: no mutate
    except ValueError:  # too few bars for a market
        return None


def report(run: Run, m: Market, intraday: Mapping[str, Sessions],
           market: dict[date, Parts] | None) -> dict[str, Estimate]:  # fmt: skip
    """The run's overnight and intraday parts, as metrics with no effect on the verdict.

    Args:
        run: The strategy's run, on daily bars.
        m: Its market, on the run's times.
        intraday: Each ticker's intraday returns (:func:`sessions`).
        market: SPY's parts by trading date (:func:`by_date`), or None without SPY.

    Returns:
        Empty for a run that fills at the open, whose periods run from one open to the next,
        or with fewer than 2 periods that split. Else "<part> mean" for each part and
        "overnight periods", the count of periods that split. With SPY on more than 3 of
        those periods, also "<part> alpha, SPY": the intercept of the run's part on SPY's
        same part.
    """
    if m.fill != AT_CLOSE:
        return {}
    found = run_parts(run, m, intraday)  # one entry for each of the market's periods
    pairs = [(end, p) for end, p in zip(m.times[1:], found, strict=True)  # pragma: no mutate
             if p is not None]  # fmt: skip
    if len(pairs) < 2:
        return {}
    out = {f"{name} mean": Estimate(statistics.fmean(p[i] for _, p in pairs))
           for i, name in enumerate(PARTS)}  # fmt: skip
    out["overnight periods"] = Estimate(len(pairs))
    spy = market or {}
    both = [(p, spy[d]) for end, p in pairs if (d := trading_date(end)) in spy]
    if len(both) > 3:
        lags = min(LAGS, len(both) - 1)
        for i, name in enumerate(PARTS):
            fit = regression([p[i] for p, _ in both], [[s[i] for _, s in both]], lags)
            out[f"{name} alpha, SPY"] = fit[0]
    return out


def evaluated(registry: Registry, records: Records, strategy: Strategy, run: Run, m: Market,
              at: datetime) -> dict[str, Estimate]:  # fmt: skip
    """The split of a strategy's run (:func:`report`), for a daily strategy only.

    Args:
        registry: The registry.
        records: Each of the strategy's series' stored lines, SPY's daily bars among them.
        strategy: The strategy.
        run: Its run.
        m: Its market.
        at: When the evaluation is made.

    Returns:
        :func:`report`'s metrics, or empty for a strategy that isn't daily.
    """
    from open_familyoffice.strategies.own import _ticker_delays  # strategies reads this module

    if bar_horizon(strategy.horizon) != DAILY:
        return {}
    delays = _ticker_delays(registry, [strategy])
    # The market came from these records, so each ticker's bars are there.
    intraday = {
        t: sessions(records[registry.tickers[t].price_in(records)], at, delays.get(t))
        for t in strategy.tickers
    }
    return report(run, m, intraday, spy_parts(registry, records, at))
