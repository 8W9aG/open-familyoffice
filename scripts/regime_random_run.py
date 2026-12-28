"""The runs of ``regime_random`` (#2597): each strategy's variants and random gates, saved.

This part reads the local store and runs the harness, so the tests don't reach it. Each
strategy's runs go to ``<cache>/<strategy>.json``, so a stopped run starts where it stopped.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import regime_random as rr
import regime_study as rs
from regime_conditions import Reading, factor_rows, read_at, readings, shared_refits
from regime_study_stats import per_year, sharpe

Transform = Callable[[Mapping[str, float], Any], dict[str, float]]
Pull = Callable[[Any, Any, Path], None]  # fills a strategy's store, given the registry
At = Callable[[list[float | None]], dict[datetime, Any]]  # a sequence's value at each time


def _unbuffered(unit: Any) -> Any:  # pragma: no cover (harness)
    """The strategy with no trading buffer, so that its targets don't read its weights.

    Args:
        unit: The strategy.

    Returns:
        The strategy, unchanged when it has no buffer.
    """
    sizing = {k: v for k, v in unit.rule["sizing"].items() if k != "buffer"}
    return replace(unit, rule={**unit.rule, "sizing": sizing})


def opened(unit: Any) -> Any:
    """B's strategy with its gate open wherever the rule reads a condition (#2888).

    Each condition is at most ``CONDITIONS - 1``, so ``regime <= CONDITIONS`` is true where
    the read has a value. The ``when`` still drops a ticker that has no priced bar, as B's own
    ``when`` does before the ranking. So, with the gate open, these targets are B's targets.

    Args:
        unit: The strategy of variant B (``regime_study._unit``).

    Returns:
        The strategy, with ``regime_states`` set to :data:`regime_random.CONDITIONS`.
    """
    return replace(unit, parameters={**unit.parameters, "regime_states": rr.CONDITIONS})


class Wrapped:  # pragma: no cover (harness)
    """A variant's targets, kept by time, so that each random gate reuses them."""

    def __init__(self, registry: Any, unit: Any, data: Any, settings: Any) -> None:
        """Build the strategy's policy with no buffer.

        Args:
            registry: The registry.
            unit: The strategy.
            data: Its records.
            settings: The harness's settings.
        """
        from open_familyoffice.evaluation.harness import strategy_policy
        from open_familyoffice.sizing.weights import buffer_of
        from open_familyoffice.strategies import targets_for

        bare = _unbuffered(unit)
        self.unit, self.buffer = unit, buffer_of(unit)
        self.policy = strategy_policy(registry, bare, data, targets_for(bare), settings.feed)
        self.kept: dict[datetime, dict[str, float]] = {}

    def targets(self, now: datetime) -> dict[str, float]:
        """The targets at ``now``, before any buffer.

        Args:
            now: The time.

        Returns:
            The targets.
        """
        if now not in self.kept:
            self.kept[now] = self.policy(now, {})
        return self.kept[now]

    def policy_with(self, transform: Transform, values: Mapping[datetime, Any]) -> Any:
        """A policy: the targets changed by ``transform`` with the value at each time.

        Args:
            transform: :func:`regime_random.gated` or :func:`regime_random.scaled`, or one
                that keeps the targets.
            values: The value at each decision time.

        Returns:
            The policy, with the strategy's buffer applied last.
        """
        from open_familyoffice.sizing.weights import apply_buffer
        from open_familyoffice.strategies import checked

        def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
            """The changed targets at ``now``, after the strategy's buffer.

            Args:
                now: The time.
                drifted: The weights drifted to ``now``, which only the buffer reads.

            Returns:
                The targets.
            """
            out = transform(self.targets(now), values.get(now))
            if self.buffer is None:
                return out
            return checked(self.unit, apply_buffer(out, drifted, self.buffer, self.unit.leverage))

        return policy


def _factors() -> list[Reading]:  # pragma: no cover (reads the store)
    """The factor rows that the rule reads over time, with the Markov model's probabilities.

    Returns:
        The readings of ``regime_conditions.readings``. A row's probabilities are None
        before the first fit.
    """
    from open_familyoffice.data.markets.fetchers import BACKFILL
    from open_familyoffice.evaluation import conditions
    from open_familyoffice.store import vintages
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store

    store = Store(Path(CACHE) / "shared")
    lines = [store.records(s) for s in conditions.FACTORS]
    released = [vintages.released(ls, BACKFILL.get(s.dataset), False,
                                  s.dataset in vintages.ESTIMATED)
                for ls, s in zip(lines, conditions.FACTORS, strict=True)]  # fmt: skip
    known, rows = factor_rows(lines, released)
    markov = rs.MODEL == "markov"
    return readings(known, rows, lambda kept: conditions.probabilities(kept, markov))


