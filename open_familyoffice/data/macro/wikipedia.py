"""Daily page views of a ticker's Wikipedia article, as a measure of attention (#964, #812).

Wikimedia's pageviews API gives an article's daily views on English Wikipedia from
2015-07-01 (:data:`START`). This module reads the views by people (``agent=user``), on every
platform. A ticker names its article in its file (``units.Ticker.wikipedia``).

A view counts against the title that the reader asked for. Views through a redirect count
under the redirect's title, not the article's. A renamed article's views before the rename
stay with its old title. So the series of a title starts at its creation or its last rename.
"""

from __future__ import annotations

import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from typing import Any

from open_familyoffice import __version__
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import Bar

URL = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/"
       "all-access/user")  # fmt: skip
# The User-Agent: the client, its version and the public repository as a contact, which
# Wikimedia's policy asks for (#2426). It holds no personal detail.
AGENT = f"open-familyoffice/{__version__} ({web.REPOSITORY})"
START = date(2015, 7, 1)  # the first day of the pageviews API
OVERLAP = timedelta(days=7)  # how far before the last bar a later pull starts, for revisions
DATASET = "wikipedia-pageviews"  # the dataset's id in the registry
VIEWS = "views"  # a bar's field: the day's views
# The pause before each request. With no contact in its User-Agent, the API answered 429 after
# about 40 requests, even at one a second. Then a tick pulls the rest later.
GAP = 1.0
REST = timedelta(minutes=30)  # how long the fetcher stops asking once the API answers 429
_resting: dict[str, datetime] = {}  # until when the fetcher stops asking, as "until"


class Throttled(Exception):
    """The API answered 429, so this pull, and the rest of the tick's, wait for a later tick."""


Get = Callable[[str], Any]  # reads one URL as JSON


def get(url: str) -> Any:
    """One of the pageviews API's JSON documents, after a pause of :data:`GAP` seconds.

    Args:
        url: The URL.

    Returns:
        The parsed JSON.
    """
    time.sleep(GAP)
    headers = {"User-Agent": AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return json.loads(web.read(response, url))


def bars(items: list[dict[str, Any]], cutoff: date | None = None) -> list[Bar]:
    """Each day's views as a bar at the end of its UTC day.

    Args:
        items: The API's ``items``: each with a ``timestamp`` such as "2026113000" and
            its ``views``.
        cutoff: Optional latest allowed UTC day. A bar after ``cutoff`` raises ValueError.

    Returns:
        The bars, in the API's order.

    Raises:
        ValueError: An item has a non-finite or negative view count, or a day past ``cutoff``.
    """
    out = []
    for item in items:
        day = datetime.strptime(str(item["timestamp"])[:8], "%Y%m%d").date()
        if cutoff is not None and day > cutoff:
            raise ValueError(f"wikipedia item day {day.isoformat()} exceeds {cutoff.isoformat()}")
        views = float(item[VIEWS])
        if not math.isfinite(views) or views < 0:
            raise ValueError(f"wikipedia item views {views!r} is invalid")
        end = datetime.combine(day + timedelta(days=1), clock(), UTC)
        out.append(Bar(end.isoformat(), {VIEWS: views}))
    return out


def fetch(symbol: str, horizon: str, last: str | None, read: Get = get,
          today: date | None = None) -> list[Bar]:  # fmt: skip
    """Pull an article's daily views, from :data:`START` or from a week before the last bar.

    Args:
        symbol: The article's title, such as "Apple_Inc.".
        horizon: Unused: the bars are daily.
        last: The time of the series' last bar, or None for its whole history.
        read: Reads a URL as JSON.
        today: The day of the pull, or None for today in UTC. Only whole days before it
            are read.

    Returns:
        The bars (:func:`bars`). No bars when the API has no views in the range, which it
        says with a 404, as for an unknown title. Any other failed status passes on as the
        reader's ``urllib.error.HTTPError``.

    Raises:
        Throttled: The API answered 429 to this pull, or to one in the last :data:`REST`.
    """
    del horizon  # the bars are daily
    now = datetime.now(UTC)
    if now < _resting.get("until", now):
        raise Throttled(f"{symbol}: the API answered 429, so pulls wait until {_resting['until']}")
    first = START if last is None else datetime.fromisoformat(last).date() - OVERLAP
    first = max(first, START)
    day_today = today or datetime.now(UTC).date()
    end = day_today - timedelta(days=1)
    if end < first:
        return []
    # Equivalent mutant: alphanumerics ('X') are always unquoted by urllib.parse.quote.
    title = urllib.parse.quote(symbol.replace(" ", "_"), safe="")  # pragma: no mutate
    try:
        found = read(f"{URL}/{title}/daily/{first:%Y%m%d}00/{end:%Y%m%d}00")
    except urllib.error.HTTPError as error:
        if error.code == 404:  # no views in the range
            return []
        if error.code == 429:  # throttled: stop asking, and let a later tick pull the rest
            _resting["until"] = now + REST
            raise Throttled(f"{symbol}: the API answered 429") from error
        raise
    return bars(found.get("items", []), cutoff=day_today)
