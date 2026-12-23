"""Count The Odds API's credits for a paper trade that decides at the start of ATP matches (#3982).

Such a trade pulls the odds in each hour before a start (``paper_trading.at_start``). This study
runs that rule hour by hour on the starts of past matches, from :data:`FIRST`. ESPN's rows have the
qualifying rounds from that season. It counts two ways to pull:

- **starting**: 1 credit for each tournament with a match in the next hour, as the tick does.
- **all**: 1 credit for each active tournament in each such hour, to compare.

Both count the standing pull of every active tournament too, when no pull came for 24 hours
(``paper_trading.betting.STANDING``). The Odds API has the ATP's big tournaments only. The study
takes those of :data:`SERIES` for them, 24 to 29 a year. A tournament is taken as active from
:data:`LISTED` before its first match to its last one.

``others`` is what the football strategies and AFL's history need in the same month, from
``scripts/odds_credits_study.py``. ``total`` adds it to ``starting``.

Run it with ``uv run python scripts/odds_credits_atp_study.py <store>``. The store is a folder with
``matches/ATP.jsonl``. The study pulls nothing. It writes :data:`OUT` and prints the table.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import odds_credits_study as football_study

from open_familyoffice.data import atp
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import at_start

OUT = football_study.OUT.with_name("odds-api-credits-atp.jsonl")
FIRST = "2022"  # the first season whose rows have the qualifying rounds
SERIES = ("Grand Slam", "Masters 1000", "ATP500")  # the tournaments that The Odds API can have
LISTED = timedelta(days=2)  # how long before its first match a tournament is active
STANDING = timedelta(hours=24)  # the interval of ATP's standing pull
USES = ("starting", "all")


def starts(rows: Iterable[Mapping[str, Any]]) -> dict[str, list[datetime]]:
    """The start of each match of the big tournaments.

    Args:
        rows: The ATP match rows. A tournament is big when one of its rows has a series of
            :data:`SERIES`, because a qualifying round has none.

    Returns:
        The sorted start times by season and tournament. A match with no start time is left out.
    """
    kept = [r for r in rows if r["season"] >= FIRST and r["kickoff"]]
    big = {(r["season"], r["tournament"]) for r in kept if r.get("series") in SERIES}
    found: dict[str, list[datetime]] = defaultdict(list)
    for r in kept:
        if (r["season"], r["tournament"]) in big:
            found[f"{r['season']} {r['tournament']}"].append(datetime.fromisoformat(r["kickoff"]))
    return {name: sorted(times) for name, times in found.items()}


def credits(times: Mapping[str, Sequence[datetime]], every: bool) -> Counter[str]:
    """The credits that the pulls cost, by month.

    Args:
        times: Each tournament's start times (:func:`starts`).
        every: Whether a pull reads each active tournament, and not only those that start.

    Returns:
        The credits by month, such as "2026-04".
    """
    events = sorted(({"id": f"{name} {i}", "sport": name, "kickoff": at.isoformat()}
                     for name, found in times.items() for i, at in enumerate(found)),
                    key=lambda e: e["kickoff"])  # fmt: skip
    spent: Counter[str] = Counter()
    if not events:
        return spent
    first = datetime.fromisoformat(events[0]["kickoff"])
    now, last, at = first.replace(minute=0) - LISTED + football_study.TICK, None, 0
    while at < len(events):
        while at < len(events) and datetime.fromisoformat(events[at]["kickoff"]) <= now:
            at += 1
        near = []
        for event in events[at:]:
            if datetime.fromisoformat(event["kickoff"]) > now + at_start.START_WITHIN:
                break
            near.append(event)
        soon = at_start.starting(near, set(), now)
        active = {name for name, found in times.items() if found[0] - LISTED <= now <= found[-1]}
        standing = bool(active) and (last is None or now - last >= STANDING)
        if soon or standing:
            spent[now.strftime("%Y-%m")] += len(active | soon if every or standing else soon)
            last = now
        now += football_study.HOUR
    return spent


def table(lines: Sequence[Mapping[str, Any]]) -> str:
    """The study's lines as a Markdown table.

    Args:
        lines: One line per month.

    Returns:
        The table: the median and the dearest month of each way to pull, and of the total. The total
        is over the months that ``others`` covers.
    """
    free = football_study.FREE
    out = [f"| credits a month | months | median | dearest month | months over {free} |",
           "|---|---:|---:|---:|---:|"]  # fmt: skip
    names = {"starting": "ATP, the tournaments that start", "all": "ATP, every active tournament",
             "total": "the first row, with football and AFL"}  # fmt: skip
    for use, name in names.items():
        mine = [x for x in lines if x[use] is not None]
        if mine:
            worst = max(mine, key=lambda x: x[use])
            median = statistics.median(x[use] for x in mine)
            out.append(f"| {name} | {len(mine)} | {median:.0f} | {worst[use]} ({worst['month']}) | "
                       f"{sum(x[use] > free for x in mine)} |")  # fmt: skip
    return "\n".join(out)


def main(argv: Sequence[str] | None = None, out: Path = OUT) -> str:
    """Run the study, write its lines, and give the table.

    Args:
        argv: The command line: the store.
        out: Where the lines go.

    Returns:
        The table.
    """
    parser = argparse.ArgumentParser(description="Credits of The Odds API on past ATP starts.")
    parser.add_argument("store", type=Path, help="a store with matches/ATP.jsonl")
    root = parser.parse_args(argv).store
    times = starts(football.read(root, atp.DIVISION, datetime.now(UTC)))
    spent = {use: credits(times, use == "all") for use in USES}
    text = football_study.OUT.read_text(encoding="utf-8")
    others = {x["month"]: x["total"] for x in map(json.loads, text.splitlines())
              if x["within"] == football_study.WITHIN[0]}  # fmt: skip
    lines = []
    for month in sorted(spent["all"]):
        line = {use: spent[use][month] for use in USES}
        other = others.get(month)
        lines.append({"month": month, **line, "others": other,
                      "total": None if other is None else other + line["starting"]})  # fmt: skip
    out.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    return table(lines)


if __name__ == "__main__":
    print(main())
