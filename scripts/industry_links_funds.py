"""Which funds could stand in for the French industries? (#3887).

The 49 portfolios cannot be traded. For each fund that follows one US industry, this script
gives the correlation of its monthly return with its portfolio's. The months start in August
2010, or with the fund's first full month. It adds the rows to the paper's results, after
``scripts/industry_links_study.py`` has written them:

    uv run python scripts/industry_links_funds.py --store <store> [--pull]
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from open_familyoffice.data.markets.fetchers import yahoo
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

PAPER = Path(__file__).resolve().parents[1] / "papers" / "industry-links-after-publication"
# One fund for each portfolio that has one, chosen by its index before its return was read.
FUNDS = {
    "Food": "PBJ",
    "Fun": "PEJ",
    "Hlth": "IHF",
    "MedEq": "IHI",
    "Drugs": "XPH",
    "Cnstr": "ITB",
    "Steel": "SLX",
    "Autos": "CARZ",
    "Aero": "ITA",
    "Gold": "GDX",
    "Mines": "XME",
    "Oil": "XLE",
    "Util": "XLU",
    "Telcm": "IYZ",
    "Softw": "IGV",
    "Chips": "SMH",
    "Trans": "IYT",
    "Rtail": "XRT",
    "Banks": "KBE",
    "Insur": "KIE",
    "Fin": "IAI",
    "Chems": "XLB",
}
FIRST = "2010-08"
MONTHS = 24  # the fewest common months that give a row


def monthly(bars: Sequence[tuple[str, float]], levels: bool) -> dict[str, float]:
    """Compound a daily series into months.

    Args:
        bars: Each day and its value, in order.
        levels: True when the values are prices, and False when they are returns.

    Returns:
        Each month's return. A series of prices has none for its first month.
    """
    out: dict[str, float] = {}
    if levels:
        last = {day[:7]: price for day, price in bars}
        months = list(last)
        return {b: last[b] / last[a] - 1 for a, b in zip(months, months[1:], strict=False)}
    for day, value in bars:
        out[day[:7]] = (1 + out.get(day[:7], 0.0)) * (1 + value) - 1
    return out


def matched(
    name: str, fund: str, industry: dict[str, float], traded: dict[str, float]
) -> dict[str, Any] | None:
    """Compare a fund with its portfolio.

    Args:
        name: The portfolio.
        fund: The fund's ticker.
        industry: The portfolio's monthly returns.
        traded: The fund's monthly returns.

    Returns:
        The row, or None with fewer than :data:`MONTHS` common months.
    """
    both = sorted(m for m in industry.keys() & traded.keys() if m >= FIRST)
    if len(both) < MONTHS:
        return None
    r = np.corrcoef([industry[m] for m in both], [traded[m] for m in both])[0, 1]
    return {
        "row": "fund",
        "portfolio": name,
        "fund": fund,
        "first": both[0],
        "months": len(both),
        "correlation": round(float(r), 4),
    }


def main(args: Sequence[str] | None = None) -> None:
    """Add the funds' rows to the results, in place of any earlier ones.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--pull", action="store_true", help="pull the funds' prices first")
    parser.add_argument("--paper", type=Path, default=PAPER)
    given = parser.parse_args(args)
    store, rows = Store(given.store), []
    for name, fund in FUNDS.items():
        prices = Source("yahoo-finance", fund)
        if given.pull:
            store.record(prices, yahoo(fund, "daily", None), datetime.now(UTC))
            print(f"{fund}: {len(store.bars(prices))} days")
        returns = [
            (b.time, b.values["value"])
            for b in store.bars(Source("french-library", f"ind49.{name}"))
        ]
        closes = [(b.time, b.values["Adj Close"]) for b in store.bars(prices)]
        if row := matched(name, fund, monthly(returns, False), monthly(closes, True)):
            rows.append(row)
    # The study writes the same file, so only the funds' own rows may be replaced here.
    out = given.paper / "results.jsonl"
    kept = [line for line in out.read_text("utf-8").splitlines() if '"row": "fund"' not in line]
    out.write_text("\n".join([*kept, *map(json.dumps, rows)]) + "\n", encoding="utf-8")
    for row in rows:
        print(f"{row['portfolio']:6}{row['fund']:6}{row['correlation']:.2f} from {row['first']}")


if __name__ == "__main__":  # pragma: no cover
    main()
