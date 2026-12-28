"""The regime study's variants against exposure-matched random gates (#2597).

The regime study (``scripts/regime_study.py``, #1532) found that no regime variant beats a
volatility target (D). It did not test the timing of a regime gate against a gate that holds
as much at random times. This script does that test for the study's 49 strategies. It also
gives each variant's results in each market condition. And it gives the correlation of
``calm`` with D's volatility forecast.

For each strategy, ``run`` rebuilds the market and the policy as ``harness.evaluate`` does.
Then it simulates the variants A to E with the study's settings, and keeps each period's
weights. It does not repeat the full evaluation, whose results the study recorded.

The regime value at each decision time comes from the Markov model on the factor rows that
were visible at that time (``regime_conditions``). A random gate is that sequence shifted in
time by at least a year (:func:`shifted`). It keeps the share of time on and the length of
each spell. A shift counts only when its exposure is within :data:`MATCH` of the real one.
For B, the exposure is the time in market. For C and E, it is the mean scale. Each random
gate runs through the harness's own ``simulate``, so it pays the same costs. B's random gates
gate the targets of B with its gate open. C's scale A's targets, and E's scale D's targets.
The same wrapper with the real sequence must give the real variant's returns. ``report``
gives the largest difference for each strategy.

``report`` writes ``papers/regime-gates-random/results.jsonl`` from the saved runs.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from regime_study_stats import drawdown, interval, paired_p, per_year, sharpe  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "docs" / "analyses" / "regimes-for-strategies.jsonl"  # the study's 49 rows
RESULTS = ROOT / "papers" / "regime-gates-random" / "results.jsonl"
LETTERS = ("A", "B", "C", "D", "E")  # G is left out: it has no random counterpart here
# Each regime variant, and the variant it wraps. B wraps itself with its gate open
# (:func:`regime_random_run.opened`). B's ``when`` also drops a ticker that has no price
# before the ranking. A's targets do not show that (#2888).
TESTED = {"B": "B", "C": "A", "E": "D"}
DRAWS = 100  # random gates for each variant and strategy, set before the run
SEED = 2597
MATCH = 0.10  # a random gate's exposure is within 10% of the real variant's
ALPHA = 0.05 / 3  # one-sided, over B, C and E, as in the study (#1532)
STATES = 1  # the study's gate: regime(markov) <= STATES
GATE_CHECK = ".gate.json"  # the suffix of a strategy's check of its wrapped gate
HELD = 1e-6  # the smallest scale that holds a ticker (``regimes.scale.HELD``)
CONDITIONS = 4  # ``conditions.STATES``

Targets = dict[str, float]
Values = list[float | None]


def shifted(values: Sequence[float | None], k: int) -> Values:
    """The values shifted in time by ``k`` places, with the first ones that have none kept.

    The values before the model's first fit have none, and stay at the start. The rest are
    rotated, so that the last ``k`` come first.

    Args:
        values: One value per decision time, None before the first.
        k: The shift, in decision times.

    Returns:
        The shifted values.
    """
    lead = next((i for i, v in enumerate(values) if v is not None), len(values))
    body = list(values[lead:])
    if not body:
        return list(values)
    k %= len(body)
    return [*values[:lead], *body[len(body) - k :], *body[: len(body) - k]]


def gate(values: Sequence[float | None], states: int = STATES) -> list[bool]:
    """Whether the regime gate is open at each decision time.

    Args:
        values: The most likely condition at each time, None before the first fit.
        states: The gate holds where the condition is at most this.

    Returns:
        One flag per time. A time with no value is closed, as a ``when`` with no value is.
    """
    return [v is not None and v <= states for v in values]


def factor(value: float | None) -> float:
    """The scale that a ``calm`` value gives, as ``regimes.scale.scaled`` applies it.

    Args:
        value: The value, or None.

    Returns:
        The value clipped to at most 1, or 0 when it is None, not finite or below
        :data:`HELD`.
    """
    if value is None or not math.isfinite(value) or value < HELD:
        return 0.0
    return min(1.0, value)


def gated(targets: Mapping[str, float], open_: bool) -> Targets:
    """The targets when the gate is open, else none.

    Args:
        targets: The wrapped variant's targets.
        open_: Whether the gate is open.

    Returns:
        The targets.
    """
    return dict(targets) if open_ else {}


def scaled(targets: Mapping[str, float], value: float | None) -> Targets:
    """Each target multiplied by the scale of ``value`` (:func:`factor`).

    Args:
        targets: The wrapped variant's targets.
        value: The ``calm`` value.

    Returns:
        The targets, with none held when the scale is 0.
    """
    f = factor(value)
    return {t: w * f for t, w in targets.items()} if f > 0 else {}


def in_market(targets: Sequence[Mapping[str, float] | None], flags: Sequence[bool]) -> float:
    """The share of the times at which the strategy acts with a holding, when ``flags`` gate it.

    Args:
        targets: The wrapped variant's targets at each decision time, None where it doesn't
            act (its horizon is longer than a period).
        flags: The gate at each time.

    Returns:
        The share, 0 with no time at which it acts.
    """
    acts = [(t, f) for t, f in zip(targets, flags, strict=True) if t is not None]
    return sum(bool(t) and f for t, f in acts) / len(acts) if acts else 0.0


def mean_scale(targets: Sequence[Mapping[str, float] | None],
               values: Sequence[float | None]) -> float:  # fmt: skip
    """The mean scale over the decision times at which the wrapped variant holds something.

    Args:
        targets: The wrapped variant's targets at each time, None where it doesn't act.
        values: The ``calm`` value at each time.

    Returns:
        The mean, or 0 when it holds nothing.
    """
    held = [factor(v) for t, v in zip(targets, values, strict=True) if t]
    return statistics.fmean(held) if held else 0.0


def close(a: float, b: float, tolerance: float = MATCH) -> bool:
    """Whether ``a`` is within ``tolerance`` of ``b``, as a share of ``b``.

    Args:
        a: The random gate's exposure.
        b: The real variant's.
        tolerance: The largest share.

    Returns:
        True when they match. Two zeros match.
    """
    return abs(a - b) <= tolerance * abs(b)


def matched(values: Sequence[float | None], exposure: Callable[[Values], float], least: int,
            draws: int = DRAWS, seed: int = SEED) -> list[int]:  # fmt: skip
    """The shifts whose exposure matches the real sequence's, in a random order.

    Args:
        values: The real values at each decision time.
        exposure: The exposure that a sequence gives (:func:`in_market` or
            :func:`mean_scale`, with the targets bound).
        least: The smallest shift, such as a year of decision times. The largest is the
            number of times with a value less ``least``.
        draws: The most shifts to return.
        seed: The random seed.

    Returns:
        Up to ``draws`` shifts, fewer when not as many match.
    """
    n = sum(v is not None for v in values)
    candidates = list(range(least, n - least + 1))
    random.Random(seed).shuffle(candidates)
    real = exposure(list(values))
    out = []
    for k in candidates:
        if len(out) >= draws:
            break
        if close(exposure(shifted(values, k)), real):
            out.append(k)
    return out


def p_value(stat: float, randoms: Sequence[float]) -> float:
    """The one-sided randomisation p-value: how often a random gate does as well.

    Args:
        stat: The real variant's Sharpe ratio.
        randoms: The random gates' Sharpe ratios.

    Returns:
        (1 + the count at or above ``stat``) / (1 + the count), or NaN with no random gate.
    """
    if not randoms:
        return math.nan
    return (1 + sum(r >= stat for r in randoms)) / (1 + len(randoms))


def at_times(values: Sequence[float], times: Sequence[str], keep: Sequence[str]) -> list[float]:
    """The values at the times in ``keep``, in that order.

    Args:
        values: One value per time.
        times: The times.
        keep: The times to keep, each one in ``times``.

    Returns:
        The values.
    """
    index = dict(zip(times, values, strict=True))
    return [index[t] for t in keep]


def by_condition(returns: Sequence[float], bills: Sequence[float], labels: Sequence[int | None],
                 rate: float, k: int = CONDITIONS) -> list[dict[str, Any]]:  # fmt: skip
    """A variant's results in each market condition.

    Args:
        returns: Its return in each period.
        bills: The bill rate in each period.
        labels: The condition at the start of each period, None before the first fit.
        rate: Periods a year.
        k: The number of conditions.

    Returns:
        One row per condition, from 0 (the calmest): the periods, the Sharpe ratio, the mean
        excess return a year and the worst period. The figures are None with fewer than 2
        periods.
    """
    out = []
    for c in range(k):
        idx = [i for i, label in enumerate(labels) if label == c]
        r, b = [returns[i] for i in idx], [bills[i] for i in idx]
        some = len(idx) >= 2
        out.append({"condition": c, "periods": len(idx),
                    "sharpe": sharpe(r, b, rate) if some else None,
                    "excess": statistics.fmean(x - y for x, y in zip(r, b, strict=True)) * rate
                    if some else None,
                    "worst": min(r) if some else None})  # fmt: skip
    return out


def gross(held: Mapping[str, float]) -> float:
    """A period's gross exposure: the sum of the absolute weights.

    Args:
        held: The weights.

    Returns:
        The gross.
    """
    return sum(abs(w) for w in held.values())


def forecasts(held_a: Sequence[Mapping[str, float]], held_d: Sequence[Mapping[str, float]],
              target: float, most: float) -> list[float | None]:  # fmt: skip
    """D's volatility forecast in each period, from its scale on A's book.

    D scales A's book by ``min(most / gross(A), target / forecast)``. So where A holds
    something and the scale is below its cap, the forecast is ``target / scale``.

    Args:
        held_a: A's weights in each period.
        held_d: D's weights in the same periods.
        target: D's volatility target.
        most: D's largest gross.

    Returns:
        The forecast, or None where A or D holds nothing or the cap binds.
    """
    out: list[float | None] = []
    for a, d in zip(held_a, held_d, strict=True):
        ga, gd = gross(a), gross(d)
        capped = ga > 0 and gd >= most * (1 - 1e-9)
        out.append(target * ga / gd if ga > 0 and gd > 0 and not capped else None)
    return out


def spearman(x: Sequence[float], y: Sequence[float]) -> float:
    """The Spearman rank correlation, with ties given their mean rank.

    Args:
        x: One sample.
        y: The other, as long.

    Returns:
        The correlation, or NaN with fewer than 3 pairs or no spread.
    """
    if len(x) < 3:
        return math.nan

    def ranks(v: Sequence[float]) -> list[float]:
        """Each value's rank, from 1, with ties at their mean rank.

        Args:
            v: The values.

        Returns:
            The ranks.
        """
        order = sorted(range(len(v)), key=lambda i: v[i])
        out = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for m in range(i, j + 1):
                out[order[m]] = (i + j) / 2 + 1
            i = j + 1
        return out

    # A constant sample has no ranks to correlate, so the correlation is undefined.
    rx, ry = ranks(x), ranks(y)
    if len(set(rx)) < 2 or len(set(ry)) < 2:
        return math.nan
    return statistics.correlation(rx, ry)


def summary(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The test across strategies, for each regime variant.

    Args:
        rows: Each strategy's row (:func:`strategy_row`), without an ``error``.

    Returns:
        For each of B, C and E: the strategies, the mean and 90% interval of the variant's
        Sharpe ratio less its random gates' median, the strategies with p below
        :data:`ALPHA`, and those that beat their random gates but not D. A variant beats D
        when the study's paired test of it against D (``regime_study_stats.paired_p``) gives
        a p-value below :data:`ALPHA`.
    """
    out: dict[str, Any] = {}
    for letter in TESTED:
        tested = [r["tests"][letter] for r in rows if letter in r.get("tests", {})]
        gaps = [t["gap"] for t in tested if math.isfinite(t["gap"])]
        low, high = interval(gaps) if gaps else (math.nan, math.nan)
        beats = [t for t in tested if t["p"] < ALPHA]
        out[letter] = {"strategies": len(tested),
                       "mean gap": statistics.fmean(gaps) if gaps else math.nan,
                       "interval": [low, high], "median gap": statistics.median(gaps)
                       if gaps else math.nan,
                       "beat random": len(beats),
                       "beat random, not D": sum(t["p vs D"] >= ALPHA for t in beats),
                       "median p": statistics.median(t["p"] for t in tested)
                       if tested else math.nan}  # fmt: skip
    return out


