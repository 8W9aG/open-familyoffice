"""Count the null strategies that the climb admits on our own records (#4823).

The rules are in ``null_twins_model.py``, and the plan on #4823 fixed the arms before any run.
The study reads the records in ``backtests/`` and runs no new backtest. It only reports: no
gate, no pool and no verdict reads its result.

Usage::

    uv run python scripts/null_twins_study.py prepare
    uv run python scripts/null_twins_study.py run check
    uv run python scripts/null_twins_study.py run planted --seeds 20
    uv run python scripts/null_twins_study.py run unfloored --seeds 20
    uv run python scripts/null_twins_study.py run only --seeds 20
    uv run python scripts/null_twins_study.py run decoys --seeds 50
    uv run python scripts/null_twins_study.py run regimes --seeds 20
    uv run python scripts/null_twins_study.py run rules --seeds 20
    uv run python scripts/null_twins_study.py report

``prepare`` reads the records once. Each ``run`` appends one row a seed to a file of its own in
the work folder, and skips the seeds that the file has. So the arms can run side by side, and a
run that stops goes on where it was. ``report`` writes :data:`OUT`.
"""

from __future__ import annotations

import argparse
import json
import math
import pickle
import statistics
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.progress import Progress

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import null_twins_model as model  # noqa: E402  (a script beside this one)
import pool_selection_model as rules  # noqa: E402  (a script beside this one)

from open_familyoffice import units  # noqa: E402
from open_familyoffice.commands.climb_pool import CAPS, SINCE  # noqa: E402
from open_familyoffice.pooling import climb_pool, regimes, sleeves  # noqa: E402
from open_familyoffice.pooling.sleeves import Sleeve  # noqa: E402

RECORDS = ROOT / "backtests"
OUT = ROOT / "docs" / "analyses" / "null-twins.json"
WORK = Path.home() / ".cache" / "open-familyoffice" / "null-twins"
RISK = 0.10  # the pool's volatility a year, as the maintainer set on #3483
REPS = 200  # the draws of ``climb-pool``
MOST = 10  # the members that a climb with no floor may take
FAMILY = "null-twins"  # the trials' own family, so that no real pool counts them
START = date(2002, 1, 1)  # the days and dates of the study on #2268
DATES = tuple(date(y, 1, 1) for y in range(2008, 2027))
END = date(2026, 12, 13)
KS = (5, 10, 20)


@dataclass(frozen=True)
class Inputs:
    """What the arms read.

    Attributes:
        found: Every strategy's whole run, by its id.
        kept: The runs that span the climb's window, cut to it.
        days: The climb's calendar.
        series: Each regime's series, by its regime's id, or none when the store lacks one.
    """

    found: dict[str, Sleeve]
    kept: dict[str, Sleeve]
    days: list[str]
    series: dict[str, Any]


def window(found: Mapping[str, Sleeve]) -> tuple[dict[str, Sleeve], list[str]]:
    """The runs that the ``climb-pool`` command keeps, and its calendar.

    Args:
        found: Every strategy's whole run, by its id.

    Returns:
        The runs cut to the window, and the days.
    """
    last = max(v.days[-1] for v in found.values())
    cut = {s: sleeves.since(v, SINCE) for s, v in found.items()}
    kept = {s: v for s, v in cut.items() if v is not None and sleeves.covers(v, SINCE, last)}
    return kept, sleeves.calendar(kept.values())


def prepare(root: Path) -> Inputs:
    """Read every strategy's record, and the regimes' series from the shared cache.

    Args:
        root: The root of the local stores.

    Returns:
        The inputs.
    """
    from open_familyoffice.store.pullcache import shared_store

    ids = [s for s in sorted(units.load().strategies) if not sleeves.is_control(s)]
    found, left = sleeves.load(RECORDS, ids)
    kept, days = window(found)
    store = shared_store(root)
    series = {r.id: regimes.points(store.bars(r.source)) for r in regimes.read()}
    print(f"{len(found)} strategies, {len(left)} with no exposures; {len(kept)} span {days[0]} "
          f"to {days[-1]}; values a regime: { {r: len(v.times) for r, v in series.items()} }",
          flush=True)  # fmt: skip
    return Inputs(found, kept, days, series)


def gridded(found: Mapping[str, Sleeve], inputs: Inputs, gates: bool = False) -> model.Grid:
    """Some runs on the climb's calendar, each at its size.

    Args:
        found: The runs, by id.
        inputs: The study's inputs.
        gates: Whether to add each run gated by each regime.

    Returns:
        The grid.
    """
    cal = climb_pool.calendar_of(found, inputs.days, daily(inputs.days))
    if gates:
        by_source = {r.source: inputs.series[r.id] for r in regimes.read()}
        cal = climb_pool.with_variants(cal, regimes.variants(found, regimes.read(), by_source))
    return model.grid(cal)


