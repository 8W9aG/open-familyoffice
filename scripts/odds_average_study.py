"""Compare a quote's market average from The Odds API with football-data's ``Avg`` (#3594).

``football-odds-dispersion-named-books`` reads football-data's market average ``Avg`` as its
consensus. A paper trade reads The Odds API, which gives each bookmaker's price and no average.
So the tick takes the mean of the quote's bookmakers (``odds_api.average``). This study checks
how close that mean is to football-data's ``Avg`` on the same matches.

football-data's ``fixtures.csv`` gives each upcoming match with ``Avg`` before kick-off. The
study reads it. It pulls The Odds API's odds once for each of the strategy's divisions in it,
with ``regions=uk,eu``. Each pull costs 2 credits. It matches each event to its
football-data row by the division, the kick-off and the team names. Then, for each of three
sets of bookmakers, it compares the quote's mean with ``Avg``:

- **named 4**: the bookmakers that football-data has too (``odds_api.BOOKS``).
- **requested**: the bookmakers that a pull names for 1 credit (``odds_api.REQUESTED``).
- **regions**: every UK and EU bookmaker in the reply, for 2 credits.

Exchanges are never in a mean. For each set, it gives the mean absolute difference in implied
probability and the mean signed difference. It also counts the rule's bets that are the same
as with football-data's ``Avg``. football-data takes its odds on the Tuesday or Friday before
a match, and the pull is later. So the study also compares the prices of the bookmakers in
both sources (:data:`DRIFT_BOOKS`), as the price drift alone.

Run it with ``uv run python scripts/odds_average_study.py``, with ``ODDS_API_KEY`` set. The
reply of each pull is kept under :data:`CACHE`, so a rerun on the same day costs no credit. It
writes :data:`OUT`, one line per set of bookmakers and per division, and prints the table.
"""

from __future__ import annotations

import csv
import difflib
import io
import json
import statistics
import sys
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.strategies.football.pricing import (
    football_odds_dispersion_named_books as rule,
)
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import ALPHA

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "odds-api-market-average.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice" / "odds-average-study"
FIXTURES = "https://football-data.co.uk/fixtures.csv"
MAX_BYTES = 2 * 1024 * 1024  # the most the fixtures file may hold: it is about 100 KB
# The strategy's divisions, and P1, which the live Portugal strategy bets on.
DIVISIONS = ("E0", "E1", "E2", "E3", "D1", "D2", "I1", "I2", "SP1", "SP2", "F2", "G1", "P1")
REGIONS = "uk,eu"  # 2 credits a pull: every bookmaker of both regions
MIN_SIMILAR = 0.5  # the least name similarity, home and away together, for a match
# The bookmakers in both sources, by Odds API key, with the fixtures file's code. football-data's
# BV isn't compared: its prices were 1.6 points from BetVictor's, twice the others' gap.
DRIFT_BOOKS = {"paddypower": "PP", "betfred_uk": "BFD", "skybet": "SKB"}
Pull = Callable[[str], list[dict[str, Any]]]  # a division to The Odds API's events


def fixtures() -> str:
    """football-data's file of upcoming matches.

    Returns:
        The file's text.

    Raises:
        ValueError: The file is over :data:`MAX_BYTES`.
    """
    request = urllib.request.Request(FIXTURES, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        data: bytes = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"fixtures.csv is over {MAX_BYTES} bytes")
    return data.decode("utf-8-sig", errors="replace")  # pragma: no mutate (a codec's case)


