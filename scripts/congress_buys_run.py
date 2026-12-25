"""Run the pre-registered Congress purchases test, and write the paper's results (#976).

``scripts/congress_buys.py`` holds the design. This file pulls the prices and runs the nine
trials, the null and the exploratory owner and chamber splits. It records each trial in a
ledger, and writes ``papers/congress-trades/results.jsonl``. Every input stays on this machine:
the trades in a staging store, the prices in the private pull cache (#1093).

Usage::

    uv run python scripts/congress_buys_run.py --staging <the congress store>
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import click
import congress_buys as cb
import numpy as np

from open_familyoffice.data.filings import congress
from open_familyoffice.data.markets.fetchers import FETCHERS
from open_familyoffice.evaluation.trials import Ledger
from open_familyoffice.schedule import DAILY
from open_familyoffice.store import pullcache
from open_familyoffice.store.store import Store
from open_familyoffice.tick import pull
from open_familyoffice.units import Source

DATASET = "yahoo-finance"
OUT = Path("papers/congress-trades/results.jsonl")
FAMILY = "congress-buys"  # the ledger's family of the nine trials


def prices(shared: Store, symbols: Sequence[str], now: datetime) -> dict[str, dict[str, float]]:
    """Pull each symbol's daily bars into the shared cache, and read their adjusted closes.

    Args:
        shared: The pull cache's shared store.
        symbols: Yahoo's symbols, the benchmark among them.
        now: The pull's time.

    Returns:
        Each symbol that has bars, with its adjusted close by day.
    """
    pull(shared, FETCHERS, {(Source(DATASET, s), DAILY): DAILY for s in symbols}, now)
    out = {}
    for s in symbols:
        closes = {b.time[:10]: b.values["Adj Close"] for b in shared.bars(Source(DATASET, s))
                  if "Adj Close" in b.values}  # fmt: skip
        if closes:
            out[s] = closes
    return out


def by_day(kept: Sequence[cb.Event], r: np.ndarray, w: np.ndarray) -> list[tuple[str, float]]:
    """A trial's return series for the ledger: each filing day's weighted mean.

    Args:
        kept: The events with a return.
        r: Their returns.
        w: Their weights.

    Returns:
        (time, return) pairs, one per filing day, oldest first.
    """
    sums: dict[str, list[float]] = {}
    for e, ri, wi in zip(kept, r, w, strict=True):
        cell = sums.setdefault(e.filed, [0.0, 0.0])
        cell[0] += ri * wi
        cell[1] += wi
    return [(f"{d}T00:00:00+00:00", s / n) for d, (s, n) in sorted(sums.items())]


def trials(p: cb.Panel, evs: Sequence[cb.Event], ledger: Ledger, now: datetime) -> list[dict]:
    """The nine trials, each with its sales comparison and its null, recorded in ``ledger``.

    Args:
        p: The panel.
        evs: Every event.
        ledger: Where each trial is recorded.
        now: The run's time.

    Returns:
        One row per trial, in :data:`congress_buys.TRIALS`' order, with Holm's verdict.
    """
    rng = np.random.default_rng(cb.SEED)
    buys = [e for e in evs if e.side == "buy"]
    sells = [e for e in evs if e.side == "sell"]
    rows, drawn = [], {}
    for hold, weight in cb.TRIALS:
        returns = cb.Returns(p, hold)
        kept, r = returns.of(buys)
        if hold not in drawn:
            drawn[hold] = cb.null(returns, kept, rng)
        w = cb.weights(kept, weight)
        bought, sold = cb.side(returns, buys, weight), cb.side(returns, sells, weight)
        nulls = drawn[hold] @ (w / w.sum())
        rows.append({"kind": "trial", "hold": hold, "weight": weight, "buys": bought,
                     "sells": sold, "difference": cb.difference(bought, sold),
                     "null": {"p": cb.against(bought["mean"], nulls),
                              "mean": float(nulls.mean()), "sd": float(nulls.std())}})  # fmt: skip
        ledger.add(FAMILY, by_day(kept, r, w), now, choices={"hold": hold, "weight": weight},
                   agent="#976")  # fmt: skip
    for row, rejected in zip(rows, cb.holm([r["buys"]["p"] for r in rows]), strict=True):
        row["holm"] = rejected
    return rows + tails(p, buys, drawn)


def tails(p: cb.Panel, buys: Sequence[cb.Event], drawn: dict[int, np.ndarray]) -> list[dict]:
    """The 95th and 99th percentiles of purchases' returns, against the null's.

    Args:
        p: The panel.
        buys: The purchases.
        drawn: Each hold's null draws (:func:`congress_buys.null`).

    Returns:
        One row per hold.
    """
    rows = []
    for hold, draws in sorted(drawn.items()):
        _, r = cb.Returns(p, hold).of(buys)
        row: dict[str, Any] = {"kind": "tails", "hold": hold}
        for q in (95, 99):
            seen, null = float(np.percentile(r, q)), np.percentile(draws, q, axis=1)
            row[f"p{q}"] = {"observed": seen, "null": float(null.mean()),
                            "p": cb.against(seen, null)}  # fmt: skip
        rows.append(row)
    return rows


def owner(p: cb.Panel, evs: Sequence[cb.Event]) -> dict:
    """The exploratory split: members' own purchases against their families', at 60 days.

    Args:
        p: The panel.
        evs: Every event.

    Returns:
        Each side and their difference, equally weighted.
    """
    returns = cb.Returns(p, 60)
    own = cb.side(returns, [e for e in evs if e.side == "buy" and e.owner == "self"], "equal")
    family = cb.side(returns, [e for e in evs if e.side == "buy" and e.owner != "self"],
                     "equal")  # fmt: skip
    return {"kind": "owner", "hold": 60, "self": own, "family": family,
            "difference": cb.difference(own, family)}  # fmt: skip


def chamber(p: cb.Panel, evs: Sequence[cb.Event]) -> list[dict]:
    """The exploratory split: House purchases against Senate purchases, at each hold (#1386).

    Args:
        p: The panel.
        evs: Every event.

    Returns:
        One row per hold. Each chamber's side and their difference are equally weighted. The
        "member" entry gives each chamber's side again with the member weight, so that a few
        members with many trades can't carry a chamber's mean.
    """
    rows = []
    for hold in cb.HOLDS:
        returns = cb.Returns(p, hold)
        buys = {c: [e for e in evs if e.side == "buy" and e.chamber == c]
                for c in ("house", "senate")}  # fmt: skip
        house, senate = (cb.side(returns, buys[c], "equal") for c in ("house", "senate"))
        member = {c: cb.side(returns, b, "member") for c, b in buys.items()}
        rows.append({"kind": "chamber", "hold": hold, "house": house, "senate": senate,
                     "difference": cb.difference(house, senate), "member": member})  # fmt: skip
    return rows


@click.command()
@click.option("--staging", type=click.Path(file_okay=False, path_type=Path), required=True,
              help="The store that holds the congress/ folder of kept reports.")  # fmt: skip
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=OUT)
def main(staging: Path, out: Path) -> None:
    """Run the test, and write each result as one line of ``out``.

    Args:
        staging: The store with the kept reports.
        out: The results file.
    """
    now = datetime.now(UTC)
    trades = congress.kept(staging)
    evs, dropped = cb.events(trades)
    series = prices(Store(pullcache.CACHE / pullcache.SHARED),
                    sorted({e.ticker for e in evs} | {cb.BENCHMARK}), now)  # fmt: skip
    p = cb.panel(series)
    ledger = Ledger(pullcache.CACHE / "congress-buys")
    rows = [{"kind": "sample", "events": len(evs), "dropped": dict(dropped),
             "priced": len(p.tickers), "tickers": len({e.ticker for e in evs}),
             "delay": cb.delay(trades), "trades": len(trades),
             "buys": sum(e.side == "buy" for e in evs), "sells": sum(e.side == "sell" for e in evs),
             "members": len({e.member for e in evs}),
             "chambers": dict(Counter(e.chamber for e in evs)),
             "weeks": len({cb.week(e.filed) for e in evs}),
             "filed": [evs[0].filed, evs[-1].filed]}]  # fmt: skip
    rows += trials(p, evs, ledger, now) + [owner(p, evs)] + chamber(p, evs)
    for name in ("buy", "sell"):
        rows.append({"kind": "path", "side": name,
                     "mean": cb.path(p, [e for e in evs if e.side == name])})  # fmt: skip
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {len(rows)} rows to {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