def daily(days: Sequence[str]) -> float:
    """The risk target a day.

    Args:
        days: The calendar.

    Returns:
        The target.
    """
    return RISK / math.sqrt(climb_pool.per_year(days))


def terms(inputs: Inputs) -> list[model.Terms]:
    """The climb's terms at each cap, with the draws of ``climb-pool``.

    Args:
        inputs: The study's inputs.

    Returns:
        One for each of ``CAPS``.
    """
    counts = model.drawn(len(inputs.days), REPS, 0)
    return [model.Terms(daily(inputs.days), cap, counts) for cap in CAPS]


Row = dict[str, Any]
Arm = Callable[[int], list[Row]]  # a seed's rows


def climbed(g: model.Grid, steps: Sequence[model.Step]) -> Row:
    """A climb, as a row keeps it.

    Args:
        g: The climb's grid.
        steps: Its steps.

    Returns:
        Its members in order, and at each step the nulls and the real strategies that could join.
    """
    null = np.array([model.is_null(s) for s in g.ids])
    return {"members": [g.ids[s.chosen] for s in steps if s.chosen is not None],
            "able": [[int(s.able[null[list(s.left)]].sum()), int(s.able[~null[list(s.left)]].sum())]
                     for s in steps]}  # fmt: skip


def climbs(inputs: Inputs, *, real: bool, floor: bool) -> Arm:
    """The arms whose twins are candidates.

    Args:
        inputs: The study's inputs.
        real: Whether the real strategies are candidates too.
        floor: Whether a candidate needs its 5% quantile above 0. Without it, a climb stops at
            :data:`MOST` members.

    Returns:
        The arm: a climb at each cap.
    """
    at = terms(inputs)
    base = gridded(inputs.kept, inputs) if real else None

    def run(seed: int) -> list[Row]:
        """One seed's climbs.

        Args:
            seed: The twins' seed.

        Returns:
            One row a cap.
        """
        null = gridded(model.twins(inputs.kept, seed), inputs)
        g = null if base is None else model.beside(base, null)
        return [{"cap": t.cap, **climbed(g, model.climb(g, t, floor=floor,
                                                       most=None if floor else MOST))}
                for t in at]  # fmt: skip

    return run


def decoyed(inputs: Inputs, *, gates: bool) -> Arm:
    """The arms whose twins are scored at each step of the real climb, and never admitted.

    Args:
        inputs: The study's inputs.
        gates: Whether every strategy and twin is also gated by each regime, as
            ``all-kinds-climbed-pool`` was. Then only the cap of 1 runs.

    Returns:
        The arm: the decoys at each step, at each cap.
    """
    real = gridded(inputs.kept, inputs, gates)
    at = terms(inputs)[:1] if gates else terms(inputs)
    real_steps = [model.climb(real, t) for t in at]

    def run(seed: int) -> list[Row]:
        """One seed's decoys.

        Args:
            seed: The twins' seed.

        Returns:
            One row a cap.
        """
        null = gridded(model.twins(inputs.kept, seed), inputs, gates)
        return [{"cap": t.cap, **climbed(real, steps), "steps": model.decoys(real, steps, null, t)}
                for t, steps in zip(at, real_steps, strict=True)]  # fmt: skip

    return run


def check(inputs: Inputs) -> Arm:
    """The check of the fast climb: it gives the steps of ``climb_pool.climb`` on the records.

    Args:
        inputs: The study's inputs.

    Returns:
        The arm. Its seed is the index of a cap.
    """
    cal = climb_pool.calendar_of(inputs.kept, inputs.days, daily(inputs.days))
    g, at = model.grid(cal), terms(inputs)

    def run(seed: int) -> list[Row]:
        """Both climbs at one cap.

        Args:
            seed: The cap's index in ``CAPS``.

        Returns:
            One row, with the members and the largest difference between two scores a year.
        """
        t = at[seed]
        fast = model.climb(g, t)
        slow = climb_pool.climb(cal, t.risk, t.cap, reps=REPS, seed=0)
        gap = max(abs(b.scores[g.ids[j]].value - x) for a, b in zip(fast, slow, strict=True)
                  for j, x in zip(a.left, a.scores, strict=True))  # fmt: skip
        row = climbed(g, fast)
        same = row["members"] == [s.chosen for s in slow if s.chosen is not None]
        return [{"cap": t.cap, **row, "same": same, "gap": float(gap) * cal.per_year}]

    return run


