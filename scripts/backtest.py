"""Backtest strategies on a local store, print a summary line, and record derived JSON.

Every strategy PR includes ``backtests/<strategy>.json`` (``tests/test_backtests.py``).
Series pull through a shared local cache (``pullcache.CACHE``, #1093, #1108). When Modal
credentials exist, the cache seeds from the Volume first. Per-strategy stores keep daily and
hourly bars separate (#840). Only derived results are saved, and raw data never enters the
repository.

Usage::

    uv run python scripts/backtest.py <strategy> [more ...] [--family] [--verbose] [--as-of T]

``--as-of record`` reruns each strategy at its record's ``run`` time. So the record of a
strategy that a change doesn't touch stays the same (``backtest_as_of``, #3197). ``--jobs N``
runs the strategies in ``N`` processes, with each family in one of them (``backtest_jobs``, #3198).
``--currency CNY`` converts each price to yuan, prints the table and writes no record (#1547).
"""

from __future__ import annotations

import argparse
import faulthandler
import json
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.backtests import (
    BACKTESTS,
    BENCHMARK,
    BILLS,
    DIGITS,
    KEPT,
    NET,
    ONE_OVER_N,
    SERIES,
    TRADES,
    compact,
    context_fingerprint,
    dumps,
    fingerprint,
    recorded_family,
    with_split,
)
from open_familyoffice.costs.currency import CAPITAL
from open_familyoffice.data.markets.fetchers import PARTIAL
from open_familyoffice.evaluation.evaluation import EXPOSURES
from open_familyoffice.evaluation.factors import kept as factor_fits
from open_familyoffice.families import root as family_root
from open_familyoffice.phases import simulated, simulation_volume
from open_familyoffice.schedule import DAILY
from open_familyoffice.site import result_line
from open_familyoffice.site.labels import summary
from open_familyoffice.site.tearsheet_members import in_market_kept
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import series_key
from open_familyoffice.strategies import bars_of

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest_as_of  # noqa: E402
import backtest_betting  # noqa: E402
import backtest_jobs  # noqa: E402
from backtest_format import (  # noqa: E402
    SPLIT,
    YEAR,
    family_members,
    print_verbose,
    short,
    split,
    split_table,
    summary_line,
    table,
)

__all__ = ["BACKTESTS", "KEPT", "SPLIT", "check_fetchers", "context_fingerprint", "factor_fits",
           "failed_reads", "family_members", "fingerprint", "missing_tickers", "pull_strategy",
           "record", "short", "split", "split_only", "split_report", "split_table", "summary",
           "summary_line", "table"]  # fmt: skip


def failed_reads(
    statuses: Mapping[str, str], sources: Sequence[Any], horizon: str = DAILY
) -> list[str]:
    """The series a strategy's rule reads beyond its prices whose pull failed or is not complete.

    A failed pull leaves the series empty, and the rule then runs as if no event happened. A
    pull that stopped part way leaves its history short (#3846), and a rerun goes on from there.
    Every Form 4 pull once failed this way, on a missing column. So the run must stop.

    Args:
        statuses: Each series' pull status, keyed by :func:`series_key`
            (``pullcache.pull_through``).
        sources: The series the rule reads: its datasets and its filings (``units.Source``).
        horizon: The strategy's horizon, used to match ``@hourly`` keys (#4929).

    Returns:
        The failed series keys, in the order of ``sources``.
    """
    keys = [series_key(s, bars_of(s, horizon)) for s in sources]
    return [k for k in keys if statuses.get(k, "").startswith(("error", PARTIAL))]


def check_fetchers(strategy: str, plan: Mapping[Any, str], fetchers: Mapping[str, Any]) -> None:
    """Fail loudly when a strategy's backtest plan reads a dataset with no fetcher (#1121).

    Args:
        strategy: The strategy's id, for the error message.
        plan: Planned series keyed by ``(source, bars_horizon)``.
        fetchers: Registered fetchers keyed by dataset id.

    Raises:
        SystemExit: One or more datasets in ``plan`` have no fetcher in ``fetchers``.
    """
    from open_familyoffice.tick import missing_fetchers

    missing = missing_fetchers(plan, fetchers)
    if missing:
        raise SystemExit(f"{strategy}: no fetcher for dataset(s): {', '.join(missing)}")


