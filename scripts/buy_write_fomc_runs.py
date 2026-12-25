"""The harness's diagnostic runs for the paper on ``buy-write-pre-fomc-high-vix`` (#4213).

``scripts/buy_write_fomc_study.py`` runs these, each in its own process. None is recorded.
"""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice import units
from open_familyoffice.backtests import recorded_family
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Settings, evaluated
from open_familyoffice.store.pullcache import CACHE
from open_familyoffice.store.store import Store
from open_familyoffice.strategies import records, targets_for

UNIT = "buy-write-pre-fomc-high-vix"
OWN = "the rule"
GATES = ("deflated Sharpe ratio", "StepM", "excess after costs and tax", "pool candidate")
# The harness's diagnostic runs: each one's ticker, and whether it keeps the filter.
VARIANTS = {
    OWN: ("CBOE-BXM", True),
    "no filter": ("CBOE-BXM", False),
    "SPY, filter": ("SPY", True),
    "SPY, no filter": ("SPY", False),
    "BXMD, filter": ("CBOE-BXMD", True),
    "BXMD, no filter": ("CBOE-BXMD", False),
}


def variant(unit: units.Strategy, ticker: str, filtered: bool) -> units.Strategy:
    """The rule on another ticker, or without its filter.

    Args:
        unit: The registered rule.
        ticker: The ticker that it holds.
        filtered: Whether to keep the condition on the VIX, which is the rule's last one.

    Raises:
        ValueError: The rule's last condition is not a comparison.
    """
    rule = json.loads(json.dumps(unit.rule))
    conditions = rule["when"]["and"]["of"]
    if "gt" not in conditions[-1]:
        raise ValueError("the rule's last condition is not the filter")
    if not filtered:
        conditions.pop()
    return replace(unit, tickers=(ticker,), rule=rule)


def judged(task: tuple[str, str]) -> dict[str, Any]:  # pragma: no cover (the harness)
    """One diagnostic run on the harness, judged as the family's trial. Nothing is recorded.

    Args:
        task: The variant's name, and the time of the record.
    """
    name, at = task
    registry = units.load()
    unit = variant(registry.strategies[UNIT], *VARIANTS[name])
    data = records(registry, Store(CACHE / "shared"), [unit])
    _, got = evaluated(registry, data, unit, targets_for(unit), datetime.fromisoformat(at),
                       Settings(VENUES["ibkr-us-stocks"], "uk"),
                       family=recorded_family(registry, registry.strategies[UNIT]))  # fmt: skip
    values = {k: v.value for k, v in got.metrics.items()}
    keep = ("dsr", "in-market periods", "in-market return", "exposure null p-value", "costs")
    return {"kind": "harness", "run": name, "verdict": got.verdict,
            "first": got.start[:10],
            **{k: values.get(k) for k in keep},
            "checks": [{"name": c.name, "passed": c.passed, "reason": c.reason}
                       for c in got.checks if c.name in GATES]}  # fmt: skip
