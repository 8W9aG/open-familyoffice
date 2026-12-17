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
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import insider_copy_measures as cm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.insider_owners import DATASET, OWNER  # noqa: E402
from open_familyoffice.insiders import BUY_VALUE, SELL_VALUE  # noqa: E402
from open_familyoffice.pullcache import CACHE  # noqa: E402
from open_familyoffice.store import KNOWN, Store  # noqa: E402
from open_familyoffice.strategies import Data, records  # noqa: E402
from open_familyoffice.strategies.own import INSIDERS, _parts, _series_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLUG = "insider-copy"
FAMILY = "insider-copy-skilled"
MEMBERS = (FAMILY, "insider-copy-hashed")
REFERENCE = "insider-open-market-buyers"  # every purchase, with no choice of insider
OUT = ROOT / "papers" / SLUG / "results.jsonl"
STORE = CACHE / "shared"  # the shared local store of scripts/backtest.py
KEYS = tuple(f"r{h}" for h in cm.HORIZONS)  # the raw outcomes, by holding
EXCESS = tuple(f"x{h}" for h in cm.HORIZONS)  # the outcomes over the equal-weighted universe


def record(unit: str) -> dict[str, Any]:  # pragma: no cover (reads the recorded backtest)
    """A unit's recorded backtest, as the paper reports it.

    Args:
        unit: The strategy's id.

    Returns:
        Its verdict, checks, metrics, net run and 1/N, and its wealth and 1/N's at every
        fifth bar.
    """
    found = json.loads((ROOT / "backtests" / f"{unit}.json").read_text(encoding="utf-8"))
    keep = ("verdict", "checks", "metrics", "strategy, net", "1/N", "start", "end", "periods",
            "trades", "family")  # fmt: skip
    wealth, w, b = [], 1.0, 1.0  # the unit's wealth and its benchmark's (1/N)
    for when, net, bench in found["series"]:
        w, b = w * (1.0 + net), b * (1.0 + bench)
        wealth.append([when[:10], w, b])
    return {"experiment": "record", "member": unit, **{k: found.get(k) for k in keep},
            "wealth": [*wealth[:-1:5], wealth[-1]]}  # fmt: skip


def main() -> None:  # pragma: no cover (reads the local store)
    """Write the study's results."""
    registry = units.load()
    unit = registry.strategies[FAMILY]
    store = Store(STORE)
    series = {src: store.bars(src) for src in records(registry, store, [unit])}
    data = Data(registry, series)
    p = unit.parameters
    hold, least, share = int(p["hold"]), int(p["least"]), float(p["share"])
    closes_by: dict[str, tuple[list[str], list[float]]] = {}
    rows: list[dict[str, Any]] = []
    owners_seen: set[int] = set()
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
                 b.values[BUY_VALUE] - b.values[SELL_VALUE]) for b in owned]  # fmt: skip
        for e in cm.events(stamps, closes, sorted(days), hold, least, share):
            owners_seen.add(e.owner)
            row = {"ticker": ticker, "bar": e.bar, "date": dates[e.bar], "month": dates[e.bar][:7],
                   "owner": e.owner, "net": e.net, "n": e.n, "t": e.t, "skilled": e.skilled,
                   "hashed": e.hashed}  # fmt: skip
            for h, key in zip(cm.HORIZONS, KEYS, strict=True):
                row[key] = cm.forward(closes, e.bar, h)
            rows.append(row)
    index = cm.index_levels(closes_by)
    for row in rows:
        dates = closes_by[row["ticker"]][0]
        for h, key, excess in zip(cm.HORIZONS, KEYS, EXCESS, strict=True):
            end = row["bar"] + h
            moved = index[dates[min(end, len(dates) - 1)]] / index[dates[row["bar"]]] - 1.0
            row[excess] = None if row[key] is None else row[key] - moved
    out: list[dict[str, Any]] = [record(m) for m in (*MEMBERS, REFERENCE)]
    buys = [r for r in rows if r["net"] > 0]
    eligible = [r for r in rows if r["n"] >= least]
    out.append({"experiment": "sample", "companies": len(closes_by), "insiders": len(owners_seen),
                "events": len(rows), "purchases": len(buys),
                "sales": sum(r["net"] < 0 for r in rows), "eligible events": len(eligible),
                "eligible purchases": sum(r["net"] > 0 for r in eligible),
                "skilled purchases": sum(r["skilled"] and r["net"] > 0 for r in rows),
                "hashed purchases": sum(r["hashed"] and r["net"] > 0 for r in rows),
                "first": min(r["date"] for r in rows), "last": max(r["date"] for r in rows),
                "hold": hold, "least": least, "share": share})  # fmt: skip
    signed = [
        r | {"s126": None if r["x126"] is None else (r["x126"] if r["net"] > 0 else -r["x126"])}
        for r in eligible
    ]
    out.append({"experiment": "persistence", "outcome": "signed excess, 126 bars",
                **cm.persistence(signed, "s126")})  # fmt: skip
    out.append({"experiment": "persistence", "outcome": "purchases, excess, 126 bars",
                **cm.persistence([r for r in eligible if r["net"] > 0], "x126")})  # fmt: skip
    groups = {"all purchases": buys, "eligible": [r for r in eligible if r["net"] > 0],
              "skilled": [r for r in buys if r["skilled"]],
              "hashed": [r for r in buys if r["hashed"]]}  # fmt: skip
    for name, found in groups.items():
        out.append({"experiment": "follow", "group": name, **cm.follow(found, EXCESS)})
    out.append({"experiment": "study", "run": datetime.now(UTC).isoformat(timespec="seconds")})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as fh:
        for row in out:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
