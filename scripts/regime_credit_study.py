"""Does a credit spread improve the regime model beside the VIX? The runs of the paper (#4608).

The plan on #4608 fixed the models, the tests and the decision before any return was read. Run
the steps in order. Each keeps its output in ``--cache``, so a stopped step starts where it
stopped:

    uv run --with numba python scripts/regime_credit_study.py models  # the regime models
    uv run --with numba python scripts/regime_credit_study.py histories  # for the forecasts
    uv run python scripts/regime_credit_study.py gates                # the strategies' runs
    uv run python scripts/regime_credit_study.py report               # the results file

The study reads the backtests' shared cache as it is, and pulls nothing. The series that it
reads are not published.
"""

from __future__ import annotations

import argparse
import json
import math
import pickle
import random
import sys
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import regime_credit_measures as cm  # noqa: E402
import regime_credit_model as model  # noqa: E402
import regime_random as rr  # noqa: E402
import regime_random_run as run  # noqa: E402
from regime_conditions import Reading, factor_rows, readings, row_sets  # noqa: E402

from open_familyoffice.evaluation import conditions  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "regime-credit-condition" / "results.jsonl"
VIX, TERM = Source("fred", "VIXCLS"), Source("fred", "T10Y2Y")
CREDIT, FIVE = Source("fred", "BAA10Y"), Source("fred", "DGS5")
SPY, JUNK = Source("yahoo-finance", "SPY"), Source("yahoo-finance", "VWEHX")
BILLS = Source("fred", "DTB3")
MODELS = ("V", "P", "S1", "S2", "V0")  # V0: V as ``conditions.py`` fits it (#4620)
PLACEBOS = 100
SEED = 4608
WINDOW = 63  # the days of S1's return
FROM = "2008"  # the strategies' returns start before this year
VARIANTS = ("B", "C")
FIRST_BLOCK = date(1993, 1, 29)  # SPY's first bar
CRISIS = ("2007-07", "2009-12")  # the months that one row leaves out
# The credit cycles of ``papers/vwehx-lending-standards``, from its text.
CYCLES = {"1990–1992": ("1990-01", "1992-12"), "1998–2002": ("1998-01", "2002-12"),
          "2007–2009": CRISIS, "2020": ("2020-01", "2020-12"),
          "2022–2023": ("2022-01", "2023-12")}  # fmt: skip
WORKERS = 10

Row = dict[str, Any]


def shift_last(rows: Sequence[Sequence[float]], k: int) -> list[list[float]]:
    """The factor rows with the last factor moved ``k`` rows later, round the end.

    Args:
        rows: The rows.
        k: The shift, or 0 for none.

    Returns:
        The rows.
    """
    last = [r[-1] for r in rows]
    k %= len(rows)
    moved = last[len(last) - k :] + last[: len(last) - k]
    return [[*r[:-1], v] for r, v in zip(rows, moved, strict=True)]


def shifts(n: int, count: int = PLACEBOS, least: int = cm.YEAR, seed: int = SEED) -> list[int]:
    """The placebos' shifts, each at least a year from the real series.

    Args:
        n: The rows.
        count: The placebos.
        least: The smallest shift.
        seed: The random seed.

    Returns:
        The shifts, without repeats.
    """
    return random.Random(seed).sample(range(least, n - least + 1), count)


def junk_lines(days: Mapping[date, float], five: Mapping[date, float],
               known: Mapping[date, float]) -> tuple[list[Row], dict[float, float]]:  # fmt: skip
    """S1's factor as stored lines: high yield's trailing return less that of Treasuries.

    Args:
        days: The fund's total return on each day.
        five: The five-year Treasury yield on each day, in percent.
        known: When both of a day's values were public, in seconds since 1970.

    Returns:
        The lines, and when each became visible, as ``factor_rows`` reads them.
    """
    shared = sorted(set(days) & set(five) & set(known))
    fund = cm.trailing(np.array([days[d] for d in shared]), WINDOW)
    bond = cm.trailing(cm.par_returns(np.array([five[d] for d in shared])), WINDOW)
    lines, released = [], {}
    for d, value in zip(shared, fund - bond, strict=True):
        if math.isfinite(value):
            time = datetime(d.year, d.month, d.day, tzinfo=UTC)
            lines.append({"time": time.isoformat(), "values": {"value": float(value)}})
            released[time.timestamp()] = known[d]
    return lines, released


def _store() -> Any:  # pragma: no cover (reads the store)
    """The backtests' shared cache.

    Returns:
        The store.
    """
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store

    return Store(Path(CACHE) / "shared")


def _released(source: Source, lines: list[Row]) -> dict[float, float]:  # pragma: no cover
    """When each value of a series was public (``vintages.released``).

    Args:
        source: The series.
        lines: Its stored lines.

    Returns:
        The time of each value, by its own time.
    """
    from open_familyoffice.data.markets.fetchers import BACKFILL
    from open_familyoffice.store import vintages

    return dict(vintages.released(lines, BACKFILL.get(source.dataset), False,
                                  source.dataset in vintages.ESTIMATED))  # fmt: skip


