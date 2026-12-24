"""Do comps chosen on financial ratios fit P/S and P/B better than industry comps? (#1976).

Jiang, Johnson and O'Cofaigh (2026) find that financial comps fit valuation multiples far
better than industry comps (``docs/literature/financial-vs-industry-comparables.md``). This
study tests the simple form on the data of this repository. The universe is the tickers of
``graham-defensive-count``, one firm a CIK. At each quarter-end, the cross-section has these
firms:

- the S&P 100 members at that time,
- that are not financial (SIC 6000 to 6999),
- that have a close and the 10-K values that :mod:`comps_model` reads, as filed by then.

A firm's estimate of a multiple is the mean of its comps' multiples. The firm is not its own
comp. Each quarter's fit is the paper's Eq. 2. The study reads the shared local store that
``scripts/backtest.py`` fills. It reads the SIC codes from EDGAR (``SEC_USER_AGENT``). The
results go to ``docs/analyses/financial-comps.jsonl``:

    uv run python scripts/comps_study.py --pull   # first fill the store, then fit

``--pull`` seeds the shared store from the Modal Volume and pulls what is new. It does this
for every series that the study reads, as ``scripts/backtest.py`` does.
"""

from __future__ import annotations

import json
import os
import random
import sys
import time
import urllib.request
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from comps_model import (  # noqa: E402
    FIELDS,
    INDEX,
    MULTIPLES,
    SEED,
    Filing,
    Firm,
    Row,
    missing,
    quarter,
    quarter_ends,
    row,
    summary,
)
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.markets.actions import SPLIT, basis  # noqa: E402
from open_familyoffice.data.markets.fetchers import EDGAR_URL  # noqa: E402
from open_familyoffice.storage.symbol_windows import symbols, window  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIVERSE = "graham-defensive-count"  # the strategy whose tickers, with past members, are used
OUT = ROOT / "docs" / "analyses" / "financial-comps.jsonl"
STORE = CACHE / "shared"  # the shared local store, which holds the closes and the filings
SIC_CACHE = CACHE / "comps-sic.json"  # each CIK's SIC code, so a rerun reads EDGAR once


def sic_codes(ciks: Sequence[str]) -> dict[str, int]:  # pragma: no cover (EDGAR)
    """Each CIK's SIC code today, from EDGAR's submissions file, kept in :data:`SIC_CACHE`.

    Args:
        ciks: The CIKs.

    Returns:
        The codes; 0 where EDGAR gives none.

    Raises:
        SystemExit: A code is missing and ``SEC_USER_AGENT`` isn't set.
    """
    got = json.loads(SIC_CACHE.read_text()) if SIC_CACHE.exists() else {}
    wanted = [c for c in ciks if c not in got]
    if wanted and not os.environ.get("SEC_USER_AGENT"):
        raise SystemExit("set SEC_USER_AGENT to read the SIC codes from EDGAR")
    bar = Progress("SIC codes", len(wanted))  # (#1120)
    for cik in wanted:
        headers = {"User-Agent": os.environ["SEC_USER_AGENT"]}
        url = EDGAR_URL.format(cik=int(cik))
        request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
        with urllib.request.urlopen(request, timeout=30) as reply:  # noqa: S310 (as above)
            got[cik] = int(json.load(reply).get("sic") or 0)
        SIC_CACHE.write_text(json.dumps(got, sort_keys=True))
        bar.step()
        time.sleep(0.15)  # the SEC asks for no more than ten requests a second
    return {c: got[c] for c in ciks}


def _when(text: str) -> datetime:
    """A bar's time.

    Args:
        text: Its ISO time.

    Returns:
        The time, in UTC when it has no zone.
    """
    got = datetime.fromisoformat(text)
    return got if got.tzinfo else got.replace(tzinfo=UTC)


def _filings(store: Store, cik: str, field: str) -> list[Filing]:  # pragma: no cover
    """A field's 10-K values from the store.

    Args:
        store: The store.
        cik: The firm's CIK.
        field: The field.

    Returns:
        The values.
    """
    out = []
    for line in store.records(Source("sec-xbrl", f"{cik}.{field}")):
        values = line["values"]
        known = datetime.fromtimestamp(values[KNOWN], UTC)
        end = datetime.fromisoformat(line["time"]).date()
        out.append(Filing(end, known, float(values["value"])))
    return out