def _values(starts: Sequence[datetime], sets: Sequence[Reading],
            ) -> tuple[rr.Values, rr.Values]:  # fmt: skip
    """The condition and ``calm`` at each decision time, from the last row the rule reads then.

    Args:
        starts: The decision times.
        sets: The readings of :func:`_factors`.

    Returns:
        The conditions and the ``calm`` values, None where no row with probabilities is
        visible.
    """
    labels: rr.Values = []
    calm: rr.Values = []
    for now in starts:
        p = read_at(sets, now.timestamp())
        labels.append(None if p is None else float(np.argmax(p)))
        calm.append(None if p is None else float(p[0]))
    return labels, calm


def _simulate(m: Any, policy: Any, unit: Any, settings: Any) -> Any:  # pragma: no cover
    """One run of the harness's ``simulate``, with the study's settings.

    Args:
        m: The market.
        policy: The policy.
        unit: The strategy, for its horizon.
        settings: The harness's settings.

    Returns:
        The run.
    """
    from open_familyoffice.evaluation.harness import simulate

    return simulate(m, policy, settings.venue, settings.capital, unit.horizon,
                    maker=settings.maker)  # fmt: skip


def _variant(registry: Any, unit: Any, root: Path, now: datetime, settings: Any,
             pull: Pull | None = None,
             ) -> tuple[Any, Any, Any]:  # pragma: no cover (harness)  # fmt: skip
    """Pull a variant's series, and run it as its rule says.

    Args:
        registry: The registry, with the variant in it.
        unit: The variant.
        root: The backtests' local store.
        now: The time of the run.
        settings: The harness's settings.
        pull: Fills the variant's store, or None to pull each series from its provider.

    Returns:
        Its market, its records and its run.
    """
    import backtest

    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.evaluation.harness import strategy_market, strategy_policy
    from open_familyoffice.storage import bad_prints
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import records, targets_for

    if pull is None:
        backtest.pull_strategy(registry, unit, root, FETCHERS, now)
    else:
        pull(registry, unit, root)
    data = records(registry, Store(root / unit.id), [unit])
    firsts = {t: registry.tickers[t].price_in(data) for t in unit.tickers}
    data, _ = bad_prints.cleaned(data, firsts)
    m = strategy_market(registry, data, unit, now, settings)
    pol = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    return m, data, _simulate(m, pol, unit, settings)


def _setup(base_id: str) -> tuple[Any, Any, float, datetime, Any]:  # pragma: no cover
    """The registry, the strategy, its tightest margin, the time and the harness's settings.

    Args:
        base_id: The strategy's id.

    Returns:
        The five, as the regime study's runs have them (``regime_study.run_all``).
    """
    from open_familyoffice import units
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.evaluation.harness import Settings
    from open_familyoffice.sizing import rules

    registry = units.load()
    base = registry.strategies[base_id]
    margin = rules.margin_limit(registry.tickers[t].market for t in base.tickers)
    return registry, base, margin, datetime.now(UTC), Settings(VENUES["ibkr-us-stocks"], "uk")


def _variants(base_id: str, root: Path, letters: Sequence[str] = rr.LETTERS,
              pull: Pull | None = None,
              ) -> dict[str, Any]:  # pragma: no cover (harness)  # fmt: skip
    """Run each variant as its rule says, and wrap the variants that the random gates use.

    Args:
        base_id: The strategy's id.
        root: The backtests' local store.
        letters: The variants to run.
        pull: Fills each variant's store, or None to pull from the providers.

    Returns:
        The strategy's ``margin`` and ``settings``, and each variant's ``markets``, ``runs``
        and, for A and D, ``wrapped`` targets.
    """
    registry, base, margin, now, settings = _setup(base_id)
    out: dict[str, Any] = {"margin": margin, "settings": settings, "markets": {}, "runs": {},
                           "wrapped": {}}  # fmt: skip
    for letter, rule in rs.variants(base.rule, margin).items():
        if letter not in letters:
            continue
        unit = rs._unit(base, letter, rule, margin)
        registry.strategies[unit.id] = unit  # only this variant joins the registry
        try:
            m, data, run = _variant(registry, unit, root, now, settings, pull)
            out["markets"][letter], out["runs"][letter] = m, run
            if letter in rr.TESTED.values():
                wrap = opened(unit) if letter == "B" else unit
                out["wrapped"][letter] = Wrapped(registry, wrap, data, settings)
        finally:
            del registry.strategies[unit.id]
        print(f"{base_id}: {letter} ran", flush=True)
    return out


