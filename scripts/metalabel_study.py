"""Test sizing by a calibrated probability on the strategies of #1429 (#1430).

Each strategy runs on/off, as its #1429 revision with continuous sizing, and with each of
``metalabel_model.SIZINGS``, once for each label of :data:`LABELS`. Every run has the same market,
venue and costs, and the page compares them from the strategy's first forecast on. Each sized run
is a trial in the local ledger. No strategy in the registry changes. The script writes
``docs/analyses/meta-label-sizing.md``.

Run ``scripts/backtest.py`` once for each strategy to fill its store, then this script. ``--page``
writes the page again from the last numbers, with no run. The text under ``## What it shows`` is
written by hand, and the script keeps it.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

from labinacan.progress import Stages

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metalabel_model as mm  # noqa: E402
from backtest_format import YEAR  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import fills, futures  # noqa: E402
from open_familyoffice.costs.capital import return_on_capital  # noqa: E402
from open_familyoffice.costs.costs import VENUES, CostModel  # noqa: E402
from open_familyoffice.evaluation.harness import (  # noqa: E402
    CAPITAL,
    Market,
    Run,
    Settings,
    simulate,
    strategy_market,
    strategy_policy,
)
from open_familyoffice.evaluation.stats import metrics, scoring  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402
from open_familyoffice.evaluation.trials import Ledger  # noqa: E402
from open_familyoffice.schedule import DAILY  # noqa: E402
from open_familyoffice.site.labels import summary  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import Targets, records, targets_for  # noqa: E402

PAGE = Path(__file__).resolve().parents[1] / "docs" / "analyses" / "meta-label-sizing.md"
HAND = "## What it shows"  # the hand-written part of the page starts here
# Each strategy of #1429 with at least MIN_TRADES trades, and its revision with continuous sizing.
PAIRS = {
    "futures-risk-parity-commodities": "futures-risk-parity-commodities-vol-target",
    "time-series-momentum-long-nofut": "time-series-momentum-long-nofut-sized",
    "commodity-momentum-tsmom": "commodity-momentum-tsmom-sized",
    "crypto-trend-ma": "crypto-trend-ma-sized",
}
MIN_TRADES = 300
ON_OFF, SIZED = "on/off", "#1429 sized"
BINS = 5  # the reliability table's groups, each with the same number of trades
FAMILY = "meta-label-sizing"


def spread_of(m: Market, model: CostModel) -> mm.Cost:
    """The spread that the harness charges, as a share of the price, by ticker and time.

    Args:
        m: The market. Its spreads are lagged a month, so each is known in its month.
        model: The venue's cost model, which this label doesn't read.

    Returns:
        The function that a ``Forecaster`` reads.
    """
    del model
    return lambda ticker, when: m.spreads[ticker].get(when.strftime("%Y-%m"), 0.0)


def fills_of(m: Market, model: CostModel) -> mm.Cost:
    """What the harness charges for two fills of the starting capital, as a share of it.

    Args:
        m: The market.
        model: The venue's cost model, for each ticker that has no venue of its own.

    Returns:
        The function that a ``Forecaster`` reads. It has the fee and the spread.
    """
    spread = spread_of(m, model)

    def cost(ticker: str, when: datetime) -> float:
        """The cost of a round trip at one time.

        Args:
            ticker: The ticker.
            when: The time of a decision.

        Returns:
            The cost, as a share of the position.
        """
        price = m.closes[ticker][when]
        payer, size = fills.payer(m, ticker, model), m.multipliers.get(ticker, 1.0)
        charged = futures.fill(payer, price, CAPITAL / price, spread(ticker, when) * price, size)
        return 2 * charged / CAPITAL

    return cost


# Each label's costs, and what its runs' names end with. The plan on the issue had only the spread.
# The other was added after the first run, which showed that the spread leaves out crypto's fee.
LABELS = {"": fills_of, ", spread label": spread_of}
RUNS = tuple(name + end for end in LABELS for name in mm.SIZINGS)  # the trials of one strategy


def traded(run: Run, starts: Sequence[datetime], capital: float) -> list[float]:
    """Each period's traded value at its start, as a share of the capital then.

    Args:
        run: The run.
        starts: The start of each of its periods.
        capital: The starting capital.

    Returns:
        One share for each period.
    """
    by_day: dict[date, float] = defaultdict(float)
    for t in run.trades:
        by_day[t.day] += abs(t.quantity) * t.price
    out = []
    for start, r in zip(starts, run.returns, strict=True):
        out.append(by_day.pop(start.date(), 0.0) / capital)
        capital *= 1 + r
    return out


def window(run: Run, starts: Sequence[datetime], first: datetime,
           capital: float) -> dict[str, Any]:  # fmt: skip
    """A run's numbers over the test window, from the first forecast to the end.

    Args:
        run: The run.
        starts: The start of each of its periods.
        first: The time of the first forecast.
        capital: The starting capital.

    Returns:
        The summary over the bills (``labels.summary``), "capital efficiency", "gross",
        "turnover" and "costs" a year, and the window's "excess" returns over the bills.
    """
    k = next(i for i, t in enumerate(starts) if t >= first)
    returns, bills = run.returns[k:], run.bills[k:] or (0.0,) * len(run.returns[k:])
    years = (datetime.fromisoformat(run.times[-1]) - starts[k]).days / YEAR
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    gross = [sum(abs(w) for w in h.values()) for h in run.held[k:]]
    out: dict[str, Any] = summary(returns, years, bills)
    per_year = len(returns) / years
    used = return_on_capital(excess, gross) * per_year if any(gross) else math.nan
    before = [r + d for r, d in zip(returns, run.drags[k:], strict=True)]  # no trading costs
    return out | {"before costs": summary(before, years, bills)["sharpe"],
                  "capital efficiency": used, "gross": statistics.fmean(gross),
                  "turnover": sum(traded(run, starts, capital)[k:]) / years,
                  "costs": sum(run.drags[k:]) / years, "excess": excess,
                  "start": starts[k].date().isoformat()}  # fmt: skip


def probabilities(pairs: Sequence[tuple[mm.Trade, mm.Forecast]]) -> dict[str, Any]:
    """How good the forecasts are, against a constant forecast of the win rate to date.

    Trades that open at one time share the market's move, so each test averages the losses at
    each entry time first.

    Args:
        pairs: The closed trades with their forecasts, in the order of their entries.

    Returns:
        The number of trades, their win rate, the mean "log" and "brier" loss of the
        calibrated probability, the raw score and the constant, the two-sided "p" of the
        calibrated log loss against the constant's, the mean width and the mean spread, and
        the "reliability" groups (:func:`reliability`).
    """
    forecasts: dict[str, Callable[[mm.Forecast], float]] = {
        "calibrated": lambda f: f.p, "raw": lambda f: f.score, "constant": lambda f: f.rate,
    }  # fmt: skip
    losses = {name: [(scoring.log_score((1 - of(f), of(f)), t.win),
                      scoring.brier((1 - of(f), of(f)), t.win)) for t, f in pairs]
              for name, of in forecasts.items()}  # fmt: skip
    days: dict[datetime, list[int]] = defaultdict(list)
    for i, (t, _) in enumerate(pairs):
        days[t.entry].append(i)
    daily = {name: [statistics.fmean(rows[i][0] for i in ids) for ids in days.values()]
             for name, rows in losses.items()}  # fmt: skip
    return {
        "trades": len(pairs), "wins": statistics.fmean(t.win for t, _ in pairs),
        "log": {n: statistics.fmean(a for a, _ in rows) for n, rows in losses.items()},
        "brier": {n: statistics.fmean(b for _, b in rows) for n, rows in losses.items()},
        "p": scoring.compare(daily["calibrated"], daily["constant"]).p_value,
        "width": statistics.fmean(f.p1 - f.p0 for _, f in pairs),
        "spread": statistics.fmean(f.spread for _, f in pairs),
        "reliability": reliability([(f.p, t.win) for t, f in pairs]),
    }  # fmt: skip


def reliability(rows: Sequence[tuple[float, int]], bins: int = BINS) -> list[tuple[float, float]]:
    """The mean forecast and the win rate in groups of trades with similar forecasts.

    Args:
        rows: Each trade's probability and its outcome.
        bins: The number of groups.

    Returns:
        Each group's mean probability and its win rate, from the lowest forecasts up.

    Examples:
        >>> reliability([(0.8, 1), (0.2, 0), (0.6, 0), (0.4, 1)], 2)
        [(0.3, 0.5), (0.7, 0.5)]
    """
    ranked = sorted(rows)
    cuts = [round(len(ranked) * i / bins) for i in range(bins + 1)]
    groups = [ranked[a:b] for a, b in pairwise(cuts) if b > a]
    return [(round(statistics.fmean(p for p, _ in g), 6), statistics.fmean(y for _, y in g))
            for g in groups]  # fmt: skip


def run_pair(  # pragma: no cover (it reads the store)
    registry: units.Registry, root: Path, sid: str, at: datetime, settings: Settings
) -> dict[str, Any]:
    """Run one strategy on/off, with #1429's sizing and with each sizing of the model.

    Args:
        registry: The registry.
        root: The folder with one store for each strategy (``pullcache.CACHE``).
        sid: The strategy's id, of :data:`PAIRS`.
        at: The time of the run.
        settings: The venue, the tax regime and the capital.

    Returns:
        Each run's numbers (:func:`window`), by its name, under "runs", with the number of
        trades, and how good each label's forecasts are (:func:`probabilities`).
    """
    unit, revision = registry.strategies[sid], registry.strategies[PAIRS[sid]]
    data = records(registry, Store(root / sid), [unit])
    m = strategy_market(registry, data, unit, at, settings)
    base = targets_for(unit)
    made = {end: mm.Forecaster(base, renew=unit.horizon != DAILY, cost=of(m, settings.venue))
            for end, of in LABELS.items()}  # fmt: skip
    arms: dict[str, tuple[units.Strategy, Targets]] = {
        ON_OFF: (unit, base), SIZED: (revision, targets_for(revision)),
    } | {name + end: (unit, f.sized(s)) for end, f in made.items()
         for name, s in mm.SIZINGS.items()}  # fmt: skip
    stages, runs = Stages(len(arms)), dict[str, Run]()
    for name, (who, code) in arms.items():
        stages.next(f"{sid}: {name}")
        policy = strategy_policy(registry, who, data, code)
        runs[name] = simulate(m, policy, settings.venue, settings.capital, who.horizon)
    starts, forecaster = m.times[:-1], made[""]  # both labels have the same trades and times
    first = forecaster.first
    ledger = Ledger(root / FAMILY)
    for name in RUNS:
        series = list(zip(runs[name].times, runs[name].returns, strict=True))
        ledger.add(sid, series, at, family=FAMILY, parameters={"sizing": name},
                   agent="metalabel_study")  # fmt: skip
    trades = len(forecaster.closed) + len(forecaster.open)
    if trades < MIN_TRADES or first is None:
        raise SystemExit(f"{sid}: {trades} trades, fewer than {MIN_TRADES}")
    return {"trades": trades, "end": m.times[-1].date().isoformat(),
            "runs": {n: window(r, starts, first, settings.capital) for n, r in runs.items()},
            "forecasts": {end: probabilities(f.scored()) for end, f in made.items()}}  # fmt: skip


def deflated(results: Mapping[str, Any]) -> dict[tuple[str, str], float]:
    """The deflated Sharpe ratio of each sized run, over all the sized runs as trials.

    Args:
        results: Each strategy's numbers (:func:`run_pair`).

    Returns:
        The DSR, by the strategy's id and the sizing's name. A run that never holds a
        position has no ratio, so it has no entry.
    """
    excess = {(sid, name): r["runs"][name]["excess"] for sid, r in results.items()
              for name in RUNS}  # fmt: skip
    ratios = {k: s for k, v in excess.items() if (s := metrics.sharpe_ratio(v)) is not None}
    variance = statistics.variance(ratios.values())
    return {k: metrics.dsr(excess[k], len(excess), variance) for k in ratios}


def small(p: float) -> str:
    """A p-value as text, such as "0.03", or "<0.01".

    Args:
        p: The p-value.

    Returns:
        The text.

    Examples:
        >>> small(0.031), small(0.004)
        ('0.03', '<0.01')
    """
    return f"{p:.2f}" if p >= 0.01 else "<0.01"


def run_rows(results: Mapping[str, Any]) -> list[str]:
    """The table of the runs, one row for each run of each strategy.

    Args:
        results: Each strategy's numbers (:func:`run_pair`).

    Returns:
        The Markdown lines.
    """
    dsr = deflated(results)
    lines = ["| Strategy | Run | Sharpe | Sharpe before costs | p against on/off | A year "
             "| Volatility | Worst drawdown | Capital efficiency | Mean gross | Turnover a year "
             "| Costs a year | DSR |",
             "|" + " --- |" * 13]  # fmt: skip
    for sid, result in results.items():
        base = result["runs"][ON_OFF]["excess"]
        for name, r in result["runs"].items():
            same = r["excess"] == base or math.isnan(r["sharpe"])  # no difference to test
            p = "–" if same else small(hac_test(r["excess"], base).p_value)
            d = f"{dsr[sid, name]:.2f}" if (sid, name) in dsr else "–"
            lines.append(f"| `{sid}` | {name} | {r['sharpe']:+.2f} | "
                         f"{r['before costs']:+.2f} | {p} | {r['a year']:+.1%} | "
                         f"{r['volatility']:.1%} | {r['max drawdown']:.1%} | "
                         f"{r['capital efficiency']:+.1%} | {r['gross']:.2f} | "
                         f"{r['turnover']:.2f} | {r['costs']:.2%} | {d} |")  # fmt: skip
    return lines


def forecast_rows(results: Mapping[str, Any]) -> list[str]:
    """The tables of the forecasts: their losses, then their reliability.

    Args:
        results: Each strategy's numbers (:func:`run_pair`).

    Returns:
        The Markdown lines.
    """
    names = ("calibrated", "raw", "constant")
    losses = " | ".join(f"{loss} loss, {n}" for loss in ("Log", "Brier") for n in names)
    lines = [f"| Strategy | Test trades | Win rate | {losses} | p against constant | Mean p1 − p0 "
             "| Mean ensemble spread |", "|" + " --- |" * 12]  # fmt: skip
    rows = [(f"`{sid}`{end}", f) for sid, r in results.items() for end, f in r["forecasts"].items()]
    for who, f in rows:
        cells = [f"{f[loss][n]:.4f}" for loss in ("log", "brier") for n in names]
        lines.append(f"| {who} | {f['trades']:,} | {f['wins']:.1%} | " + " | ".join(cells)
                     + f" | {small(f['p'])} | {f['width']:.3f} | {f['spread']:.3f} |")  # fmt: skip
    lines += ["", "Reliability: in each group of a fifth of the test trades, the mean calibrated "
              "forecast, then the share that won.", "",
              "| Strategy |" + "".join(f" Group {i + 1} |" for i in range(BINS)),
              "|" + " --- |" * (BINS + 1)]  # fmt: skip
    for who, f in rows:
        cells = [f"{p:.1%} → {y:.1%}" for p, y in f["reliability"]]
        lines.append(f"| {who} | " + " | ".join(cells) + " |")
    return lines


def page(results: Mapping[str, Any], at: str, written: str) -> str:
    """The study's page.

    Args:
        results: Each strategy's numbers (:func:`run_pair`).
        at: The date of the runs.
        written: The hand-written end of the page, from :data:`HAND` on, or "".

    Returns:
        The Markdown text.
    """
    spans = [f"- `{sid}`: from {r['runs'][ON_OFF]['start']} to {r['end']}, with {r['trades']:,} "
             "trades in all" for sid, r in results.items()]  # fmt: skip
    lines = [
        "# Sizing by a calibrated probability of a win (#1430)", "",
        f"Run on {at} by `scripts/metalabel_study.py`, net of costs and before tax, at the IBKR US "
        "stocks venue. The Sharpe ratio is over the bill rate. The method and its settings are in "
        "`scripts/metalabel_model.py`. The issue's plan set them before the first run, except the "
        "second label below. Every run of a strategy covers the same window, from its first "
        "forecast:", "", *spans, "",
        f"The DSR counts the {len(results) * len(RUNS)} sized runs as trials. *Turnover* is "
        "the traded value a year over the capital. *Sharpe before costs* adds each period's "
        "trading costs back to its return. *Costs* is the return a year that they took.",
        "", "A run whose name ends in *spread label* has the label of the issue's plan, which "
        "charges a trade its spread only. The others charge it the fee and the spread. The second "
        "label came after the first run's results, so the page gives both.",
        "", "## The runs", "", *run_rows(results), "", "## The forecasts", "",
        *forecast_rows(results), "",
    ]  # fmt: skip
    return "\n".join(lines) + "\n" + (written or HAND + "\n")


def main() -> None:  # pragma: no cover (it reads the store)
    """Run every strategy of :data:`PAIRS`, keep the numbers, and write the page."""
    from open_familyoffice.store.pullcache import CACHE

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=CACHE, help="the folder of the stores")
    parser.add_argument("--page", action="store_true", help="write the page from the last numbers")
    args = parser.parse_args()
    kept = args.store / FAMILY / "results.json"
    if not args.page:
        at, registry = datetime.now(UTC), units.load()
        settings = Settings(VENUES["ibkr-us-stocks"], "uk")
        results = {s: run_pair(registry, args.store, s, at, settings) for s in PAIRS}
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps({"at": at.date().isoformat(), "results": results}))
    found = json.loads(kept.read_text(encoding="utf-8"))
    old = PAGE.read_text(encoding="utf-8") if PAGE.exists() else ""
    written = HAND + old.split(HAND, 1)[1] if HAND in old else ""
    PAGE.write_text(page(found["results"], found["at"], written), encoding="utf-8")
    print(f"Wrote {PAGE}")


if __name__ == "__main__":  # pragma: no cover
    main()