def firms() -> list[Firm]:  # pragma: no cover (registry and local store)
    """The universe's firms, one a ticker, with their series from the shared store.

    Returns:
        The firms that have a price series and a CIK.
    """
    registry = units.load()
    store = Store(STORE)
    now = datetime.now(UTC)
    tickers = registry.strategies[UNIVERSE].tickers
    # A firm that a new holding company took over has a CIK for each, each with its window
    # (#2531). Its SIC code is the newest CIK's, and its filings are both CIKs' together.
    ciks = {t: parts for t in tickers if (parts := symbols(registry.tickers[t], "sec-xbrl"))}
    sics = sic_codes(sorted({window(parts[-1])[0] for parts in ciks.values()}))
    out = []
    bar = Progress("firms", len(ciks))  # (#1120)
    for t, parts in ciks.items():
        cik = window(parts[-1])[0]
        sources = registry.tickers[t].sources
        price = sources[0]
        index = next((s.symbol for s in sources if s.dataset == "index-history"), None)
        records = store.records(price)
        bars = basis(records, now)
        closes = {
            _when(b.time).date(): float(b.values["Close"]) for b in bars if b.values.get("Close")
        }
        splits = [(_when(b.time), float(b.values[SPLIT])) for b in bars if b.values.get(SPLIT)]
        held = store.bars(Source("index-history", f"{INDEX}.{index}")) if index else []
        member = [(_when(b.time), float(b.values["member"])) for b in held]
        filings = {f: [x for part in parts for x in _filings(store, part, f)] for f in FIELDS}
        out.append(Firm(t, cik, sics[cik], member, closes, splits, filings))
        bar.step()
    return out


def pull_all() -> None:  # pragma: no cover (Modal Volume and providers)
    """Seed the shared store from the Volume, then pull what is new, for every series read."""
    from backtest import seed_cache

    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.tick import pull

    registry = units.load()
    # Each ticker's price, each field of its filings and its membership, as daily series.
    plan = {}
    for t in registry.strategies[UNIVERSE].tickers:
        sources = registry.tickers[t].sources
        plan[(sources[0], DAILY)] = DAILY
        for s in sources:
            if s.dataset == "sec-xbrl":
                for f in FIELDS:
                    plan[(Source(s.dataset, f"{s.symbol}.{f}"), DAILY)] = DAILY
            if s.dataset == "index-history":
                plan[(Source(s.dataset, f"{INDEX}.{s.symbol}"), DAILY)] = DAILY
    # The Volume first, so that the providers are asked only for what is new since.
    shared = Store(STORE)
    seed_cache(shared, plan)
    statuses = pull(shared, FETCHERS, plan, datetime.now(UTC))
    failed = {k: v for k, v in statuses.items() if v not in ("ok", "not due")}
    print(f"pulled {len(statuses)} series, {len(failed)} not ok: {failed}", file=sys.stderr)


def main() -> None:  # pragma: no cover (registry, local store and EDGAR)
    """Fit both multiples by each method at each quarter-end, and write the results."""
    if "--pull" in sys.argv[1:]:
        pull_all()
    universe = firms()
    rng = random.Random(SEED)
    lines: list[dict[str, Any]] = []
    held: list[Row] = []
    days = quarter_ends()
    bar = Progress("quarters", len(days))  # (#1120)
    for day in days:
        at = datetime(day.year, day.month, day.day, 23, 59, tzinfo=UTC)
        rows, seen = [], set()
        for firm in universe:
            got = row(firm, at)
            if got is not None and firm.cik not in seen:
                rows.append(got)
                seen.add(firm.cik)
        held.extend(rows)
        for name in MULTIPLES:
            got = quarter(rows, name, rng) if rows else None
            if got is not None:
                lines.append({"kind": "quarter", "at": day.isoformat(), "multiple": name, **got})
        bar.step()
    out = [summary(lines, n) for n in MULTIPLES]
    out.append({"kind": "missing", "rows": len(held), **missing(held)})
    firms_used = sorted({(r.firm.ticker, r.firm.cik, r.firm.sic) for r in held})
    out.extend({"kind": "firm", "ticker": t, "cik": c, "sic": s} for t, c, s in firms_used)
    OUT.write_text("".join(json.dumps(x) + "\n" for x in [*out, *lines]))
    for x in out[: len(MULTIPLES) + 1]:
        print(json.dumps({k: round(v, 3) if isinstance(v, float) else v for k, v in x.items()}))


if __name__ == "__main__":
    sys.exit(main())
