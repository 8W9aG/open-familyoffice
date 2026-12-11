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
from regime_conditions import factor_rows
from regime_study_stats import per_year, sharpe

Transform = Callable[[Mapping[str, float], Any], dict[str, float]]


def _unbuffered(unit: Any) -> Any:  # pragma: no cover (harness)
    """The strategy with no trading buffer, so that its targets don't read its weights.

    Args:
        unit: The strategy.

    Returns:
        The strategy, unchanged when it has no buffer.
    """
    sizing = {k: v for k, v in unit.rule["sizing"].items() if k != "buffer"}
    return replace(unit, rule={**unit.rule, "sizing": sizing})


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
        from open_familyoffice.harness import strategy_policy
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
            out = transform(self.targets(now), values.get(now))
            if self.buffer is None:
                return out
            return checked(self.unit, apply_buffer(out, drifted, self.buffer, self.unit.leverage))

        return policy


def _factors() -> tuple[np.ndarray, list[Any]]:  # pragma: no cover (reads the store)
    """When each factor row became visible, and the Markov model's probabilities on it.

    Returns:
        The times, in seconds since 1970, rising, and the probabilities, None before the
        first fit.
    """
    from open_familyoffice import conditions, vintages
    from open_familyoffice.fetchers import BACKFILL
    from open_familyoffice.pullcache import CACHE
    from open_familyoffice.store import Store

    store = Store(Path(CACHE) / "shared")
    lines = [store.records(s) for s in conditions.FACTORS]
    released = [vintages.released(ls, BACKFILL.get(s.dataset), False,
                                  s.dataset in vintages.ESTIMATED)
                for ls, s in zip(lines, conditions.FACTORS, strict=True)]  # fmt: skip
    known, rows = factor_rows(lines, released)
    probs = conditions.probabilities(rows, rs.MODEL == "markov")
    return np.maximum.accumulate(np.asarray(known, dtype=float)), probs


def _values(starts: Sequence[datetime], known: np.ndarray, probs: Sequence[Any],
            ) -> tuple[rr.Values, rr.Values]:  # pragma: no cover (harness)  # fmt: skip
    """The condition and ``calm`` at each decision time, from the last row visible then.

    Args:
        starts: The decision times.
        known: When each row became visible.
        probs: Each row's probabilities.

    Returns:
        The conditions and the ``calm`` values, None where no row with probabilities is
        visible.
    """
    labels: rr.Values = []
    calm: rr.Values = []
    for now in starts:
        i = int(np.searchsorted(known, now.timestamp(), side="right")) - 1
        p = probs[i] if i >= 0 else None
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
    from open_familyoffice.harness import simulate

    return simulate(m, policy, settings.venue, settings.capital, unit.horizon,
                    maker=settings.maker)  # fmt: skip


def _variant(registry: Any, unit: Any, root: Path, now: datetime,
             settings: Any) -> tuple[Any, Any, Any]:  # pragma: no cover (harness)  # fmt: skip
    """Pull a variant's series, and run it as its rule says.

    Args:
        registry: The registry, with the variant in it.
        unit: The variant.
        root: The backtests' local store.
        now: The time of the run.
        settings: The harness's settings.

    Returns:
        Its market, its records and its run.
    """
    import backtest

    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.harness import strategy_market, strategy_policy
    from open_familyoffice.storage import bad_prints
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import records, targets_for

    backtest.pull_strategy(registry, unit, root, FETCHERS, now)
    data = records(registry, Store(root / unit.id), [unit])
    firsts = {t: registry.tickers[t].price_in(data) for t in unit.tickers}
    data, _ = bad_prints.cleaned(data, firsts)
    m = strategy_market(registry, data, unit, now, settings)
    pol = strategy_policy(registry, unit, data, targets_for(unit), settings.feed)
    return m, data, _simulate(m, pol, unit, settings)


