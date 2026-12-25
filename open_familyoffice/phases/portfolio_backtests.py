"""A portfolio's recorded backtest: its fingerprint, its cost context, and loading it (#614).

A portfolio's record is ``backtests/portfolios/<id>.json``. It is current when its
:func:`portfolio_fingerprint` and its :func:`portfolio_context` are both current (#3747).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from open_familyoffice import backtests
from open_familyoffice.backtests import PORTFOLIO_BACKTESTS, STRATEGIES, Recorded


def portfolio_fingerprint(registry: Any, portfolio: Any, code: Path = STRATEGIES) -> str:
    """The SHA-256 of what decides a portfolio's backtest result (#614).

    Args:
        registry: Loaded registry holding the portfolio's strategies.
        portfolio: The portfolio (``units.Portfolio``).
        code: Folder of coded strategy modules.

    Returns:
        SHA-256 hex of holdings, weights, weighting, window, cap, buffer, regime, pool and members.
    """
    what: dict[str, Any] = {
        "holdings": [{"strategy": h.strategy, "weight": h.weight,
                      "fingerprint": backtests.fingerprint(registry.strategies[h.strategy], code)}
                     for h in portfolio.holdings],
        "weighting": portfolio.weighting,
        "window": portfolio.window,
        # A field goes in only when it is set, so the other portfolios keep their fingerprints.
        **({"cap": portfolio.cap} if portfolio.cap is not None else {}),
        **({"buffer": b} if (b := getattr(portfolio, "buffer", None)) is not None else {}),
        **({"regime": {**r.hashed(), "signal": backtests.fingerprint(r.signal, code)}}
           if (r := getattr(portfolio, "regime", None)) is not None else {}),
        **({"pool": p.hashed()} if (p := getattr(portfolio, "pool", None)) is not None else {}),
        **({"chosen_by_results": c.isoformat()}
           if (c := getattr(portfolio, "chosen_by_results", None)) is not None else {}),
    }  # fmt: skip
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def portfolio_context(registry: Any, portfolio: Any) -> str:
    """The SHA-256 of a portfolio's cost context: each held strategy's (#3747).

    Kept apart from :func:`portfolio_fingerprint`, as :func:`context_fingerprint` is for a
    strategy. The simulation cache keys a portfolio by it too (``phases.simulated.unit_keys``).

    Args:
        registry: The registry (``units.Registry``).
        portfolio: The portfolio (``units.Portfolio``).

    Returns:
        The hash of each held strategy's :func:`context_fingerprint` at protocol 1, in the
        order of the holdings. Every unit hashes the same version there, so a protocol bump
        keeps it. A change to a held ticker's spread, contract or hourly source changes it.
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    contexts = ",".join(backtests.context_fingerprint(registry, s, 1) for s in held)
    return hashlib.sha256(contexts.encode()).hexdigest()


def load_portfolio(unit: Any, registry: Any, folder: Path = PORTFOLIO_BACKTESTS) -> Recorded | None:
    """A portfolio's recorded backtest in ``backtests/portfolios/<id>.json``, or None.

    Args:
        unit: The portfolio (``units.Portfolio``).
        registry: Loaded registry used to verify :func:`portfolio_fingerprint` and
            :func:`portfolio_context`.
        folder: Folder holding portfolio backtest JSON records.

    Returns:
        Recorded backtest with staleness flag, or None when absent. The record is current
        only when its fingerprint and its cost context are current. A record without a
        context is stale (#3747).
    """
    path = folder / f"{unit.id}.json"
    if not path.is_file():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))  # pragma: no mutate, equivalent: ASCII
    same = (record.get("fingerprint") == portfolio_fingerprint(registry, unit)
            and record.get("context") == portfolio_context(registry, unit))  # fmt: skip
    return Recorded(record, same)
