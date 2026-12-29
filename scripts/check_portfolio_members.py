"""Find a portfolio whose sleeve disagrees with its strategy's own record (#4880).

A portfolio's record holds each strategy's returns alone (``members``), and the strategy has its
own record. When only one of the two is rerun, on corrected data or with a changed harness,
nothing else says so: the fingerprint and the context read the spec and the costs. This compares
the two by day, from the committed records, and no backtest runs. It has two measures:

- **Opposite days.** One side is in bills and the other isn't, and their returns differ. A rule
  can trade one day apart on the two clocks, so the side in bills must also be in bills on the
  shared day before and the one after.
- **Differing days.** The two returns differ, whatever each side holds.

A sleeve over a limit fails, unless ``portfolio_members.yaml`` lists it with its reason. A listed
sleeve fails when it goes over its own limits, and when it no longer needs its entry.

    uv run python scripts/check_portfolio_members.py              # every portfolio
    uv run python scripts/check_portfolio_members.py <portfolio>  # some of them
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from open_familyoffice.backtests import (  # noqa: E402
    BACKTESTS,
    BILLS,
    MEMBERS,
    PORTFOLIO_BACKTESTS,
    SERIES,
)

LISTED = Path(__file__).with_name("portfolio_members.yaml")  # the sleeves that may disagree
DIFFERS = 2e-4  # two returns of a day differ by more than this: 0.02 points
IN_BILLS = 5e-6  # a side is in bills when its return is this near to the bills': the rounding
MOST_OPPOSITE = 3  # days. No sleeve with a known structural cause but the listed ones has more
MOST_DIFFERING = 0.05  # a share of the shared days

Days = dict[str, tuple[float, float]]  # each date's return and its bills' return


@dataclass(frozen=True)
class Gap:
    """How far a sleeve is from its strategy's own record.

    Attributes:
        shared: The number of days that both records have.
        differing: The number of them on which the returns differ.
        opposite: The number of them on which only one side is in bills, but for a shift of a day.
    """

    shared: int
    differing: int
    opposite: int

    def over(self, opposite: int = MOST_OPPOSITE, differing: float = MOST_DIFFERING) -> bool:
        """Whether the sleeve is over a limit.

        Args:
            opposite: The most opposite days.
            differing: The most differing days, as a share of the shared days.

        Returns:
            True when either measure is above its limit.
        """
        return self.opposite > opposite or self.differing > differing * self.shared


def by_day(times: Sequence[str], returns: Sequence[float], bills: Sequence[float]) -> Days:
    """Compound a record's periods into days, by the date of each period's end.

    Args:
        times: Each period's end, ISO 8601.
        returns: Each period's return.
        bills: Each period's bill return, or nothing in a record without bills.

    Returns:
        Each date's return and bill return.
    """
    days: Days = {}
    for time, r, b in zip(times, returns, bills or [0.0] * len(times), strict=True):
        growth, idle = days.get(time[:10], (0.0, 0.0))
        days[time[:10]] = ((1 + growth) * (1 + r) - 1, (1 + idle) * (1 + b) - 1)
    return days


def gap(sleeve: Days, own: Days) -> Gap:
    """Compare a sleeve with its strategy's own record on the days that both have.

    Args:
        sleeve: The strategy's days in the portfolio's record.
        own: The days of the strategy's own record.

    Returns:
        The two measures.
    """
    shared = sorted(sleeve.keys() & own.keys())
    sides = [[abs(days[d][0] - days[d][1]) > IN_BILLS for d in shared] for days in (sleeve, own)]
    differing = [i for i, d in enumerate(shared) if abs(sleeve[d][0] - own[d][0]) > DIFFERS]
    opposite = 0
    for i in differing:
        invested = [side[i] for side in sides]
        if invested[0] != invested[1]:
            idle = sides[invested.index(False)]
            opposite += not any(idle[max(i - 1, 0) : i + 2])
    return Gap(len(shared), len(differing), opposite)


@cache
def _own(strategy: str, folder: Path) -> Days:
    """The days of a strategy's own record.

    Args:
        strategy: The strategy's id.
        folder: The folder of the strategies' records.

    Returns:
        Each date's return and bill return.
    """
    kept = json.loads((folder / f"{strategy}.json").read_text(encoding="utf-8"))
    return by_day([r[0] for r in kept[SERIES]], [r[1] for r in kept[SERIES]], kept.get(BILLS, []))


def gaps(portfolio: str, folder: Path = BACKTESTS) -> dict[str, Gap]:
    """Compare each sleeve of a portfolio's record with its strategy's own record.

    Args:
        portfolio: The portfolio's id.
        folder: The folder of the strategies' records, with the portfolios' in it.

    Returns:
        Each held strategy's gap.
    """
    path = folder / PORTFOLIO_BACKTESTS.name / f"{portfolio}.json"
    kept = json.loads(path.read_text(encoding="utf-8"))
    times, bills = [r[0] for r in kept[SERIES]], kept.get(BILLS, [])
    return {sid: gap(by_day(times, returns, bills), _own(sid, folder))
            for sid, returns in kept[MEMBERS].items()}  # fmt: skip


def listed(path: Path = LISTED) -> dict[tuple[str, str], dict[str, Any]]:
    """The sleeves that may disagree, with their own limits and their reasons.

    Args:
        path: The list.

    Returns:
        Each entry, by its portfolio and its strategy.
    """
    found: dict[tuple[str, str], dict[str, Any]] = {}
    for entry in yaml.safe_load(path.read_text(encoding="utf-8")):
        for portfolio in entry["portfolios"]:
            found[portfolio, entry["strategy"]] = entry
    return found


def problems(portfolio: str, found: Mapping[str, Gap],
             allowed: Mapping[tuple[str, str], Mapping[str, Any]]) -> list[str]:  # fmt: skip
    """What is wrong with a portfolio's sleeves, one line each.

    Args:
        portfolio: The portfolio's id.
        found: Each sleeve's gap (:func:`gaps`).
        allowed: The listed sleeves (:func:`listed`).

    Returns:
        The lines, or none when each sleeve agrees or is listed.
    """
    lines = []
    for sid, g in found.items():
        name = f"{portfolio}/{sid}"
        entry = allowed.get((portfolio, sid))
        says = (f"{g.differing} of {g.shared} days differ from the strategy's own record, "
                f"and {g.opposite} are opposite")  # fmt: skip
        if entry is None:
            if g.over():
                lines.append(f"{name}: {says}. Rerun the one that is stale, or list the sleeve "
                             f"in scripts/{LISTED.name} with its reason")  # fmt: skip
        elif not g.over():
            lines.append(f"{name}: {says}, so remove its entry from scripts/{LISTED.name}")
        elif g.over(entry["opposite"], entry["differing"]):
            lines.append(f"{name}: {says}, which is over its limits in scripts/{LISTED.name}")
    gone = sorted(s for p, s in allowed if p == portfolio and s not in found)
    return lines + [f"{portfolio}/{s}: listed in scripts/{LISTED.name}, but not held" for s in gone]


def main(argv: Sequence[str] | None = None) -> int:
    """Check some portfolios, or every one.

    Args:
        argv: The command's arguments, or None for the process's own.

    Returns:
        1 when a sleeve has a problem, else 0.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("portfolios", nargs="*", help="portfolio ids; none checks every one")
    ids = parser.parse_args(argv).portfolios
    ids = ids or sorted(p.stem for p in PORTFOLIO_BACKTESTS.glob("*.json"))
    allowed = listed()
    lines = [line for p in ids for line in problems(p, gaps(p), allowed)]
    print("\n".join(lines) or f"each sleeve of {len(ids)} portfolio(s) agrees or is listed")
    return int(bool(lines))


if __name__ == "__main__":
    raise SystemExit(main())