def _sequence(letter: str, starts: Sequence[datetime], values: tuple[rr.Values, rr.Values],
              ) -> tuple[rr.Values, Transform, At]:  # fmt: skip
    """A regime variant's sequence, its transform, and the map from a sequence to its values.

    Args:
        letter: B, C or E.
        starts: The wrapped variant's decision times.
        values: The conditions and the ``calm`` values at those times (:func:`_values`).

    Returns:
        The real sequence, :func:`regime_random.gated` or :func:`regime_random.scaled`, and a
        function that gives the transform's value at each time from a sequence.
    """
    if letter == "B":
        flags = lambda seq: dict(zip(starts, rr.gate(seq), strict=True))  # noqa: E731
        return values[0], rr.gated, flags
    return values[1], rr.scaled, lambda seq: dict(zip(starts, seq, strict=True))


def _returns(run: Any, times: Sequence[str]) -> list[float]:
    """A run's returns at the given times.

    Args:
        run: The run.
        times: The times, each one in the run.

    Returns:
        The returns.
    """
    return rr.at_times(list(run.returns), list(run.times), times)


def _test(letter: str, got: Mapping[str, Any], values: Mapping[str, Any], shared: list[str],
          bills: list[float], draws: int) -> dict[str, Any]:  # pragma: no cover  # fmt: skip
    """One regime variant: the check of its wrapper, and its matched random gates.

    Args:
        letter: B, C or E.
        got: The strategy's runs (:func:`_variants`).
        values: Each wrapped variant's decision times (``starts``) and values.
        shared: The periods that every variant has.
        bills: The bill rate in each of them.
        draws: The random gates.

    Returns:
        The largest difference of the wrapper from the variant, the random gates' Sharpe
        ratios, and the real and the mean random exposure.
    """
    inner = rr.TESTED[letter]
    w, m, settings = got["wrapped"][inner], got["markets"][inner], got["settings"]
    starts = values["starts"][inner]
    seq, transform, at = _sequence(letter, starts, values[inner])
    _simulate(m, w.policy_with(lambda t, _v: dict(t), {}), w.unit, settings)  # keeps targets
    mine = _simulate(m, w.policy_with(transform, at(seq)), w.unit, settings)
    theirs = got["runs"][letter]
    both = sorted(set(mine.times) & set(theirs.times) & set(shared))
    check = max((abs(a - b) for a, b in zip(_returns(mine, both), _returns(theirs, both),
                                            strict=True)), default=float("nan"))  # fmt: skip
    targets = [w.kept.get(t) for t in starts]
    if letter == "B":
        exposure = lambda vals: rr.in_market(targets, rr.gate(vals))  # noqa: E731
    else:
        exposure = lambda vals: rr.mean_scale(targets, vals)  # noqa: E731
    least = round(per_year([t.isoformat() for t in starts]))
    sharpes, shares, rate = [], [], per_year(shared)
    for k in rr.matched(seq, exposure, least, draws):
        moved = rr.shifted(seq, k)
        run = _simulate(m, w.policy_with(transform, at(moved)), w.unit, settings)
        sharpes.append(sharpe(_returns(run, shared), bills, rate))
        shares.append(exposure(moved))
    return {"check": check, "random": sharpes,
            "exposure": {"real": exposure(list(seq)),
                         "random": float(np.mean(shares)) if shares else None}}  # fmt: skip


