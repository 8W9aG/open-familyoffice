"""An index's members over time, from the revisions of its Wikipedia article (#865).

A universe chosen from today's index members looks ahead: a stock is in it because it grew
and survived. This module gives each symbol's membership as it was known at each time. The
source is the revision history of Wikipedia's article on the index. Each revision's members
table is the membership as the page showed it then, so it is point in time by construction.

The page lags the index's own changes, often by days or weeks. So a change is known later
than it was announced, never earlier. The S&P 100 page has a members table from December
2008, so membership before then is unknown. Wikipedia's text is under CC BY-SA 4.0.

A revision counts only when its table holds 95 to 110 well-formed symbols. A symbol's change
that is undone within :data:`REVERT` is vandalism, and is skipped. :data:`ALIASES` maps typos
and pure renames of one company to its current symbol, such as FB to META.
"""

from __future__ import annotations

import functools
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Any

from labinacan.progress import quiet

from open_familyoffice.data.markets import web
from open_familyoffice.storage import symbol_windows
from open_familyoffice.store.store import KNOWN, Bar

API = "https://en.wikipedia.org/w/api.php"
ARTICLES = {"sp100": "S&P 100"}  # each index's Wikipedia article
# Each index's companies, about: the S&P 100 has 100, and its table 101 symbols with GOOG (#1058).
COMPANIES = {"sp100": 100}
SIZE = (95, 110)  # the fewest and most symbols a members table may have
REVERT = timedelta(days=2)  # a change undone within this is vandalism, not the index
WAITS = (0, 30, 60, 120, 240)  # seconds to wait before each try, when Wikipedia says 429
PAUSE = 3  # seconds between pages of revisions, as Wikipedia asks of clients
SYMBOL = re.compile(r"[A-Z]{1,5}(?:[.-][A-Z])?")
# A typo, or a company that only changed its symbol, to the symbol it has now.
# Each rename keeps its SEC CIK (#890): Kraft Foods became Mondelez, United Technologies RTX,
# and Sara Lee Hillshire. The page's "CTS" row names Cognizant, whose symbol is CTSH.
ALIASES = {"APPL": "AAPL", "HONA": "HON", "BRK-B": "BRK.B", "FB": "META", "PCLN": "BKNG",
           "BK": "BNY", "KFT": "MDLZ", "UTX": "RTX", "SLE": "HSH", "CTS": "CTSH"}  # fmt: skip
FIELD = "member"  # a bar's field: 1 while the symbol is a member, else 0
KEEP = timedelta(hours=1)  # how long one pull's history serves the next symbols' pulls
CONTINUE = ("continue", "rvcontinue")  # the continuation keys the API returns for revisions
EVERY = 400  # the revisions between two progress lines: 20 pages of 20 (#1120)
_kept: dict[str, tuple[datetime, list[Revision]]] = {}  # each index's history, with when read


@dataclass(frozen=True)
class Revision:
    """One revision of an article: when it was saved, and the members its table lists."""

    time: datetime
    members: frozenset[str]


def members(text: str) -> frozenset[str] | None:
    """The symbols in a revision's members table, or None when it has no sound table.

    Args:
        text: The revision's wikitext.

    Returns:
        The symbols, each through :data:`ALIASES`, or None.
    """
    start = text.find("! Symbol")
    if start < 0:
        return None
    found = []
    for row in text[start : text.find("|}", start)].split("|-")[1:]:
        cells = [line for line in row.strip().split("\n") if line.startswith("|")]
        if cells:
            found.append(_cell(cells[0][1:].split("||")[0]))
    found = [s for s in found if s]
    if not SIZE[0] <= len(found) <= SIZE[1] or not all(SYMBOL.fullmatch(s) for s in found):
        return None
    return frozenset(ALIASES.get(s, s) for s in found)


def _cell(text: str) -> str:
    """A table cell's plain text: templates, links and tags taken out.

    Args:
        text: The cell's wikitext.

    Returns:
        The text, stripped.
    """
    text = re.sub(r"\{\{[^|}]*\|([^}|]*)[^}]*\}\}", r"\1", text)  # {{NyseSymbol|XOM}} to XOM
    text = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", text)  # [[a|b]] to b
    return re.sub(r"<[^>]*>", "", text).strip()


