"""Write the S&P 100 tickers' quoted spreads into the registry (#2302).

The SEC publishes each US stock's spreads for each trading day of 2013, as a ZIP of daily CSV
files (:data:`SEC_PAGE`). A ticker's spread is the median of its daily time-weighted relative
quoted spreads, the column :data:`COLUMN`. The companies are matched by hand, because a symbol
can pass to another company. :data:`SYMBOLS_2013` names the tickers that had another symbol in
2013. :data:`STAND_INS` names the ones with no row of their own. They take the 95th percentile
of the quoted spreads of S&P 500 stocks in December 2015 (Hagströmer 2019, Table 1).

Download the ZIP with the contact that the SEC asks for (``SEC_USER_AGENT``), then run:

    uv run python scripts/sp100_spreads.py <the ZIP>
"""

from __future__ import annotations

import argparse
import csv
import io
import statistics
import sys
import zipfile
from collections.abc import Iterable, Mapping
from pathlib import Path

from open_familyoffice import units

SEC_PAGE = "https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security"
STUDY = "https://www.hec.edu/sites/default/files/documents/overestEspr-v12.pdf"
COLUMN = "TWRQSpread"  # the time-weighted quoted spread, as a share of the price
SINCE = "2013-01-01"  # the first year of the SEC's file
CHECKED = "2026-12-08"  # the day both sources were read
STAND_IN_BPS = 9.13  # Hagströmer (2019), Table 1, quoted spread, 95th percentile

# A ticker, and the symbol that its company, or the one it succeeds, had in 2013.
SYMBOLS_2013 = {
    "AA.OLD": "AA",
    "AGN": "ACT",  # Allergan plc was Actavis. AGN in 2013 was Allergan, Inc.
    "BKNG": "PCLN",
    "BNY": "BK",
    "BRK-B": "BRK.B",
    "CL.N": "CL",
    "DD.OLD": "DD",
    "GOOG": "GOOG",  # Class A's row: Class C began in 2014
    "GOOGL": "GOOG",
    "LIN": "PX",  # Linde plc succeeds Praxair. LIN in 2013 was another company.
    "META": "FB",
    "RTX": "UTX",
    "WBA": "WAG",
}
# No row in the file, or a row of another company: DD, DELL, DOW and SNDK.
STAND_INS = frozenset(
    [
        "ACN",
        "AMT",
        "ANET",
        "AVGO",
        "COV",
        "DD",
        "DELL",
        "DOW",
        "DWDP",
        "GEV",
        "KHC",
        "PLTR",
        "PYPL",
        "SLB",
        "SNDK",
        "SPG",
        "UBER",
        "WY",
    ]
)
ENDED = frozenset({"HSH", "MER"})  # their prices end before SINCE, so they need no quote


def medians(archive: Path) -> dict[str, float]:
    """Each symbol's median daily quoted spread in the SEC's file.

    Args:
        archive: The SEC's ZIP, with one CSV file a day.

    Returns:
        Each symbol's spread, in basis points.
    """
    days: dict[str, list[float]] = {}
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            if name.endswith(".csv"):
                for row in csv.DictReader(io.StringIO(z.read(name).decode())):
                    days.setdefault(row["Ticker"].strip(), []).append(float(row[COLUMN]) * 10_000)
    return {symbol: statistics.median(values) for symbol, values in days.items()}


def quotes(tickers: Iterable[str], found: Mapping[str, float]) -> dict[str, tuple[float, str]]:
    """Each ticker's spread and the page that states it.

    Args:
        tickers: The registry's ticker ids.
        found: Each 2013 symbol's spread in basis points, from :func:`medians`.

    Returns:
        Each ticker's spread in basis points, to 2 decimals, and its source. A ticker in
        :data:`ENDED` has none.

    Raises:
        KeyError: A ticker has no row in the file and is not in :data:`STAND_INS`.
    """
    out = {}
    for ticker in sorted(set(tickers) - ENDED):
        if ticker in STAND_INS:
            out[ticker] = (STAND_IN_BPS, STUDY)
        else:
            out[ticker] = (round(found[SYMBOLS_2013.get(ticker, ticker)], 2), SEC_PAGE)
    return out


def with_spread(text: str, bps: float, source: str) -> str:
    """A ticker's YAML with its ``spread`` block set.

    Args:
        text: The file's text.
        bps: The spread, in basis points.
        source: The page that states it.

    Returns:
        The text with the block at its end. An old block is dropped.
    """
    kept, inside = [], False
    for line in text.splitlines():
        inside = line == "spread:" or (inside and line.startswith(" "))
        if not inside:
            kept.append(line)
    kept += ["spread:", f"  bps: {bps:g}", f"  since: {SINCE}", f"  source: {source}",
             f"  checked: {CHECKED}"]  # fmt: skip
    return "\n".join(kept) + "\n"


def universe(registry: units.Registry) -> set[str]:
    """Every ticker of the strategies that trade the S&P 100's members.

    Args:
        registry: The loaded registry.

    Returns:
        The tickers of each strategy that trades 20 or more tickers, Apple among them.
    """
    return {t for s in registry.strategies.values()
            if len(s.tickers) >= 20 and "AAPL" in s.tickers for t in s.tickers}  # fmt: skip


def main() -> int:
    """Write each ticker's spread into its file.

    Returns:
        0.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("archive", type=Path, help="the SEC's ZIP of 2013 spreads")
    parser.add_argument("--registry", type=Path, default=Path("registry"))
    args = parser.parse_args()
    found = quotes(universe(units.load(args.registry)), medians(args.archive))
    for ticker, (bps, source) in found.items():
        path = args.registry / "tickers" / f"{ticker}.yaml"
        path.write_text(with_spread(path.read_text(), bps, source))
    print(f"{len(found)} tickers have a quoted spread")
    return 0


if __name__ == "__main__":
    sys.exit(main())