def by_division(text: str) -> dict[str, list[dict[str, Any]]]:
    """The fixtures file's matches in each division, as ``football.rows`` gives them.

    Args:
        text: The file's text, whose ``Div`` column names each row's division.

    Returns:
        Each division's rows. A row's odds also have the drift bookmakers'
        (:data:`DRIFT_BOOKS`) prices, which ``football.rows`` doesn't read.
    """
    lines = list(csv.DictReader(io.StringIO(text)))
    found: dict[str, list[dict[str, Any]]] = {}
    for division in dict.fromkeys(line["Div"] for line in lines):
        mine = [line for line in lines if line["Div"] == division]
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(mine[0]))
        writer.writeheader()
        writer.writerows(mine)
        rows = football.rows(buffer.getvalue(), division, "fixtures")
        for row, line in zip(rows, mine, strict=True):
            for code in DRIFT_BOOKS.values():
                for outcome in betting.OUTCOMES:
                    if price := football._number(line.get(f"{code}{outcome}")):
                        row["odds"][f"{code}.{football.PRE}.{outcome}"] = price
        found[division] = rows
    return found


def cached_pull(day: date) -> Pull:
    """A pull of one division's odds with :data:`REGIONS`, kept under :data:`CACHE`.

    Args:
        day: The day of the cache's folder, so that each day pulls once.

    Returns:
        The pull.
    """

    def pull(division: str) -> list[dict[str, Any]]:
        """One division's events, from the day's file, or from one request that fills it.

        Args:
            division: The division's code.

        Returns:
            The reply's events.
        """
        path = CACHE / day.isoformat() / f"{division}.json"
        # A pull costs 2 credits, so a rerun on the same day reads the kept reply.
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
        url = odds_api.URL.format(sport=odds_api.sport(division), endpoint=odds_api.ODDS)
        query = {"regions": REGIONS, "markets": "h2h", "oddsFormat": "decimal", "dateFormat": "iso"}
        events = odds_api.request(url, query)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(events), encoding="utf-8")
        return events

    return pull


def similar(a: str, b: str) -> float:
    """How alike two team names are, from 0 to 1, ignoring case.

    Args:
        a: One name.
        b: The other.

    Returns:
        difflib's ratio, or 1 when one name is a word of the other's, as "Leeds" in
        "Leeds United".
    """
    a, b = a.lower(), b.lower()
    if a in b.split() or b in a.split():
        return 1.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def pair(rows: Sequence[Mapping[str, Any]], events: Sequence[Mapping[str, Any]]
         ) -> list[tuple[Mapping[str, Any], Mapping[str, Any]]]:  # fmt: skip
    """Each fixtures row with its Odds API event: the same kick-off and the most alike names.

    Args:
        rows: One division's fixtures rows, with ``kickoff`` in UTC.
        events: The division's Odds API events, with ``commence_time``.

    Returns:
        ``(row, event)`` for each row whose best event has a mean name similarity of at least
        :data:`MIN_SIMILAR`. An event is paired once.
    """
    found = []
    used: set[str] = set()
    for row in rows:
        same_time = [e for e in events if e["id"] not in used and row["kickoff"] is not None
                     and datetime.fromisoformat(e["commence_time"])
                     == datetime.fromisoformat(row["kickoff"])]  # fmt: skip
        scored = [((similar(row["home"], e["home_team"]) + similar(row["away"], e["away_team"]))
                   / 2, e) for e in same_time]  # fmt: skip
        if scored:
            score, event = max(scored, key=lambda se: se[0])
            if score >= MIN_SIMILAR:
                used.add(event["id"])
                found.append((row, event))
    return found


def books(event: Mapping[str, Any]) -> dict[str, list[float | None]]:
    """Each bookmaker's home, draw and away prices on an event.

    Args:
        event: The Odds API event.

    Returns:
        The prices by the bookmaker's key, for each one with all three.
    """
    return {b["key"]: p for b in event.get("bookmakers", [])
            if (p := odds_api._prices(event, b, two_way=False))}  # fmt: skip


