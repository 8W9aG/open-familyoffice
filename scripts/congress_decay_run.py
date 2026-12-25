"""Run the Congress trade-date and filing-delay decay study (#1766).

This script reads the staged Congress trades and the shared Yahoo Finance pull cache. It
computes trade-date (not tradable) returns, intermediate entry points, delay regressions, and
prompt-versus-late tests. It merges its ``decay-*`` rows into
``papers/congress-trades/results.jsonl`` and keeps the main study's rows intact.

Usage::

    uv run python scripts/congress_decay_run.py --staging <the congress store>
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

import click
import congress_buys as cb
import congress_buys_run as cbr
import congress_decay as cd
import numpy as np
from labinacan.progress import Progress, Stages

from open_familyoffice.data.filings import congress
from open_familyoffice.store import pullcache
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

OUT = Path("papers/congress-trades/results.jsonl")
PROMPT_CUTOFFS = (7, 27, 45)  # one week, sample median, and STOCK Act limit


def _start_trade(p: cb.Panel, e: cd.DatedEvent) -> int:
    """Trade-date entry index for ``e``.

    Args:
        p: The price panel.
        e: A dated event.
    """
    return cd.trade_entry(p, e.traded)


def _start_filed(p: cb.Panel, e: cd.DatedEvent) -> int:
    """Filing-date entry index for ``e``.

    Args:
        p: The price panel.
        e: A dated event.
    """
    return p.entry(e.filed)


def _start_fraction(p: cb.Panel, fraction: float, e: cd.DatedEvent) -> int:
    """Intermediate fractional entry index for ``e``.

    Args:
        p: The price panel.
        fraction: Progress in ``[0, 1]`` from trade to filing.
        e: A dated event.
    """
    return cd.fraction_entry(p, e.traded, e.filed, fraction)


def _start_lag(p: cb.Panel, lag_days: int, e: cd.DatedEvent) -> int:
    """Fixed calendar-lag entry index for ``e``.

    Args:
        p: The price panel.
        lag_days: Calendar days after trade date.
        e: A dated event.
    """
    return cd.lag_entry(p, e.traded, lag_days)


def _cluster_trade(e: cd.DatedEvent) -> str:
    """Trade-week cluster key for ``e``.

    Args:
        e: A dated event.
    """
    return cb.week(e.traded)


def _cluster_filed(e: cd.DatedEvent) -> str:
    """Filing-week cluster key for ``e``.

    Args:
        e: A dated event.
    """
    return cb.week(e.filed)


def trade_trials(p: cb.Panel, evs: Sequence[cd.DatedEvent]) -> list[dict]:
    """All nine hold-by-weight trials entered on the trade date (not tradable).

    Args:
        p: The price panel.
        evs: Dated stock events.

    Returns:
        One row per (hold, weight) with net and gross buy/sell means and differences.
    """
    buys = [e for e in evs if e.side == "buy"]
    sells = [e for e in evs if e.side == "sell"]
    start = partial(_start_trade, p)
    rows = []
    # Compute both net (comparable to Table 1) and gross (comparable to Belmont et al.).
    for hold, weight in cb.TRIALS:
        net_ret = cb.Returns(p, hold, net=True)
        gross_ret = cb.Returns(p, hold, net=False)
        bought = cd.summarise(net_ret, buys, weight, start, _cluster_trade)
        sold = cd.summarise(net_ret, sells, weight, start, _cluster_trade)
        bought_gross = cd.summarise(gross_ret, buys, weight, start, _cluster_trade)
        sold_gross = cd.summarise(gross_ret, sells, weight, start, _cluster_trade)
        rows.append(
            {
                "kind": "decay-trade",
                "hold": hold,
                "weight": weight,
                "buys": bought,
                "sells": sold,
                "difference": cb.difference(bought, sold),
                "buys_gross": bought_gross,
                "sells_gross": sold_gross,
                "difference_gross": cb.difference(bought_gross, sold_gross),
            }
        )
    for row, rejected in zip(rows, cb.holm([r["buys"]["p"] for r in rows]), strict=True):
        row["holm"] = rejected
    return rows


def trade_chambers(p: cb.Panel, evs: Sequence[cd.DatedEvent]) -> list[dict]:
    """House versus Senate purchases from the trade date (not tradable).

    Args:
        p: The price panel.
        evs: Dated stock events.

    Returns:
        One row per hold with equal- and member-weighted net and gross chamber means.
    """
    start = partial(_start_trade, p)
    rows = []
    for hold in cb.HOLDS:
        net_ret, gross_ret = cb.Returns(p, hold, net=True), cb.Returns(p, hold, net=False)
        buys = {c: [e for e in evs if e.side == "buy" and e.chamber == c]
                for c in ("house", "senate")}  # fmt: skip
        house = cd.summarise(net_ret, buys["house"], "equal", start, _cluster_trade)
        senate = cd.summarise(net_ret, buys["senate"], "equal", start, _cluster_trade)
        member = {c: cd.summarise(net_ret, b, "member", start, _cluster_trade)
                  for c, b in buys.items()}  # fmt: skip
        gross = {c: cd.summarise(gross_ret, b, "equal", start, _cluster_trade)
                 for c, b in buys.items()}  # fmt: skip
        rows.append({"kind": "decay-chamber", "hold": hold, "house": house, "senate": senate,
                     "difference": cb.difference(house, senate), "member": member,
                     "gross": gross})  # fmt: skip
    return rows


def prefiling_summary(p: cb.Panel, evs: Sequence[cd.DatedEvent]) -> list[dict]:
    """Gross abnormal return earned between trade-date entry and filing-date entry.

    Args:
        p: The price panel.
        evs: Dated stock events.

    Returns:
        One row per side ("buy", "sell") across all three weights, plus buy-minus-sell.
    """
    rows = []
    for side_name in ("buy", "sell"):
        kept, r = cd.prefiling_returns(p, [e for e in evs if e.side == side_name])
        groups = [_cluster_trade(e) for e in kept]
        by_weight = {}
        for weight in cb.WEIGHTS:
            mean, se = cb.clustered(r, cb.weights(kept, weight), groups)
            by_weight[weight] = {
                "n": len(kept),
                "mean": mean,
                "se": se,
                "p": cb.one_sided(mean, se),
                "p_two": cd.two_sided(mean, se),
            }
        fit = cd.clustered_ols(r, np.array([e.delay for e in kept], dtype=float), groups)
        rows.append({"kind": "decay-prefiling", "side": side_name, "weights": by_weight,
                     "vs_delay": fit})  # fmt: skip
    return rows


def intermediate_points(p: cb.Panel, buys: Sequence[cd.DatedEvent]) -> list[dict]:
    """Purchase net abnormal returns at fractional and calendar-lag entry points.

    Args:
        p: The price panel.
        buys: Dated stock purchase events.

    Returns:
        ``decay-fraction`` and ``decay-lag`` rows for every hold.
    """
    rows = []
    for hold in cb.HOLDS:
        ret = cb.Returns(p, hold, net=True)
        for frac in cd.FRACTIONS:
            start = partial(_start_fraction, p, frac)
            cluster = _cluster_filed if frac == 1.0 else _cluster_trade
            stats = {w: cd.summarise(ret, buys, w, start, cluster) for w in cb.WEIGHTS}
            rows.append({"kind": "decay-fraction", "hold": hold, "fraction": frac,
                         "weights": stats})  # fmt: skip
        for lag in cd.LAGS:
            start = partial(_start_lag, p, lag)
            stats = {w: cd.summarise(ret, buys, w, start, _cluster_trade) for w in cb.WEIGHTS}
            rows.append({"kind": "decay-lag", "hold": hold, "lag": lag, "weights": stats})
    return rows


def delay_regressions(p: cb.Panel, buys: Sequence[cd.DatedEvent]) -> list[dict]:
    """Regress post-filing net abnormal returns on calendar delay and log(1 + delay).

    Fits the full plausible sample (0 to 400 days) and on-time filings (0 to 45 days).
    Standard errors cluster by filing week.

    Args:
        p: The price panel.
        buys: Dated stock purchase events.

    Returns:
        ``decay-regression`` rows for every hold, sample and regressor transform.
    """
    start = partial(_start_filed, p)
    rows = []
    for hold in cb.HOLDS:
        kept, r = cd.evaluate(cb.Returns(p, hold, net=True), buys, start)
        for scope, mask in (
            ("all", np.ones(len(kept), dtype=bool)),
            ("ontime", np.array([e.delay <= cd.STOCK_ACT_LIMIT for e in kept])),
        ):
            sub_e = [e for e, keep in zip(kept, mask, strict=True) if keep]
            sub_r = r[mask]
            groups = [_cluster_filed(e) for e in sub_e]
            d = np.array([e.delay for e in sub_e], dtype=float)
            rows.append(
                {
                    "kind": "decay-regression",
                    "hold": hold,
                    "scope": scope,
                    "regressor": "delay",
                    "fit": cd.clustered_ols(sub_r, d, groups),
                }
            )
            rows.append({"kind": "decay-regression", "hold": hold, "scope": scope,
                         "regressor": "log1p_delay",
                         "fit": cd.clustered_ols(sub_r, np.log1p(d), groups)})  # fmt: skip
    return rows


def delay_buckets_and_prompt(p: cb.Panel, buys: Sequence[cd.DatedEvent]) -> list[dict]:
    """Post-filing purchase returns by delay bucket and prompt-versus-slower tests.

    Args:
        p: The price panel.
        buys: Dated stock purchase events.

    Returns:
        ``decay-buckets`` and ``decay-prompt`` rows for every hold.
    """
    rows = []
    for hold in cb.HOLDS:
        ret = cb.Returns(p, hold, net=True)
        rows.append({"kind": "decay-buckets", "hold": hold,
                     "buckets": cd.bucket_split(ret, buys)})  # fmt: skip
        for cutoff in PROMPT_CUTOFFS:
            rows.append({"kind": "decay-prompt", "hold": hold,
                         **cd.prompt_test(ret, buys, cutoff)})  # fmt: skip
    return rows


def build_rows(p: cb.Panel, evs: Sequence[cd.DatedEvent], dropped: Counter[str]) -> list[dict]:
    """Run every stage of the decay study and return its result rows.

    Args:
        p: The price panel.
        evs: Dated stock events.
        dropped: Dropped trade counts from :func:`congress_decay.dated_events`.

    Returns:
        Ordered list of ``decay-*`` result dicts.
    """
    buys = [e for e in evs if e.side == "buy"]
    sells = [e for e in evs if e.side == "sell"]
    buy_delays = np.array([e.delay for e in buys], dtype=float)
    q1, med, q3 = np.percentile(buy_delays, [25, 50, 75])
    stages = Stages(6)
    # Record the filtered sample metadata before running the six analysis stages.
    rows: list[dict] = [
        {
            "kind": "decay-sample",
            "events": len(evs),
            "buys": len(buys),
            "sells": len(sells),
            "dropped": dict(dropped),
            "priced": len(p.tickers),
            "buy_delay": {
                "q1": float(q1),
                "median": float(med),
                "q3": float(q3),
                "mean": float(buy_delays.mean()),
                "ontime_share": float(np.mean(buy_delays <= cd.STOCK_ACT_LIMIT)),
            },
            "filed": [evs[0].filed, evs[-1].filed],
        }
    ]
    stages.next("trade-date trials and chambers")
    rows += trade_trials(p, evs) + trade_chambers(p, evs)
    stages.next("pre-filing abnormal returns")
    rows += prefiling_summary(p, evs)
    stages.next("intermediate entry fractions and lags")
    rows += intermediate_points(p, buys)
    stages.next("delay regressions")
    rows += delay_regressions(p, buys)
    stages.next("delay buckets and prompt-filing tests")
    rows += delay_buckets_and_prompt(p, buys)
    stages.next("trade-date cumulative abnormal return paths")
    for name, subset in (("buy", buys), ("sell", sells)):
        rows.append({"kind": "decay-path", "side": name, "mean": cd.trade_path(p, subset)})
    return rows


def merge_results(out: Path, new_rows: Sequence[dict]) -> list[dict]:
    """Keep non-decay lines already in ``out`` and replace any previous ``decay-*`` lines.

    Args:
        out: Path to ``results.jsonl``.
        new_rows: Newly computed ``decay-*`` rows.

    Returns:
        Combined rows written to ``out``.
    """
    existing = []
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("kind") not in cd.KINDS:
                existing.append(row)
    combined = existing + list(new_rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in combined),
                   encoding="utf-8")  # fmt: skip
    return combined


def cached_prices(shared: Store, symbols: Sequence[str]) -> dict[str, dict[str, float]]:
    """Read adjusted closes already stored in the shared pull cache without pulling.

    Args:
        shared: The pull cache's shared store.
        symbols: Yahoo's symbols, the benchmark among them.

    Returns:
        Each symbol with bars in ``shared``, mapped to ``{day: adj_close}``.
    """
    out = {}
    progress = Progress("Cached prices read", len(symbols))
    for s in symbols:
        closes = {b.time[:10]: b.values["Adj Close"]
                  for b in shared.bars(Source(cbr.DATASET, s))
                  if "Adj Close" in b.values}  # fmt: skip
        if closes:
            out[s] = closes
        progress.step()
    return out


@click.command()
@click.option("--staging", type=click.Path(file_okay=False, path_type=Path), required=True,
              help="The store that holds the congress/ folder of kept reports.")  # fmt: skip
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=OUT)
@click.option("--pull/--no-pull", default=True,
              help="Pull missing or stale Yahoo prices before running.")  # fmt: skip
def main(staging: Path, out: Path, pull: bool = True) -> None:
    """Run the trade-date and filing-delay decay study and merge into ``out``.

    Args:
        staging: The store with the kept reports.
        out: Results JSONL path (defaults to ``papers/congress-trades/results.jsonl``).
        pull: Whether to pull Yahoo prices before reading the shared cache.
    """
    now = datetime.now(UTC)
    evs, dropped = cd.dated_events(congress.kept(staging))
    shared = Store(pullcache.CACHE / pullcache.SHARED)
    symbols = sorted({e.ticker for e in evs} | {cb.BENCHMARK})
    series = cbr.prices(shared, symbols, now) if pull else cached_prices(shared, symbols)
    p = cb.panel(series)
    rows = build_rows(p, evs, dropped)
    combined = merge_results(out, rows)
    print(f"wrote {len(rows)} decay rows ({len(combined)} total) to {out}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover
    main()
