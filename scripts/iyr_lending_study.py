"""Run the experiments of the paper on the strategy ``iyr-ief-lending-standards`` (#4891).

The rule holds ``IEF`` while banks squeeze credit, and ``IYR`` otherwise. Each run uses the
harness's own market, policy and simulation, on the bars that ``scripts/backtest.py`` pulled
into the local store. The net run must match ``backtests/iyr-ief-lending-standards.json`` on
each day. Three more runs are diagnostics, not trials, because no verdict reads them. They are
the late rule, the rule with bills as its refuge, and the funds in the rule's mean mix. The
results go to
``papers/iyr-ief-lending-standards/results.jsonl``:

    uv run python scripts/backtest.py iyr-ief-lending-standards
    uv run python scripts/iyr_lending_study.py
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import iyr_lending_measures as im  # noqa: E402
import lending_experiments as le  # noqa: E402
import lending_model as lm  # noqa: E402
from cryptovol_experiments import scaled  # noqa: E402

from open_familyoffice.evaluation.benchmarks import buy_and_hold  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "iyr-ief-lending-standards"
BACKTESTS = ROOT / "backtests"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
RECENT = ("2022-01-01", "2026-12-31")  # the years since the start of the largest fall
CURVES = ("rule", "equal", "iyr")  # the runs that the wealth figure draws
WORKERS = 4  # the processes that measure the runs and the spans
EVERY = 5  # the trading days between the points of the wealth figure


def record_line(record: Mapping[str, Any]) -> dict[str, Any]:
    """The recorded verdict, checks, metrics and factor fit that the paper quotes.

    Args:
        record: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in record["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": record["verdict"], "run": record["run"][:10],
            "start": record["start"][:10], "end": record["end"][:10],
            "periods": record["periods"], "net": record["strategy, net"],
            "benchmark": record["buy and hold"], "metrics": record["metrics"],
            "factors": record["factors"], "out of sample": record["out of sample"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad ticks": len(record["checks"]) - len(checks)}  # fmt: skip


def survey_records(folder: Path = ROOT) -> dict[str, dict[str, Any]]:
    """The recorded backtest of each registered strategy that reads the survey.

    Args:
        folder: The repository's root.
    """
    specs = sorted((folder / "registry" / "strategies").glob("*.yaml"))
    return {p.stem: json.loads((folder / "backtests" / f"{p.stem}.json").read_text())
            for p in specs if im.reads_survey(p.read_text())}  # fmt: skip


def first_values(lines: Sequence[str]) -> dict[str, float]:
    """The first value that the store keeps for each date of a series.

    Args:
        lines: The series' lines in the store, as JSON.

    Returns:
        Each value by its date, ``YYYY-MM-DD``. A later vintage does not replace the first.
    """
    out: dict[str, tuple[float, float]] = {}
    for x in map(json.loads, lines):
        day, known = x["time"][:10], x["values"]["known"]
        if day not in out or known < out[day][0]:
            out[day] = (known, float(x["values"]["value"]))
    return {day: value for day, (_, value) in out.items()}


def simulated(record: dict[str, Any],  # pragma: no cover # long-function: it names each run
              ) -> tuple[dict[str, Run], list[str], list[bool]]:  # fmt: skip
    """Run the rule, its controls and its diagnostics on the unit's market.

    Args:
        record: The recorded backtest, which the rule and its benchmark must match.

    Returns:
        Each run by its name, the day of each decision, and whether it chose ``IEF``.

    Raises:
        SystemExit: A run differs from the record, or a run's days differ.
    """
    lab = le.lab(record, UNIT)
    decided: list[str] = []
    squeezed: list[bool] = []

    def spy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The rule's targets, with the decision kept.

        Args:
            now: The time.
            drifted: The weights drifted to now.
        """
        targets = lab.policy(now, drifted)
        decided.append(now.isoformat()[:10])
        squeezed.append("IEF" in targets)
        return targets

    def no_refuge(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The rule's targets with bills in place of ``IEF``.

        Args:
            now: The time.
            drifted: The weights drifted to now.
        """
        return {t: w for t, w in lab.policy(now, drifted).items() if t != "IEF"}

    runs = {"rule": lab.run(spy)}
    share = 1 - sum(squeezed) / len(squeezed)

    def mix(_now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Both funds at the rule's mean weights.

        Args:
            _now: The time.
            _drifted: Unused: the weights are set afresh.
        """
        return {"IYR": share, "IEF": 1 - share}

    runs |= {"equal": lab.run(scaled(["IYR", "IEF"], lab.m, 1.0)), "mix": lab.run(mix),
             "bills refuge": lab.run(no_refuge), "late": lab.run(le.late(lab.policy))}  # fmt: skip
    for name in ("IYR", "IEF"):
        runs[name.lower()] = lab.run(buy_and_hold([name], lab.m), horizon=None)
    for column, name in ((1, "rule"), (2, "equal")):
        pairs = zip(runs[name].returns, record["series"], strict=True)
        worst = max(abs(a - b[column]) for a, b in pairs)
        if worst > le.TOLERANCE:
            raise SystemExit(f"the run {name} differs from the record by {worst:.2e}")
        print(f"{name} matches the record to {worst:.1e}", file=sys.stderr, flush=True)
    if any(run.times != runs["rule"].times for run in runs.values()):
        raise SystemExit("a run has other days than the rule")
    return runs, decided, squeezed


def main() -> None:  # pragma: no cover # long-function: it lists every experiment in order
    """Run every experiment and write the results."""
    records = survey_records()
    record = records[UNIT]
    raw, decided, squeezed = simulated(record)
    times, bills = list(raw["rule"].times), list(raw["rule"].bills)
    ann = le.years_per(times)
    runs = {k: list(v.returns) for k, v in raw.items()}
    segs = lm.segments(times, decided)
    squeezed = squeezed[: len(segs)]
    # The surveys must give the rule's own states, so this check comes before the slow part.
    rows = im.quarter_rows(times, runs["iyr"], runs["ief"], bills, segs, squeezed)
    stored = CACHE / UNIT / "observations" / "fred" / f"{im.SURVEY}.jsonl"
    rows = im.surveyed(rows, first_values(stored.read_text().splitlines()))
    print("measuring the runs", file=sys.stderr, flush=True)
    lines: list[dict[str, Any]] = [record_line(record)]
    # Each span and each run is measured alone, so the processes share no state (#1120).
    with ProcessPoolExecutor(WORKERS) as pool:
        spans = [pool.submit(im.span_line, times, runs, bills, ann, s) for s in im.SPANS]
        risks = [pool.submit(partial(cm.risk, ann=ann), runs[k], bills) for k in im.NAMES]
        for name, got in zip(im.NAMES, risks, strict=True):
            lines.append({"experiment": "run", "name": name, "ann": ann,
                          "turnover": raw[name].turnover, **got.result()})  # fmt: skip
            print(f"measured {name}", file=sys.stderr, flush=True)
        measured = [x.result() for x in spans]
    over = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in runs.items()}
    lines += [{"experiment": "spanning", "base": k,
               **cm.spanning(over["rule"], over[k], lags=le.SPAN_LAGS, ann=ann)}
              for k in im.AGAINST]  # fmt: skip
    lines += measured
    lines += [im.state_line(rows, "all"),
              im.state_line([r for r in rows if not r["episode"]], "without both")]  # fmt: skip
    lines += im.spell_lines(rows)
    iyr, ief = np.array(over["iyr"]), np.array(over["ief"])
    lines += im.null_lines(iyr, ief, segs, squeezed, ann, "all")
    quiet = [i for i, r in enumerate(rows) if not r["episode"]]
    lines += im.null_lines(iyr, ief, [segs[i] for i in quiet], [squeezed[i] for i in quiet], ann,
                        "without both")  # fmt: skip
    # The rule with IYR in the quarter of the pandemic: the exit that no bank could foresee.
    flipped = [s and not im.COVID[0] <= times[a][:10] <= im.COVID[1]
               for s, (a, _) in zip(squeezed, segs, strict=True)]  # fmt: skip
    both = np.array([squeezed, flipped], dtype=bool)
    own, without = im.switch_sharpes(iyr, ief, segs, both, ann).tolist()
    lines.append({"experiment": "covid flipped", "rule, no costs": own, "flipped": without,
                  "iyr": cm.window_return(times, runs["iyr"], *im.COVID),
                  "ief": cm.window_return(times, runs["ief"], *im.COVID)})  # fmt: skip
    tested = next(c["reason"] for c in record["checks"] if c["name"].startswith("excess after"))
    lines += im.search_lines(
        records, over["rule"], float(tested.split("one-sided p ")[1].split()[0])
    )
    lines += im.year_lines(times, runs) + im.paper_trade_lines(runs, bills, ann)
    lines.append({"experiment": "since 2021"}
                 | {k: cm.window_return(times, runs[k], *RECENT) for k in im.NAMES})  # fmt: skip
    lines.append({"experiment": "curves",
                  "states": [[r["start"], not r["squeeze"]] for r in rows]}
                 | {k: cm.weekly(times, runs[k], every=EVERY) for k in CURVES})  # fmt: skip
    lines.append({"experiment": "quarters", "rows": rows})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True, allow_nan=False) + "\n" for x in lines))
    for x in lines:
        if x["experiment"] not in ("curves", "quarters", "record"):
            print(json.dumps({k: v for k, v in x.items() if k != "values"}))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