def pull_strategy(registry: Any, unit: Any, root: Path, fetchers: Mapping[str, Any],
                  now: datetime | None = None) -> dict[str, str]:  # fmt: skip
    """Validate fetchers and pull every series ``unit`` reads through the shared cache (#1121).

    Args:
        registry: The loaded registry.
        unit: The strategy (``units.Strategy``).
        root: Local store root containing ``<strategy>`` and ``shared``.
        fetchers: Fetchers keyed by dataset id.
        now: The time at which the pull runs, not a pinned evaluation time (#2834), or None
            for the time when the series' locks are held (#4390).

    Returns:
        Per-series pull statuses from :func:`pullcache.pull_through`.
    """
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.pullcache import pull_through, shared_store
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import bars_of, harness_series, reads

    # A daily-only series, such as page views, is daily for an hourly strategy too (#1334).
    pairs = [(s, bars_of(s, unit.horizon)) for s in reads(registry, unit)]
    plan = {(s, b): b for s, b in pairs} | {
        (s, DAILY): DAILY for s in harness_series(registry, unit)
    }
    check_fetchers(unit.id, plan, fetchers)
    return pull_through(Store(root / unit.id), shared_store(root), fetchers, plan, now,
                        seed=seed_cache)  # fmt: skip


def seed_cache(shared: Any, plan: Any, volume: Any = None) -> None:
    """Seed the shared cache from the Modal Volume when this machine can read it (#1108).

    Args:
        shared: The shared cache's store.
        plan: Each series, with its horizon.
        volume: The Volume, or None to look it up from the credentials.
    """
    from open_familyoffice.store import volume_seed

    if volume is not None:  # a Volume the caller holds, such as a test's
        print(volume_seed.report(volume_seed.seed(volume, shared, plan)), file=sys.stderr)
        return
    if volume_seed.from_env() is None:  # no remote call, so no Modal thread starts here
        print("no Modal credentials: every series comes from its provider", file=sys.stderr)
        return
    print(volume_seed.report(volume_seed.seed_apart(shared, plan)), file=sys.stderr)


def missing_tickers(registry: Any, unit: Any, data: Mapping[Any, Sequence[Any]]) -> list[str]:
    """Tickers of ``unit`` (and its benchmark) whose primary price source has no bars (#1096).

    Args:
        registry: The loaded registry.
        unit: The strategy (``units.Strategy``).
        data: Stored records keyed by source, from :func:`strategies.records`.

    Returns:
        The missing ticker ids, in order without duplicates.
    """
    from open_familyoffice.schedule import bar_horizon
    from open_familyoffice.strategies import benchmark_tickers

    tickers = dict.fromkeys([*unit.tickers, *unit.reads, *benchmark_tickers(registry, unit)])
    bars = bar_horizon(unit.horizon)  # an hourly strategy reads a ticker's hourly source (#1360)
    return [t for t in tickers if not data.get(registry.tickers[t].price(bars))]


