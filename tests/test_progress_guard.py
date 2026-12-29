"""Every fetcher reports its progress, or says why it needn't (#1120).

A pull that reads many documents must say how far it is, so a slow one is never silent. A
fetcher's module reports through ``labinacan.progress``, or is listed below with its reason.
A new fetcher fails here until it does one or the other.
"""

import functools
import inspect

from open_familyoffice.data.markets.fetchers import FETCHERS

# The modules whose fetchers read one document, or one short listing, for each series. The
# tick's own line for each series (``tick.pull``, #1150) is their progress.
MARKETS = "open_familyoffice.data.markets"
MACRO = "open_familyoffice.data.macro"
QUICK = {
    f"{MARKETS}.fetchers": "Yahoo, FRED, Alpha Vantage, EDGAR's submissions, XBRL facts and "
                           "the macro calendar: one request or a few for a series. sec-edgar's "
                           "spin-off reader reports from spinoffs.py",
    f"{MARKETS}.options.listing_fees": "a stock's prices, the bill's yield and one chain: three "
                                       "requests for a series",
    f"{MACRO}.cot": "one query of the CFTC's API for a series, and the schedule page once an "
                    "hour",
    f"{MARKETS}.alpha_vantage_prices": "one request of Alpha Vantage's for a series",
    f"{MARKETS}.alpha_vantage_dividends": "one request of Alpha Vantage's for a series",
    f"{MARKETS}.alpha_vantage_earnings": "one request of Alpha Vantage's for a series",
    f"{MARKETS}.calendars.alpha_vantage": "one request of Alpha Vantage's for a calendar",
    f"{MARKETS}.cups": "two files of a few MB, read once an hour for every team",
    f"{MACRO}.cleveland_nowcast": "one file of 8 MB for a series",
    f"{MARKETS}.aqr": "one of the AQR library's files for a series",
    f"{MARKETS}.options.cboe_indices": "one of Cboe's files of about 230 KB for a series",
    f"{MARKETS}.french_library": "one of the French library's files for a series",
    f"{MARKETS}.kalshi": "one market's rules and its pages of trades. A series reports each "
                         "market from prediction_series.py",
    f"{MARKETS}.polymarket": "one market's pages of trades. A series reports each market from "
                             "prediction_series.py",
    f"{MARKETS}.polymarket_prices": "one market's spans of 14 days, about 20 for a year. A "
                                    "series reports each market from prediction_series.py",
    f"{MARKETS}.wallets.positions": "one wallet's pages of positions. The script that pulls "
                                    "many wallets reports each one",
    f"{MARKETS}.insider_owners": "it reads its filings through insiders.read, which reports "
                                 "each quarter",
    f"{MACRO}.wikipedia": "one request for a series",
    "open_familyoffice.property.mortgage": "one small CSV file of the Bank of England's",
}  # fmt: skip


def _modules():
    for name, fetch in sorted(FETCHERS.items()):
        fetch = getattr(fetch, "__wrapped__", fetch)  # an SEC fetcher reads windows (#2531)
        fn = fetch.func if isinstance(fetch, functools.partial) else fetch
        yield name, inspect.getmodule(fn)


def test_every_fetcher_reports_its_progress_or_is_quick():
    silent = [f"{name} ({module.__name__})" for name, module in _modules()
              if module.__name__ not in QUICK
              and "labinacan.progress" not in inspect.getsource(module)]  # fmt: skip
    assert not silent, f"these fetchers read many documents with no progress line: {silent}"


def test_every_quick_module_still_backs_a_fetcher():
    backing = {module.__name__ for _, module in _modules()}
    assert set(QUICK) <= backing, f"remove from QUICK: {sorted(set(QUICK) - backing)}"