def _by_day(source: Source) -> tuple[dict[date, float], dict[date, float]]:  # pragma: no cover
    """A FRED series' first value on each day, and when it was public.

    Args:
        source: The series.

    Returns:
        The values and the times.
    """
    lines = _store().records(source)
    values: dict[date, float] = {}
    for line in lines:
        if "value" in line["values"]:
            day = datetime.fromisoformat(line["time"]).date()
            values.setdefault(day, float(line["values"]["value"]))
    known = {datetime.fromtimestamp(t, UTC).date(): k for t, k in _released(source, lines).items()}
    return values, known


def _returns(source: Source) -> dict[date, float]:  # pragma: no cover (reads the store)
    """A fund's total return on each day.

    Args:
        source: The series.

    Returns:
        The returns.
    """
    from ticker_news import returns

    return returns(_store(), source, datetime.now(UTC))


def _rows(name: str) -> tuple[list[float], list[list[float]]]:  # pragma: no cover
    """A model's factor rows.

    Args:
        name: One of :data:`MODELS`.

    Returns:
        When each row was public, and the rows. The credit factor is the last of each row.
    """
    sources = {"P": (VIX, TERM, CREDIT), "S2": (CREDIT, TERM)}.get(name, (VIX, TERM))
    store = _store()
    lines = [store.records(s) for s in sources]
    released = [_released(s, ls) for s, ls in zip(sources, lines, strict=True)]
    if name == "S1":
        five, five_known = _by_day(FIVE)
        fund = _released(JUNK, store.records(JUNK))
        fund_known = {datetime.fromtimestamp(t, UTC).date(): k for t, k in fund.items()}
        both = {d: max(k, fund_known[d]) for d, k in five_known.items() if d in fund_known}
        more, when = junk_lines(_returns(JUNK), five, both)
        lines, released = [*lines, more], [*released, when]
    known, rows = factor_rows(lines, released)
    start = datetime(1990, 1, 1, tzinfo=UTC).timestamp()  # the VIX's start, for S2 too
    kept = [i for i, k in enumerate(known) if k >= start]
    return [known[i] for i in kept], [rows[i] for i in kept]


def _fit(name: str, cache: Path) -> str:  # pragma: no cover (reads the store)
    """Fit one model or placebo, and save its readings.

    Args:
        name: A model, or ``placebo-<shift>``.
        cache: The study's folder.

    Returns:
        The name.
    """
    path = cache / "models" / f"{name}.pkl"
    if path.exists():
        return name
    shift = int(name.split("-")[1]) if name.startswith("placebo") else 0
    known, rows = _rows("P" if shift else name)
    fitted: Callable[[list[list[float]]], list[Any]] = model.probabilities
    if name == "V0":
        fitted = lambda kept: conditions.probabilities(kept, True)  # noqa: E731
    path.write_bytes(pickle.dumps(readings(known, shift_last(rows, shift), fitted)))
    return name


def night(day: date) -> float:
    """The end of a day, when its close is known.

    Args:
        day: The day.

    Returns:
        The time, in seconds since 1970.
    """
    return (datetime(day.year, day.month, day.day, tzinfo=UTC) + timedelta(days=1)).timestamp()


def spy_days() -> list[date]:  # pragma: no cover (reads the store)
    """SPY's days, from which the forecasts' blocks are cut.

    Returns:
        The days, oldest first.
    """
    return [d for d in sorted(_returns(SPY)) if d >= FIRST_BLOCK]


def _history(name: str, cache: Path) -> str:  # pragma: no cover (reads the store)
    """Save what the model in force at each block's start says of every block up to it.

    Until a late row is public, a block reads the rows without it (``row_sets``).

    Args:
        name: A model, or ``placebo-<shift>``.
        cache: The study's folder.

    Returns:
        The name.
    """
    path = cache / "histories" / f"{name}.pkl"
    if path.exists():
        return name
    shift = int(name.split("-")[1]) if name.startswith("placebo") else 0
    known, rows = _rows("P" if shift else name)
    rows = shift_last(rows, shift)
    days = spy_days()
    nights = [night(d) for d in days[: len(days) - cm.BLOCK : cm.BLOCK]]
    fitted = model.plain_refits if name == "V0" else model.refits
    out: dict[int, Any] = {}
    for start, kept in row_sets(known):
        seen = np.maximum.accumulate(np.array([known[i] for i in kept]))
        at = (np.searchsorted(seen, nights, side="right") - 1).tolist()
        found = model.histories(fitted([rows[i] for i in kept]), at)
        out.update({i: h for i, h in found.items() if nights[i] >= start})
    path.write_bytes(pickle.dumps([out[i] for i in range(len(nights))]))
    return name


def _pool(what: str, work: Callable[..., str], jobs: Sequence[str],
          cache: Path) -> None:  # pragma: no cover  # fmt: skip
    """Run the jobs in :data:`WORKERS` processes, and say how far they are.

    Args:
        what: What the jobs are.
        work: The function, given a job and the cache.
        jobs: The jobs.
        cache: The study's folder.
    """
    from labinacan.progress import Progress

    progress = Progress(what, len(jobs), interval=15)
    with ProcessPoolExecutor(WORKERS) as pool:
        for done in as_completed([pool.submit(work, job, cache) for job in jobs]):
            done.result()
            progress.step()