def strategy_row(base: str, saved: Mapping[str, Any]) -> dict[str, Any]:
    """One strategy's row, from its saved runs.

    Args:
        base: The strategy's id.
        saved: Its saved runs: ``times``, ``bills``, each variant's ``returns``, the
            ``labels``, the random gates' Sharpe ratios by variant (``random``), the checks
            (``checks``) and the forecasts' ``calm`` pairs (``pairs``).

    Returns:
        The row: each variant's Sharpe ratio, largest loss and results by condition, the
        test of each regime variant, the checks and the correlation.
    """
    times, bills, returns = saved["times"], saved["bills"], saved["returns"]
    rate = per_year(times)
    sharpes = {k: sharpe(v, bills, rate) for k, v in returns.items()}
    tests = {}
    for letter in TESTED:
        randoms = saved["random"].get(letter, [])
        middle = statistics.median(randoms) if randoms else math.nan
        tests[letter] = {"sharpe": sharpes[letter], "draws": len(randoms),
                         "random median": middle, "gap": sharpes[letter] - middle,
                         "p": p_value(sharpes[letter], randoms),
                         "minus D": sharpes[letter] - sharpes["D"],
                         "p vs D": paired_p(returns[letter], returns["D"], bills, rate),
                         "random": [round(x, 4) for x in randoms]}  # fmt: skip
    calm, forecast = saved["pairs"]
    return {"strategy": base, "start": times[0], "end": times[-1], "periods": len(times),
            "variants": {k: {"sharpe": sharpes[k], "drawdown": drawdown(v),
                             "conditions": by_condition(v, bills, saved["labels"], rate)}
                         for k, v in returns.items()},
            "tests": tests, "checks": saved["checks"], "exposure": saved["exposure"],
            "calm vs forecast": spearman(calm, forecast),
            "forecast periods": len(calm)}  # fmt: skip


