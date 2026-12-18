"""The stress and liquidity report on a backtest (#219).

LTCM's four-year record would have passed the repo's metrics. Its risk lay where the record
never looked (``docs/literature/when-genius-failed.md``). So beside the metrics with errors,
the harness reports four things with no error and no pass level:

- **Exposure:** gross and net exposure against capital.
- **Size against the market:** each position as a share of the volume known then, and the
  days needed to exit it at :data:`PARTICIPATION`.
- **Crisis windows:** the return, the drawdown and the positions' co-movement in the fixed
  windows of :data:`CRISES`.
- **One factor in disguise:** the share of the variance that one stress series explains.
- **Market conditions:** the run in each condition of some factor series. A mixture and a
  hidden Markov model find the conditions, each fitted on the past only (#328).
"""

from __future__ import annotations

import bisect
import contextlib
import math
import operator
import statistics
from collections.abc import Sequence
from datetime import datetime
from itertools import combinations, pairwise
from typing import TYPE_CHECKING

from open_familyoffice import bootstrap, conditions, exposure_benchmark, futures
from open_familyoffice.data.markets.actions import basis
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.evaluation import WARNING, Check, Estimate
from open_familyoffice.metrics import capital_efficiency, max_drawdown, sortino

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Market, Records, Run, Settings
    from open_familyoffice.units import Source

# The stress windows, fixed before any run: a name, and the first and last days.
CRISES = (
    ("LTCM and Russia", "1998-08-01", "1998-10-31"),
    ("the financial crisis", "2008-09-01", "2009-03-31"),
    ("the Covid crash", "2020-02-01", "2020-04-30"),
)
# The market-condition models: a name, and whether it has memory (a Markov chain).
MODELS = (("mixture", False), ("Markov", True))
PARTICIPATION = 0.10  # the share of a day's volume an exit may take
VOLUME_DAYS = 20  # the bars that the average daily volume spans
YEAR_SECONDS = 365.25 * 86_400  # seconds in a Julian year, for annualising
INVERSE_VOLATILITY = "excess over inverse volatility"  # the metric's name (#332)


def leverage(run: Run) -> dict[str, Estimate]:
    """The run's exposure, time in market, and annualised capital efficiency.

    Time in market is the share of periods with gross exposure above 0 (#1057).
    Capital efficiency is :func:`metrics.capital_efficiency` on returns less any bill
    return, annualised by the run's span.

    Args:
        run: The run, with its held weights, returns and times.

    Returns:
        Largest and mean gross exposure, largest net exposure, time in market, and
        capital efficiency when the run held a position over a positive span.
    """
    gross = [sum(abs(w) for w in held.values()) for held in run.held]
    net = [abs(sum(held.values())) for held in run.held]
    mean_gross = statistics.fmean(gross)
    out = {
        "max gross exposure": Estimate(max(gross)),
        "mean gross exposure": Estimate(mean_gross),
        "max net exposure": Estimate(max(net)),
        "time in market": Estimate(sum(g > 0 for g in gross) / len(gross)),
    }
    span = (
        datetime.fromisoformat(run.times[-1]) - datetime.fromisoformat(run.times[0])
    ).total_seconds()
    if mean_gross > 0 and span > 0:
        # Subtract bill returns so idle cash does not inflate return on locked capital (#1057).
        excess = list(map(operator.sub, run.returns, run.bills)) if run.bills else run.returns
        out["capital efficiency"] = Estimate(
            capital_efficiency(excess, gross) * len(run.returns) * YEAR_SECONDS / span
        )
    return out


