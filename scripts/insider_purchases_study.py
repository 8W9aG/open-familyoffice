"""Run the experiments of the paper on copying insiders by their purchases alone (#3538).

Six members of the ``insider-copy-skilled`` family rank insiders on purchases only. Two of
them also drop routine purchases, and two trade spin-offs, which are smaller companies. Their
records are in ``backtests/``. This study reads the same series from the shared local store.
It works out each insider's events with the rule's own choice of events
(:func:`copy_reads.counted`), record and pick (:func:`insider_copy_measures.events`). It asks:

- ``persistence``: does a buyer's skill at a purchase predict the purchase's outcome?
- ``follow``: what does a follower earn after a purchase, by how the insider was chosen?
- ``class``: do stocks do better after opportunistic trades than after routine ones?
- ``size``: how much smaller are the spin-offs, by the dollars traded in a day?

No run here is a new trial: each is a diagnostic. The results go to
``papers/insider-copy-purchases/results.jsonl``:

    uv run python scripts/insider_purchases_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import bisect
import json
import statistics
import sys
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import insider_copy_measures as cm  # noqa: E402
from fund_copy_measures import paired  # noqa: E402
from insider_copy_study import EXCESS, STORE, Closes  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings.insiders import BUY_VALUE, SELL_VALUE  # noqa: E402
from open_familyoffice.data.markets.insider_owners import DATASET, OWNER, traded  # noqa: E402
from open_familyoffice.grammar import copy_reads as cr  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store  # noqa: E402
from open_familyoffice.strategies import Data, records  # noqa: E402
from open_familyoffice.strategies.own import INSIDERS, _parts, _series_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "insider-copy-purchases" / "results.jsonl"
FAMILY = "insider-copy"
# Each universe's name, and the choices of events that the family tests in it.
DESIGNS = (("S&P 100", "purchases", (cr.PURCHASES, cr.OPPORTUNISTIC)),
           ("spin-offs", "spin-offs", (cr.PURCHASES,)))  # fmt: skip
MEMBERS = ("insider-copy-skilled", "insider-copy-hashed",
           *(f"insider-copy-{v}-{p}" for v in ("purchases", "opportunistic", "spin-offs")
             for p in ("skilled", "hashed")))  # fmt: skip
LEASTS = (3, 5)  # the rules' fewest outcomes, and the first paper's, as a check
BREADTH = 10  # the fewest stocks with a close for a day of the equal-weighted universe
LAST = "x126"  # the main outcome, over the universe
SIZE_SINCE = "2012-01-01"  # the first day of the dollar volumes compared
WARNING = "a warning that doesn't change the verdict"  # in the reason of a check that only warns
ROUTINE, UNCLASSED = "routine", "unclassified"  # a trade's class, beside cr.OPPORTUNISTIC
Day = tuple[float, int, float, cr.Month]  # when public, the insider, net dollars, filing month


def classed(days: Iterable[Day]) -> list[str]:
    """Each trade's class, from the insider's earlier trades in the company.

    Args:
        days: One company's insiders' days, in the order of their filing dates.

    Returns:
        ``routine`` (:func:`copy_reads.routine`), ``opportunistic`` for another trade of an
        insider with a trade in each of the three years before, or ``unclassified`` when the
        insider's history is shorter, as Cohen, Malloy and Pomorski (2012) define them.
    """
    months: dict[int, set[cr.Month]] = {}
    out = []
    for _, owner, _, month in days:
        past = months.setdefault(owner, set())
        years = {y for y, _ in past}
        if cr.routine(past, month):
            out.append(ROUTINE)
        elif all(month[0] - k in years for k in range(1, cr.ROUTINE_YEARS + 1)):
            out.append(cr.OPPORTUNISTIC)
        else:
            out.append(UNCLASSED)
        past.add(month)
    return out


def kept(days: Sequence[Day], trades: str) -> list[tuple[float, int, float]]:
    """The days that a rule with ``trades`` counts, in the order in which they were public.

    Args:
        days: One company's insiders' days, in the order of their filing dates.
        trades: One of :data:`copy_reads.TRADES`.

    Returns:
        When each was public, its insider and its net dollars.
    """
    months: dict[int, set[cr.Month]] = {}
    out = []
    for known, owner, net, month in days:
        past = months.setdefault(owner, set())
        if counts := cr.counted(net, trades, past, month):
            out.append((known, owner, counts))
        past.add(month)
    return sorted(out)


def broad(closes_by: Closes, least: int = BREADTH) -> str:
    """The first date on which at least ``least`` stocks have a close.

    Args:
        closes_by: Each stock's dates and closes.
        least: The fewest stocks.

    Returns:
        The date, YYYY-MM-DD.

    Raises:
        ValueError: No date has so many.
    """
    counts: dict[str, int] = {}
    for dates, _ in closes_by.values():
        for d in dates:
            counts[d] = counts.get(d, 0) + 1
    found = [d for d, n in counts.items() if n >= least]
    if not found:
        raise ValueError(f"no date has {least} stocks with a close")
    return min(found)


def outcomes(ticker: str, bar: int, closes_by: Closes, index: Mapping[str, float],
             since: str) -> dict[str, Any]:  # fmt: skip
    """A row of one trade: its stock, date, month and excess returns by holding.

    Args:
        ticker: The stock.
        bar: The bar at which the trade was public.
        closes_by: Each stock's dates and closes.
        index: The equal-weighted universe's level by date.
        since: The first date with an outcome. Before it, each is None.

    Returns:
        The row, with the returns over the universe under :data:`EXCESS`. One is None when
        the stock's prices end first.
    """
    dates, closes = closes_by[ticker]
    row: dict[str, Any] = {"ticker": ticker, "bar": bar, "date": dates[bar],
                           "month": dates[bar][:7]}  # fmt: skip
    for h, key in zip(cm.HORIZONS, EXCESS, strict=True):
        raw = cm.forward(closes, bar, h) if dates[bar] >= since else None
        row[key] = (None if raw is None
                    else raw - (index[dates[bar + h]] / index[dates[bar]] - 1.0))  # fmt: skip
    return row


def choice(rows: Sequence[Mapping[str, Any]], least: int) -> dict[str, list[Mapping[str, Any]]]:
    """The purchases of each group of insiders.

    Args:
        rows: The purchases, each with its insider's count of outcomes and choice.
        least: The fewest outcomes of an eligible insider.

    Returns:
        The rows of every purchase, of the eligible insiders', and of each pick's.
    """
    return {"all": list(rows), "eligible": [r for r in rows if r["n"] >= least],
            "skilled": [r for r in rows if r["skilled"]],
            "hashed": [r for r in rows if r["hashed"]]}  # fmt: skip


def experiments(rows: Sequence[Mapping[str, Any]], least: int, last: Mapping[str, str],
                end: str) -> list[dict[str, Any]]:  # fmt: skip
    """The sample, persistence and follow lines of one design.

    Args:
        rows: The purchases, with their outcomes (:func:`outcomes`) and choice.
        least: The fewest outcomes of an eligible insider.
        last: Each stock's last date with a close.
        end: The universe's last date.

    Returns:
        The lines. ``lost`` counts the purchases with no 126-bar outcome because the stock's
        prices ended before the universe's.
    """
    groups = choice(rows, least)
    lost = [r for r in rows if r[LAST] is None and r["x5"] is not None and last[r["ticker"]] < end]
    sample = {
        "experiment": "sample",
        "purchases": len(rows),
        "lost": len(lost),
        **{f"{k} purchases": len(v) for k, v in groups.items() if k != "all"},
        **{f"{k} insiders": len({r["owner"] for r in v}) for k, v in groups.items()},
        **{f"{k} companies": len({r["ticker"] for r in v}) for k, v in groups.items()},
    }
    out = [sample, {"experiment": "persistence", **cm.persistence(groups["eligible"], LAST)}]
    out += [{"experiment": "follow", "group": k, **cm.follow(v, EXCESS)}
            for k, v in groups.items()]  # fmt: skip
    out += [{"experiment": "gap", "group": "skilled", "less": other,
             **{k: paired(groups["skilled"], groups[other], k) for k in EXCESS}}
            for other in ("hashed", "all")]  # fmt: skip
    return out


def by_class(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """What a stock does after each class of trade, for purchases and for sales.

    Args:
        rows: Every trade, with its ``class``, its ``net`` dollars and its outcomes.

    Returns:
        A line for each side and class, and one for each side's opportunistic less routine.
    """
    out = []
    for side, sign in (("purchases", 1), ("sales", -1)):
        groups = {c: [r for r in rows if r["net"] * sign > 0 and r["class"] == c]
                  for c in (ROUTINE, cr.OPPORTUNISTIC, UNCLASSED)}  # fmt: skip
        out += [{"experiment": "class", "side": side, "class": c, "trades": len(v),
             **cm.follow(v, EXCESS)}
                for c, v in groups.items()]  # fmt: skip
        out.append({"experiment": "class gap", "side": side,
                    **{k: paired(groups[cr.OPPORTUNISTIC], groups[ROUTINE], k)
                       for k in EXCESS}})  # fmt: skip
    return out


def typical(volumes: Mapping[str, Sequence[float]]) -> dict[str, Any]:
    """The size of a universe's stocks, by the dollars traded in a day.

    Args:
        volumes: Each stock's dollars traded on each day.

    Returns:
        The count of stocks with a day, and the quartiles over them of their median day.
    """
    mids = sorted(statistics.median(v) for v in volumes.values() if v)
    low, mid, high = statistics.quantiles(mids, n=4)
    return {"stocks": len(mids), "lower quartile": low, "median": mid, "upper quartile": high}


def deciding(checks: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """The checks that can change a verdict, without the harness's warnings.

    Args:
        checks: A record's checks, each with its ``name``, ``passed`` and ``reason``.

    Returns:
        The checks that aren't warnings, in order.
    """
    return [c for c in checks if WARNING not in c["reason"]]


def since_held(series: Sequence[Sequence[Any]], exposures: Sequence[float]) -> dict[str, Any]:
    """What a rule and its benchmark grew 1 to, from the rule's first day with a holding.

    The spin-offs' prices start years before the Form 4 data, so a whole run sets years of
    bills against the benchmark's stocks.

    Args:
        series: The record's days, each with its date, the rule's return and the benchmark's.
        exposures: The rule's gross exposure on each day.

    Returns:
        The first day (``first``), and the growth of the rule and of the benchmark.

    Raises:
        ValueError: The rule never held anything.
    """
    start = next((i for i, x in enumerate(exposures) if x > 0), None)
    if start is None:
        raise ValueError("the rule never held anything")
    rule = bench = 1.0
    for _, net, base in series[start:]:
        rule, bench = rule * (1.0 + net), bench * (1.0 + base)
    return {"first": series[start][0][:10], "rule": rule, "benchmark": bench}


def record(unit: str) -> dict[str, Any]:  # pragma: no cover (reads the recorded backtest)
    """A unit's recorded backtest, as the paper reports it.

    Args:
        unit: The strategy's id.

    Returns:
        Its verdict, deciding checks, metrics, net run and benchmarks, and its wealth and
        buy-and-hold's at every fifth bar.
    """
    found = json.loads((ROOT / "backtests" / f"{unit}.json").read_text(encoding="utf-8"))
    found["checks"] = deciding(found["checks"])
    keep = ("verdict", "checks", "metrics", "strategy, net", "buy and hold", "1/N", "start", "end",
            "periods", "in_market")  # fmt: skip
    wealth, w, b = [], 1.0, 1.0
    for when, net, bench in found["series"]:
        w, b = w * (1.0 + net), b * (1.0 + bench)
        wealth.append([when[:10], round(w, 5), round(b, 5)])
    return {"experiment": "record", "member": unit, **{k: found.get(k) for k in keep},
            "since held": since_held(found["series"], found["exposures"]),
            "wealth": [*wealth[:-1:5], wealth[-1]]}  # fmt: skip


def read(registry: units.Registry, unit: units.Strategy
         ) -> tuple[Closes, dict[str, list[float]], dict[str, list[Day]],
                    dict[str, list[float]]]:  # fmt: skip  # pragma: no cover (the local store)
    """Each stock's closes, bar times, insiders' days and dollar volumes, from the store.

    Args:
        registry: The registry.
        unit: A member, whose tickers the study reads.

    Returns:
        The four, by ticker.
    """
    store = Store(STORE)
    series = {src: store.bars(src) for src in records(registry, store, [unit])}
    data = Data(registry, series)
    closes_by: Closes = {}
    stamps: dict[str, list[float]] = {}
    days: dict[str, list[Day]] = {}
    volumes: dict[str, list[float]] = {}
    progress = Progress(f"companies of {unit.id} read", len(unit.tickers))
    for ticker in unit.tickers:
        progress.step()
        bars = [b for b in data.ticker(ticker) if "Close" in b.values]
        if not bars:
            continue
        closes_by[ticker] = ([b.time[:10] for b in bars], [float(b.values["Close"]) for b in bars])
        stamps[ticker] = [datetime.fromisoformat(b.time).timestamp() for b in bars]
        volumes[ticker] = [b.values["Close"] * b.values["Volume"] for b in bars
                           if b.time[:10] >= SIZE_SINCE and "Volume" in b.values]  # fmt: skip
        owned = _series_of(series, DATASET, _parts(registry, ticker, INSIDERS))
        days[ticker] = [(b.values[KNOWN], int(b.values[OWNER]),
                         b.values[BUY_VALUE] - b.values[SELL_VALUE], cr.month_of(b.time))
                        for b in owned if traded(b.values)]  # fmt: skip
    return closes_by, stamps, days, volumes


def main() -> None:  # pragma: no cover (reads the local store)
    """Write the study's results."""
    registry = units.load()
    out = [record(m) for m in MEMBERS]
    for universe, name, designs in DESIGNS:
        unit = registry.strategies[f"{FAMILY}-{name}-skilled"]
        p = unit.parameters
        closes_by, stamps, days, volumes = read(registry, unit)
        index, since = cm.index_levels(closes_by), broad(closes_by)
        last = {t: d[-1] for t, (d, _) in closes_by.items()}
        end = max(last.values())
        out.append({"experiment": "size", "universe": universe, "since": SIZE_SINCE,
                    "broad since": since, **typical(volumes)})  # fmt: skip
        for trades in designs:
            for least in LEASTS:
                rows = []
                for t, (_, closes) in closes_by.items():
                    for e in cm.events(stamps[t], closes, kept(days[t], trades), int(p["hold"]),
                                       least, float(p["share"])):  # fmt: skip
                        rows.append(outcomes(t, e.bar, closes_by, index, since)
                                    | {"owner": e.owner, "n": e.n, "t": e.t,
                                       "skilled": e.skilled, "hashed": e.hashed})  # fmt: skip
                where = {"universe": universe, "trades": trades, "least": least}
                out += [where | x for x in experiments(rows, least, last, end)]
        rows = []
        for t, found in days.items():
            for (known, owner, net, _), label in zip(found, classed(found), strict=True):
                if (j := bisect.bisect_left(stamps[t], known)) < len(stamps[t]):
                    rows.append(outcomes(t, j, closes_by, index, since)
                                | {"owner": owner, "net": net, "class": label})  # fmt: skip
        out += [{"universe": universe} | x for x in by_class(rows)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in out), encoding="utf-8")
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