def run_one(base_id: str, root: Path, sets: Sequence[Reading], draws: int = rr.DRAWS,
            pull: Pull | None = None) -> dict[str, Any]:  # pragma: no cover  # fmt: skip
    """One strategy's variants, its random gates and the checks of the wrappers.

    Args:
        base_id: The strategy's id.
        root: The backtests' local store.
        sets: The factor rows that the rule reads over time (:func:`_factors`).
        draws: The random gates for each variant.
        pull: Fills each variant's store, or None to pull from the providers.

    Returns:
        What :func:`regime_random.strategy_row` reads.
    """
    got = _variants(base_id, root, pull=pull)
    runs, markets = got["runs"], got["markets"]
    shared = sorted(set.intersection(*(set(r.times) for r in runs.values())))
    bills = rr.at_times(list(runs["A"].bills), list(runs["A"].times), shared)
    starts = {k: list(markets[k].times[:-1]) for k in rr.TESTED.values()}
    values: dict[str, Any] = {k: _values(starts[k], sets) for k in starts}
    values["starts"] = starts
    returns = {k: _returns(r, shared) for k, r in runs.items()}
    out: dict[str, Any] = {"times": shared, "bills": bills, "returns": returns}
    tests = {k: _test(k, got, values, shared, bills, draws) for k in rr.TESTED}
    for name in ("check", "random", "exposure"):
        out["checks" if name == "check" else name] = {k: t[name] for k, t in tests.items()}
    ends = [t.isoformat() for t in markets["A"].times[1:]]  # each period, by its end
    label = dict(zip(ends, values["A"][0], strict=True))  # the condition at its start
    calm = dict(zip(ends, values["A"][1], strict=True))
    out["labels"] = [None if label[t] is None else int(label[t]) for t in shared]
    held = {k: rr.at_times(list(runs[k].held), list(runs[k].times), shared) for k in "AD"}
    most = min(rs.MOST_LEVERAGE, got["margin"])
    found = rr.forecasts(held["A"], held["D"], rs.TARGET, most)
    pairs = [(calm[t], f) for t, f in zip(shared, found, strict=True)
             if f is not None and calm[t] is not None]  # fmt: skip
    out["pairs"] = [[p[0] for p in pairs], [p[1] for p in pairs]]
    return out


def gate_check(
    base_id: str, root: Path, sets: Sequence[Reading]
) -> dict[str, Any]:  # pragma: no cover (harness)
    """How far the wrapped regime gate is from B's own run, period by period.

    Args:
        base_id: The strategy's id.
        root: The backtests' local store.
        sets: The factor rows that the rule reads over time (:func:`_factors`).

    Returns:
        The periods that differ by more than 1e-6, the periods compared, the first and last
        that differ, and the Sharpe ratios of B and of the wrapper on the periods compared.
    """
    inner = rr.TESTED["B"]
    got = _variants(base_id, root, (inner,))
    w, m, theirs = got["wrapped"][inner], got["markets"][inner], got["runs"]["B"]
    starts = list(m.times[:-1])
    seq, transform, at = _sequence("B", starts, _values(starts, sets))
    mine = _simulate(m, w.policy_with(transform, at(seq)), w.unit, got["settings"])
    both = [t for t in theirs.times if t in set(mine.times)]
    a, b = _returns(theirs, both), _returns(mine, both)
    bad = [t for t, x, y in zip(both, a, b, strict=True) if abs(x - y) > 1e-6]
    bills = rr.at_times(list(theirs.bills), list(theirs.times), both)
    rate = per_year(both)
    return {"periods": len(bad), "of": len(both), "first": bad[0] if bad else None,
            "last": bad[-1] if bad else None, "sharpe B": sharpe(a, bills, rate),
            "sharpe wrapped": sharpe(b, bills, rate)}  # fmt: skip


def run_all(
    root: Path,
    cache: Path,
    ids: Sequence[str],
    shard: int = 0,
    shards: int = 1,
    draws: int = rr.DRAWS,
    stored: bool = False,
) -> None:  # pragma: no cover (harness)
    """Run each strategy's variants and random gates, skipping those already saved.

    Args:
        root: The backtests' local store (``pullcache.CACHE``).
        cache: The folder for the saved runs.
        ids: The strategies.
        shard: Which share of the strategies this process runs, from 0.
        shards: How many processes share them.
        draws: The random gates for each variant.
        stored: Whether to read each variant's store as it is, with no pull.
    """
    from labinacan.progress import Progress

    cache.mkdir(parents=True, exist_ok=True)
    jobs = list(ids)[shard::shards]
    pull: Pull | None = (lambda _registry, _unit, _root: None) if stored else None
    progress = Progress(f"regime random gates, shard {shard + 1} of {shards}", len(jobs))
    with shared_refits():
        sets = _factors()
        for base in jobs:
            path = cache / f"{base}.json"
            if not path.exists():
                try:
                    saved = run_one(base, root, sets, draws, pull)
                except (SystemExit, ValueError) as error:  # a strategy with no run is reported
                    saved = {"error": str(error)}
                path.write_text(json.dumps(saved))
            progress.step()