def report(cache: Path,
           results: Path = RESULTS) -> list[dict[str, Any]]:  # pragma: no cover  # fmt: skip
    """Write the results from the saved runs: one row per strategy, then the summary.

    Args:
        cache: The folder of the saved runs.
        results: The file to write.

    Returns:
        The rows.
    """
    rows = []
    for base in study_ids():
        path = cache / f"{base}.json"
        saved = json.loads(path.read_text()) if path.exists() else {"error": "no run"}
        row = {"strategy": base, **saved} if "error" in saved else strategy_row(base, saved)
        check = cache / f"{base}{GATE_CHECK}"
        if check.exists():
            row["gate check"] = json.loads(check.read_text())
        rows.append(row)
    ok = [r for r in rows if "error" not in r]
    results.parent.mkdir(parents=True, exist_ok=True)
    lines = [*rows, {"summary": summary(ok), "draws": DRAWS, "match": MATCH, "seed": SEED}]
    results.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in lines))
    return rows


def study_ids() -> list[str]:  # pragma: no cover (reads the study's results)
    """The study's strategies, as its results list them.

    Returns:
        The ids.
    """
    return [json.loads(line)["strategy"] for line in STUDY.read_text().splitlines() if line]


def main() -> None:  # pragma: no cover (the CLI)
    """Run the strategies' variants and random gates, or report on them."""
    from open_familyoffice.store.pullcache import CACHE

    # run: the variants and the random gates; check: the wrapped gate against B's own run;
    # report: the results file from the saved runs.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("run", "check", "report"))
    parser.add_argument("--cache", type=Path, default=Path(CACHE).parent / "regime-random")
    parser.add_argument("--shard", default="1/1", help="this process's share, such as 2/3")
    parser.add_argument("--only", nargs="*", default=(), help="these strategies only")
    parser.add_argument("--draws", type=int, default=DRAWS, help="random gates a variant")
    parser.add_argument("--stored", action="store_true", help="read the stores, with no pull")
    parser.add_argument("--results", type=Path, default=RESULTS, help="the report's file")
    args = parser.parse_args()
    if args.action == "run":
        from regime_random_run import run_all

        k, n = (int(x) for x in args.shard.split("/"))
        run_all(
            Path(CACHE),
            args.cache,
            list(args.only) or study_ids(),
            k - 1,
            n,
            args.draws,
            args.stored,
        )
    elif args.action == "check":
        from regime_random_run import _factors, gate_check

        sets = _factors()
        for base in args.only:
            out = gate_check(base, Path(CACHE), sets)
            (args.cache / f"{base}{GATE_CHECK}").write_text(json.dumps(out))
            print(base, out, flush=True)
    else:
        rows = report(args.cache, args.results)
        print(f"{len(rows)} strategies; results at {args.results}")


if __name__ == "__main__":
    main()
