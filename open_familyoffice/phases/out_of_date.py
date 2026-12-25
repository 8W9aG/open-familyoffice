"""Which evaluations on the Volume must be judged again, and from which simulation (#3954).

A change to the decision rule makes earlier evaluations out of date. ``autoeval.run`` judges
them again. :func:`out_of_date` says which, and :func:`newest_fit` finds the cached simulation
that gives the new verdict without a new run.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.evaluation.verdict import PROTOCOL_VERSION
from open_familyoffice.phases import judged, simulated
from open_familyoffice.phases.simulation_volume import BUNDLE, at_of
from open_familyoffice.units import LIVE, Registry, Strategy

REJECTED = "rejected"  # the verdict that isn't judged again, unless the strategy is live


def out_of_date(registry: Registry, unit: Strategy, record: Evaluation,
                failure: dict[str, Any] | None) -> bool:  # fmt: skip
    """Whether an evaluation of a strategy's current version must be judged again (#3954).

    It must when the decision rule that applies to the strategy has changed since. A rejected
    strategy that isn't live is left alone. To judge them all would take longer than the time
    between two changes to the rule. The site shows their repo records (``phases.judged``).

    Args:
        registry: The registry.
        unit: The strategy.
        record: Its latest evaluation at its current version.
        failure: Its latest failure at its current version, or None. One under the current rule
            stops another try.

    Returns:
        True when it must.
    """
    if unit.status != LIVE and record.verdict == REJECTED:
        return False
    now = judged.applied(PROTOCOL_VERSION, registry, unit)
    # A failure from before #3954 names no protocol.
    if (failure and "protocol" in failure
            and judged.applied(failure["protocol"], registry, unit) == now):  # fmt: skip
        return False
    return judged.evaluation_protocol(record, registry, unit) != now


def newest_fit(registry: Registry, unit: Strategy, root: Path, settings: Settings,
               since: datetime) -> simulated.Cached | None:  # fmt: skip
    """The newest cached simulation that can judge a strategy as a full run would.

    Args:
        registry: The registry.
        unit: The strategy.
        root: The simulations' folder (``simulated.SIMULATIONS`` in the store, #3216).
        settings: The full run's settings, without its graph reader, which no bundle holds.
        since: The oldest time of its data that counts.

    Returns:
        The simulation, or None. A strategy on graph edges has none, because a simulation from
        a machine without the graphs lacks the edges' checks.
    """
    if unit.edges:
        return None
    folder = simulated.path("strategies", unit.id, since, root).parent
    for at in sorted((at_of(p.name) for p in folder.glob(f"*{BUNDLE}")), reverse=True):
        if at < since:
            return None
        found = simulated.load("strategies", unit.id, at, root)
        if (found is not None and found.settings == settings
                and not simulated.refusal(found, registry, "strategies", unit.id)):  # fmt: skip
            return found
    return None