def record(
    unit: Any, result: Mapping[str, Any], when: datetime, registry: Any = None
) -> dict[str, Any]:
    """A backtest's record: the strategy's fingerprint, the verdict, the checks and the metrics.

    Args:
        unit: The strategy (``units.Strategy``).
        result: The harness's evaluation, as ``Evaluation.to_dict`` gives it.
        when: The time of the run.
        registry: Optional registry; when given, also stamps :func:`context_fingerprint` (#988).

    Returns:
        The record, for ``backtests/<strategy>.json``. It holds no price or other raw data,
        only results derived from them.
    """
    series = result["series"]
    bills = [float(b) for b in result.get(BILLS, [])]  # the Sharpe ratio is over them (#1348)
    start, end = datetime.fromisoformat(series[0][0]), datetime.fromisoformat(series[-1][0])
    years = (end - start).days / YEAR
    kept: dict[str, Any] = {
        "strategy": unit.id,
        "fingerprint": fingerprint(unit),
        # Kept apart from the fingerprint, so naming a family needs a new backtest here but
        # no new trial on the Volume (backtests.context_fingerprint, #988, #1217).
        **({"family": unit.family} if unit.family is not None else {}),
        **({"context": context_fingerprint(registry, unit)} if registry is not None else {}),
        "run": when.isoformat(),
        "start": series[0][0],
        "end": series[-1][0],
        "periods": len(series),
        "verdict": result["verdict"],
        "checks": result["checks"],
        NET: summary([float(r[1]) for r in series], years, bills),
        BENCHMARK: summary([float(r[2]) for r in series], years, bills),
        **({ONE_OVER_N: found} if (found := split(result)) else {}),
        "metrics": {k: result["metrics"][k]["value"] for k in KEPT if k in result["metrics"]},
        SERIES: compact(series),  # the page's charts are drawn from it (#878)
        **{k: [round(x, DIGITS) for x in v] for k in (BILLS, EXPOSURES) if (v := result.get(k))},
        **({TRADES: trades} if (trades := result.get(TRADES)) else {}),  # the chart's marks (#2757)
        **factor_fits(result["metrics"]),  # the factor fits (#1842)
        **in_market_kept(result["metrics"], result.get("checks", ())),  # in-market figures (#1535)
    }
    return with_split(kept, unit)  # the split at the source's date, when it names one (#1342)


def split_report(strategy: str, folder: Path = BACKTESTS) -> str:
    """Split a strategy's recorded backtest at its source's date, and say what it gives.

    Args:
        strategy: The strategy's id.
        folder: The folder of the records.

    Returns:
        The split's table (:func:`split_table`), or a line that says the strategy names no
        source.
    """
    from open_familyoffice import units

    kept = split_only(units.load().strategies[strategy], folder)
    return split_table(kept) or f"{strategy} names no source: no split"


def split_only(unit: Any, folder: Path = BACKTESTS) -> dict[str, Any]:
    """Give a recorded backtest the split at its source's date, with no new run (#1342).

    The split reads only the record's series and the strategy's ``source``
    (``backtests.with_split``). So a source date added to a strategy needs no new run, and
    no new trial.

    Args:
        unit: The strategy (``units.Strategy``).
        folder: The folder of the records.

    Returns:
        The new record, which is also written to its file.

    Raises:
        SystemExit: The strategy has no record yet.
    """
    path = folder / f"{unit.id}.json"
    if not path.is_file():
        raise SystemExit(f"{unit.id} has no backtest to split: run it in full first")
    kept = with_split(json.loads(path.read_text(encoding="utf-8")), unit)
    path.write_text(dumps(kept))
    return kept


def _keep(
    store: Any, sim: Any, result: Any, registry: Any, settings: Any
) -> None:  # pragma: no cover (network and harness)
    """Keep a run's simulation and its evaluation.

    Args:
        store: The strategy's local store (``store.Store``).
        sim: The simulation, kept so a change to the judging rejudges it (#3196).
        result: The evaluation.
        registry: The registry.
        settings: The run's settings (``harness.Settings``).
    """
    simulated.keep(sim, registry, settings)
    store.evaluate(result)