def run_one(base_id: str, root: Path, known: np.ndarray, probs: Sequence[Any],
            draws: int = rr.DRAWS) -> dict[str, Any]:  # pragma: no cover (harness)  # fmt: skip
    """One strategy's variants, its random gates and the checks of the wrappers.

    Args:
        base_id: The strategy's id.
        root: The backtests' local store.
        known: When each factor row became visible (:func:`_factors`).
        probs: The rows' probabilities.
        draws: The random gates for each variant.

    Returns:
        What :func:`regime_random.strategy_row` reads.
    """
    from open_familyoffice import units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings
    from open_familyoffice.sizing import rules

    registry = units.load()
    base = registry.strategies[base_id]
    margin = rules.margin_limit(registry.tickers[t].market for t in base.tickers)
    now = datetime.now(UTC)
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")  # as regime_study.run_all
    markets, runs, wrapped = {}, {}, {}
    for letter, rule in rs.variants(base.rule, margin).items():
        if letter not in rr.LETTERS:
            continue
        unit = rs._unit(base, letter, rule, margin)
        registry.strategies[unit.id] = unit
        try:
            markets[letter], data, runs[letter] = _variant(registry, unit, root, now, settings)
            if letter in rr.TESTED.values():
                wrapped[letter] = Wrapped(registry, unit, data, settings)
        finally:
            del registry.strategies[unit.id]
        print(f"{base_id}: {letter} ran", flush=True)
    shared = sorted(set.intersection(*(set(r.times) for r in runs.values())))
    index = {k: {t: i for i, t in enumerate(r.times)} for k, r in runs.items()}
    bills = [runs["A"].bills[index["A"][t]] for t in shared]
    rate = per_year(shared)
    starts = {k: list(markets[k].times[:-1]) for k in rr.TESTED.values()}
    values = {k: _values(starts[k], known, probs) for k in starts}
    out: dict[str, Any] = {"times": shared, "bills": bills, "random": {}, "checks": {},
                           "exposure": {},
                           "returns": {k: [r.returns[index[k][t]] for t in shared]
                                       for k, r in runs.items()}}  # fmt: skip
    for letter, inner in rr.TESTED.items():
        w, m = wrapped[inner], markets[inner]
        seq = values[inner][0] if letter == "B" else values[inner][1]
        transform: Transform = rr.gated if letter == "B" else rr.scaled
        rule_value = (lambda v: v is not None and v <= rr.STATES) if letter == "B" else None
        real = {t: (rule_value(v) if rule_value else v) for t, v in zip(starts[inner], seq,
                                                                         strict=True)}  # fmt: skip
        _simulate(m, w.policy_with(lambda t, _v: dict(t), {}), w.unit, settings)  # fills the targets
        mine = _simulate(m, w.policy_with(transform, real), w.unit, settings)
        theirs = runs[letter]
        both = sorted(set(mine.times) & set(theirs.times) & set(shared))
        mi, ti = {t: i for i, t in enumerate(mine.times)}, index[letter]
        out["checks"][letter] = max((abs(mine.returns[mi[t]] - theirs.returns[ti[t]])
                                     for t in both), default=float("nan"))  # fmt: skip
        targets = [w.kept.get(t) for t in starts[inner]]
        if letter == "B":
            exposure = lambda vals, targets=targets: rr.in_market(targets, rr.gate(vals))  # noqa: E731
        else:
            exposure = lambda vals, targets=targets: rr.mean_scale(targets, vals)  # noqa: E731
        least = round(per_year([t.isoformat() for t in starts[inner]]))
        shifts = rr.matched(seq, exposure, least, draws)
        sharpes, shares = [], []
        for k in shifts:
            moved = rr.shifted(seq, k)
            vals = {t: (rule_value(v) if rule_value else v)
                    for t, v in zip(starts[inner], moved, strict=True)}  # fmt: skip
            run = _simulate(m, w.policy_with(transform, vals), w.unit, settings)
            ri = {t: i for i, t in enumerate(run.times)}
            sharpes.append(sharpe([run.returns[ri[t]] for t in shared], bills, rate))
            shares.append(exposure(moved))
        out["random"][letter] = sharpes
        out["exposure"][letter] = {"real": exposure(list(seq)),
                                   "random": float(np.mean(shares)) if shares else None}  # fmt: skip
        print(f"{base_id}: {letter} against {len(sharpes)} random gates", flush=True)
    a_start = dict(zip([t.isoformat() for t in markets["A"].times[1:]], values["A"][0],
                       strict=True))  # each period's condition, at its start  # fmt: skip
    out["labels"] = [None if a_start[t] is None else int(a_start[t]) for t in shared]
    a_calm = dict(zip([t.isoformat() for t in markets["A"].times[1:]], values["A"][1],
                      strict=True))  # fmt: skip
    held_a = [runs["A"].held[index["A"][t]] for t in shared]
    held_d = [runs["D"].held[index["D"][t]] for t in shared]
    most = min(rs.MOST_LEVERAGE, margin)
    pairs = [(a_calm[t], f) for t, f in zip(shared, rr.forecasts(held_a, held_d, rs.TARGET,
                                                                  most), strict=True)
             if f is not None and a_calm[t] is not None]  # fmt: skip
    out["pairs"] = [[p[0] for p in pairs], [p[1] for p in pairs]]
    return out


