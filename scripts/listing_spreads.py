"""Write a quoted spread for each stock of the ``new-listings`` basket (#4865).

Most of these stocks listed after 2013, so the SEC's file of 2013 spreads has no row for them.
Their spreads are fitted instead. The fit is a regression over the 961 stocks of that file that
traded over USD 100,000 a day. It explains the log of a stock's mean quoted spread from the logs
of its dollar volume, volatility and price in 2013. Its R² is 0.88.

A stock's spread uses only the bars up to the session of its fee, its last before day 100 from
its listing. So no later price can change it. A stock whose file has a spread keeps that one. A
stock that another strategy trades gets none. A new cost would make that strategy's published
record out of date, and also each portfolio that holds the strategy.

    uv run python scripts/listing_spreads.py <a store with the stocks' prices and fees>
"""

from __future__ import annotations

import argparse
import math
import statistics
import sys
from datetime import UTC, date, datetime
from pathlib import Path

from open_familyoffice import units
from open_familyoffice.data.markets.options import listing_fees
from open_familyoffice.store.store import Bar, Store

SEC_PAGE = "https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security"
PRICES = "alpha-vantage-prices"
BASKET = "new-listings"
CHECKED = "2026-12-30"  # the day of the fit
# The regression: a constant, then the logs of dollar volume, yearly volatility and price.
LEVEL, VOLUME, VOLATILITY, PRICE = 2.31898747, -0.52543411, 0.62674637, 0.13561665
SMEAR = 1.10529  # the mean of the residuals' exponentials, which turns a mean log into a mean
FLOOR_BPS = 2.0  # no fitted spread is under this
DAYS, MOVES = 20, 60  # the sessions of the dollar volume, and the changes of the volatility
YEAR = 252  # sessions in a year


def fitted(dollars: float, volatility: float, price: float) -> float:
    """The quoted spread that the regression gives a stock.

    Args:
        dollars: The mean dollar volume a day.
        volatility: The volatility a year, as a share.
        price: The price, in USD.

    Returns:
        The spread in basis points, to 2 decimals.
    """
    logs = (LEVEL + VOLUME * math.log(dollars) + VOLATILITY * math.log(volatility)
            + PRICE * math.log(price))  # fmt: skip
    return round(max(FLOOR_BPS, math.exp(logs) * SMEAR * 10_000), 2)


def measured(bars: list[Bar], fee: Bar) -> tuple[float, date] | None:
    """A new stock's spread and the day from which it holds.

    Args:
        bars: The stock's daily bars, the oldest first.
        fee: The stock's bar in ``alpha-vantage-listing-fees``.

    Returns:
        The spread in basis points and the listing's date. None when the bars up to the fee's
        session are too few, or show no volume or no move.
    """
    past = [bar.values for bar in bars if bar.time <= fee.time]
    if len(past) <= MOVES:
        return None
    dollars = statistics.mean(v["Close"] * v["Volume"] for v in past[-DAYS:])
    prices = [v["Adj Close"] for v in past[-MOVES - 1 :]]
    moves = [math.log(b / a) for a, b in zip(prices[:-1], prices[1:], strict=True)]
    volatility = statistics.stdev(moves) * math.sqrt(YEAR)
    if not dollars or not volatility:
        return None
    listed = datetime.fromtimestamp(fee.values["listed"], UTC).date()
    return fitted(dollars, volatility, past[-1]["Close"]), listed


def block(bps: float, since: date) -> str:
    """The YAML of a fitted spread.

    Args:
        bps: The spread, in basis points.
        since: The first day that it holds.

    Returns:
        The ``spread`` block, with a comment that says that it is fitted.
    """
    lines = ("# Fitted to the SEC's spreads of 2013 (scripts/listing_spreads.py).", "spread:",
             f"  bps: {bps:g}", f"  since: {since}", f"  source: {SEC_PAGE}",
             f"  checked: {CHECKED}")  # fmt: skip
    return "\n".join(lines) + "\n"


def main() -> int:
    """Write the spread of each stock that has none into its file.

    Returns:
        0.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("store", type=Path, help="a store with the stocks' prices and fees")
    parser.add_argument("--registry", type=Path, default=Path("registry"))
    args = parser.parse_args()
    store, registry = Store(args.store), units.load(args.registry)
    others = {t for s in registry.strategies.values() if BASKET not in s.baskets
              for t in s.tickers}  # fmt: skip
    wrote, missing = 0, []
    for name in registry.baskets[BASKET].members:
        sources = {source.dataset: source for source in registry.tickers[name].sources}
        if (registry.tickers[name].spread or name in others
                or listing_fees.DATASET not in sources):  # fmt: skip
            continue
        fees = store.bars(sources[listing_fees.DATASET])
        found = measured(store.bars(sources[PRICES]), fees[0]) if fees else None
        if found is None:
            missing.append(name)
            continue
        path = args.registry / "tickers" / f"{name}.yaml"
        path.write_text(path.read_text().rstrip("\n") + "\n" + block(*found))
        wrote += 1
    print(f"{wrote} stocks have a fitted spread; none for {', '.join(missing) or 'no stock'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
