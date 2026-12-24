"""Count the credits of The Odds API that the tick's schedule needs, on past kick-offs (#3598).

The free plan gives 500 credits a month. ``paper_trading.odds_schedule`` pulls a league's odds
only when a match needs a quote before its kick-off. This study runs that rule hour by hour on
past kick-offs of the strategies' 13 divisions. It starts in 2019/20, the first season whose
files give a time. It asks whether each month fits in the plan. It counts these credits:

- **quote**: 1 for each pull that :func:`odds_schedule.due` asks for.
- **close**: 1 for each pull in the hour before a bet's kick-off (``paper_trading.closing``).
- **scores**: 2 for each pull while a bet that has kicked off is open, once in 24 hours.
- **history**: 1 for each pull of AFL at its own interval (``paper_trading.betting.STANDING``).

The bets are those of the two strategies' backtests, at football-data's prices. The Odds API has
fewer bookmakers, so a paper trade bets less often. A bet's score is known
:data:`PLAYED` after its kick-off. Each pull is taken to pass, and to quote each match that has
not started.

Run it with ``uv run python scripts/odds_credits_study.py <store>``. The store is a folder with
the ``matches/`` tables of every division. The study pulls nothing. It writes :data:`OUT`, one line
per schedule and month, and prints the table.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import betting as paper
from open_familyoffice.paper_trading import closing, odds_schedule

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "odds-api-credits.jsonl"
STRATEGIES = ("football-odds-dispersion-named-books", "football-flb-calibration-portugal")
FREE = 500  # the credits that the free plan gives in a month
HOUR = timedelta(hours=1)
TICK = timedelta(minutes=7)  # the tick runs 7 minutes after each hour
PLAYED = timedelta(hours=2, minutes=30)  # how long after its kick-off a match has its score
WITHIN = (24, 48)  # the hours before a kick-off at which a match needs a quote, to compare
BREAK = (6, 7)  # June and July, when most of these leagues don't play


def kickoffs(root: Path, now: datetime) -> dict[str, dict[tuple[str, str, str], datetime]]:
    """Each division's matches that have a kick-off time.

    Args:
        root: The store's root, with ``matches/<division>.jsonl``.
        now: The moment of the reading.

    Returns:
        Each match's kick-off by ``betting.Match.key``, by division.
    """
    registry = units.load()
    held = [d for s in STRATEGIES for d in paper.divisions(registry, registry.strategies[s])]
    return {d: {(r["date"], r["home"], r["away"]): datetime.fromisoformat(r["kickoff"])
                for r in football.read(root, d, now) if r["kickoff"]} for d in held}  # fmt: skip


def placed(root: Path, now: datetime) -> set[tuple[str, str, str]]:
    """The matches that the strategies' backtests bet on.

    Args:
        root: The store's root.
        now: The moment of the reading.

    Returns:
        The key of each match with a bet (``betting.Match.key``).

    Raises:
        ValueError: A strategy has no ``step``.
    """
    registry, found = units.load(), set()
    for sid in STRATEGIES:
        s = registry.strategies[sid]
        if (rule := betting.step_for(s)) is None:
            raise ValueError(f"{sid} has no step")

        def noted(history: Any, upcoming: Any, params: Any, state: Any, rule: Any = rule) -> Any:
            forecasts, state = rule(history, upcoming, params, state)
            found.update(fc.match_key for fc in forecasts if fc.bets)
            return forecasts, state

        betting.replay(betting.load_matches(root, paper.divisions(registry, s), now), noted,
                       s.parameters)  # fmt: skip
    return found


def credits(times: Mapping[Any, datetime], bets: Collection[Any], within: timedelta
            ) -> Counter[tuple[str, str]]:  # fmt: skip
    """The credits that one division's pulls cost, by month and use.

    Args:
        times: Each match's kick-off, by its key.
        bets: The keys of the matches with a bet.
        within: How near to its kick-off a match needs a quote (:func:`odds_schedule.due`).

    Returns:
        The credits by ``(month, use)``, the month as "2026-04" and the use as "quote", "close"
        or "scores".
    """
    ahead = sorted(({"id": key, "kickoff": at.isoformat()} for key, at in times.items()),
                   key=lambda e: e["kickoff"])  # fmt: skip
    if not ahead:
        return Counter()
    ends = sorted(at for key, at in times.items() if key in bets)
    spent: Counter[tuple[str, str]] = Counter()
    done: set[Any] = set()
    last = scored = None
    now = min(times.values()).replace(minute=0) - 3 * odds_schedule.DECIDE_WITHIN + TICK
    while ahead or ends:
        month = now.strftime("%Y-%m")
        while ahead and datetime.fromisoformat(ahead[0]["kickoff"]) <= now:
            done.discard(ahead.pop(0)["id"])
        edge = (now + odds_schedule.DECIDE_WITHIN).isoformat()
        near = []
        for event in ahead:
            if event["kickoff"] > edge:
                break
            near.append(event)
        close = any(now < at <= now + closing.CLOSE_WITHIN
                    and (last is None or last < at - closing.CLOSE_WITHIN)
                    for at in ends)  # fmt: skip
        quote = odds_schedule.due(near, done, last, now, within)
        if quote or close:
            spent[month, "quote" if quote else "close"] += 1
            done |= odds_schedule.quoted({**e, "pulled": now.isoformat()} for e in near)
            last = now
        if ends and ends[0] <= now and (scored is None or now - scored >= paper.SCORES_EVERY):
            spent[month, "scores"] += 2
            ends, scored = [at for at in ends if at + PLAYED > now], now
        now += HOUR
    return spent


def history(month: str) -> int:
    """The credits that AFL's standing pulls cost in a month.

    Args:
        month: The month, such as "2026-04".

    Returns:
        The pulls at its interval, at 1 credit each.
    """
    start = datetime.strptime(month, "%Y-%m").replace(tzinfo=UTC)
    after = (start + timedelta(days=32)).replace(day=1)
    return int((after - start) / paper.STANDING["AFL"])


def table(lines: Sequence[Mapping[str, Any]]) -> str:
    """The study's lines as a Markdown table, one row per schedule.

    Args:
        lines: One line per schedule and month.

    Returns:
        The table: the mean credits of each use and the median total over the months outside
        :data:`BREAK`, the dearest month of all, and the months over :data:`FREE`.
    """
    out = ["| a match needs a quote within | quote | close | scores | history | median month | "
           "dearest month | months over 500 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for hours in dict.fromkeys(x["within"] for x in lines):
        mine = [x for x in lines if x["within"] == hours]
        season = [x for x in mine if int(x["month"][-2:]) not in BREAK]
        uses = " | ".join(f"{statistics.fmean(x[u] for x in season):.0f}"
                          for u in ("quote", "close", "scores", "history"))  # fmt: skip
        worst = max(mine, key=lambda x: x["total"])
        over = sum(x["total"] > FREE for x in mine)
        median = statistics.median(x["total"] for x in season)
        out.append(f"| {hours} hours | {uses} | {median:.0f} | {worst['total']} "
                   f"({worst['month']}) | {over} of {len(mine)} |")  # fmt: skip
    return "\n".join(out)


def main(argv: Sequence[str] | None = None, out: Path = OUT) -> str:
    """Run the study, write its lines, and give the table.

    Args:
        argv: The command line: the store.
        out: Where the lines go.

    Returns:
        The table.
    """
    parser = argparse.ArgumentParser(description="Credits of The Odds API on past kick-offs.")
    parser.add_argument("store", type=Path, help="a store with every division's matches/ table")
    root = parser.parse_args(argv).store
    now = datetime.now(UTC)
    times, bets = kickoffs(root, now), placed(root, now)
    bar = Progress("divisions", len(WITHIN) * len(times))
    lines = []
    for hours in WITHIN:
        spent: Counter[tuple[str, str]] = Counter()
        for found in times.values():
            spent += credits(found, bets, timedelta(hours=hours))
            bar.step()
        for month in sorted({m for m, _ in spent}):
            line = {u: spent[month, u] for u in ("quote", "close", "scores")}
            line["history"] = history(month)
            lines.append({"within": hours, "month": month, **line, "total": sum(line.values())})
    out.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    return table(lines)


if __name__ == "__main__":
    print(main())
