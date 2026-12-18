"""FRED's API: every vintage of a series, in parts that FRED allows (#295, #427).

ALFRED, FRED's archive, keeps each value of each observation over the real-time period it
held. One request of observations may span at most 2,000 vintage dates. A daily series has
a new vintage most days, so its whole window is asked for in parts (:func:`windows`).
:func:`merge` joins the periods that a part's start cut. ``fetchers.fred`` is the fetcher.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import date, timedelta
from typing import Any

from open_familyoffice.data.markets import web  # also installs the redirect rules for every request

URL = "https://api.stlouisfed.org/fred/series/observations"
# FRED's whole real-time window: every vintage, as ALFRED keeps them (#295).
ALL = {"realtime_start": "1776-07-04", "realtime_end": "9999-12-31"}
PAGE = 100_000  # the most observations FRED gives in one request
VINTAGES_URL = "https://api.stlouisfed.org/fred/series/vintagedates"
VINTAGE_PAGE = 10_000  # the most vintage dates FRED lists in one request
# The vintage dates one request of observations spans at most. FRED allows 2,000, and
# refuses more with HTTP 400, as a daily series with a vintage most days, such as DGS10,
# has (#427). A window from a vintage date counts one date more than the list gives it.
SPAN = 1999


def _get(path_url: str, query: dict[str, str]) -> dict[str, Any]:
    """One request to FRED's API.

    Args:
        path_url: The endpoint.
        query: The query, the key among it.

    Returns:
        The reply's JSON.

    Raises:
        ValueError: The reply is larger than ``web.MAX_BYTES``.
    """
    url = f"{path_url}?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        reply: dict[str, Any] = json.loads(web.read(response, path_url))
    return reply


def vintages(symbol: str, key: str) -> list[str]:
    """Every date on which a FRED series had a new vintage, in order.

    Args:
        symbol: FRED's series id.
        key: The API key.

    Returns:
        The dates, as YYYY-MM-DD.

    Raises:
        ValueError: FRED sends no short page in ``web.MAX_PAGES`` pages.
    """
    found: list[str] = []
    for _ in range(web.MAX_PAGES):
        query = {"series_id": symbol, "api_key": key, "file_type": "json",
                 "limit": str(VINTAGE_PAGE), "offset": str(len(found))}  # fmt: skip
        page = _get(VINTAGES_URL, query)["vintage_dates"]
        found += page
        if len(page) < VINTAGE_PAGE:
            return found
    raise ValueError(web.too_many_pages(f"{symbol} vintages"))


def windows(dates: list[str]) -> list[tuple[str, str]]:
    """The real-time windows to ask for, each spanning at most :data:`SPAN` vintages.

    The first starts at :data:`ALL`'s start and the last ends at its end. Each other
    one starts on a vintage date and ends the day before the next window starts.

    Args:
        dates: The series' vintage dates, in order (:func:`vintages`).

    Returns:
        Each window's first and last day, as YYYY-MM-DD.
    """
    starts = [ALL["realtime_start"], *dates[SPAN::SPAN]]
    ends = [(date.fromisoformat(d) - timedelta(days=1)).isoformat() for d in starts[1:]]
    pairs = zip(starts, [*ends, ALL["realtime_end"]], strict=True)  # pragma: no mutate, equivalent
    return list(pairs)


def pages(symbol: str, key: str, start: str, end: str) -> list[dict[str, str]]:
    """Every observation of a FRED series in one real-time window, page by page.

    Args:
        symbol: FRED's series id.
        key: The API key.
        start: The window's first day.
        end: Its last day.

    Returns:
        FRED's rows: "date", "value", "realtime_start" and "realtime_end".

    Raises:
        ValueError: FRED sends no short page in ``web.MAX_PAGES`` pages.
    """
    rows: list[dict[str, str]] = []
    for _ in range(web.MAX_PAGES):
        query = {"series_id": symbol, "api_key": key, "file_type": "json",
                 "realtime_start": start, "realtime_end": end,
                 "limit": str(PAGE), "offset": str(len(rows))}  # fmt: skip
        page = _get(URL, query)["observations"]
        rows += page
        if len(page) < PAGE:
            return rows
    raise ValueError(web.too_many_pages(f"{symbol} observations"))


def merge(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Join the parts of a real-time period that a window's start cut in two.

    FRED gives each value of an observation once, over the whole period it held. So two
    rows of one date, with one value, where one starts the day after the other ends, are
    one period cut by a window. The first row is kept, and its period runs on.

    Args:
        rows: FRED's rows from every window.

    Returns:
        The rows, by date and then real-time start, with each cut period joined.
    """
    out: list[dict[str, str]] = []
    for row in sorted(rows, key=lambda o: (o["date"], o["realtime_start"])):
        last = out[-1] if out else None
        after = (
            (date.fromisoformat(last["realtime_end"]) + timedelta(days=1)).isoformat()
            if last and last["realtime_end"] != ALL["realtime_end"]
            else None
        )
        if (
            last
            and last["date"] == row["date"]
            and last["value"] == row["value"]
            and after == row["realtime_start"]
        ):
            out[-1] = {**last, "realtime_end": row["realtime_end"]}
        else:
            out.append(row)
    return out