def sets(quoted: Mapping[str, list[float | None]]) -> dict[str, dict[str, list[float | None]]]:
    """The quote's bookmakers in each set that the study compares.

    Args:
        quoted: Each bookmaker's prices (:func:`books`).

    Returns:
        "named 4", "requested" and "regions", each with its bookmakers' prices.
    """
    return {"named 4": {k: v for k, v in quoted.items() if k in odds_api.BOOKS},
            "requested": {k: v for k, v in quoted.items() if k in odds_api.REQUESTED},
            "regions": dict(quoted)}  # fmt: skip


def bets(odds: Mapping[str, float], mean: Sequence[float], played: date) -> set[int]:
    """The outcomes that the rule bets on, with a given consensus.

    Args:
        odds: The match's named prices, keyed as ``betting.Match`` keys them.
        mean: The consensus odds, home, draw and away.
        played: The match's date, which sets whether Pinnacle is read.

    Returns:
        The outcomes bet on, 0 for home, 1 for the draw and 2 for away.
    """
    full = {**odds, **{f"Avg.{football.PRE}.{o}": m for o, m in zip(betting.OUTCOMES, mean,
                                                                       strict=True)}}  # fmt: skip
    match = betting.Match("study", "fixtures", played, "home", "away", None, None, full)
    forecast = rule.forecast(match, ALPHA)
    return {b.outcome for b in forecast.bets} if forecast else set()


def implied_gap(a: Sequence[float], b: Sequence[float]) -> float:
    """The mean absolute difference between two sets of odds' implied probabilities.

    Args:
        a: Home, draw and away odds.
        b: The same from another source.

    Returns:
        The mean of ``|1/a - 1/b|`` over the three outcomes, in percentage points.
    """
    return 100 * statistics.fmean(abs(1 / x - 1 / y) for x, y in zip(a, b, strict=True))


def implied_bias(a: Sequence[float], b: Sequence[float]) -> float:
    """The mean signed difference between two sets of odds' implied probabilities.

    Args:
        a: Home, draw and away odds.
        b: The same from another source.

    Returns:
        The mean of ``1/a - 1/b`` over the three outcomes, in percentage points. It is above 0
        when ``a`` gives the higher probabilities, which are the lower odds.
    """
    return 100 * statistics.fmean(1 / x - 1 / y for x, y in zip(a, b, strict=True))


def _cell() -> dict[str, Any]:
    """An empty cell of :func:`compare`.

    Returns:
        The cell, with each count at 0 and each list empty.
    """
    return {"matches": 0, "gap": [], "bias": [], "bets": 0, "same": 0, "new": 0, "books": []}