def gate_check(base_id: str, root: Path, known: np.ndarray,
               probs: Sequence[Any]) -> dict[str, Any]:  # pragma: no cover (harness)  # fmt: skip
    """How far the wrapped regime gate is from B's own run, period by period.

    Args:
        base_id: The strategy's id.
        root: The backtests' local store.
        known: When each factor row became visible (:func:`_factors`).
        probs: The rows' probabilities.

    Returns:
        The periods that differ by more than 1e-6, the periods compared, the first and last
        that differ, and the Sharpe ratios of B and of the wrapper on the periods compared.
    """
    from open_familyoffice import units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings
    from open_familyoffice.sizing import rules

    registry = units.load()
    base = registry.strategies[base_id]
    margin = rules.margin_limit(registry.tickers[t].market for t in base.tickers)
    now, settings = datetime.now(UTC), Settings(VENUES["ibkr-us-stocks"], "uk")
    got = {}
    for letter in ("A", "B"):
        unit = rs._unit(base, letter, rs.variants(base.rule, margin)[letter], margin)
        registry.strategies[unit.id] = unit
        try:
            got[letter] = (unit, *_variant(registry, unit, root, now, settings))
        finally:
            del registry.strategies[unit.id]
    unit, m, data, _ = got["A"]
    theirs = got["B"][3]
    w = Wrapped(registry, unit, data, settings)
    starts = list(m.times[:-1])
    labels, _ = _values(starts, known, probs)
    real = {t: v is not None and v <= rr.STATES for t, v in zip(starts, labels, strict=True)}
    mine = _simulate(m, w.policy_with(rr.gated, real), unit, settings)
    mi, ti = ({t: i for i, t in enumerate(r.times)} for r in (mine, theirs))
    both = [t for t in theirs.times if t in mi]
    bad = [t for t in both if abs(mine.returns[mi[t]] - theirs.returns[ti[t]]) > 1e-6]
    bills = [theirs.bills[ti[t]] for t in both]
    rate = per_year(both)
    return {"periods": len(bad), "of": len(both), "first": bad[0] if bad else None,
            "last": bad[-1] if bad else None,
            "sharpe B": sharpe([theirs.returns[ti[t]] for t in both], bills, rate),
            "sharpe wrapped": sharpe([mine.returns[mi[t]] for t in both], bills, rate)}  # fmt: skip


def run_all(root: Path, cache: Path, ids: Sequence[str], shard: int = 0,
            shards: int = 1, draws: int = rr.DRAWS) -> None:  # pragma: no cover (harness)  # fmt: skip
    """Run each strategy's variants and random gates, skipping those already saved.

    Args:
        root: The backtests' local store (``pullcache.CACHE``).
        cache: The folder for the saved runs.
        ids: The strategies.
        shard: Which share of the strategies this process runs, from 0.
        shards: How many processes share them.
        draws: The random gates for each variant.
    """
    from labinacan.progress import Progress

    cache.mkdir(parents=True, exist_ok=True)
    known, probs = _factors()
    jobs = list(ids)[shard::shards]
    progress = Progress(f"regime random gates, shard {shard + 1} of {shards}", len(jobs))
    for base in jobs:
        path = cache / f"{base}.json"
        if not path.exists():
            try:
                saved = run_one(base, root, known, probs, draws)
            except (SystemExit, ValueError) as error:  # a strategy with no run is reported
                saved = {"error": str(error)}
            path.write_text(json.dumps(saved))
        progress.step()
