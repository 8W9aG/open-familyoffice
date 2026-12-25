"""Run the experiments of the paper on the insider-copy family (#3385).

The family's two members are backtested by ``scripts/backtest.py``, whose records are in
``backtests/``. This study reads the same series from the shared local store that the
backtests read: each company's closes and its ``sec-insider-owners`` series. It works out
each insider's events with the rule's own record and choice
(:func:`insider_copy_measures.events`), and asks two questions of them:

- ``persistence``: does an eligible insider's skill at an event predict the event's outcome?
- ``follow``: what does a follower earn after a purchase, by how the insider was chosen?

No run here is a new trial: each is a diagnostic of the recorded rules. The results go to
``papers/insider-copy/results.jsonl``:

    uv run python scripts/insider_copy_study.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import math
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import insider_copy_measures as cm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings.insiders import BUY_VALUE, SELL_VALUE  # noqa: E402
from open_familyoffice.data.markets.insider_owners import DATASET, OWNER, traded  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store  # noqa: E402
from open_familyoffice.strategies import Data, records  # noqa: E402
from open_familyoffice.strategies.own import INSIDERS, _parts, _series_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLUG = "insider-copy"
FAMILY = "insider-copy-skilled"
MEMBERS = (FAMILY, "insider-copy-hashed")
REFERENCE = "insider-open-market-buyers"  # every purchase, with no choice of insider
OUT = ROOT / "papers" / SLUG / "results.jsonl"
STORE = CACHE / "shared"  # the shared local store of scripts/backtest.py
START = "2008-12-09"  # the first day of the family's backtests
KEYS = tuple(f"r{h}" for h in cm.HORIZONS)  # the raw outcomes, by holding
EXCESS = tuple(f"x{h}" for h in cm.HORIZONS)  # the outcomes over the equal-weighted universe


def record(unit: str) -> dict[str, Any]:  # pragma: no cover (reads the recorded backtest)
    """A unit's recorded backtest, as the paper reports it.

    Args:
        unit: The strategy's id.

    Returns:
        Its verdict, checks, metrics, net run, buy-and-hold and 1/N, and its wealth and
        buy-and-hold's at every fifth bar.
    """
    found = json.loads((ROOT / "backtests" / f"{unit}.json").read_text(encoding="utf-8"))
    keep = ("verdict", "checks", "metrics", "strategy, net", "buy and hold", "1/N", "start",
            "end", "periods",
            "trades", "family")  # fmt: skip
    wealth, w, b = [], 1.0, 1.0  # the unit's wealth and its benchmark's (buy-and-hold)
    for when, net, bench in found["series"]:
        w, b = w * (1.0 + net), b * (1.0 + bench)
        wealth.append([when[:10], w, b])
    return {"experiment": "record", "member": unit, **{k: found.get(k) for k in keep},
            "wealth": [*wealth[:-1:5], wealth[-1]]}  # fmt: skip


Closes = dict[str, tuple[list[str], list[float]]]  # each stock's dates and closes


def read_events(
    registry: units.Registry, unit: units.Strategy
) -> tuple[list[dict[str, Any]], Closes]:  # pragma: no cover (reads the local store)
    """Each company's insider events, with their raw outcomes, from the local store.

    Args:
        registry: The registry.
        unit: The skilled member, whose tickers and parameters the study reads.

    Returns:
        One row per event (:func:`insider_copy_measures.events`), and each stock's closes.
    """
    store = Store(STORE)
    series = {src: store.bars(src) for src in records(registry, store, [unit])}
    data = Data(registry, series)
    p = unit.parameters
    closes_by: Closes = {}
    rows: list[dict[str, Any]] = []
    progress = Progress("companies read", len(unit.tickers))
    for ticker in unit.tickers:
        progress.step()
        bars = [b for b in data.ticker(ticker) if "Close" in b.values]
        if not bars:
            continue
        stamps = [datetime.fromisoformat(b.time).timestamp() for b in bars]
        closes = [float(b.values["Close"]) for b in bars]
        dates = [b.time[:10] for b in bars]
        closes_by[ticker] = (dates, closes)
        owned = _series_of(series, DATASET, _parts(registry, ticker, INSIDERS))
        days = [(b.values[KNOWN], int(b.values[OWNER]),
                 b.values[BUY_VALUE] - b.values[SELL_VALUE])
                for b in owned if traded(b.values)]  # fmt: skip
        found = cm.events(stamps, closes, sorted(days), int(p["hold"]), int(p["least"]),
                          float(p["share"]))  # fmt: skip
        for e in found:
            row = {"ticker": ticker, "bar": e.bar, "date": dates[e.bar], "month": dates[e.bar][:7],
                   "owner": e.owner, "net": e.net, "n": e.n, "t": e.t, "skilled": e.skilled,
                   "hashed": e.hashed}  # fmt: skip
            for h, key in zip(cm.HORIZONS, KEYS, strict=True):
                row[key] = cm.forward(closes, e.bar, h)
            rows.append(row)
    return rows, closes_by


def add_excess(rows: list[dict[str, Any]], closes_by: Closes) -> None:  # pragma: no cover
    """Add each row's outcomes over the equal-weighted universe, under :data:`EXCESS`.

    Args:
        rows: The events' rows, changed in place.
        closes_by: Each stock's dates and closes.
    """
    index = cm.index_levels(closes_by)
    for row in rows:
        dates = closes_by[row["ticker"]][0]
        for h, key, excess in zip(cm.HORIZONS, KEYS, EXCESS, strict=True):
            end = min(row["bar"] + h, len(dates) - 1)
            moved = index[dates[end]] / index[dates[row["bar"]]] - 1.0
            row[excess] = None if row[key] is None else row[key] - moved


def experiments(
    rows: list[dict[str, Any]], dates: dict[str, list[str]], p: dict[str, Any]
) -> list[dict[str, Any]]:  # pragma: no cover (on the local store's events)
    """The sample, persistence and follow lines of the results.

    Args:
        rows: The events' rows, with their outcomes.
        dates: Each company's dates with a close.
        p: The skilled member's parameters.

    Returns:
        The lines.
    """
    least = int(p["least"])
    buys = [r for r in rows if r["net"] > 0]
    eligible = [r for r in rows if r["n"] >= least]
    out = [{"experiment": "sample", "companies": len(dates),
            "insiders": len({r["owner"] for r in rows}), "events": len(rows),
            "purchases": len(buys), "sales": sum(r["net"] < 0 for r in rows),
            "eligible events": len(eligible),
            "eligible purchases": sum(r["net"] > 0 for r in eligible),
            "skilled purchases": sum(r["skilled"] and r["net"] > 0 for r in rows),
            "hashed purchases": sum(r["hashed"] and r["net"] > 0 for r in rows),
            "first": min(r["date"] for r in rows), "last": max(r["date"] for r in rows),
            "hold": int(p["hold"]), "least": least, "share": float(p["share"])}]  # fmt: skip
    signed = [r | {"s126": None if r["x126"] is None else math.copysign(1, r["net"]) * r["x126"]}
              for r in eligible]  # fmt: skip
    out.append({"experiment": "persistence", "outcome": "signed excess, 126 bars",
                **cm.persistence(signed, "s126")})  # fmt: skip
    out.append({"experiment": "persistence", "outcome": "purchases, excess, 126 bars",
                **cm.persistence([r for r in eligible if r["net"] > 0], "x126")})  # fmt: skip
    groups = {"all purchases": buys, "eligible": [r for r in eligible if r["net"] > 0],
              "skilled": [r for r in buys if r["skilled"]],
              "hashed": [r for r in buys if r["hashed"]]}  # fmt: skip
    for name, found in groups.items():
        out.append({"experiment": "follow", "group": name, **cm.follow(found, EXCESS)})
        bars: dict[str, list[int]] = {}
        for r in found:
            bars.setdefault(r["ticker"], []).append(r["bar"])
        out.append({"experiment": "held", "group": name,
                    **cm.held(bars, dates, int(p["window"]), START)})  # fmt: skip
    return out


def main() -> None:  # pragma: no cover (reads the local store)
    """Write the study's results."""
    registry = units.load()
    unit = registry.strategies[FAMILY]
    rows, closes_by = read_events(registry, unit)
    add_excess(rows, closes_by)
    out = [record(m) for m in (*MEMBERS, REFERENCE)]
    dates = {t: d for t, (d, _) in closes_by.items()}
    out += experiments(rows, dates, dict(unit.parameters))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as fh:
        for row in out:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
