"""Whether a store's contracts reach the end of a run, so that no payout is missing (#4034).

A local copy of the prediction markets doesn't refresh itself. A replay on an old copy gives no
error. A position whose market closed since the copy has no payout, so it stays at its last
price. The record of ``kalshi-payrolls-two-year-yield`` missed a report on which all of its 11
positions lost, and its verdict was "paper trade". :func:`require` stops such a run.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from open_familyoffice.store.store import VOLUME
from open_familyoffice.units import Source

if TYPE_CHECKING:
    from open_familyoffice.betting.event_contracts import Contract

# The longest time from a series' newest bar to the run's end. From January to December 2026,
# no series that the strategies trade went more than 46 hours without a trade or a payout.
MAX_LAG = timedelta(days=3)


def newest(contracts: Iterable[Contract]) -> datetime | None:
    """The time of the newest trade or payout of some contracts.

    Args:
        contracts: The contracts, from ``event_contracts.load``.

    Returns:
        The time, or None when they have no trade and no payout.
    """
    times = [t for c in contracts for t in (c.trades[-1].time if c.trades else None, c.settled)]
    return max((t for t in times if t is not None), default=None)


def unpaid(contracts: Iterable[Contract], at: datetime) -> list[Contract]:
    """The contracts that closed more than :data:`MAX_LAG` before a run's end with no payout.

    Args:
        contracts: The contracts, from ``event_contracts.load``.
        at: The end of the run.

    Returns:
        The contracts, the first to close first.
    """
    late = [c for c in contracts if c.payout is None and at - c.closes > MAX_LAG]
    return sorted(late, key=lambda c: (c.closes, c.market))


def require(loaded: Mapping[Source, Sequence[Contract]], at: datetime, root: Path) -> list[str]:
    """Stop a run whose store ends too early, and name the closed markets with no payout.

    A closed market with no payout doesn't stop the run, because a venue can settle late. A
    shutdown of the US government delayed payrolls payouts by 48 days in 2025.

    Args:
        loaded: Each series that the run trades, with its contracts.
        at: The end of the run.
        root: The store's root, for the message.

    Returns:
        A warning for each series with an :func:`unpaid` contract.

    Raises:
        ValueError: A series' :func:`newest` bar is more than :data:`MAX_LAG` before ``at``,
            or it has none.
    """
    warnings = []
    for source, contracts in loaded.items():
        last = newest(contracts)
        if last is None or at - last > MAX_LAG:
            ends = "has no bars" if last is None else f"ends at {last.isoformat()}"
            raise ValueError(
                f"{source.dataset}/{source.symbol} in {root} {ends}, but the run ends at "
                f"{at.isoformat()}. Payouts since then are missing. Refresh the store: modal "
                f"volume get --force {VOLUME} observations/{source.dataset} {root}/observations"
            )
        if late := unpaid(contracts, at):
            warnings.append(
                f"{source.dataset}/{source.symbol}: {len(late)} closed market(s) with no payout, "
                f"such as {late[-1].market}, closed {late[-1].closes.date()}"
            )
    return warnings