def run(
    strategy: str,
    root: Path,
    venue: str,
    regime: str,
    *,
    verbose: bool = False,
    registry: Any = None,
    lone: bool = False,
    at: datetime | None = None,
    currency: str | None = None,
) -> tuple[Any, Any, Any]:  # pragma: no cover (network and harness)
    """Pull a strategy's series into its own store, and run the harness on them.

    Args:
        strategy: The strategy's id.
        root: Local folder containing ``<strategy>`` and ``shared``.
        venue: Cost model venue key in ``costs.VENUES``.
        regime: Tax regime code.
        verbose: Print raw pull status dict when True.
        registry: Optional pre-loaded registry to avoid repeated loads.
        lone: Run with no family statistics. The returns are the same, so a family whose
            members all changed can record each member's returns first (#1352).
        at: When the evaluation is made, or None for now. The record keeps it as its
            ``run``, and the rerun on other hardware evaluates at it (#2003).
        currency: Another currency for the capital (``costs.currency``), or None for US
            dollars. A run in another one keeps no simulation and no evaluation (#1547).

    Returns:
        The strategy (``units.Strategy``), its evaluation, and the rows that the harness
        read. The rows are None for a sports-betting or a contract strategy.

    Raises:
        SystemExit: The strategy has neither a rule nor code.
    """
    from open_familyoffice import units
    from open_familyoffice.betting import betting, event_replay
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.evaluation.harness import Settings, evaluated
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import filed, records, targets_for

    registry = registry if registry is not None else units.load()
    unit = registry.strategies[strategy]
    now = at if at is not None else datetime.now(UTC)
    if betting.is_betting(registry, unit):
        return (*backtest_betting.run_betting(registry, unit, root, now), None)
    if event_replay.is_contracts(registry, unit):
        from backtest_contracts import run_contracts

        return (*run_contracts(registry, unit, root, now, lone, regime=regime), None)
    code = targets_for(unit)
    if code is None:
        raise SystemExit(f"{strategy} has no rule, and no code in strategies/")
    store = Store(root / strategy)
    # The pull runs now, whatever ``at`` is, or its bars look known at ``at`` (#2834).
    statuses = pull_strategy(registry, unit, root, FETCHERS)
    if verbose:
        print(statuses)
    if failed := failed_reads(statuses, [*unit.datasets, *filed(registry, unit)], unit.horizon):
        raise SystemExit(f"{strategy}: the pull failed for {', '.join(failed)}; fix or rerun")
    data = records(registry, store, [unit])
    missing = missing_tickers(registry, unit, data)
    if missing:
        raise SystemExit(f"{strategy}: no bars pulled for {', '.join(missing)}; rerun to retry")
    print(f"running the harness on {strategy}", file=sys.stderr, flush=True)  # (#1120)
    # A revision's DSR counts every trial of its family (#1217).
    settings = Settings(VENUES[venue], regime, **({"currency": currency} if currency else {}))
    sim, result = evaluated(registry, data, unit, code, now, settings,
                            family=None if lone else recorded_family(registry, unit))  # fmt: skip
    if not currency:  # a run in another currency is a comparison, not the record (#1547)
        _keep(store, sim, result, registry, settings)
    return unit, result, data


def _returns_first(targets: list[str], root: Path, venue: str, regime: str, registry: Any,
                   as_of: str | None = None) -> None:  # pragma: no cover (harness)  # fmt: skip
    """Record each member's returns, with no family statistics, before the family's run.

    Each member's family statistics read the others' current returns. When a change touches
    every member, none is current, so none could run first (#1352).

    Args:
        targets: The strategies' ids.
        root: The local store's root.
        venue: The cost model's venue.
        regime: The tax regime's code.
        registry: The registry (``units.Registry``).
        as_of: The ``--as-of`` value (``backtest_as_of.at``), or None for now.
    """
    for strategy in targets:
        path = BACKTESTS / f"{strategy}.json"
        at = backtest_as_of.at(as_of, path, datetime.now(UTC))
        unit, result, _ = run(strategy, root, venue, regime, registry=registry, lone=True, at=at)
        write_atomic(path, text := dumps(record(unit, result.to_dict(), at, registry)))  # (#3198)
        simulated.bind("strategies", strategy, at, text)  # the record its cache made (#3196)