def liquidity(run: Run, m: Market, capital: float) -> dict[str, Estimate]:
    """Each position against the volume known when it was held, at its largest.

    A position's size is its weight times the run's wealth, over the price. The average
    daily volume is the mean over the last :data:`VOLUME_DAYS` bars up to that time.

    Args:
        run: The run, with its held weights.
        m: The market it ran on, with its volumes.
        capital: The run's starting capital.

    Returns:
        The largest share of the average volume, and the most days to exit at
        :data:`PARTICIPATION`, when a held ticker has volumes. Then the harness's fills
        against their bars' volume (#383): the largest share, the fills it capped at
        :data:`PARTICIPATION`, and the fills at a bar with no volume, which it couldn't cap.
        Last, the fills that paid no price impact, because their ticker had no volume or too
        few closes before the fill's day (``Run.unimpacted``, #3492).
    """
    fills = {"max fill share of bar volume": Estimate(run.max_fill_share),
             "fills capped by volume": Estimate(float(run.capped)),
             "fills with no volume": Estimate(float(run.unvolumed)),
             "fills with no impact": Estimate(float(run.unimpacted))}  # fmt: skip
    # Sort each ticker's volumes once so each bar uses O(log T) bisect (#998).
    vol_idx = {t: (ts, [vs[x] for x in ts]) for t, vs in m.volumes.items() if (ts := sorted(vs))}
    wealth, shares = capital, []
    for i, held in enumerate(run.held):
        start = m.times[i]
        for ticker, w in held.items():
            if not w or ticker not in vol_idx:
                continue
            ts, vs = vol_idx[ticker]
            pos = bisect.bisect_right(ts, start)
            if not pos:
                continue
            average = statistics.fmean(vs[max(0, pos - VOLUME_DAYS) : pos])
            size = futures.contracts(m, ticker, abs(w) * wealth / m.closes[ticker][start])
            shares.append(size / average if average > 0 else math.inf)
        wealth *= 1 + run.returns[i]
    if not shares:
        return fills
    worst = max(shares)
    return {"max share of daily volume": Estimate(worst),
            "days to exit": Estimate(worst / PARTICIPATION)} | fills  # fmt: skip


def _co_movement(run: Run, m: Market, periods: list[int]) -> float | None:
    """The mean pairwise correlation of the positions' contributions over some periods.

    Args:
        run: The run.
        m: Its market.
        periods: The periods' indices.

    Returns:
        The mean correlation, or None with fewer than 2 tickers held or 3 periods.
    """
    tickers = sorted({t for i in periods for t in run.held[i]})
    if len(tickers) < 2 or len(periods) < 3:
        return None
    flows: dict[str, list[float]] = {t: [] for t in tickers}
    for i in periods:
        start, end = m.times[i], m.times[i + 1]
        for t in tickers:
            # A ticker that isn't held adds nothing. Its prices can have ended, as a delisted
            # stock's do, so they aren't read (#1352). A held one has both (fills.tradable).
            w = run.held[i].get(t)
            flows[t].append(w * (m.closes[t][end] / m.closes[t][start] - 1) if w else 0.0)
    pairs = [statistics.correlation(flows[a], flows[b]) for a, b in combinations(tickers, 2)
             if len(set(flows[a])) > 1 and len(set(flows[b])) > 1]  # fmt: skip
    return statistics.fmean(pairs) if pairs else None


def crises(run: Run, m: Market) -> dict[str, Estimate]:
    """The run in each crisis window it reaches.

    Args:
        run: The run, with its held weights.
        m: Its market.

    Returns:
        Three numbers for each window that has a period ending in it. They are the
        compounded return, the maximum drawdown and, where it can, the positions' mean
        correlation.
    """
    out = {}
    for name, first, last in CRISES:
        periods = [i for i, end in enumerate(run.times) if first <= end[:10] <= last]
        if not periods:
            continue
        returns = [run.returns[i] for i in periods]
        out[f"{name}: return"] = Estimate(math.prod(1 + r for r in returns) - 1)
        out[f"{name}: drawdown"] = Estimate(max_drawdown(returns))
        together = _co_movement(run, m, periods)
        if together is not None:
            out[f"{name}: co-movement"] = Estimate(together)
    return out