def compare(rows: Sequence[Mapping[str, Any]], events: Sequence[Mapping[str, Any]],
            minimum: int) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Each set's agreement with football-data's ``Avg`` over one division's paired matches.

    Args:
        rows: The division's fixtures rows.
        events: The division's Odds API events.
        minimum: The fewest bookmakers that make an average (``odds_api.average``).

    Returns:
        For each set, and for "drift" (each bookmaker of :data:`DRIFT_BOOKS` against itself):
        ``matches``, the paired matches with an average (for "drift", the pairs of prices);
        ``gap``, the mean implied gap in points; ``bias``, the mean signed difference; ``bets``,
        the bets
        with football-data's ``Avg``; ``same``, those that the set's average also makes; and
        ``new``, the set's bets that ``Avg`` doesn't make. ``books`` is the mean count of
        bookmakers in the set's average.
    """
    out: dict[str, dict[str, Any]] = {}
    for row, event in pair(rows, events):
        avg = tuple(row["odds"].get(f"Avg.{football.PRE}.{o}") for o in betting.OUTCOMES)
        if None in avg:
            continue
        quoted = books(event)
        named = {f"{odds_api.BOOKS[k]}.{football.PRE}.{o}": p
                 for k, prices in quoted.items() if k in odds_api.BOOKS
                 for o, p in zip(betting.OUTCOMES, prices, strict=True)}  # fmt: skip
        played = datetime.fromisoformat(row["kickoff"]).date()
        truth = bets(named, avg, played)  # type: ignore[arg-type]
        for name, chosen in sets(quoted).items():
            mean = odds_api.average(chosen, minimum)
            if mean is None:
                continue
            mine = bets(named, mean, played)
            cell = out.setdefault(name, _cell())
            cell["matches"] += 1
            cell["gap"].append(implied_gap(mean, avg))  # type: ignore[arg-type]
            cell["bias"].append(implied_bias(mean, avg))  # type: ignore[arg-type]
            cell["bets"] += len(truth)
            cell["same"] += len(truth & mine)
            cell["new"] += len(mine - truth)
            cell["books"].append(len([k for k in chosen if k not in odds_api.NOT_AVERAGED]))
        for key, code in DRIFT_BOOKS.items():
            theirs = tuple(row["odds"].get(f"{code}.{football.PRE}.{o}") for o in betting.OUTCOMES)
            if key in quoted and None not in theirs:
                cell = out.setdefault("drift", _cell())
                cell["matches"] += 1
                cell["gap"].append(implied_gap(quoted[key], theirs))  # type: ignore[arg-type]
                cell["bias"].append(implied_bias(quoted[key], theirs))  # type: ignore[arg-type]
    for cell in out.values():
        cell["gap"] = round(statistics.fmean(cell["gap"]), 3)
        cell["bias"] = round(statistics.fmean(cell["bias"]), 3)
        cell["books"] = round(statistics.fmean(cell["books"]), 1) if cell["books"] else None
    return out


def table(lines: Sequence[Mapping[str, Any]]) -> str:
    """The study's lines as a Markdown table, with a total for each set.

    Args:
        lines: One line per division and set, with :func:`compare`'s cell.

    Returns:
        The table: each set's matches, mean books, gap, bias, and bets kept and added.
    """
    out = ["| set | matches | books | gap (pp) | bias (pp) | bets with Avg | same | new |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for name in ("named 4", "requested", "regions", "drift"):
        mine = [x for x in lines if x["set"] == name]
        if not mine:
            continue
        n = sum(x["matches"] for x in mine)
        gap = sum(x["gap"] * x["matches"] for x in mine) / n
        bias = sum(x["bias"] * x["matches"] for x in mine) / n
        known = [x for x in mine if x["books"] is not None]
        weight = sum(x["matches"] for x in known)
        count = f"{sum(x['books'] * x['matches'] for x in known) / weight:.1f}" if known else ""
        placed, same, new = (sum(x[k] for x in mine) for k in ("bets", "same", "new"))
        out.append(f"| {name} | {n} | {count} | {gap:.2f} | {bias:+.2f} | {placed} | {same} | "
                   f"{new} |")  # fmt: skip
    return "\n".join(out)


def main(argv: Sequence[str] | None = None, pull: Pull | None = None,
         text: str | None = None, out: Path = OUT) -> str:  # fmt: skip
    """Run the study, write its lines, and give the table.

    Args:
        argv: Unused; the study has no options.
        pull: Pulls a division's events. None means :func:`cached_pull` for today.
        text: The fixtures file's text. None means :func:`fixtures`.
        out: Where the lines go.

    Returns:
        The table.
    """
    del argv
    now = datetime.now(UTC)
    found = by_division(text if text is not None else fixtures())
    pull = pull or cached_pull(now.date())
    lines = []
    for division in DIVISIONS:
        if division not in found:
            print(f"{division}: no match in fixtures.csv", file=sys.stderr)
            continue
        events = pull(division)
        print(f"{division}: {len(found[division])} fixtures, {len(events)} events", file=sys.stderr)
        for name, cell in compare(found[division], events, odds_api.MIN_AVERAGE).items():
            lines.append({"division": division, "set": name, "pulled": now.date().isoformat(),
                          **cell})  # fmt: skip
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines), encoding="utf-8")
    return table(lines)


if __name__ == "__main__":
    print(main(sys.argv[1:]))
