"""Formatting and family expansion helpers for ``scripts/backtest.py`` (#1448)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.backtests import BILLS, NET, rows
from open_familyoffice.evaluation.out_of_sample import SECTION, heading
from open_familyoffice.evaluation.out_of_sample import table as split_rows
from open_familyoffice.site.labels import SUMMARY, label, summary, text

ROOT = Path(__file__).parents[1]
YEAR = 365.25
# Each 1/N metric of an evaluation (``one_over_n.report``), by its name in a summary.
SPLIT = {"1/N: a year": "a year", "1/N: Sharpe": "sharpe", "1/N: drawdown": "max drawdown"}


def split(result: Mapping[str, Any]) -> dict[str, float]:
    """The 1/N run's numbers in an evaluation, by their names in a summary (#1184).

    Args:
        result: The harness's evaluation, as ``Evaluation.to_dict`` gives it.

    Returns:
        "a year", "sharpe" and "max drawdown", where the evaluation has them. Empty with no
        1/N run.
    """
    metrics = result.get("metrics", {})
    return {name: metrics[key]["value"] for key, name in SPLIT.items() if key in metrics}


def short(result: Mapping[str, Any]) -> str | None:
    """Why buy and hold holds fewer tickers than the universe, or None when it holds them all.

    Args:
        result: The harness's evaluation, as ``Evaluation.to_dict`` gives it.

    Returns:
        The "benchmark tickers" check's reason when it failed.
    """
    found = [c for c in result.get("checks", []) if c["name"] == "benchmark tickers"]
    return found[0]["reason"] if found and not found[0]["passed"] else None


def table(series: Sequence[Sequence[str | float]], result: Mapping[str, Any] | None = None) -> str:
    """The strategy against its benchmarks, as a Markdown table.

    Args:
        series: Each period's time, the strategy's return and the benchmark's return.
        result: The whole evaluation, for the 1/N column and benchmark note (#1184), or None.

    Returns:
        The table, with one row for each summary metric (``labels.SUMMARY``).
    """
    start = datetime.fromisoformat(str(series[0][0]))
    end = datetime.fromisoformat(str(series[-1][0]))
    years = (end - start).days / YEAR
    bills = [float(b) for b in (result or {}).get(BILLS, [])]  # over the bills (#1348)
    mine, theirs = (summary([float(r[k]) for r in series], years, bills) for k in (1, 2))
    found = split(result or {})
    extra = (" 1/N |", " --- |") if found else ("", "")
    lines = [f"{start.date()} to {end.date()}, {len(series)} periods", "",
             f"| Metric | Strategy, net | Buy and hold |{extra[0]}",
             f"| --- | --- | --- |{extra[1]}"]  # fmt: skip
    for (shown, a, b), (name, (_, form)) in zip(rows(mine, theirs), SUMMARY.items(), strict=True):
        third = f" {form.format(found[name]) if name in found else '—'} |" if found else ""
        lines.append(f"| {shown} | {a} | {b} |{third}")
    note = short(result or {})
    return "\n".join(lines + (["", f"Buy and hold: {note}."] if note else []))


def split_table(kept: Mapping[str, Any]) -> str | None:
    """The record's split at its source's date, as a Markdown table (#1342).

    Args:
        kept: The backtest record dictionary.

    Returns:
        The heading and the table, or None for a record with no split.
    """
    found = kept.get(SECTION)
    if found is None:
        return None
    lines = [heading(found), "", f"| Metric | To {found['split']} | After it |",
             "| --- | --- | --- |"]  # fmt: skip
    lines += [f"| {shown} | {before} | {after} |" for shown, before, after in split_rows(found)]
    return "\n".join(lines)


def summary_line(kept: Mapping[str, Any], path: Path | None = None) -> str:
    """Format one compact result line for a recorded backtest (#1448).

    Args:
        kept: Backtest record dictionary.
        path: Optional path where the record was written.

    Returns:
        Single-line summary with verdict, span, key metrics, and record path.
    """
    net = kept[NET]
    parts = [
        f"{kept['strategy']}: {kept['verdict']}",
        f"{str(kept['start'])[:10]}..{str(kept['end'])[:10]} ({kept['periods']})",
        f"a year {net['a year']:+.1%}",
        f"Sharpe {net['sharpe']:+.2f}",
        f"DD {net['max drawdown']:+.1%}",
    ]
    dsr = (kept.get("metrics") or {}).get("deflated sharpe")
    if dsr is not None:
        parts.append(f"DSR {dsr:.3f}")
    if path is not None:
        shown = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        parts.append(str(shown))
    return " | ".join(parts)


def family_members(registry: Any, names: Sequence[str]) -> list[str]:
    """Expand ``names`` to include every strategy in the same family (#1256, #1448).

    Args:
        registry: Loaded registry containing ``strategies``.
        names: Requested strategy ids.

    Returns:
        Deduplicated strategy ids in order, with each named strategy's family included.
    """
    wanted: list[str] = []
    for name in names:
        unit = registry.strategies[name]
        family = unit.family or unit.id
        members = sorted(s.id for s in registry.strategies.values() if (s.family or s.id) == family)
        for member in [name, *members]:
            if member not in wanted:
                wanted.append(member)
    return wanted


def print_verbose(
    strategy: str, result: Any, done: Mapping[str, Any], kept: Mapping[str, Any], path: Path
) -> None:  # pragma: no cover (CLI formatting)
    """Print the full Markdown verdict, checks, tables, and metrics for ``strategy``.

    Args:
        strategy: The strategy's id.
        result: Evaluation returned by the harness.
        done: Dictionary form of ``result``.
        kept: Backtest record dictionary.
        path: Path where the record was written.
    """
    print(f"{strategy}: {result.verdict}")
    for check in result.checks:
        print(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")
    print()
    print(table(done["series"], done))
    for name, value in kept["metrics"].items():
        print(f"{label(name)}: {text(name, value)}")
    if (shown := split_table(kept)) is not None:
        print(f"\n{shown}")
    print(f"recorded in {path.relative_to(ROOT)}: commit it with the strategy")