def coverage(times: Sequence[str]) -> Check:
    """Which crisis windows a run covers: a warning that doesn't change the verdict (#557).

    A crash-risk premium looks safe in a sample with no crash: Ilmanen's peso problem
    (``docs/literature/expected-returns-ilmanen.md``). :func:`crises` reports only the windows
    a run reaches, so a run that reaches none would otherwise say nothing.

    Args:
        times: The run's period ends, ISO 8601.

    Returns:
        The check, failed when the run covers none of :data:`CRISES`.
    """
    days = [t[:10] for t in times]
    covered = [name for name, first, last in CRISES if any(first <= d <= last for d in days)]
    missed = [name for name, _, _ in CRISES if name not in covered]
    if not covered:
        reason = (f"it covers none of the crisis windows ({', '.join(missed)}), so its Sortino "
                  "ratio, CVaR and drawdown come from a sample with no crisis")  # fmt: skip
    else:
        reason = f"it covers {', '.join(covered)}" + (
            f", but not {', '.join(missed)}" if missed else "")  # fmt: skip
    return Check("crisis windows", bool(covered), f"{WARNING} (#557): {reason}")


def factor_share(returns: Sequence[float], changes: Sequence[float]) -> float:
    """The share of the returns' variance that a stress series' changes explain: R².

    Args:
        returns: The strategy's period returns.
        changes: The stress series' changes over the same periods.

    Returns:
        The squared correlation, from 0 to 1, or 0 when either has no spread.

    Raises:
        ValueError: The two differ in length, or there are fewer than 3 periods.
    """
    if len(returns) != len(changes):
        raise ValueError("the stress series' periods differ from the strategy's")
    if len(returns) < 3:
        raise ValueError(f"{len(returns)} period(s): a factor share needs at least 3")
    if len(set(returns)) < 2 or len(set(changes)) < 2:
        return 0.0
    return statistics.correlation(returns, changes) ** 2


def _level_at(times: Sequence[datetime], levels: dict[datetime, float], t: datetime) -> float:
    """A stress series' last level known by ``t``.

    Args:
        times: The series' sorted timestamps.
        levels: The series' level at each of its own times.
        t: The time.

    Returns:
        The level.

    Raises:
        ValueError: The series has no level by then.
    """
    pos = bisect.bisect_right(times, t)
    if not pos:
        raise ValueError(f"the stress series has no level by {t.isoformat()}")
    return levels[times[pos - 1]]


def factor_changes(levels: dict[datetime, float], times: Sequence[datetime]) -> list[float]:
    """A stress series' change over each period, from its last level known at each end.

    A series with no level by the run's first time stops it with a ValueError.

    Args:
        levels: The series' level at each of its own times.
        times: The run's times, from the first start to the last end.

    Returns:
        One change per period: the level known at its end less the level known at its start.
    """
    keys = sorted(levels)
    return [_level_at(keys, levels, end) - _level_at(keys, levels, start)
            for start, end in pairwise(times)]  # fmt: skip


def _levels(records: Records, source: Source, at: datetime) -> dict[datetime, float]:
    """A series' levels as known at ``at``, read through its dataset's back-fill delay.

    Args:
        records: Each series' stored lines.
        source: The series.
        at: When the evaluation is made.

    Returns:
        Each time's level: the line's "value", or else its "Close". Times with neither are
        left out.
    """
    bars = basis(records[source], at, BACKFILL.get(source.dataset))
    levels = {datetime.fromisoformat(b.time): b.values.get("value", b.values.get("Close"))
              for b in bars}  # fmt: skip
    return {t: v for t, v in levels.items() if v is not None}


def factor_rows(series: Sequence[dict[datetime, float]],
                times: Sequence[datetime]) -> list[list[float] | None]:  # fmt: skip
    """Each period's factors: every series' last level known at the period's end.

    Args:
        series: The factor series, each a level at each of its own times.
        times: The run's times, from the first start to the last end.

    Returns:
        One row per period, or None for a period that ends before a series' first level.
    """
    indexed = [(sorted(levels), levels) for levels in series]
    rows: list[list[float] | None] = []
    for end in times[1:]:
        try:
            rows.append([_level_at(keys, levels, end) for keys, levels in indexed])
        except ValueError:
            rows.append(None)
    return rows