def placebo_names() -> list[str]:  # pragma: no cover (reads the store)
    """The placebos, by their shift of P's rows.

    Returns:
        The names.
    """
    return [f"placebo-{k}" for k in shifts(len(_rows("P")[1]))]


def _load(cache: Path, name: str) -> list[Reading]:  # pragma: no cover (reads the cache)
    """A model's saved readings.

    Args:
        cache: The study's folder.
        name: The model or the placebo.

    Returns:
        The readings.
    """
    found: list[Reading] = saved(cache / "models" / f"{name}.pkl")
    return found


def saved(path: Path) -> Any:  # pragma: no cover (reads the cache)
    """What an earlier step of this study saved.

    Args:
        path: The file.

    Returns:
        The object.
    """
    return pickle.loads(path.read_bytes())  # noqa: S301 (this study wrote the file)


def _mirror(registry: Any, unit: Any, root: Path) -> None:  # pragma: no cover (writes stores)
    """Fill a strategy's store from the shared cache, with no pull.

    Args:
        registry: The registry.
        unit: The strategy.
        root: The folder of the stores.
    """
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import bars_of, harness_series, reads

    shared, store = _store(), Store(root / unit.id)
    pairs = {(s, bars_of(s, unit.horizon)) for s in reads(registry, unit)}
    for source, bars in pairs | {(s, DAILY) for s in harness_series(registry, unit)}:
        lines = shared.raw_records(source, bars)
        if lines:
            store.mirror(source, lines, bars)


def _gate(base: str, cache: Path) -> str:  # pragma: no cover (harness)
    """Run one strategy as it is, and under each model's gate and scale. Save the returns.

    Args:
        base: The strategy.
        cache: The study's folder.

    Returns:
        The strategy.
    """
    path = cache / "gates" / f"{base}.pkl"
    if path.exists():
        return base
    got = run._variants(base, cache / "stores", ("A", "B", "C"), _mirror)
    runs, settings = got["runs"], got["settings"]
    times = sorted(set.intersection(*(set(r.times) for r in runs.values())))
    plain = runs["A"]
    out: dict[str, Any] = {
        "times": times,
        "bills": rr.at_times(list(plain.bills), list(plain.times), times),
        "A": run._returns(plain, times),
        "harness": {k: run._returns(runs[k], times) for k in VARIANTS}, "held": {},
    }  # fmt: skip
    for i, name in enumerate(names := [*MODELS, *placebo_names()]):
        if i % 15 == 0:
            print(f"{base}: {i} of {len(names)} models run", flush=True)
        sets = _load(cache, name)
        for letter in VARIANTS:
            inner = rr.TESTED[letter]
            w, m = got["wrapped"][inner], got["markets"][inner]
            starts = list(m.times[:-1])
            seq, transform, at = run._sequence(letter, starts, run._values(starts, sets))
            done = run._simulate(m, w.policy_with(transform, at(seq)), w.unit, settings)
            out[f"{name} {letter}"] = np.array(run._returns(done, times), dtype=np.float32)
            targets = [w.kept.get(t) for t in starts]
            out["held"][f"{name} {letter}"] = (
                rr.in_market(targets, rr.gate(seq)) if letter == "B"
                else rr.mean_scale(targets, seq))  # fmt: skip
    path.write_bytes(pickle.dumps(out))
    return base


def sample() -> list[str]:
    """The strategies of the #1532 study whose returns start before :data:`FROM`.

    Returns:
        The ids.
    """
    rows = [json.loads(x) for x in rr.STUDY.read_text().splitlines() if x]
    return [r["strategy"] for r in rows if r["start"] < FROM]


def main() -> None:  # pragma: no cover (the CLI)
    """Run one step of the study."""
    from open_familyoffice.store.pullcache import CACHE

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("models", "histories", "gates", "report"))
    parser.add_argument("--cache", type=Path, default=Path(CACHE).parent / "regime-credit")
    parser.add_argument("--only", nargs="*", default=(), help="these jobs only")
    args = parser.parse_args()
    for name in ("models", "histories", "gates", "stores"):
        (args.cache / name).mkdir(parents=True, exist_ok=True)
    # Each step reads what the one before it saved, and skips the jobs that are already there.
    if args.action == "models":
        jobs = args.only or [*MODELS, *placebo_names()]
        _pool("regime models fitted", _fit, jobs, args.cache)
    elif args.action == "histories":
        jobs = args.only or [*MODELS, *placebo_names()]
        _pool("models read at each block", _history, jobs, args.cache)
    elif args.action == "gates":
        _pool("strategies run", _gate, args.only or sample(), args.cache)
    else:
        import regime_credit_report

        regime_credit_report.write(args.cache, OUT)


if __name__ == "__main__":
    main()