def joined(a: rules.Past, b: rules.Past) -> rules.Past:
    """The candidates of two panels at one date.

    Args:
        a: The first panel's candidates.
        b: The second's.

    Returns:
        Both, those of ``a`` first.
    """
    return rules.Past(a.ids + b.ids, np.concatenate([a.ratio, b.ratio]),
                      np.concatenate([a.z, b.z]), np.hstack([a.recent, b.recent]),
                      np.concatenate([a.usual, b.usual]))  # fmt: skip


def ruled(inputs: Inputs) -> Arm:
    """The arm of the "strongest" and "offsetting" rules (#2268), with a twin a strategy.

    Args:
        inputs: The study's inputs.

    Returns:
        The arm: at each date, each rule's choices in order, as 1 for a null and 0 for not.
    """
    p = rules.panel(inputs.found, START, END)
    real = {d: rules.past(p, d) for d in DATES}

    def run(seed: int) -> list[Row]:
        """One seed's choices.

        Args:
            seed: The twins' seed.

        Returns:
            One row a date.
        """
        q = rules.panel(model.twins(inputs.found, seed), START, END)
        rows = []
        for d in DATES:
            seen = joined(real[d], rules.past(q, d))
            null = [int(model.is_null(s)) for s in seen.ids]
            rows.append({"date": d.isoformat(), "candidates": len(null), "nulls": sum(null),
                         "strongest": [null[j] for j in rules.strongest(seen, max(KS))],
                         "offsetting": [null[j] for j in rules.offsetting(seen, max(KS))],
                         })  # fmt: skip
        return rows

    return run


ARMS: dict[str, Callable[[Inputs], Arm]] = {
    "check": check,
    "planted": lambda i: climbs(i, real=True, floor=True),
    "unfloored": lambda i: climbs(i, real=True, floor=False),
    "only": lambda i: climbs(i, real=False, floor=True),
    "decoys": lambda i: decoyed(i, gates=False),
    "regimes": lambda i: decoyed(i, gates=True),
    "rules": ruled,
}


def rows_of(work: Path, arm: str) -> list[Row]:
    """An arm's rows so far.

    Args:
        work: The work folder.
        arm: The arm.

    Returns:
        The rows, each with its ``seed``.
    """
    path = work / f"{arm}.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def run(work: Path, arm: str, seeds: Iterable[int], inputs: Inputs) -> None:
    """Run an arm for each seed that its file lacks, and append each seed's rows at once.

    Args:
        work: The work folder.
        arm: One of :data:`ARMS`.
        seeds: The seeds.
        inputs: The study's inputs.
    """
    have = {r["seed"] for r in rows_of(work, arm)}
    todo = [s for s in seeds if s not in have]
    if not todo:
        return
    one, progress = ARMS[arm](inputs), Progress(arm, len(todo))
    for seed in todo:
        text = "".join(json.dumps({"seed": seed, **r}) + "\n" for r in one(seed))
        with (work / f"{arm}.jsonl").open("a") as f:
            f.write(text)
        progress.step()


def spread(values: Sequence[float]) -> dict[str, float]:
    """The mean of one number a seed, with its spread.

    Args:
        values: The number for each seed, at least 2.

    Returns:
        The mean, the standard deviation, the largest, and the share of seeds above 0.
    """
    return {"mean": statistics.fmean(values), "sd": statistics.stdev(values), "max": max(values),
            "any": sum(v > 0 for v in values) / len(values)}  # fmt: skip


def admitted(rows: Sequence[Row]) -> dict[str, Any]:
    """The nulls that the climbs of one cap admitted.

    Args:
        rows: The climbs, one a seed.

    Returns:
        The members and nulls of a climb, the nulls' share of all the members, and for each step
        the climbs that chose a member there and those that chose a null.
    """
    nulls = [[model.is_null(m) for m in r["members"]] for r in rows]
    deepest = max(len(n) for n in nulls)
    total = sum(len(n) for n in nulls)
    return {"seeds": len(rows), "members": spread([len(n) for n in nulls]),
            "nulls": spread([sum(n) for n in nulls]),
            "share": sum(sum(n) for n in nulls) / total if total else 0.0,
            "able at the first step": [statistics.fmean(r["able"][0][k] for r in rows)
                                       for k in (0, 1)],
            "steps": [[sum(len(n) > k for n in nulls), sum(n[k] for n in nulls if len(n) > k)]
                      for k in range(deepest)]}  # fmt: skip


def counted(rows: Sequence[Row]) -> dict[str, Any]:
    """The decoys at each step of the real climb of one cap.

    Args:
        rows: The seeds' rows.

    Returns:
        The real climb's members, and for each step the decoys that pass and that beat its choice.
    """
    steps = range(len(rows[0]["steps"]))
    return {"seeds": len(rows), "members": rows[0]["members"],
            "steps": [{"scored": rows[0]["steps"][k]["scored"], "real able": rows[0]["able"][k][1],
                       **{key: spread([r["steps"][k][key] for r in rows])
                          for key in ("pass", "beat")}} for k in steps]}  # fmt: skip