def by_condition(returns: Sequence[float], labels: Sequence[int | None], name: str,
                 k: int) -> dict[str, Estimate]:  # fmt: skip
    """The returns in each market condition: share, mean, Sortino ratio and drawdown.

    The drawdown is of the condition's returns joined in time order, as if the strategy
    were held only in that condition.

    Args:
        returns: The run's period returns.
        labels: Each period's condition, or None where it has none.
        name: The model's name, for the keys.
        k: The number of conditions, numbered from 1 (the calmest) in the keys.

    Returns:
        Up to four metrics for each condition with a period. The mean has its standard
        error with 2 or more periods. The Sortino ratio is left out where it has no value.
    """
    out = {}
    labelled = sum(label is not None for label in labels)
    for j in range(k):
        rs = [r for r, label in zip(returns, labels, strict=True) if label == j]
        if not rs:
            continue
        key = f"{name} condition {j + 1} of {k}"
        out[f"{key}: share"] = Estimate(len(rs) / labelled)
        se = statistics.stdev(rs) / math.sqrt(len(rs)) if len(rs) > 1 else None
        out[f"{key}: mean return"] = Estimate(statistics.fmean(rs), se)
        out[f"{key}: drawdown"] = Estimate(max_drawdown(rs))
        with contextlib.suppress(ValueError):  # fewer than 2 returns, or none below 0
            out[f"{key}: Sortino"] = sortino(rs)
    return out


def condition_labels(times: Sequence[datetime], records: Records, at: datetime,
                     sources: Sequence[Source]) -> dict[str, list[int | None]]:  # fmt: skip
    """Each period's market condition, under each model in :data:`MODELS` (#328).

    The periods before every factor series has a level have no condition. The models are
    fitted on the rest, on an expanding window (:func:`conditions.labels`).

    Args:
        times: The periods' times.
        records: Each series' stored lines, the factors' among them.
        at: When the evaluation is made.
        sources: The factor series.

    Returns:
        Each model's labels by its name, one for each period between ``times``. A label
        is a condition from 0 (the calmest) to ``conditions.STATES`` − 1, or None where the
        period has none.
    """
    series = [_levels(records, source, at) for source in sources]
    rows = factor_rows(series, times)
    known = [i for i, row in enumerate(rows) if row is not None]
    xs = [row for row in rows if row is not None]
    out: dict[str, list[int | None]] = {}
    for name, memory in MODELS:
        labels: list[int | None] = [None] * len(rows)
        found = conditions.labels(xs, memory)  # one label per known period
        for i, j in zip(known, found, strict=True):  # pragma: no mutate, equivalent: equal sizes
            labels[i] = j
        out[name] = labels
    return out


def market_conditions(run: Run, m: Market, records: Records, at: datetime,
                      sources: Sequence[Source]) -> dict[str, Estimate]:  # fmt: skip
    """The run in each market condition of each model in :data:`MODELS` (#328).

    Args:
        run: The run.
        m: Its market.
        records: Each series' stored lines, the factors' among them.
        at: When the evaluation is made.
        sources: The factor series.

    Returns:
        :func:`by_condition`'s metrics for each model, on :func:`condition_labels`. Empty
        with too few periods for a fit.
    """
    out: dict[str, Estimate] = {}
    for name, labels in condition_labels(m.times, records, at, sources).items():
        out |= by_condition(run.returns, labels, name, conditions.STATES)
    return out


