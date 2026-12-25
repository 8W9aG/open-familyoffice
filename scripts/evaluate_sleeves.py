"""Evaluate a betting, contract or mixed portfolio by the evaluation of its kind (#1709).

``backtest_portfolios`` records a registered portfolio with it, and ``sleeve_pool_study``
runs variants of one that are not in the registry (#1747).
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from open_familyoffice.betting import betting_portfolios as bp
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.store.store import Store
from open_familyoffice.units import Portfolio


def evaluate_sleeves(reg: Any, unit: Portfolio, store: Store, at: datetime,
                    venue: str = "ibkr-us-stocks",
                    regime: str = "uk") -> Any:  # pragma: no cover (the store)  # fmt: skip
    """Evaluate a betting, contract or mixed portfolio by the evaluation of its kind.

    Args:
        reg: The registry.
        unit: The portfolio. It need not be in the registry, so a study can vary it (#1747).
        store: The store, with the data of each sleeve's kind.
        at: When the evaluation is made.
        venue: The cost model's venue of the price sleeves.
        regime: The tax regime's code.

    Returns:
        The evaluation.
    """
    from open_familyoffice.mixed_portfolios import evaluate_mixed

    kind = bp.held_kind(reg, unit)
    if kind == bp.MIXED:  # sleeves of each kind (#1709)
        return evaluate_mixed(reg, unit, store, at, Settings(VENUES[venue], regime, seed=0))
    if kind == bp.CONTRACTS:
        return bp.evaluate_contracts(reg, unit, store, at, regime=regime)
    return bp.evaluate_bets(reg, unit, store, at)
