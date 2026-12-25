"""Measure how far each price strategy's size reaches into its market's volume (#2436).

The study runs no backtest. Each local backtest keeps its newest evaluation in
``<CACHE>/<strategy>/evaluations/strategies/<strategy>.jsonl``, and that evaluation holds the
liquidity stress of ``stress.liquidity``. The study reads three of its measures for each price
strategy that is still in the registry:

- the largest position's share of the mean volume of the last ``stress.VOLUME_DAYS`` bars;
- the fills that the volume cap cut (#383);
- the fills on a bar with no volume, which the cap can't cut.

The share grows in proportion to the capital. So the largest position is
``stress.PARTICIPATION`` of that mean volume at ``CAPITAL × PARTICIPATION / share``. The
results go to ``papers/order-book-depth/results.jsonl``:

    uv run python scripts/order_book_depth_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import bisect
import json
import math
import statistics
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from open_familyoffice import units
from open_familyoffice.costs import futures
from open_familyoffice.evaluation.harness import CAPITAL
from open_familyoffice.evaluation.stats.stress import PARTICIPATION, VOLUME_DAYS
from open_familyoffice.store.pullcache import CACHE

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "order-book-depth"
OUT = PAPER / "results.jsonl"
YEARS = CACHE / "order-book-depth-years.jsonl"  # the reruns' yearly shares, kept locally
SHARE = "max share of daily volume"
CAPPED = "fills capped by volume"
UNVOLUMED = "fills with no volume"
BAR_SHARE = "max fill share of bar volume"
MIXED = "mixed"  # the market of a strategy whose tickers trade in more than one market
HOURLY = "hourly"
SLOWER = "daily or slower"
# The capitals of Figure 2's curve: ten thousand to ten billion dollars, four steps a decade.
CAPITALS = tuple(10 ** (4 + k / 4) for k in range(25))


def latest(path: Path) -> dict[str, Any] | None:
    """The newest evaluation in a strategy's evaluation file.

    Args:
        path: The JSON Lines file, one evaluation a line, oldest first.

    Returns:
        The last line's evaluation, or None when the file is empty.
    """
    lines = path.read_text().splitlines()
    return json.loads(lines[-1]) if lines else None


def value(metrics: Mapping[str, Any], name: str) -> float | None:
    """One metric's value, as a float.

    Args:
        metrics: The evaluation's metrics, each ``{"value": ..., "se": ...}``.
        name: The metric's name.

    Returns:
        The value, or None when the metric is missing or has no value.
    """
    got = metrics.get(name)
    return None if got is None or got.get("value") is None else float(got["value"])


def yearly_shares(run: Any, m: Any, capital: float) -> dict[int, dict[str, Any]]:
    """The largest position's share of the mean volume in each year, as ``stress.liquidity``.

    ``stress.liquidity`` keeps only the largest share of the whole run. This keeps the largest
    share of each calendar year by the same rule. A position's size is its weight times the
    run's wealth over the price. The mean volume spans the last :data:`stress.VOLUME_DAYS`
    bars up to the bar. The wealth compounds from ``capital``, as the harness's fills do. So
    it also keeps the largest share with the wealth set back to ``capital``. That is the share
    that a book of ``capital`` would take in that year.

    Args:
        run: The run (``harness.Run``), with its held weights and returns.
        m: The market it ran on (``harness.Market``), with its volumes.
        capital: The run's starting capital.

    Returns:
        For each year, ``share`` and its ``ticker``, and ``flat``, the largest share at
        ``capital``. A year in which no held ticker has a volume is left out. A mean volume
        of 0 gives an infinite share.
    """
    # Sort each ticker's volumes once, so each bar finds its window by bisection, as stress does.
    index = {t: (ts, [vs[x] for x in ts]) for t, vs in m.volumes.items() if (ts := sorted(vs))}
    wealth, worst = capital, {}
    for i, held in enumerate(run.held):
        start = m.times[i]
        for ticker, w in held.items():
            if not w or ticker not in index:
                continue
            ts, vs = index[ticker]
            pos = bisect.bisect_right(ts, start)
            if not pos:
                continue
            average = statistics.fmean(vs[max(0, pos - VOLUME_DAYS) : pos])
            size = futures.contracts(m, ticker, abs(w) / m.closes[ticker][start])
            # The share at the starting capital, then scaled to the wealth the run has now.
            flat = capital * size / average if average > 0 else math.inf
            share = flat * wealth / capital
            year = worst.setdefault(start.year, {"share": -1.0, "ticker": "", "flat": -1.0})
            if share > year["share"]:
                year["share"], year["ticker"] = share, ticker
            year["flat"] = max(year["flat"], flat)
        wealth *= 1 + run.returns[i]
    return worst


def market_of(markets: Iterable[str]) -> str:
    """A strategy's market: its tickers' one market, or :data:`MIXED`.

    Args:
        markets: The market of each ticker that the strategy trades.

    Returns:
        The market's name, or :data:`MIXED` when there is more than one.

    Examples:
        >>> market_of(["crypto", "crypto"])
        'crypto'
        >>> market_of(["crypto", "fx"])
        'mixed'
    """
    found = set(markets)
    return found.pop() if len(found) == 1 else MIXED


def capacity(share: float | None) -> float | None:
    """The capital at which the largest position is :data:`PARTICIPATION` of the mean volume.

    Args:
        share: The largest position's share of the mean volume, at :data:`CAPITAL`.

    Returns:
        ``CAPITAL × PARTICIPATION / share``. None when the share is missing, 0 or infinite,
        because the bars then report no volume to measure against.

    Examples:
        >>> capacity(0.1)
        100000.0
        >>> capacity(math.inf) is None
        True
    """
    if share is None or share <= 0 or not math.isfinite(share):
        return None
    return CAPITAL * PARTICIPATION / share


def row(strategy: Any, markets: Mapping[str, str], evaluation: Mapping[str, Any]) -> dict:
    """One strategy's line of results.

    Args:
        strategy: The strategy (``units.Strategy``).
        markets: Each registered ticker's market.
        evaluation: The strategy's newest evaluation.

    Returns:
        The line: its market, horizon, run time and the three liquidity measures, with the
        capacity that the share gives.
    """
    m = evaluation["metrics"]
    share = value(m, SHARE)
    return {
        "kind": "strategy",
        "id": strategy.id,
        "market": market_of(markets[t] for t in strategy.tickers if t in markets),
        "horizon": strategy.horizon,
        "at": evaluation["at"],
        "share": share if share is None or math.isfinite(share) else "inf",
        "capped": int(value(m, CAPPED) or 0),
        "unvolumed": int(value(m, UNVOLUMED) or 0),
        "bar_share": value(m, BAR_SHARE),
        "capacity": capacity(share),
    }


def group(rows: Sequence[Mapping[str, Any]], market: str, horizon: str) -> dict:
    """The summary of one market and horizon group.

    Args:
        rows: The group's strategy lines.
        market: The group's market, or ``"all"``.
        horizon: :data:`HOURLY`, :data:`SLOWER` or ``"all"``.

    Returns:
        The line: the strategies, those with a capped fill, those with a fill on a bar with no
        volume, those whose bars report no volume at all, and the median share and capacity of
        the rest.
    """
    sized = [r for r in rows if r["capacity"] is not None]
    return {
        "kind": "group",
        "market": market,
        "horizon": horizon,
        "n": len(rows),
        "capped": sum(r["capped"] > 0 for r in rows),
        "unvolumed": sum(r["unvolumed"] > 0 for r in rows),
        "no_volume": sum(r["capacity"] is None for r in rows),
        "median_share": statistics.median(r["share"] for r in sized) if sized else None,
        "median_capacity": statistics.median(r["capacity"] for r in sized) if sized else None,
        "past_cap": sum(r["share"] > PARTICIPATION for r in sized),
    }


def horizon_group(horizon: str) -> str:
    """A horizon's group: :data:`HOURLY`, or :data:`SLOWER` for every other horizon.

    Args:
        horizon: The strategy's horizon.

    Returns:
        The group.
    """
    return HOURLY if horizon == HOURLY else SLOWER


def curve(rows: Sequence[Mapping[str, Any]], market: str) -> list[dict]:
    """Figure 2's curve: the share of a market's strategies past the cap, by capital.

    Args:
        rows: The market's strategy lines, or every line.
        market: The market's name, or ``"all"``.

    Returns:
        One line for each capital in :data:`CAPITALS`: how many of the strategies with a
        capacity have a capacity below it.
    """
    caps = [r["capacity"] for r in rows if r["capacity"] is not None]
    return [{"kind": "curve", "market": market, "capital": c, "n": len(caps),
             "past": sum(k < c for k in caps)} for c in CAPITALS]  # fmt: skip


def newest(rows: Sequence[Mapping[str, Any]]) -> list[dict]:
    """One line for each strategy: the newest, when two stores hold the strategy.

    Args:
        rows: The strategy lines.

    Returns:
        The newest line of each strategy, sorted by the strategy's id.
    """
    kept: dict[str, Mapping[str, Any]] = {}
    for r in rows:
        if r["id"] not in kept or r["at"] > kept[r["id"]]["at"]:
            kept[r["id"]] = r
    return [dict(kept[k]) for k in sorted(kept)]


def today(line: Mapping[str, Any], rows: Mapping[str, Mapping[str, Any]]) -> dict:
    """One rerun strategy's share in its last year, beside its whole run's (Figure 1's rows).

    Args:
        line: The strategy's ``years`` line, from ``order_book_depth_rerun.py``.
        rows: Each strategy's line, by id.

    Returns:
        The line: the strategy's market and horizon, its whole run's capacity, and its last
        year's share at :data:`CAPITAL` (``flat``) with the capacity that share gives.
    """
    year = max(line["years"], key=int)
    flat = line["years"][year]["flat"]
    flat = math.inf if flat == "inf" else float(flat)
    mine = rows[line["id"]]
    return {"kind": "today", "id": line["id"], "market": mine["market"],
            "horizon": mine["horizon"], "year": int(year), "whole": mine["capacity"],
            "flat": flat if math.isfinite(flat) else "inf", "capacity": capacity(flat)}  # fmt: skip


def study(registry: Any, root: Path, years: Sequence[Mapping[str, Any]] = ()) -> list[dict]:
    """Every line of results, from the local evaluations under ``root``.

    Args:
        registry: The registry (``units.Registry``).
        root: The local backtest store's root.
        years: The reruns' ``years`` lines, if any.

    Returns:
        A summary line, a line for each price strategy, a line for each market and horizon
        group, and the curve's lines. Then each rerun's ``years`` line and its ``today`` line.
    """
    markets = {t.id: t.market for t in registry.tickers.values()}
    rows, dropped = [], []
    for path in sorted(root.glob("*/evaluations/strategies/*.jsonl")):
        evaluation = latest(path)
        if evaluation is None or value(evaluation["metrics"], CAPPED) is None:
            continue  # no evaluation, or no price run: a betting or contract strategy
        strategy = registry.strategies.get(evaluation["unit"])
        if strategy is None:
            dropped.append(evaluation["unit"])
            continue
        rows.append(row(strategy, markets, evaluation))
    rows = newest(rows)
    out: list[dict] = [{"kind": "summary", "strategies": len(rows), "dropped": len(dropped),
                        "first": min(r["at"] for r in rows), "last": max(r["at"] for r in rows),
                        "capital": CAPITAL, "participation": PARTICIPATION}]  # fmt: skip
    out += rows
    names = sorted({r["market"] for r in rows})
    for market in [*names, "all"]:
        mine = [r for r in rows if market in ("all", r["market"])]
        for horizon in (HOURLY, SLOWER, "all"):
            part = [r for r in mine if horizon in ("all", horizon_group(r["horizon"]))]
            if part:
                out.append(group(part, market, horizon))
        out += curve(mine, market)
    by_id = {r["id"]: r for r in rows}
    for line in sorted(years, key=lambda y: y["id"]):
        if line["id"] in by_id:
            out += [dict(line), today(line, by_id)]
    return out


def main() -> None:  # pragma: no cover (reads the local store)
    """Write the results file from the local backtest store."""
    years = [json.loads(y) for y in YEARS.read_text().splitlines()] if YEARS.exists() else []
    lines = study(units.load(), CACHE, years)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line, sort_keys=True) + "\n" for line in lines))
    print(f"{lines[0]['strategies']} strategies, {lines[0]['dropped']} dropped -> {OUT}")


if __name__ == "__main__":
    main()