def history(revisions: Sequence[tuple[datetime, str]]) -> list[Revision]:
    """The sound revisions: those with a sound members table, in time order.

    Args:
        revisions: Each revision's time and wikitext.

    Returns:
        The revisions whose tables count.
    """
    return sorted((Revision(t, m) for t, text in revisions if (m := members(text)) is not None),
                  key=lambda r: r.time)  # fmt: skip


def bars(kept: Sequence[Revision], symbol: str) -> list[Bar]:
    """One symbol's membership: a bar at the first revision and at each one that changes it.

    A change that the next change undoes within :data:`REVERT` is vandalism, and is left out.

    Args:
        kept: The sound revisions (:func:`history`).
        symbol: The symbol, as the index lists it now.

    Returns:
        The bars, each with :data:`FIELD` 1 or 0, known at its revision's time.
    """
    changes: list[tuple[datetime, float]] = []
    for r in kept:
        member = float(symbol in r.members)
        if changes and member == changes[-1][1]:
            continue
        # This change undoes the one before it, soon after: drop both.
        if len(changes) > 1 and r.time - changes[-1][0] < REVERT:
            changes.pop()
            continue
        changes.append((r.time, member))
    return [Bar(t.isoformat(), {FIELD: v, KNOWN: t.timestamp()}) for t, v in changes]


def _page(query: dict[str, str]) -> dict[str, Any]:
    """One page of the API's answer, waiting and trying again when Wikipedia says 429.

    Args:
        query: The query's parameters.

    Returns:
        The parsed answer.

    Raises:
        urllib.error.HTTPError: Another error, or a 429 after every wait.
    """
    url = f"{API}?{urllib.parse.urlencode(query)}"
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    for k, wait in enumerate(WAITS):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
                answer: dict[str, Any] = json.loads(web.read(response, url))
                return answer
        except urllib.error.HTTPError as error:
            if error.code != 429 or k == len(WAITS) - 1:
                raise
    raise AssertionError("unreachable")  # pragma: no cover  # pragma: no mutate, unreachable


def revisions(article: str) -> list[tuple[datetime, str]]:
    """Every revision of an article: its time and its wikitext.

    Args:
        article: The article's title.

    Returns:
        The revisions, oldest first.

    Raises:
        ValueError: The article ran past :data:`web.MAX_PAGES` pages.
    """
    out: list[tuple[datetime, str]] = []
    more: dict[str, str] = {}
    for _ in range(web.MAX_PAGES):
        query = {
            **{k: v for k, v in more.items() if k in CONTINUE},
            "action": "query", "prop": "revisions", "titles": article, "rvlimit": "20",
            "rvprop": "timestamp|content", "rvslots": "main", "rvdir": "newer",
            "format": "json",
        }  # fmt: skip
        answer = _page(query)
        for r in next(iter(answer["query"]["pages"].values())).get("revisions", []):
            text = r.get("slots", {}).get("main", {}).get("*", "")
            out.append((datetime.fromisoformat(r["timestamp"]), text))
        if "continue" not in answer:
            return out
        _counted(article, len(out))
        more = answer["continue"]
        time.sleep(PAUSE)
    raise ValueError(web.too_many_pages(article))


def _counted(article: str, revisions: int) -> None:
    """Say how many of an article's revisions are read, once every :data:`EVERY` of them (#1120).

    The total isn't known until the last page, so the line gives the count so far.

    Args:
        article: The article.
        revisions: The revisions read so far.
    """
    if revisions % EVERY == 0 and not quiet():
        # Flushing changes when the line shows, not what it says, so no test can tell.
        print(
            f"{article}: {revisions} revisions read", file=sys.stderr, flush=True
        )  # pragma: no mutate, equivalent


