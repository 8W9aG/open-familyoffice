"""Each strategy's metrics before its source's date, and its outcomes after it (#4412).

One line a strategy, for the paper ``papers/metrics-after-publication``. The metrics read only
the periods before the split that the strategy's record names, and the outcomes only the
periods after it. The returns are the record's, after costs and tax. Turnover, cost drag and
the holding period aren't in a record for one side of a split. So they come from the cached
simulation of the same run (``phases.simulated``). A strategy without one has None for them.

    uv run python scripts/metric_trial_measures.py --jobs 4

It writes ``results-units.jsonl``. ``scripts/metric_trial_study.py`` then tests the metrics.
"""

from __future__ import annotations

import argparse
import json
import statistics
from bisect import bisect_right
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import units
from open_familyoffice.autocorrelation import annual
from open_familyoffice.backtests import BACKTESTS
from open_familyoffice.evaluation.one_over_n import YEAR
from open_familyoffice.evaluation.out_of_sample import MIN_PERIODS, SECTION, first_after
from open_familyoffice.evaluation.runs import Run
from open_familyoffice.evaluation.source_dates import PUBLICATION
from open_familyoffice.evaluation.stats.metrics import max_drawdown, sortino
from open_familyoffice.phases import simulated
from open_familyoffice.research.markets import markets_of
from open_familyoffice.sizing.passive import researched

PAPER = Path(__file__).resolve().parents[1] / "papers" / "metrics-after-publication"
MEASURES = PAPER / "results-units.jsonl"
DAY = 86_400  # seconds

Trading = dict[str, float | None]  # the three metrics that only a simulation gives
NO_TRADING: Trading = {"holding_days": None, "turnover": None, "cost_drag": None}


def sharpe_over_bills(excess: Sequence[float], per_year: float) -> float | None:
    """The annualised Sharpe ratio of returns over the bills, as a record annualises it.

    Args:
        excess: Each period's return less the bills' return.
        per_year: The periods a year.

    Returns:
        The ratio, or None with under 2 returns or returns that don't vary.
    """
    sd = statistics.pstdev(excess) if len(excess) > 1 else 0.0
    return statistics.fmean(excess) / sd * annual(excess, per_year) if sd else None


def sortino_over_bills(excess: Sequence[float], per_year: float) -> float | None:
    """The annualised Sortino ratio of returns over the bills, with a target of 0.

    Args:
        excess: Each period's return less the bills' return.
        per_year: The periods a year.

    Returns:
        The ratio, or None when no return is below the bills'.
    """
    try:
        ratio = sortino(excess).value
    except ValueError:  # under 2 returns, or none below the target
        return None
    return ratio * annual(excess, per_year)


def spell_days(held: Sequence[Mapping[str, float]], times: Sequence[datetime]) -> float | None:
    """The mean length in days of a ticker's unbroken spell on one side of the market.

    A change of sign ends a spell. A spell that is still open at the last period counts with
    the length that it has by then.

    Args:
        held: The weights held over each period.
        times: Each period's end time, as many as ``held``.

    Returns:
        The mean, or None when nothing was held or there are under 2 periods.
    """
    if len(times) < 2:
        return None
    starts = [times[0] - (times[1] - times[0]), *times[:-1]]  # a period starts as the last ends
    opened: dict[tuple[str, bool], datetime] = {}
    lengths = []
    for i, weights in enumerate(held):
        now = {(t, w > 0) for t, w in weights.items() if w}
        for key in [k for k in opened if k not in now]:
            lengths.append((starts[i] - opened.pop(key)).total_seconds() / DAY)
        for key in now:
            opened.setdefault(key, starts[i])
    lengths += [(times[-1] - start).total_seconds() / DAY for start in opened.values()]
    return statistics.fmean(lengths) if lengths else None


def traded_share(run: Run, capital: float, until: date) -> float:
    """The value of every fill up to a day, each as a share of the wealth as that day began.

    Args:
        run: The simulated run.
        capital: The capital that it started with.
        until: The last day to count.

    Returns:
        The sum of the shares. A fill after a ruin counts as 0.
    """
    days: list[str] = []
    wealths: list[float] = []
    wealth = capital
    for time, r in zip(run.times, run.returns, strict=True):
        if not days or time[:10] != days[-1]:
            days.append(time[:10])
            wealths.append(wealth)
        wealth *= 1 + r
    total = 0.0
    for trade in run.trades:
        if trade.day <= until:
            base = wealths[max(bisect_right(days, trade.day.isoformat()) - 1, 0)]
            total += abs(trade.quantity) * trade.price / base if base > 0 else 0.0
    return total


def trading(run: Run | None, capital: float, cut: int, until: date, years: float) -> Trading:
    """The holding period, turnover and cost drag of a run's periods before the split.

    Args:
        run: The simulated run, or None when none is cached.
        capital: The capital that it started with.
        cut: The count of periods before the split.
        until: The split's day.
        years: The length of those periods, in years.

    Returns:
        ``holding_days``, ``turnover`` a year and ``cost_drag`` a year. Each is None without
        a run.
    """
    if run is None or years <= 0:
        return dict(NO_TRADING)
    times = [datetime.fromisoformat(t) for t in run.times[:cut]]
    return {"holding_days": spell_days(run.held[:cut], times),
            "turnover": traded_share(run, capital, until) / years,
            "cost_drag": sum(run.drags[:cut]) / years}  # fmt: skip