def record_all(targets: list[str], options: dict[str, Any],
               registry: Any) -> list[str]:  # pragma: no cover (harness)  # fmt: skip
    """Run and record each strategy in order: one task of ``--jobs`` (``backtest_jobs``).

    Args:
        targets: The strategies' ids. Each family's members are all in one task.
        options: The command line's ``root``, ``venue``, ``regime``, ``verbose``, ``as_of``
            and ``family``.
        registry: The registry (``units.Registry``).

    Returns:
        The summary line of each strategy, or none with ``verbose``, which prints the reports.
    """
    o = options
    if o["family"]:  # record each member's returns first (#1352)
        _returns_first(targets, o["root"], o["venue"], o["regime"], registry, o["as_of"])
    lines = []
    for strategy in targets:
        path = BACKTESTS / f"{strategy}.json"
        at = backtest_as_of.at(o["as_of"], path, datetime.now(UTC))  # (#3197)
        unit, result, _ = run(strategy, o["root"], o["venue"], o["regime"], verbose=o["verbose"],
                              registry=registry, at=at)  # fmt: skip
        done = result.to_dict()
        kept = record(unit, done, at, registry)
        write_atomic(path, text := dumps(kept))  # another worker may read it (#3198)
        simulated.bind("strategies", strategy, at, text)  # the record its cache made (#3196)
        simulation_volume.share_apart("strategies", [(strategy, at)])  # (#3216)
        result_line.refresh_unit("strategies", strategy, kept, BACKTESTS)  # (#4252)
        if o["verbose"]:
            print_verbose(strategy, result, done, kept, path)
        else:
            lines.append(summary_line(kept, path))
    return lines


def main() -> None:  # pragma: no cover  # long-function: its CLI options, then one loop
    """Run one or more backtests, record them in ``backtests/``, and print summaries."""
    faulthandler.enable()  # a crash prints every thread's Python stack (#1771)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("strategies", nargs="+", help="one or more strategy ids")
    parser.add_argument("--store", type=Path, default=None,
                        help="the local folder; pullcache.CACHE by default (#1093)")  # fmt: skip
    parser.add_argument("--fresh", action="store_true", help="empty the shared cache first")
    parser.add_argument("--venue", default="ibkr-us-stocks")
    parser.add_argument("--regime", default="uk")
    parser.add_argument("--split-only", action="store_true",
                        help="split the record at the source date, with no run")  # fmt: skip
    parser.add_argument("--family", action="store_true",
                        help="also rerun every member of the family (#1256)")  # fmt: skip
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="print full checks, tables, and pull statuses")  # fmt: skip
    parser.add_argument("--jobs", type=int, default=1,
                        help="run the strategies in N processes (#3198)")  # fmt: skip
    parser.add_argument("--currency", choices=CAPITAL,
                        help="run in this currency, and write no record (#1547)")  # fmt: skip
    backtest_as_of.add_option(parser)
    args = parser.parse_args()
    if args.split_only:  # a source's date needs no new run (#1342)
        for strategy in args.strategies:
            print(split_report(strategy))
        return
    from open_familyoffice import units
    from open_familyoffice.store.pullcache import CACHE, clear

    root = args.store or CACHE
    if args.fresh:
        clear(root)
    registry = units.load()
    if args.currency:
        for strategy in args.strategies:
            _, found, _ = run(strategy, root, args.venue, args.regime, registry=registry,
                              currency=args.currency)  # fmt: skip
            print(f"{strategy} in {args.currency}\n\n{table((e := found.to_dict())['series'], e)}")
        return
    targets = family_members(registry, args.strategies) if args.family else args.strategies
    BACKTESTS.mkdir(exist_ok=True)
    options = {"root": root, "venue": args.venue, "regime": args.regime, "verbose": args.verbose,
               "as_of": args.as_of, "family": args.family}  # fmt: skip
    tasks = backtest_jobs.groups({s: family_root(registry.strategies[s]) for s in targets}, targets)
    # Record each strategy and print one line by default (or the full report with --verbose).
    errors = []
    for (group, _), lines, error in backtest_jobs.run_tasks(
            [(group, options) for group in tasks], backtest_jobs.backtest_group, args.jobs,
            "strategies backtested", size=lambda task: len(task[0])):  # fmt: skip
        if error is not None:
            errors.append((", ".join(group), error))
        for line in lines or ():
            print(line)
    if (stop := backtest_jobs.failed(errors, "tasks")) is not None:
        raise stop


if __name__ == "__main__":
    main()
