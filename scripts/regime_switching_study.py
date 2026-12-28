"""Regime-switching portfolios against static mixes and random switches (#3126).

Six regime portfolios are fixed before any run: two pairs of an offensive and a defensive
sleeve, each switched by three conditions. Each regime portfolio holds the offensive sleeve
while its condition doesn't hold, and the defensive sleeve while it holds. A new state is
kept for the hold of its pair (:data:`PAIRS`). Each pair also runs as three static mixes on
the same market. They are equal weights, inverse volatility over :data:`WINDOW` bars, and
fixed weights equal to the regime portfolio's mean weights (the matched mix).

Each regime portfolio is then run again with its own state path shifted in time. There are
:data:`DRAWS` shifts, each of at least a year (:func:`shifted`). A shifted path keeps the
number, the order and the lengths of the spells, and changes only when they fall. Every run
goes through the harness's own ``simulate``, on the market of ``portfolios.portfolio_market``.
So each run pays the same costs.

Each condition also has a blend (#3274), fixed before any blend ran (:data:`BLENDS`). A blend
holds the defensive sleeve with a weight ``b`` in [0, 1] and the offensive one with ``1 − b``.
Each blend is centred on its condition's threshold, so ``b`` is 0.5 where the switch flips. A
blend has no hold. It runs against the same static mixes and its own shifts, as a switch does.

``run`` writes each run's returns to :data:`RUNS`. ``report`` writes
``papers/regime-switching-portfolios/results.jsonl`` from them.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import Settings, simulate  # noqa: E402
from open_familyoffice.portfolios import combined, portfolio_market  # noqa: E402
from open_familyoffice.schedule import finest  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records as strategy_records  # noqa: E402
from open_familyoffice.strategies import targets_for  # noqa: E402
from open_familyoffice.switching.regime import REGIME  # noqa: E402
from open_familyoffice.units import Holding, Portfolio  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "regime-switching-portfolios"
RUNS = CACHE / "regime-switching" / "runs.json"
AT = datetime(2026, 12, 16, tzinfo=UTC)  # the evaluation time, fixed so a rerun is the same
VENUE, TAX = "ibkr-us-stocks", "uk"  # as scripts/backtest_portfolios.py
SEED, DRAWS = 3126, 100  # the random shifts of each regime portfolio, set before the run
WINDOW = 60  # the inverse-volatility mix's trailing bars
# Each pair: its offensive sleeve, its defensive sleeve, and the acts a new state is kept.
# The first acts weekly, so 4 acts is about a month; the second acts monthly (#3126).
PAIRS = {
    "equities-gold": ("volatility-managed-spy", "gold-real-yield-shock-exit", 4),
    "momentum-credit": ("etf-momentum", "hyg-ief-relative-momentum", 1),
}
YEAR_ACTS = {"equities-gold": 52, "momentum-credit": 12}  # a shift's least size, in acts
# Each condition: its datasets, parameters and rule. It holds in stress, and is read on SPY.
CONDITIONS = {
    "vix": ([{"dataset": "fred", "symbol": "VIXCLS"}], {"window": 252, "threshold": 1},
            "zscore(series(fred.VIXCLS), window) > $threshold"),
    "trend": ([], {"window": 200}, "price < mean(price, window)"),
    "markov": ([], {"turbulent": 2}, "regime(markov) >= $turbulent"),
}  # fmt: skip
# Each condition's blend: its datasets, parameters and weight on the defensive sleeve (#3274).
# VIX: 0 at a z-score of 0 or less, 0.5 at 1 and 1 at 2 or more. Trend: 0 at 10% above the
# 200-day mean, 0.5 at it and 1 at 10% below it. Markov: the chance that the market isn't in
# its calmest state, since the grammar gives only that state's chance (#1532).
BLENDS = {
    "vix": ([{"dataset": "fred", "symbol": "VIXCLS"}], {"window": 252, "width": 2},
            "ratio(zscore(series(fred.VIXCLS), window), $width)"),
    "trend": ([], {"window": 200, "top": 1.1, "width": 0.2},
              "ratio(difference($top, ratio(price, mean(price, window))), $width)"),
    "markov": ([], {"one": 1}, "difference($one, calm(markov))"),
}  # fmt: skip
BLEND = " blend"  # a blend's name is its condition's, then this
REGIMES = (*CONDITIONS, *(f"{c}{BLEND}" for c in BLENDS))  # every regime portfolio of a pair
STATIC = ("equal", "inverse volatility", "matched")


def regime_portfolio(pair: str, condition: str) -> Portfolio:
    """One of the twelve regime portfolios, read as the registry reads a portfolio's file.

    Args:
        pair: A key of :data:`PAIRS`.
        condition: One of :data:`REGIMES`: a key of :data:`CONDITIONS` for a switch, or of
            :data:`BLENDS` then :data:`BLEND` for a blend.

    Returns:
        The portfolio, with its tickers set as ``units.load`` sets them.
    """
    offence, defence, hold = PAIRS[pair]
    if condition.endswith(BLEND):
        datasets, parameters, blend = BLENDS[condition.removesuffix(BLEND)]
        reads: dict[str, Any] = {"blend": blend}
    else:
        datasets, parameters, when = CONDITIONS[condition]
        reads = {"when": when, "hold": hold}
    block = {"ticker": "SPY", "datasets": datasets, "parameters": parameters, **reads,
             "then": {defence: 1}, "otherwise": {offence: 1}}  # fmt: skip
    return units._portfolio(Path(f"{pair}-{condition.replace(' ', '-')}.yaml"), {
        "name": f"{pair} {condition}", "description": "The regime study (#3126).",
        "status": "prelive", "weighting": REGIME, "regime": block,
        "strategies": [{"strategy": offence}, {"strategy": defence}],
    })  # fmt: skip


def static_portfolio(pair: str, kind: str, defence_weight: float = 0.5) -> Portfolio:
    """A static mix of a pair's two sleeves.

    Args:
        pair: A key of :data:`PAIRS`.
        kind: One of :data:`STATIC`.
        defence_weight: The defensive sleeve's fixed weight, for the matched mix.

    Returns:
        The portfolio.
    """
    offence, defence, _hold = PAIRS[pair]
    if kind == "matched":
        held = (Holding(offence, 1 - defence_weight), Holding(defence, defence_weight))
        return Portfolio(f"{pair}-{kind}", kind, "D", "prelive", held)
    held = (Holding(offence, None), Holding(defence, None))
    if kind == "equal":
        return Portfolio(f"{pair}-{kind}", kind, "D", "prelive", held, weighting="equal")
    return Portfolio(f"{pair}-{kind}", kind, "D", "prelive", held,
                     weighting="inverse_volatility", window=WINDOW)  # fmt: skip


def shifted(path: list[float], k: int) -> list[float]:
    """The state path rotated by ``k`` acts, so that its last ``k`` states come first.

    Args:
        path: The state at each act, or a blend's weight.
        k: The shift.

    Returns:
        The rotated path.

    Examples:
        >>> shifted([True, False, False, True], 1)
        [True, True, False, False]
    """
    k %= len(path)
    return path[len(path) - k :] + path[: len(path) - k]


def shifts(n: int, least: int, draws: int = DRAWS, seed: int = SEED) -> list[int]:
    """The random shifts, each at least ``least`` acts from no shift at either end.

    Args:
        n: The number of acts.
        least: The smallest shift.
        draws: The number of shifts.
        seed: The seed.

    Returns:
        The shifts.
    """
    rng = random.Random(seed)
    return [rng.randint(least, n - least) for _ in range(draws)]


class World:
    """The registry, the records and each pair's market, read once."""

    def __init__(self, store: Path) -> None:
        """Read the registry and the series of every sleeve and condition.

        Args:
            store: The local store (``scripts/backtest_portfolios.py``'s).
        """
        self.reg = units.load()
        self.settings = Settings(VENUES[VENUE], TAX, seed=0)
        held = [self.reg.strategies[s] for pair in PAIRS.values() for s in pair[:2]]
        signals = [regime_portfolio(p, c).regime.signal for p in PAIRS for c in REGIMES]
        self.records = strategy_records(self.reg, Store(store), held + signals)
        self.targets = {s.id: targets_for(s) for s in held}
        self.markets: dict[str, Any] = {}

    def run(self, p: Portfolio, pair: str) -> dict[str, Any]:
        """Run one portfolio on its pair's market, and keep its returns and its states.

        Args:
            p: The portfolio.
            pair: Its pair.

        Returns:
            The times, the returns, the bills, the mean gross exposure, the turnover and
            the costs, and each act's state for a regime portfolio.
        """
        p = replace(
            p,
            tickers=sorted(
                {t for h in p.holdings for t in self.reg.strategies[h.strategy].tickers}
            ),
        )
        if pair not in self.markets:
            self.markets[pair] = portfolio_market(self.reg, self.records, p, AT, self.settings)
        m, recs, _dropped = self.markets[pair]
        horizon = finest([self.reg.strategies[h.strategy].horizon for h in p.holdings])
        states: dict[datetime, float] = {}
        seen: dict[datetime, dict[str, float]] = {}
        policy = combined(self.reg, p, recs, self.targets, self.settings.feed, seen,
                          states=states, closes=m.closes)  # fmt: skip
        run = simulate(m, policy, self.settings.venue, self.settings.capital, horizon)
        acts = sorted(seen)
        return {"times": list(run.times), "returns": list(run.returns),
                "bills": list(run.bills), "turnover": run.turnover, "costs": sum(run.drags),
                "gross": sum(sum(abs(w) for w in h.values()) for h in run.held) / len(run.held),
                "acts": [t.isoformat() for t in acts],
                "states": [states[t] for t in acts] if states else [],
                "weights": [seen[t] for t in acts]}  # fmt: skip