def sides(record: Mapping[str, Any], day: date, run: Run | None,
          capital: float) -> dict[str, Any] | None:  # fmt: skip
    """The metrics before a day and the outcomes after it, for one record.

    Args:
        record: The recorded backtest.
        day: The split's day. A period that ends on it is before the split.
        run: The simulated run of the record, or None.
        capital: The capital that the run started with.

    Returns:
        The two sides, or None when a side has under ``MIN_PERIODS`` periods or no Sharpe
        ratio.
    """
    series = record["series"]
    times = [datetime.fromisoformat(row[0]) for row in series]
    cut = first_after(day, [row[0] for row in series])
    if min(cut, len(series) - cut) < MIN_PERIODS:
        return None
    per_year = len(series) / ((times[-1] - times[0]).days / YEAR)
    returns = [float(row[1]) for row in series]
    excess = [r - float(b) for r, b in zip(returns, record["bills"], strict=True)]
    before, after = (sharpe_over_bills(x, per_year) for x in (excess[:cut], excess[cut:]))
    if before is None or after is None:
        return None
    years = (times[cut - 1] - times[0]).days / YEAR
    exposures = record["exposures"][:cut]
    raw = sharpe_over_bills(returns[:cut], per_year)  # with no bills taken off, as the record
    return {
        "split": day.isoformat(),
        "years_before": years,
        "years_after": (times[-1] - times[cut]).days / YEAR,
        "raw_sharpe": raw,
        "metrics": {
            "sharpe": before,
            "sortino": sortino_over_bills(excess[:cut], per_year),
            "drawdown": max_drawdown(returns[:cut]),
            "time_in_market": sum(e > 0 for e in exposures) / cut,
            **trading(run, capital, cut, day, years),
        },
        "after": {"sharpe": after, "drawdown": max_drawdown(returns[cut:])},
        "gross_sharpe_after": run
        and sharpe_over_bills(
            [e + d for e, d in zip(excess[cut:], run.drags[cut:], strict=True)], per_year
        ),
    }


def simulation(record: Mapping[str, Any], root: Path | None = None) -> tuple[Run | None, float]:
    """The cached run that made a record, with the capital that it started with.

    Args:
        record: The recorded backtest.
        root: The cache's root, or None for the default.

    Returns:
        The run and its capital. The run is None when no bundle is cached for the record's
        time, or when its periods aren't the record's.
    """
    at = datetime.fromisoformat(record["run"])
    cached = simulated.load("strategies", record["strategy"], at, root)
    if cached is None:
        return None, 0.0
    run = cached.simulated.run
    if list(run.times) != [row[0] for row in record["series"]] or len(run.held) != len(run.times):
        return None, 0.0
    return run, float(cached.settings.capital)


def measure(unit: Mapping[str, Any], folder: Path = BACKTESTS) -> dict[str, Any] | None:
    """One strategy's line.

    Args:
        unit: The strategy's ``id``, ``family``, ``market``, ``horizon`` and ``published`` day.
        folder: The recorded backtests.

    Returns:
        The line, or None when the strategy has no record that can be split. ``publication``
        holds the same sides split at the publication day, or None when they can't be.
    """
    path = folder / f"{unit['id']}.json"
    if not path.is_file():
        return None
    record = json.loads(path.read_text())
    found = record.get(SECTION)
    if not found or found["too short"] or "exposures" not in record:
        return None
    run, capital = simulation(record)
    main = sides(record, date.fromisoformat(found["split"]), run, capital)
    if main is None:
        return None
    published = unit["published"]
    if found["at"] == PUBLICATION:
        later: dict[str, Any] | None = dict(main)
    else:
        later = sides(record, date.fromisoformat(published), run, capital) if published else None
    names = ("id", "family", "market", "horizon")
    return {**{k: unit[k] for k in names}, "at": found["at"], "simulated": run is not None,
            **main, "publication": later or None}  # fmt: skip


def catalogue(registry: units.Registry) -> list[dict[str, Any]]:
    """What a line needs from the registry, for each strategy that isn't passive.

    Args:
        registry: The registry.

    Returns:
        Each strategy's id, family root, markets, horizon and its source's publication day.
    """
    return [{"id": s.id, "family": s.family or s.id,
             "market": "+".join(sorted(markets_of(registry, s))), "horizon": s.horizon,
             "published": s.source.published.isoformat() if s.source and s.source.published
             else None} for s in researched(registry)]  # fmt: skip


def main() -> None:
    """Write one line a strategy to ``results-units.jsonl``."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n", 1)[0])
    parser.add_argument("--jobs", type=int, default=4, help="processes to run")
    args = parser.parse_args()
    todo = catalogue(units.load())
    lines, bar = [], Progress("strategies measured", len(todo))
    with ProcessPoolExecutor(args.jobs) as pool:
        for line in pool.map(measure, todo, chunksize=4):
            bar.step()
            if line is not None:
                lines.append(line)
    PAPER.mkdir(parents=True, exist_ok=True)
    MEASURES.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"{len(lines)} strategies, {sum(x['simulated'] for x in lines)} with a simulation")


if __name__ == "__main__":
    main()