def report(run: Run, m: Market, records: Records, at: datetime,
           settings: Settings, benchmark: Run | None = None) -> dict[str, Estimate]:  # fmt: skip
    """The stress and liquidity report on the run (#219), as metrics with no error.

    Args:
        run: The strategy's run.
        m: Its market.
        records: Each series' stored lines, the stress series' among them.
        at: When the evaluation is made.
        settings: The capital, the stress series and the factor series.
        benchmark: Optional primary benchmark run for paired in-market figures (#1535).

    Returns:
        Exposure, size against volume, capacity (#1382), the crisis windows and, with a stress
        series, the share of the variance it explains. With factor series, the run in each
        market condition. The exposure-matched null and in-market figures (#1535). The excess
        over exposure-matched buy and hold (#837) and over the inverse-volatility benchmark
        (#332) are after tax, so the judge phase adds them from :func:`excess_runs` (#3196).
    """
    from open_familyoffice.fees import capacity  # a cycle: impact reads VOLUME_DAYS (#1382)

    out = {**leverage(run), **liquidity(run, m, settings.capital),
           **capacity.report(run, m, settings.capital), **crises(run, m)}  # fmt: skip
    if settings.factor is not None:
        known = _levels(records, settings.factor, at)
        out["stress factor share"] = Estimate(
            factor_share(run.returns, factor_changes(known, m.times))
        )
    if settings.conditions:
        out |= market_conditions(run, m, records, at, settings.conditions)
    return (
        out
        | exposure_benchmark.report(
            run,
            m,
            settings,
            benchmark=benchmark,
            excess=False,  # pragma: no mutate, equivalent: None is falsy too
        )
        | _alternative_paths(run, settings.seed)
    )


def _alternative_paths(run: Run, seed: int) -> dict[str, Estimate]:
    """Alternative-path drawdown and ruin metrics, reported without changing the verdict (#445).

    Args:
        run: The strategy's or the portfolio's run.
        seed: The evaluation's random seed.

    Returns:
        Median drawdown, 5% worst drawdown, below-start share, and ruin share, or empty
        when the run has fewer than 2 returns.
    """
    if len(run.returns) < 2:
        return {}
    alt = bootstrap.alternative_paths(run.returns, seed=seed)
    return {
        "paths: median drawdown": Estimate(alt.median_drawdown),
        "paths: 5% worst drawdown": Estimate(alt.worst_drawdown),
        "paths: below start": Estimate(alt.below_start),
        f"paths: ruin ({alt.ruin_level:.0%})": Estimate(alt.ruin),
    }


def inverse_volatility_run(m: Market, settings: Settings) -> Run | None:
    """The inverse-volatility benchmark's run on a market (#332), with no tax yet (#3196).

    Args:
        m: The strategy's or the portfolio's market.
        settings: The cost model, the capital and σ's window.

    Returns:
        The run, for 2 or more tickers. None for one.
    """
    from open_familyoffice.benchmarks import inverse_volatility
    from open_familyoffice.harness import simulate  # a cycle

    tickers = sorted(m.closes)
    if len(tickers) < 2:
        return None
    policy = inverse_volatility(tickers, m, settings.vol_window)
    return simulate(m, policy, settings.venue, settings.capital)


def excess_runs(run: Run, m: Market, settings: Settings,
                horizon: str | None = None) -> dict[str, Run]:  # fmt: skip
    """The benchmark runs that :func:`report` reads an excess after tax over (#3196).

    The simulate phase keeps them, and the judge phase computes each excess, because tax is
    judging. :func:`report` leaves out exactly these metrics.

    Args:
        run: The strategy's or the portfolio's run.
        m: Its market.
        settings: The cost model, the capital and σ's window.
        horizon: The run's rebalance cadence, for the exposure-matched benchmark.

    Returns:
        Each run, by its metric's name: the inverse-volatility and the exposure-matched
        benchmarks', when they apply.
    """
    runs = {
        INVERSE_VOLATILITY: inverse_volatility_run(m, settings),
        exposure_benchmark.METRIC: exposure_benchmark.matched_run(run, m, settings, horizon),
    }
    return {name: found for name, found in runs.items() if found is not None}
