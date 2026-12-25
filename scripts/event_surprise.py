"""Split the event study's earnings releases by their surprise, and test each group (#3848).

The rules were posted on #3848 before any return was read. In short:

- **The event** is an 8-K Item 2.02 of the catalogue of #3729. Its surprise is the reported EPS
  less the analysts' consensus, from ``alpha-vantage-earnings``. It enters at the first daily open
  after both were public.
- **The groups** split by the sign of the surprise, and by how it compares with the company's
  own last :data:`PAST` surprises.
- **Everything else** is the study of #3729: the hedge, the tests, the costs, the sample and the
  holdout. The new trials and its recorded ones are one family.
- **The macro surprises** of ``release-forecasts`` are counted, and not tested: they are too few.

It needs the catalogue (``scripts/event_catalogue.py``) and the recorded rows of
``scripts/event_study.py``. Then:

    uv run python scripts/event_surprise.py [--holdout | --table]

It writes ``docs/analyses/event-surprise.jsonl``, one line a pair, and prints each one.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from bisect import bisect_right
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as catalogue  # noqa: E402
import event_study as study  # noqa: E402
from event_catalogue import DAY, Event, Reader  # noqa: E402
from event_filings_pull import STAGING  # noqa: E402
from event_study_measures import Panel, hedges  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings.earnings import first_close  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

OUT = study.ROOT / "docs" / "analyses" / "event-surprise.jsonl"
EARNINGS, FORECASTS = "alpha-vantage-earnings", "release-forecasts"
RELEASE = "8-K 2.02"
PAST = 8  # the earlier surprises that say what is usual for a company
UNUSUAL = 1.0  # the standard deviations from its usual surprise that make a group
NEAREST = 5 * DAY  # the most between the reacting closes of an 8-K and of its quarter
BEAT, MEET, MISS = "beat", "meet", "miss"
BETTER, WORSE, SPREAD = "better than usual", "worse than usual", "better less worse"
EXPECTED = {BEAT: 1, MEET: 0, MISS: -1, BETTER: 1, WORSE: -1, SPREAD: 1}
FAMILIES = ("cpi", "payrolls", "fed", "gdp")
REACTION = "reaction session"  # the holding of the check, which isn't a trial

Quarter = tuple[float, float | None]  # the reacting close, and the surprise where there is one


def quarters(lines: Sequence[Mapping[str, Any]]) -> list[Quarter]:
    """A company's reported quarters, in time order.

    Args:
        lines: The lines of its ``alpha-vantage-earnings`` series.

    Returns:
        The quarters. One with no consensus has no surprise.
    """
    latest = {line["time"]: line["values"].get("surprise") for line in lines}
    return sorted((datetime.fromisoformat(t).timestamp(), s) for t, s in latest.items())


def matched(releases: Sequence[Event], reported: Sequence[Quarter]) -> Iterator[Event]:
    """The groups of each of a company's releases.

    Args:
        releases: Its earnings 8-Ks, in time order.
        reported: Its quarters, in time order.

    Yields:
        One event for each group that a release is in. Its size is the surprise, or for the
        groups against the usual, the standard deviations from it.
    """
    used = set()
    for release in releases:
        close = first_close(datetime.fromtimestamp(release.public, UTC))
        gaps = [abs(at - close) for at, _ in reported]
        k = gaps.index(min(gaps)) if gaps else -1
        if k < 0 or gaps[k] > NEAREST or k in used:
            continue
        used.add(k)
        at, surprise = reported[k]
        if surprise is None:
            continue
        public = at if at > close else release.public  # the later report is the safe one
        event = replace(release, public=public, size=surprise)
        yield replace(event, type=BEAT if surprise > 0 else MISS if surprise < 0 else MEET)
        past = [s for _, s in reported[:k] if s is not None][-PAST:]
        if len(past) < PAST or not (sd := statistics.stdev(past)):
            continue
        score = (surprise - statistics.fmean(past)) / sd
        if abs(score) > UNUSUAL:
            yield replace(event, type=BETTER if score > 0 else WORSE, size=score)
            yield replace(event, type=SPREAD, size=score)


def surprises(registry: units.Registry, reader: Reader, events: Sequence[Event],
              opens: Sequence[float]) -> list[Event]:  # fmt: skip
    """Every release's groups, over the companies with a series of surprises.

    Args:
        registry: The registry.
        reader: Reads the series.
        events: The catalogue.
        opens: The sessions' opens, in seconds since 1970.

    Returns:
        The events. The releases are spaced as #3729 spaced them.
    """
    kept = catalogue.spaced((e for e in events if e.type == RELEASE), opens, max(study.HOLDINGS))
    out: list[Event] = []
    for ticker in sorted({e.subject for e in kept}):
        for source in registry.tickers[ticker].sources:
            if source.dataset == EARNINGS:
                mine = [e for e in kept if e.subject == ticker]
                out += matched(mine, quarters(reader.lines(source)))
    return out


def reactions(events: Sequence[Event], panel: Panel, first: str) -> list[dict[str, Any]]:
    """The hedged return of the session that reacts to the news, by group. It can't be traded.

    Args:
        events: The events by group.
        panel: The daily prices, which end where the sample does.
        first: The first day of the sample, YYYY-MM-DD.

    Returns:
        One row a group: the mean from the close before the entry to the entry session's close.
    """
    move, opens = hedges(panel).unexplained(panel.returns()), study.stamps(panel)
    start = bisect_right([d.isoformat() for d in panel.days], first)
    column = {name: n for n, name in enumerate(panel.names)}
    values: dict[str, list[float]] = {name: [] for name in EXPECTED}
    for event in events:
        entry = bisect_right(opens, event.public)
        if start <= entry < len(opens) and np.isfinite(got := move[entry, column[event.subject]]):
            against = event.type == SPREAD and (event.size or 0.0) < 0
            values[event.type].append(-got if against else got)
    return [{"type": name, "holding": REACTION, "expected": EXPECTED[name], "events": len(got),
             "mean": float(np.mean(got)) if got else 0.0}
            for name, got in values.items()]  # fmt: skip


def macro_counts(reader: Reader, first: str, last: str) -> list[dict[str, Any]]:
    """How many surprises each US release has in a sample.

    Args:
        reader: Reads the series.
        first: The first day, YYYY-MM-DD.
        last: The last day.

    Returns:
        One row a release, with no test.
    """
    out = []
    for family in FAMILIES:
        lines = reader.lines(units.Source(FORECASTS, f"{family}.surprise"))
        found = {
            x["time"]: x["values"]["surprise"] for x in lines if first <= x["time"][:10] <= last
        }
        out.append({"type": f"{family} surprise", "holding": "", "events": len(found),
                    "not zero": sum(s != 0 for s in found.values())})  # fmt: skip
    return out


def run(registry: units.Registry, reader: Reader, events: Sequence[Event], first: str,
        last: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:  # fmt: skip
    """The rows of one sample, from prices that end at its last day.

    Args:
        registry: The registry.
        reader: Reads the series.
        events: The catalogue.
        first: The first day.
        last: The last day. No later price is loaded.

    Returns:
        The trials' rows without q-values, then the rows that aren't trials. The latter start with
        every release unsplit, which must equal the rows that #3729 recorded.
    """
    names = catalogue.tickers(registry)
    panel = catalogue.panel(registry, reader, names, last)
    opens = study.stamps(panel)
    spreads = study.spread_of(registry, [*names, catalogue.MARKET])
    groups = surprises(registry, reader, events, opens)
    rows = study.company_rows(groups, panel, spreads, first, (SPREAD,))
    trials = [{**row, "expected": EXPECTED[row["type"]]} for row in rows]
    releases = catalogue.spaced(
        (e for e in events if e.type == RELEASE), opens, max(study.HOLDINGS)
    )
    whole = [{**row, "check": True} for row in study.company_rows(releases, panel, spreads, first)]
    checks = whole + reactions(groups, panel, first) + macro_counts(reader, first, last)
    return trials, checks


def recorded(path: Path) -> list[dict[str, Any]]:
    """The rows of a record.

    Args:
        path: The file.

    Returns:
        The rows.
    """
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def tested(rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """The trials of an earlier study's record.

    Args:
        rows: Its rows.

    Returns:
        The rows with a p-value, less the holdout's and those of a check.
    """
    return [r for r in rows if r["sample"] == "study" and "p" in r and not r.get("check")]


def held_out(out: Path, trials: Callable[[], list[dict[str, Any]]]) -> None:
    """Read the holdout once, for the pairs that passed, and add its rows to the record.

    Args:
        out: The record.
        trials: Runs the holdout and gives every pair's row. It isn't called when the holdout
            stays shut.
    """
    before = recorded(out)
    passed = {study.key(r) for r in before if r.get("found")}
    if not passed or any(r["sample"] == "holdout" for r in before):
        print("The holdout stays shut: no pair passed, or it was read before.")
        return
    lines = [study.rounded({"sample": "holdout", **r}) for r in trials() if study.key(r) in passed]
    with out.open("a", encoding="utf-8") as file:
        file.writelines(lines)
    print("".join(lines), end="")


def record(out: Path, trials: Sequence[dict[str, Any]], checks: Sequence[dict[str, Any]],
           earlier: Sequence[dict[str, Any]]) -> None:  # fmt: skip
    """Judge the trials with the earlier ones as one family, and write the record.

    Args:
        out: The record.
        trials: This study's rows.
        checks: The rows that aren't trials.
        earlier: The earlier studies' trials.
    """
    judged = study.judged([*trials, *earlier])[: len(trials)]
    lines = [study.rounded({"sample": "study", **r}) for r in (*judged, *checks)]
    out.write_text("".join(lines), encoding="utf-8")
    print("".join(lines), end="")
    mine = [r for r in judged if "p" in r]
    print(f"{len(mine)} trials beside {len(earlier)} earlier ones, "
          f"{sum(r['found'] for r in mine)} found at {study.RATE:.0%}, "
          f"{sum(r['clears'] for r in mine)} clear their costs")  # fmt: skip


def options(args: Sequence[str] | None) -> argparse.Namespace:
    """Read the command's options.

    Args:
        args: The command's arguments, or None for ``sys.argv``.

    Returns:
        The options.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--store", type=Path, default=catalogue.STORE)
    parser.add_argument("--staging", type=Path, default=STAGING)
    stores = [STAGING.parent / name for name in (EARNINGS, FORECASTS)]
    parser.add_argument("--surprises", type=Path, nargs="*", default=stores, help="read first")
    parser.add_argument("--first-study", type=Path, default=study.OUT)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--holdout", action="store_true", help="read 2024 onward, once")
    parser.add_argument("--table", action="store_true", help="print the recorded trials")
    return parser.parse_args(args)


def main(args: Sequence[str] | None = None) -> None:
    """Run the split study, or read the holdout for the pairs that passed.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    given = options(args)
    if given.table:
        print(study.table(r for r in recorded(given.out) if not r.get("check")))
        return
    registry = units.load()
    reader = Reader([Store(p) for p in (*given.surprises, given.staging, given.store)])
    events = study.read(given.staging / catalogue.OUT)
    if given.holdout:
        held_out(given.out, lambda: run(registry, reader, events, study.HELD_OUT,
                                        study.HELD_END)[0])  # fmt: skip
        return
    trials, checks = run(registry, reader, events, study.FIRST, study.LAST)
    record(given.out, trials, checks, tested(recorded(given.first_study)))


if __name__ == "__main__":  # pragma: no cover
    main()
