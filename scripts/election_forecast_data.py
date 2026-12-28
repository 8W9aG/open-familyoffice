"""Read the inputs of the paper on election forecasts and prediction markets (#4622).

The inputs are in a local cache, ``~/.cache/open-familyoffice/i4622``, which is never committed:

- ``raw_polls.csv`` and the two ``*_elections.csv``: FiveThirtyEight's polls and its archived
  forecasts, from GitHub.
- ``nyt-*.csv``: the New York Times poll files for 2026, with the time each poll was entered.
- ``president-2024.json``: Wikipedia's table of the 2024 presidential result by state.
- ``markets.json`` and ``candles``: Kalshi's settled 2026 markets and their hourly quotes.

:func:`pull` reads what is missing. Kalshi's requests are paced across the threads.
"""

from __future__ import annotations

import csv
import html
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from labinacan.progress import Progress

from open_familyoffice.data import kalshi_matches
from open_familyoffice.data.markets import kalshi, web

CACHE = Path.home() / ".cache" / "open-familyoffice" / "i4622"
EASTERN = ZoneInfo("America/New_York")
ELECTION = datetime(2026, 11, 3, tzinfo=EASTERN)
GITHUB = "https://raw.githubusercontent.com/fivethirtyeight"
FILES = {
    "raw_polls.csv": f"{GITHUB}/data/master/pollster-ratings/raw_polls.csv",
    **{f"{o}_elections.csv": f"{GITHUB}/checking-our-work-data/master/{o}_elections.csv"
       for o in ("us_senate", "governors")},
    **{f"nyt-{o}.csv": f"https://www.nytimes.com/newsgraphics/polls/{o}.csv"
       for o in ("senate", "governor", "house")},
    "president-2024.json": "https://en.wikipedia.org/w/api.php?action=parse&format=json&prop=text"
    "&page=2024_United_States_presidential_election&section=56",
}  # fmt: skip
WINDOW = timedelta(days=45)  # the quotes kept before the election
PACE = 0.26  # seconds between two requests to Kalshi, below its limit
WORKERS = 8
STATES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA",
    "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
    "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New_Hampshire": "NH",
    "New_Jersey": "NJ", "New_Mexico": "NM", "New_York": "NY", "North_Carolina": "NC",
    "North_Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode_Island": "RI", "South_Carolina": "SC", "South_Dakota": "SD", "Tennessee": "TN",
    "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West_Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}  # fmt: skip
PARTY = re.compile(r"(?:KX)?(SENATE|GOV)(?:PARTY)?-?([A-Z]{2})(S?)-\w+-([A-Z]+)")
_LOCK, _NEXT = threading.Lock(), [0.0]


def _read(url: str, tries: int = 6) -> Any:  # pragma: no cover (network)
    """One of Kalshi's JSON documents, paced across the threads and tried again.

    Args:
        url: The URL.
        tries: The most tries.
    """
    for k in range(tries):
        with _LOCK:
            time.sleep(max(0.0, _NEXT[0] - time.monotonic()))
            _NEXT[0] = time.monotonic() + PACE
        try:
            return kalshi.get(url)
        except urllib.error.HTTPError as error:
            if error.code in (400, 404) or k == tries - 1:
                raise
        except OSError:
            if k == tries - 1:
                raise
        time.sleep(2**k)
    return None


def _series() -> list[dict[str, Any]]:  # pragma: no cover (network)
    """Every market of Kalshi's race series for the Senate, governors and the House."""
    found: set[str] = set()
    for category in ("Elections", "Politics"):
        page = _read(f"{kalshi.URL}/series?category={category}")
        found |= {s["ticker"] for s in page["series"]}
    # The two categories also hold nominations, bills and other votes. Only these names are races.
    shape = re.compile(r"(KX)?(SENATE|GOV)(PARTY)?-?[A-Z]{2}S?|KXHOUSERACE")
    names = sorted(s for s in found if shape.fullmatch(s))
    bar = Progress("race series", len(names))

    def one(name: str) -> list[dict[str, Any]]:
        """One series' markets.

        Args:
            name: The series' ticker.
        """
        got = list(kalshi.series_markets(name, _read).values())
        bar.step()
        return got

    with ThreadPoolExecutor(WORKERS) as pool:
        return [m for ms in pool.map(one, names) for m in ms]


def _quotes(record: Mapping[str, Any], path: Path) -> None:  # pragma: no cover (network)
    """Save one market's hourly candles to the day after the election's start.

    Args:
        record: The market's record.
        path: The file to write.
    """
    start = max(datetime.fromisoformat(record["open_time"]), ELECTION - WINDOW)
    asked = {**record, "open_time": start.isoformat()}
    rows = kalshi_matches.candles(asked, ELECTION + timedelta(days=1), _read)
    part = path.with_suffix(".part")
    part.write_text(json.dumps(rows))
    part.replace(path)