def run_all(store: Path, draws: int = DRAWS, regimes: Sequence[str] = REGIMES) -> dict[str, Any]:
    """Run the twelve regime portfolios, the static mixes and the random shifts.

    Args:
        store: The local store.
        draws: The random shifts for each regime portfolio.
        regimes: The regime portfolios of each pair to run, some of :data:`REGIMES`.

    Returns:
        Each run by its name: ``<pair> <condition>``, ``<pair> <static mix>``, and
        ``<pair> <condition> shift <i>``. A shift's run also keeps its shift in acts.
    """
    world, out = World(store), {}
    progress = Progress("regime study runs",
                        len(PAIRS) * len(regimes) * (draws + 3) + len(PAIRS) * 4)  # fmt: skip
    for pair in PAIRS:
        for kind in ("equal", "inverse volatility"):
            out[f"{pair} {kind}"] = world.run(static_portfolio(pair, kind), pair)
            progress.step()
        for sleeve, weight in (("offence", 0.0), ("defence", 1.0)):  # each alone, on the market
            out[f"{pair} {sleeve}"] = world.run(static_portfolio(pair, "matched", weight), pair)
            progress.step()
        for condition in regimes:
            p = regime_portfolio(pair, condition)
            real = out[f"{pair} {condition}"] = world.run(p, pair)
            on = sum(real["states"]) / len(real["states"])
            out[f"{pair} {condition} matched"] = world.run(static_portfolio(pair, "matched", on),
                                                           pair)  # fmt: skip
            progress.step(3)
            acts = [datetime.fromisoformat(t) for t in real["acts"]]
            # The real path, forced, must give the real run: the check of the forced runs.
            forced = replace(
                p, regime=replace(p.regime, forced=dict(zip(acts, real["states"], strict=True)))
            )
            check = world.run(forced, pair)
            out[f"{pair} {condition} forced"] = {"returns": check["returns"]}
            for i, k in enumerate(shifts(len(acts), YEAR_ACTS[pair], draws)):
                path = shifted(real["states"], k)
                moved = replace(
                    p, regime=replace(p.regime, forced=dict(zip(acts, path, strict=True)))
                )
                r = world.run(moved, pair)
                out[f"{pair} {condition} shift {i}"] = {"shift": k, "returns": r["returns"],
                                                        "states": r["states"],
                                                        "turnover": r["turnover"],
                                                        "costs": r["costs"]}  # fmt: skip
                progress.step()
    return out


def main() -> None:  # pragma: no cover
    """Run the study, or write its results from the saved runs."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("run", "report"))
    parser.add_argument("--store", type=Path, default=CACHE / "portfolios")
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--only", choices=tuple(CONDITIONS), help="this condition only")
    parser.add_argument("--runs", type=Path, default=RUNS, help="the saved runs")
    parser.add_argument("--results", type=Path, default=PAPER / "results.jsonl")
    args = parser.parse_args()
    # A condition's switch and its blend run together, because the report compares them.
    regimes = (args.only, f"{args.only}{BLEND}") if args.only else REGIMES
    if args.command == "run":
        from regime_conditions import shared_refits

        t0 = time.perf_counter()
        with shared_refits():
            out = run_all(args.store, args.draws, regimes)
        args.runs.parent.mkdir(parents=True, exist_ok=True)
        args.runs.write_text(json.dumps(out), encoding="utf-8")
        print(f"wrote {len(out)} runs to {args.runs} in {time.perf_counter() - t0:.0f} s")
    else:
        import regime_switching_report

        saved = json.loads(args.runs.read_text(encoding="utf-8"))
        regime_switching_report.write(saved, args.results, regimes)


if __name__ == "__main__":
    main()
