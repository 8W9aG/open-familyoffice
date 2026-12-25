"""The private data of the causal filter study (#3787), as arrays.

Each store was already on this machine. Nothing here pulls or publishes a value.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gdelt_volume_model as gm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.costs import cash  # noqa: E402
from open_familyoffice.data.markets.actions import total_returns  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

CACHE = Path.home() / ".cache" / "open-familyoffice"
STOCKS = CACHE / "backtests" / "accruals-sp100"  # the stocks' daily bars and DTB3
FUNDS = CACHE / "graph-2754"  # the funds' and the pairs' daily bars
MATCHES = CACHE / "volume-staging" / "football-data" / "matches"
BASKET = "asset-growth-sp100"  # a strategy on the basket of members that still trade
YAHOO = "yahoo-finance"
PAIRS = (("GLD", "SLV"), ("GLD", "DBB"), ("QQQ", "SPY"), ("IWM", "SPY"), ("EFA", "EEM"),
         ("IEF", "TLT"), ("KO", "PEP"), ("XOM", "CVX"), ("HD", "LOW"), ("V", "MA"),
         ("UPS", "FDX"), ("GS", "MS"))  # fmt: skip
ETFS = ("SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "IEF", "GLD", "SLV", "HYG", "VNQ", "USO")

Run = Callable[..., Any]  # takes the days, the columns, the returns, the variances and the bills


def load_prices(
    store: Store, symbols: Sequence[str], day_of: Sequence[date], now: datetime
) -> tuple[np.ndarray, np.ndarray]:  # pragma: no cover (local store)
    """Each ticker's daily total return and Parkinson variance on the trading days.

    Args:
        store: The private store.
        symbols: Yahoo's symbols.
        day_of: The trading days.
        now: The time of the read.

    Returns:
        Two T by N arrays, NaN where a ticker has no value.
    """
    row = {d: i for i, d in enumerate(day_of)}
    returns, ranges = (np.full((len(day_of), len(symbols)), np.nan) for _ in range(2))
    for j, symbol in enumerate(symbols):
        records = store.records(Source(YAHOO, symbol))
        if not records:
            raise SystemExit(f"{symbol}: no bars in {store.root}")
        for time, value in total_returns(records, now, timedelta(days=1)):
            if (i := row.get(time.astimezone(gm.NEW_YORK).date())) is not None:
                returns[i, j] = value
        for r in records:
            day = datetime.fromisoformat(r["time"]).astimezone(gm.NEW_YORK).date()
            v = gm.parkinson(r["values"].get("High", 0.0), r["values"].get("Low", 0.0))
            if day in row and v is not None:
                ranges[row[day], j] = v
    return returns, ranges


def load_matches() -> dict[str, list]:  # pragma: no cover (local store)
    """Each division's matches in date order, the newest record of each."""
    out = {}
    for path in sorted(MATCHES.glob("*.jsonl")):
        kept: dict[tuple[str, str, str], Any] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("home_goals") is not None and r.get("away_goals") is not None:
                kept[r["date"], r["home"], r["away"]] = (
                    r["season"], r["date"], r["home"], r["away"],
                    float(r["home_goals"] - r["away_goals"]))  # fmt: skip
        out[path.stem] = sorted(kept.values(), key=lambda m: m[1:4])
    return out


def market_study(
    root: Path, symbols: Sequence[str], run: Run
) -> Any:  # pragma: no cover (local store)
    """Load one universe on SPY's trading days, and run its study.

    Args:
        root: The store's folder.
        symbols: The tickers. The run picks its columns from them by name.
        run: Takes the days, each ticker's column, the returns, the variances and the bills.

    Returns:
        The study's records and jobs.
    """
    now, store = datetime.now(UTC), Store(root)
    times = [t for t, _ in total_returns(store.records(Source(YAHOO, "SPY")), now,
                                         timedelta(days=1))]  # fmt: skip
    day_of = [t.astimezone(gm.NEW_YORK).date() for t in times]
    bill = cash.bill_returns(Store(STOCKS).records(cash.RISK_FREE), times)
    bills = np.array([bill.get(t, 0.0) for t in times])
    returns, ranges = load_prices(store, symbols, day_of, now)
    return run(day_of, {s: j for j, s in enumerate(symbols)}, returns, ranges, bills)


def stocks() -> tuple[list[str], list[str]]:  # pragma: no cover (local store)
    """The basket's tickers with bars on this machine, and those without."""
    folder, have, absent = STOCKS / "observations" / YAHOO, [], []
    for t in units.load().strategies[BASKET].tickers:
        (have if (folder / f"{t}.jsonl").exists() else absent).append(t)
    return have, absent


def pair_columns(run: Run) -> tuple[list[str], Run]:
    """The pairs' tickers, and ``run`` on each pair's two legs' returns.

    Args:
        run: Takes the days, the first legs' returns, the second legs' and the bills.

    Returns:
        The two last arguments of :func:`market_study`. A run that returns only records gets
        an empty list of jobs.
    """

    def on(day_of: Any, at: dict[str, int], returns: np.ndarray, _: Any, bills: Any) -> Any:
        """Run on the pairs' legs.

        Args:
            day_of: The trading days.
            at: Each ticker's column.
            returns: Every ticker's returns.
            _: The variances, which no pair needs.
            bills: The bills' daily return.

        Returns:
            The run's records and jobs.
        """
        first, second = ([at[p[k]] for p in PAIRS] for k in (0, 1))
        found = run(day_of, returns[:, first], returns[:, second], bills)
        return found if isinstance(found, tuple) else (found, [])

    return sorted({t for p in PAIRS for t in p}), on