def shares(rows: Sequence[Row]) -> dict[str, Any]:
    """The null share of each rule's pools, over the dates of each seed.

    Args:
        rows: The rows, one a seed and date.

    Returns:
        The share among the candidates, and for each rule and size its spread over the seeds.
    """
    seeds = sorted({r["seed"] for r in rows})
    by = {s: [r for r in rows if r["seed"] == s] for s in seeds}

    def share(rule: str, k: int) -> list[float]:
        """Each seed's null share of a rule's members.

        Args:
            rule: The rule.
            k: The pool's size.

        Returns:
            One share a seed.
        """
        return [sum(sum(r[rule][:k]) for r in rs) / sum(len(r[rule][:k]) for r in rs)
                for rs in by.values()]  # fmt: skip

    return {"seeds": len(seeds), "dates": len({r["date"] for r in rows}),
            "candidates": spread([sum(r["nulls"] for r in rs) / sum(r["candidates"] for r in rs)
                                  for rs in by.values()]),
            **{rule: {str(k): spread(share(rule, k)) for k in KS}
               for rule in ("strongest", "offsetting")}}  # fmt: skip


def report(work: Path, inputs: Inputs) -> dict[str, Any]:
    """Every arm's summary.

    Args:
        work: The work folder.
        inputs: The study's inputs.

    Returns:
        The report. An arm with no row is left out.
    """
    how = {"planted": admitted, "unfloored": admitted, "only": admitted, "decoys": counted,
           "regimes": counted}  # fmt: skip
    out: dict[str, Any] = {
        "strategies": len(inputs.found), "in the window": len(inputs.kept),
        "days": [inputs.days[0], inputs.days[-1], len(inputs.days)], "block": model.BLOCK,
        "reps": REPS, "risk": RISK, "check": rows_of(work, "check")}  # fmt: skip
    for arm, summary in how.items():
        rows = rows_of(work, arm)
        caps = sorted({r["cap"] for r in rows})
        if rows:
            out[arm] = {f"{c:g}": summary([r for r in rows if r["cap"] == c]) for c in caps}
    if found := rows_of(work, "rules"):
        out["rules"] = shares(found)
    return out


def record(root: Path, work: Path, now: datetime) -> int:
    """Write each climb with twins among its candidates as one trial of :data:`FAMILY`.

    Args:
        root: The store's root, with the trial ledger.
        work: The work folder.
        now: When it ran.

    Returns:
        The number of trials written.
    """
    from open_familyoffice.evaluation.trials import Ledger

    choices = [{"arm": arm, "seed": r["seed"], "cap": r["cap"], "members": len(r["members"]),
                "nulls": sum(model.is_null(m) for m in r["members"])}
               for arm in ("planted", "unfloored", "only") for r in rows_of(work, arm)]  # fmt: skip
    return len(Ledger(root).add_all(FAMILY, choices, now))


def main(argv: Sequence[str] | None = None) -> None:
    """Prepare the inputs, run one arm, or write the report.

    Args:
        argv: The arguments, or None for the command line's.
    """
    from open_familyoffice.store.pullcache import CACHE

    parser = argparse.ArgumentParser(description="Plant null twins among the climb's candidates.")
    parser.add_argument("--work", type=Path, default=WORK, help="the folder of the arms' rows")
    todo = parser.add_subparsers(dest="todo", required=True)
    todo.add_parser("prepare", help="read the records")
    runs = todo.add_parser("run", help="run one arm")
    runs.add_argument("arm", choices=sorted(ARMS))
    runs.add_argument("--seeds", type=int, default=1, help="how many seeds, from 0")
    ends = todo.add_parser("report", help="write the report")
    ends.add_argument("--store", type=Path, help="a store whose ledger records each climb")
    args = parser.parse_args(argv)
    path, small = args.work / "inputs.pickle", args.work / "window.pickle"
    if args.todo == "prepare":
        args.work.mkdir(parents=True, exist_ok=True)
        inputs = prepare(CACHE)
        path.write_bytes(pickle.dumps(inputs))
        small.write_bytes(pickle.dumps(replace(inputs, found={})))
        return
    climbing = args.todo == "run" and args.arm != "rules"  # a climb needs no whole run
    source = small if climbing else path
    inputs = pickle.loads(source.read_bytes())  # noqa: S301  (this script wrote it)
    if args.todo == "run":
        run(args.work, args.arm, range(args.seeds), inputs)
        return
    if args.store is not None:
        print(f"{record(args.store, args.work, datetime.now(UTC))} trials", flush=True)
    OUT.write_text(json.dumps(report(args.work, inputs), indent=1) + "\n")


if __name__ == "__main__":
    main()
