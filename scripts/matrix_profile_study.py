"""Test a causal matrix profile as a novelty gate and as an analog forecast (#3782).

``gates`` runs each strategy of the regime study (#1532) with four gates on it
(``matrix_profile_run``). A gate closes when its measure is above the 90th percentile of its
own past values:

- **M**: the novelty of the market's state, the log VIX and the 10-year less 2-year yield.
- **O**: the novelty of the strategy's own state, its log volatility and its drawdown.
- **V**: the VIX itself, the control for M.
- **S**: the strategy's own volatility, the control for O.

Each gate is set against 100 shifts of itself in time that hold as much (#2597). It is also
set against the strategy as it is (A) and with a volatility target (D). M and V are one
signal for every strategy, so their gains are not independent. ``common`` in the results moves
the factor rows by the same shift for every strategy, and so tests the mean gain.

``analogs`` scores the analog forecasts of ``matrix_profile_model`` on a fixed panel.
``planted`` runs both tools on made-up series with a known answer. ``report`` writes
``papers/matrix-profile-novelty/results.jsonl`` from the saved runs::

    uv run python scripts/matrix_profile_study.py gates --shard 1/3
    uv run python scripts/matrix_profile_study.py analogs
    uv run python scripts/matrix_profile_study.py planted
    uv run python scripts/matrix_profile_study.py report
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matrix_profile_model as mp  # noqa: E402
from regime_random import p_value, spearman, study_ids  # noqa: E402
from regime_study_stats import drawdown, interval, paired_p, per_year, sharpe  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "papers" / "matrix-profile-novelty" / "results.jsonl"
GATES = ("M", "O", "V", "S")  # the two novelty gates, then their two controls
CONTROL = {"M": "V", "O": "S"}
ALPHA = 0.05 / 4  # one-sided: two novelty gates and two measures, set before the run
PANEL = ("SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "IEF", "HYG", "GLD", "SLV", "USO",
         "BTC-USD", "ETH-USD")  # fmt: skip
# Each forecast and the baseline it is set against. The last pair was added after the first
# results: both of its forecasts are rescaled, so it tests the choice of windows alone.
PAIRS = (("analog", "random"), ("analog", "past"), ("analog", "scaled"),
         ("analog scaled", "scaled"))  # fmt: skip
PLANTED = 40  # the made-up series for each case


def spell(returns: Sequence[float], bills: Sequence[float], on: Sequence[bool],
          rate: float) -> dict[str, float | int | None]:  # fmt: skip
    """The strategy's excess return and volatility over some of its periods.

    Args:
        returns: Its returns.
        bills: The bill rates.
        on: Which periods count.
        rate: Periods a year.

    Returns:
        The ``periods``, and the ``excess`` return and ``volatility`` a year, None with
        fewer than 2 periods.
    """
    x = [r - b for r, b, o in zip(returns, bills, on, strict=True) if o]
    if len(x) < 2:
        return {"periods": len(x), "excess": None, "volatility": None}
    return {"periods": len(x), "excess": statistics.fmean(x) * rate,
            "volatility": statistics.stdev(x) * math.sqrt(rate)}  # fmt: skip


def gate_row(k: str, saved: Mapping[str, Any]) -> dict[str, Any]:
    """One gate's results on one strategy.

    Args:
        k: The gate.
        saved: The strategy's saved runs (``matrix_profile_run.run_one``).

    Returns:
        Its two measures, their p-values and gaps against the random shifts, its Sharpe
        ratio less A's and D's, and A's results while the gate is open and closed.
    """
    bills, returns = saved["bills"], saved["returns"]
    rate = per_year(saved["times"])
    mine, free = returns[k], returns["A"]
    randoms = saved["gates"][k]["random"]
    ratio, loss = sharpe(mine, bills, rate), drawdown(mine)
    ratios, losses = [r[0] for r in randoms], [r[1] for r in randoms]
    shut = [mp.closed(r) == 1.0 for r in saved["ranks"][k]]
    return {
        "sharpe": ratio, "drawdown": loss, "draws": len(randoms),
        "changed": sum(abs(a - b) > 1e-9 for a, b in zip(mine, free, strict=True)),
        "p": p_value(ratio, ratios), "p drawdown": p_value(loss, losses),
        "gap": ratio - statistics.median(ratios) if ratios else None,
        "gap drawdown": loss - statistics.median(losses) if losses else None,
        "minus A": ratio - sharpe(free, bills, rate),
        "minus D": ratio - sharpe(returns["D"], bills, rate),
        "p vs D": paired_p(mine, returns["D"], bills, rate),
        "drawdown minus A": loss - drawdown(free),
        "closed": spell(free, bills, shut, rate),
        "open": spell(free, bills, [not s for s in shut], rate),
        "random": [[round(a, 4), round(b, 4)] for a, b in randoms],
    }  # fmt: skip


def strategy_row(base: str, saved: Mapping[str, Any]) -> dict[str, Any]:
    """One strategy's row, from its saved runs.

    Args:
        base: The strategy's id.
        saved: Its saved runs.

    Returns:
        The row: A's and D's measures, each gate's (:func:`gate_row`), the gains of the
        shifts common to all strategies, and the rank correlation of each novelty with its
        control.
    """
    bills, rate = saved["bills"], per_year(saved["times"])
    free = (sharpe(saved["returns"]["A"], bills, rate), drawdown(saved["returns"]["A"]))
    ranks = saved["ranks"]
    return {
        "strategy": base, "start": saved["times"][0], "end": saved["times"][-1],
        "periods": len(saved["times"]),
        "variants": {k: {"sharpe": sharpe(saved["returns"][k], bills, rate),
                         "drawdown": drawdown(saved["returns"][k])} for k in "AD"},
        "gates": {k: gate_row(k, saved) for k in GATES},
        "common": {k: [[round(x - f, 4) for x, f in zip(r, free, strict=True)] for r in v]
                   for k, v in saved["common"].items()},
        "novelty vs control": {k: spearman(ranks[k], ranks[c]) for k, c in CONTROL.items()},
    }  # fmt: skip


def _mean(values: Sequence[float]) -> dict[str, Any]:
    """A mean across strategies, with its 90% interval from resampled strategies.

    Args:
        values: One value per strategy.

    Returns:
        The ``mean`` and the ``interval``.
    """
    return {"mean": statistics.fmean(values), "interval": list(interval(values))}


def _spells(got: Sequence[Mapping[str, Any]], state: str) -> dict[str, float] | None:
    """The mean excess return and volatility of A across strategies in one state of a gate.

    Args:
        got: The strategies' results for the gate, each with periods in both states.
        state: ``closed`` or ``open``.

    Returns:
        The two means, or None with no strategy.
    """
    fields = ("excess", "volatility")
    return {f: statistics.fmean(g[state][f] for g in got) for f in fields} if got else None


def pooled(moved: Sequence[Sequence[Sequence[float]]],
           gate: Mapping[str, Any]) -> dict[str, dict[str, float]]:  # fmt: skip
    """The mean gain of a market gate, against shifts common to every strategy.

    Args:
        moved: For each strategy, the change of the two measures from A under each shift.
        gate: The gate's summary, with its mean changes from A.

    Returns:
        For each measure, the median mean change under the shifts, and the p-value.
    """
    shifted = np.mean(moved, axis=0)  # by shift and measure
    names = (("sharpe", "minus A"), ("drawdown", "drawdown minus A"))
    return {name: {"median": float(np.median(shifted[:, i])),
                   "p": p_value(gate[mine]["mean"], shifted[:, i].tolist())}
            for i, (name, mine) in enumerate(names)}  # fmt: skip


def summary(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Each gate's results across the strategies.

    Args:
        rows: The strategies' rows, without an ``error``.

    Returns:
        For each gate, the mean gaps with their intervals, and the counts of strategies.
        For M and V, also the p-value of the mean gain against the common shifts.
    """
    out: dict[str, Any] = {}
    for k in GATES:
        got = [r["gates"][k] for r in rows]
        some = [g for g in got if g["gap"] is not None]
        both = [g for g in got if g["closed"]["excess"] is not None]
        out[k] = {
            "strategies": len(got),
            "changed": sum(g["changed"] > 0 for g in got),
            "minus A": _mean([g["minus A"] for g in got]),
            "minus D": _mean([g["minus D"] for g in got]),
            "drawdown minus A": _mean([g["drawdown minus A"] for g in got]),
            "gap": _mean([g["gap"] for g in some]),
            "gap drawdown": _mean([g["gap drawdown"] for g in some]),
            "beat random": sum(g["p"] < ALPHA for g in some),
            "beat random on drawdown": sum(g["p drawdown"] < ALPHA for g in some),
            "beat D": sum(g["p vs D"] < ALPHA for g in got),
            "beat random and D": sum(g["p"] < ALPHA and g["p vs D"] < ALPHA for g in some),
            "closed": _spells(both, "closed"),
            "open": _spells(both, "open"),
            "closed share": statistics.fmean(
                g["closed"]["periods"] / (g["closed"]["periods"] + g["open"]["periods"])
                for g in got),
            "riskier closed": sum(g["closed"]["volatility"] > g["open"]["volatility"]
                                  for g in both),
        }  # fmt: skip
        if k in rows[0]["common"]:
            out[k]["common"] = pooled([r["common"][k] for r in rows], out[k])
        if k in CONTROL:
            c = CONTROL[k]
            out[k]["minus control"] = _mean(
                [r["gates"][k]["sharpe"] - r["gates"][c]["sharpe"] for r in rows]
            )
            out[k]["correlation"] = statistics.median(r["novelty vs control"][k] for r in rows)
    return out