def fetch(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one symbol's membership of an index: the ``index-history`` fetcher.

    Args:
        symbol: ``<index>.<symbol>``, such as ``sp100.AAPL``, with an index of :data:`ARTICLES`.
        horizon: Unused: membership has no horizon.
        last: Unused: every pull reads every revision.

    Returns:
        The symbol's bars (:func:`bars`).

    Raises:
        ValueError: The index isn't one of :data:`ARTICLES`.
    """
    del horizon, last  # every pull reads the whole history
    index, _, member = symbol.partition(".")
    if index not in ARTICLES or not member:
        names = ", ".join(ARTICLES)
        raise ValueError(f"{symbol!r} is not <index>.<symbol> with an index of {names}")
    return bars(_history(index, datetime.now(UTC)), member)


def windowed(fetch: Callable[..., list[Bar]]) -> Callable[..., list[Bar]]:
    """An ``index-history`` fetcher that also reads a symbol with a window of dates (#2615).

    Two tickers can share one index symbol, when a new company took over the old company's
    symbol. DuPont's ``DD`` is E. I. du Pont's until 2017 and DuPont de Nemours' from 2019.
    So each ticker names the symbol with its window, ``sp100.DD@..2017-09-05`` and
    ``sp100.DD@2019-06-03..``. The fetcher reads the symbol without the window, and keeps
    only the window's membership (:func:`within`).

    Args:
        fetch: The fetcher, which takes ``<index>.<symbol>``, the horizon and the last bar's time.

    Returns:
        The fetcher of windowed symbols. Its ``__wrapped__`` is ``fetch``.
    """

    @functools.wraps(fetch)
    def run(symbol: str, horizon: str, last: str | None) -> list[Bar]:
        """The membership of the symbol without its window, then only that in its window.

        Args:
            symbol: ``<index>.<symbol>``, with or without a window.
            horizon: The horizon, for ``fetch``.
            last: The time of the series' last bar, or None, for ``fetch``.

        Returns:
            The bars of the window (:func:`within`).
        """
        bare, dated = symbol_windows.split(symbol)
        if bare == symbol:
            return fetch(symbol, horizon, last)
        symbol_windows.window(dated)  # a bad window is refused before any request
        return within(fetch(bare, horizon, last), dated)

    return run


def within(bars: Sequence[Bar], symbol: str) -> list[Bar]:
    """A membership kept to a symbol's window of dates.

    The bars are changes only. A plain clip would lose the state at the window's start. It
    would also never say that the ticker left at the window's end. So:

    - The bars before the first date are dropped. If there are any, a bar at the first date,
      00:00 UTC, carries the state in force then. It is known at the later of that time and
      when the state was known.
    - The bars after the last date are dropped. If the ticker is a member at the last date, a
      bar at 00:00 UTC on the next day says 0. It is known at that time.

    Args:
        bars: The membership, in time order (:func:`bars`).
        symbol: The symbol, with or without a window (:func:`symbol_windows.window`).

    Returns:
        The bars of the window, in time order.
    """
    _, first, last = symbol_windows.window(symbol)
    kept = [b for b in bars if b.time[:10] <= last]
    day = date.fromisoformat(first) if first else date.min
    cut = next((i for i, b in enumerate(kept) if date.fromisoformat(b.time[:10]) >= day),
               len(kept))  # fmt: skip
    out = kept[cut:]
    if cut and not (out and out[0].time.startswith(first)):
        state = kept[cut - 1].values
        start = datetime.fromisoformat(first).replace(tzinfo=UTC)
        known = max(start.timestamp(), state[KNOWN])
        out.insert(0, Bar(start.isoformat(), {FIELD: state[FIELD], KNOWN: known}))
    if out and out[-1].values[FIELD] == 1.0 and last != symbol_windows.LAST:
        end = datetime.fromisoformat(last).replace(tzinfo=UTC) + timedelta(days=1)
        out.append(Bar(end.isoformat(), {FIELD: 0.0, KNOWN: end.timestamp()}))
    return out


def _history(index: str, now: datetime) -> list[Revision]:
    """An index's history, read once and kept for :data:`KEEP`.

    The tick pulls each member as its own series. So the first pull reads the article's
    revisions, and the others within the hour reuse them.

    Args:
        index: The index, one of :data:`ARTICLES`.
        now: The time of the pull.

    Returns:
        The sound revisions (:func:`history`).
    """
    read = _kept.get(index)
    if read is None or now - read[0] >= KEEP:
        read = _kept[index] = (now, history(revisions(ARTICLES[index])))
    return read[1]
