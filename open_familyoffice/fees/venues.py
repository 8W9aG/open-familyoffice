"""The venue whose fees a ticker's fills pay, when it isn't the run's venue (#1347).

A run charges each fill the fee of its venue, by default ``ibkr-us-stocks``: USD 0.005 a
share. A spot crypto pair's "share" is one coin. So that fee is about 0.2 basis points of a
BTC fill, where a crypto exchange charges tens of basis points. A ticker can name its own
venue in the registry (``fees``). Every fill of it then pays that venue's fee, whatever the
run's venue. BTC-USD and ETH-USD pay ``coinbase-advanced-us``, which the maintainer chose
in #1347. A currency pair pays ``costs.FX_VENUE`` by its own rule (#1189).
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from open_familyoffice.costs.costs import VENUES
from open_familyoffice.units import Registry

if TYPE_CHECKING:
    from open_familyoffice.evaluation.harness import Market


def venues(registry: Registry, tickers: list[str]) -> dict[str, str]:
    """The tickers that name their own fee venue, each with that venue's ``VENUES`` key.

    Args:
        registry: The registry.
        tickers: The tickers of a run.

    Returns:
        Each ticker with a ``fees`` field, and its venue.

    Raises:
        ValueError: A ticker names a venue that ``costs.VENUES`` doesn't have.
    """
    named = {t: f for t in tickers if (f := registry.tickers[t].fees) is not None}
    unknown = sorted(f"{t}: {f}" for t, f in named.items() if f not in VENUES)
    if unknown:
        raise ValueError(f"no such fee venue in costs.VENUES: {', '.join(unknown)}")
    return named


def venued(m: Market, registry: Registry) -> Market:
    """The market, with each ticker's own fee venue, and each options index's roll cost (#3925).

    Args:
        m: The market.
        registry: The registry.

    Returns:
        The market, whose ``fees`` :func:`harness.simulate` charges in place of the run's. It
        charges ``replications`` at each monthly roll, and ``borrow`` on each short (#4585).
    """
    copied = {t: r.roll_bps / 10_000 for t in m.closes
              if (r := registry.tickers[t].replication) is not None}  # fmt: skip
    borrow = {t: b.rate for t in m.closes if (b := registry.tickers[t].borrow) is not None}
    return replace(m, fees=venues(registry, list(m.closes)), replications=copied, borrow=borrow)