def pull() -> None:  # pragma: no cover (network)
    """Read what the cache lacks: the files, Kalshi's race markets and their hourly quotes."""
    folder = CACHE / "candles"
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        if not (CACHE / name).is_file():
            agent = {"User-Agent": "research-fetch/1.0"}
            request = urllib.request.Request(url, headers=agent)  # noqa: S310 (fixed https URLs)
            with urllib.request.urlopen(request, timeout=60) as reply:  # noqa: S310
                (CACHE / name).write_bytes(web.read(reply, url))
    listed = CACHE / "markets.json"
    if not listed.is_file():
        listed.write_text(json.dumps(_series()))
    # A race's two party markets mirror each other, so only the Republican's is read.
    kept = [m for m in json.loads(listed.read_text()) if settled(m) and m["ticker"][-2:] == "-R"]
    paths = {folder / f"{urllib.parse.quote(m['ticker'], safe='')}.json": m for m in kept}
    todo = {p: m for p, m in paths.items() if not p.is_file()}
    bar = Progress("race quotes", len(todo))
    with ThreadPoolExecutor(WORKERS) as pool:
        for _ in pool.map(_quotes, todo.values(), todo):
            bar.step()


def settled(record: Mapping[str, Any]) -> bool:
    """Whether a market is a party's market on a race of November 2026, with a result.

    Args:
        record: The market's record.
    """
    ends = datetime.fromisoformat(record["close_time"])
    late = datetime(2026, 11, 3, tzinfo=UTC) <= ends <= datetime(2026, 12, 27, tzinfo=UTC)
    return late and record.get("result") in ("yes", "no")


def rows(name: str) -> list[dict[str, str]]:  # pragma: no cover (local cache)
    """The rows of one cached CSV file.

    Args:
        name: The file's name.
    """
    with (CACHE / name).open(encoding="utf-8", newline="") as lines:
        return list(csv.DictReader(lines))


def lean_2024(page: Mapping[str, Any]) -> dict[str, float]:
    """Each state's 2024 presidential margin less the country's, Republican less Democratic.

    Args:
        page: Wikipedia's parse reply for the table of results by state.

    Returns:
        The lean in points, by the state's postal code.

    Raises:
        ValueError: The table lacks a state or the national total.
    """
    margin: dict[str, float] = {}
    for row in re.findall(r"(?s)<tr.*?</tr>", page["parse"]["text"]["*"]):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"(?s)<t[hd].*?</t[hd]>", row)]  # fmt: skip
        name = re.sub(r"\[.*?\]|†", "", cells[0]).strip().replace(" ", "_") if cells else ""
        shares = [float(c[:-1]) for c in cells if re.fullmatch(r"\d+\.\d+%", c)]
        if (name in STATES or name == "Total") and len(shares) >= 2:
            margin[STATES.get(name, "US")] = shares[0] - shares[1]
    if set(margin) != {*STATES.values(), "US"}:
        raise ValueError(f"the table lacks {sorted({*STATES.values(), 'US'} - set(margin))}")
    return {s: m - margin["US"] for s, m in margin.items() if s != "US"}


def races(markets: Sequence[Mapping[str, Any]]) -> dict[tuple[str, str], Mapping[str, Any]]:
    """The Republican's market of each Senate and governor race of November 2026.

    The state comes from the market's title, not its ticker. Kalshi's ``SENATELA-26-R`` is the
    race in Kentucky, by its title and its rules. When a race has two markets, this keeps the
    one with the higher volume.

    Args:
        markets: Kalshi's markets.

    Returns:
        The market by (office, state). In 2026 no state held two Senate races.

    Raises:
        ValueError: A market's title names no state.
    """
    out: dict[tuple[str, str], Mapping[str, Any]] = {}
    for record in markets:
        found = PARTY.fullmatch(record["ticker"])
        if not found or not settled(record) or found[4] != "R":
            continue
        office = "senate" if found[1] == "SENATE" else "governor"
        title = record["title"].replace(" ", "_")
        # The longest name first, because "West Virginia" holds "Virginia".
        named = [n for n in sorted(STATES, key=len, reverse=True) if n in title]
        if not named:
            raise ValueError(f"{record['ticker']} names no state: {record['title']}")
        key = (office, STATES[named[0]])
        if key not in out or float(record["volume_fp"]) > float(out[key]["volume_fp"]):
            out[key] = record
    return out
