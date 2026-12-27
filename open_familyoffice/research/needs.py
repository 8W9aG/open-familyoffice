"""What the live portfolio needs from each market, which weights a strategy draw (#4438).

A market needs new strategies when few of its strategies can add a new source of return to the
live portfolio. Such a strategy is not rejected, is outside the portfolio, and has a weekly
correlation with it below :data:`LOW`. The need falls with their number (:meth:`Needs.of`).

The need reads the correlation, not the gain in the portfolio's Sharpe ratio. The strategy with
the largest gain up to 2018 and up to 2020 added nothing in the years after
(``docs/analyses/portfolio-headroom.md``).

The draw runs offline, and the correlations read every recorded backtest. So
``scripts/portfolio_needs.py`` writes the numbers to a small committed file, :data:`FILE`. A new
backtest makes the file a little old, and the draw still reads it. After :data:`OLD` the draw
notes its age. When another portfolio is live, the draw leaves the file out, with a note.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path

from open_familyoffice.units import LIVE, REGISTRY, Registry

IN_REGISTRY = Path("draws") / "needs.json"  # the file in a registry folder
FILE = REGISTRY / IN_REGISTRY  # the committed file
SCRIPT = "scripts/portfolio_needs.py"  # what writes it
LOW = 0.3  # the weekly correlation with the live portfolio below which a strategy counts
FLOOR = 0.25  # the least need, so that the draw still reaches every market
OLD = timedelta(days=30)  # the age at which the draw notes that the file is old


@dataclass(frozen=True)
class Needs:
    """The strategies in each market that can add a new source to the live portfolio.

    Attributes:
        portfolio: The live portfolio's id.
        as_of: When the script counted them, ISO 8601.
        low: The number of them in each market. A market that is not here has none.
    """

    portfolio: str
    as_of: str
    low: Mapping[str, int]

    def of(self, market: str) -> float:
        """The market's need: 1 with no such strategy, and less with each one more.

        Args:
            market: The market.

        Returns:
            One over the root of 1 plus their number, and at least :data:`FLOOR`.
        """
        return max(FLOOR, 1 / math.sqrt(1 + self.low.get(market, 0)))


def write(path: Path, needs: Needs) -> None:
    """Write the file, with the markets in order.

    Args:
        path: The file.
        needs: What to write.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    body = asdict(needs) | {"low": dict(sorted(needs.low.items()))}
    text = json.dumps(body, indent=2) + "\n"
    path.write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8


def read(path: Path) -> Needs | None:
    """Read the file.

    Args:
        path: The file.

    Returns:
        What it holds, or None when there is no file.
    """
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8
    return Needs(**json.loads(text))


def usable(needs: Needs | None, registry: Registry,
           now: datetime) -> tuple[Needs | None, list[str]]:  # fmt: skip
    """The needs that a draw may read, and what it notes about them.

    Args:
        needs: What the file holds, or None.
        registry: The registry.
        now: The time of the draw.

    Returns:
        The needs, or None when they are for a portfolio that is not live. Then the notes, none
        when there is nothing to say.
    """
    if needs is None:
        return None, []
    if needs.portfolio not in {p.id for p in registry.portfolios.values() if p.status == LIVE}:
        return None, [f"market: {IN_REGISTRY} is for {needs.portfolio}, which is not live, so no "
                      f"need weighs the market. Run {SCRIPT}"]  # fmt: skip
    if now - datetime.fromisoformat(needs.as_of) > OLD:
        return needs, [f"market: {IN_REGISTRY} is more than {OLD.days} days old. Run {SCRIPT}"]
    return needs, []