def panel_rows(scores: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The analog forecast's skill for each ticker and for the panel, by horizon and score.

    The panel's score on a date is the mean over its tickers. Each ticker's score is a share
    of its own mean score of ``past``. So a volatile ticker has no more weight.

    Args:
        scores: For each ``<ticker> <horizon>``, the ``dates`` and each score by model.

    Returns:
        One row per ticker (or ``panel``), horizon, score and baseline.
    """
    out = []
    for h in mp.HORIZONS:
        names = [t for t in PANEL if f"{t} {h}" in scores]
        for score in ("crps", "brier") if names else ():
            by_date: dict[str, list[list[float]]] = {}
            for t in names:
                s = scores[f"{t} {h}"]
                x = np.array([s[score][name] for name in mp.MODELS]).T
                x = x / x[:, mp.MODELS.index("past")].mean()
                for day, row in zip(s["dates"], x.tolist(), strict=True):
                    by_date.setdefault(day, []).append(row)
                out += _skills(t, h, score, x)
            pooled = np.array([np.mean(by_date[d], axis=0) for d in sorted(by_date)])
            out += _skills("panel", h, score, pooled)
    return out


def _skills(name: str, h: int, score: str, x: np.ndarray) -> list[dict[str, Any]]:
    """The skill of each analog forecast against its baselines.

    Args:
        name: The ticker, or ``panel``.
        h: The horizon.
        score: The score.
        x: One row per date, one column per model of ``mp.MODELS``.

    Returns:
        One row per pair of :data:`PAIRS`. The Brier score has no ``scaled`` row: a scale changes
        no sign.
    """
    return [{"analog": name, "horizon": h, "score": score, "forecast": f, "against": b,
             "dates": len(x), **mp.skill(x[:, mp.MODELS.index(f)], x[:, mp.MODELS.index(b)])}
            for f, b in PAIRS if not (b == "scaled" and score == "brier")]  # fmt: skip


def planted_novelty(seed: int, jump: float) -> dict[str, float]:
    """How often the gate closes in a new state, and before it, on a made-up series.

    Two features follow an AR(1) with a coefficient of 0.95 for 3,000 rows. From row 2,500,
    the first one's level jumps, for 60 rows.

    Args:
        seed: The random seed.
        jump: The jump, in standard deviations of the feature.

    Returns:
        The share of rows with a closed gate ``before`` the jump, in the ``first`` rows
        whose whole window is in the new state, and ``later``. A first row has no earlier
        window of the new state to match. A later one has, two windows after the jump.
    """
    noise = np.random.default_rng(seed).normal(size=(3000, 2)) * math.sqrt(1 - 0.95**2)
    x = np.zeros_like(noise)
    for t in range(1, len(x)):
        x[t] = 0.95 * x[t - 1] + noise[t]
    x[2500:2560, 0] += jump
    shut = mp.past_rank(mp.novelty(x)) > mp.CLOSED
    return {"before": float(shut[2 * mp.FIRST + mp.WINDOW : 2500].mean()),
            "first": float(shut[2500 + mp.WINDOW - 1 : 2500 + 2 * mp.WINDOW - 1].mean()),
            "later": float(shut[2500 + 2 * mp.WINDOW - 1 : 2560].mean())}  # fmt: skip


def planted_analog(seed: int, size: float) -> float:
    """The one-day CRPS skill of the analog forecast over ``past``, on a made-up cycle.

    Args:
        seed: The random seed.
        size: The cycle's amplitude, in standard deviations of a day's noise. Its length is
            21 days, and 0 leaves noise alone.

    Returns:
        The skill.
    """
    noise = np.random.default_rng(seed).normal(size=2500)
    r = 0.01 * (noise + size * np.sin(2 * np.pi * np.arange(2500) / mp.WINDOW))
    s = mp.analogs(np.exp(np.cumsum(r)), 1)["crps"]
    return 1 - statistics.fmean(s["analog"]) / statistics.fmean(s["past"])


def planted(draws: int = PLANTED) -> list[dict[str, Any]]:
    """The two tools on the made-up series.

    Args:
        draws: The series for each case.

    Returns:
        One row per case, with means over the series.
    """
    out: list[dict[str, Any]] = []
    for jump in (0.0, 2.0, 4.0, 8.0):
        got = [planted_novelty(mp.SEED + i, jump) for i in range(draws)]
        shares = {k: statistics.fmean(g[k] for g in got) for k in ("before", "first", "later")}
        out.append({"planted": "novelty", "size": jump, "series": draws, **shares})
    for size in (0.0, 0.25, 0.5, 1.0):
        skills = [planted_analog(mp.SEED + i, size) for i in range(draws)]
        out.append({"planted": "analog", "size": size, "series": draws,
                    "skill": statistics.fmean(skills),
                    "positive": sum(s > 0 for s in skills) / draws})  # fmt: skip
    return out


def closed_by_year(years: Sequence[int], ranks: Sequence[Sequence[float]]) -> list[dict[str, Any]]:
    """The share of the days of each year on which each market gate is closed.

    Args:
        years: The year of each factor row.
        ranks: Each row's ranks for M and V, NaN before the first.

    Returns:
        One row per year with a rank.
    """
    shut: dict[int, list[list[bool]]] = {}
    for year, pair in zip(years, ranks, strict=True):
        if not math.isnan(pair[0]):
            shut.setdefault(year, []).append([mp.closed(r) == 1.0 for r in pair])
    return [{"year": y, "days": len(rows),
             **{k: statistics.fmean(r[i] for r in rows) for i, k in enumerate("MV")}}
            for y, rows in sorted(shut.items())]  # fmt: skip


def ticker_scores(ticker: str) -> dict[str, Any]:  # pragma: no cover (reads the store)
    """The analog scores of a ticker at each horizon.

    Args:
        ticker: The ticker.

    Returns:
        For each ``<ticker> <horizon>``, the ``dates`` and the scores.
    """
    from open_familyoffice import units
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store

    source = units.load().tickers[ticker].price("daily")
    first: dict[str, float] = {}
    for line in Store(Path(CACHE) / "shared").records(source):
        if (line["values"].get("Close") or 0) > 0:
            first.setdefault(line["time"][:10], float(line["values"]["Close"]))
    days = sorted(d for d in first if d <= "2026-12-07")
    closes = np.array([first[d] for d in days])
    out = {}
    for h in mp.HORIZONS:
        s = mp.analogs(closes, h)
        out[f"{ticker} {h}"] = {"dates": [days[i] for i in s["days"]],
                                "crps": s["crps"], "brier": s["brier"]}  # fmt: skip
    return out


def saved_row(path: Path) -> dict[str, Any]:
    """A strategy's row from its file, or what stopped its run.

    Args:
        path: The file of its saved runs, named after it.

    Returns:
        The row, with an ``error`` when it has no run.
    """
    saved = json.loads(path.read_text()) if path.exists() else {"error": "no run"}
    if "error" in saved:
        return {"strategy": path.stem, **saved}
    return strategy_row(path.stem, saved)


def report(cache: Path, jobs: int) -> list[dict[str, Any]]:  # pragma: no cover (reads the cache)
    """Write the results from the saved runs.

    Args:
        cache: The folder of the saved runs.
        jobs: The processes that share the strategies.

    Returns:
        The rows.
    """
    from concurrent.futures import ProcessPoolExecutor

    from matrix_profile_run import market_readings

    with ProcessPoolExecutor(jobs) as pool:
        rows = list(pool.map(saved_row, [cache / f"{base}.json" for base in study_ids()]))
    ok = [r for r in rows if "error" not in r]
    rows.append({"summary": summary(ok), "alpha": ALPHA, "seed": mp.SEED})
    _, seen, ranks = market_readings()[-1]
    rows += closed_by_year([datetime.fromtimestamp(t, UTC).year for t in seen], ranks)
    rows += panel_rows(json.loads((cache / "analogs.json").read_text()))
    rows += json.loads((cache / "planted.json").read_text())
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    return rows


def main() -> None:  # pragma: no cover (the CLI)
    """Run the gates, the analog forecasts or the planted cases, or report on them."""
    from concurrent.futures import ProcessPoolExecutor

    from open_familyoffice.store.pullcache import CACHE

    # gates, analogs and planted save to the cache, in any order; report reads all three.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("gates", "analogs", "planted", "report"))
    parser.add_argument("--cache", type=Path, default=Path(CACHE).parent / "matrix-profile")
    parser.add_argument("--shard", default="1/1", help="this process's share, such as 2/3")
    parser.add_argument("--jobs", type=int, default=3, help="processes for analogs and report")
    args = parser.parse_args()
    if args.action == "gates":
        from matrix_profile_run import run_all

        k, n = (int(x) for x in args.shard.split("/"))
        run_all(args.cache, study_ids(), k - 1, n)
    elif args.action == "analogs":
        found: dict[str, Any] = {}
        with ProcessPoolExecutor(args.jobs) as pool:
            for ticker, got in zip(PANEL, pool.map(ticker_scores, PANEL), strict=True):
                found |= got
                print(f"{ticker} scored", flush=True)
        (args.cache / "analogs.json").write_text(json.dumps(found))
    elif args.action == "planted":
        (args.cache / "planted.json").write_text(json.dumps(planted()))
    else:
        print(f"{len(report(args.cache, args.jobs))} rows at {RESULTS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
