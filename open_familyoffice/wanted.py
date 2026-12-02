"""Datasets that strategies and portfolios ask for, ranked for the site (#1039).

A strategy or portfolio can list ``wanted`` datasets in its YAML.
Each entry names the dataset, provider, access tier, optional cost, what it adds, expected gain,
and optional impact (:data:`IMPACTS`).
:func:`rank` groups those requests by dataset and ranks them by score and unit count for
``/datasets/wanted/``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, choice, read_fields

ACCESS = ("free", "key", "paid")  # mirrors units.ACCESS without circular imports
IMPACTS = ("high", "medium", "low")  # how much a unit expects a dataset to help
IMPACT_WEIGHT = {"high": 3, "medium": 2, "low": 1}  # per-unit score contribution


@dataclass(frozen=True)
class Wanted:
    """One dataset that a strategy or portfolio asks for (#1039).

    Attributes:
        dataset: Dataset id or name, such as ``databento-cme-globex``.
        provider: Data provider, such as ``Databento``.
        access: Access tier, one of :data:`ACCESS`.
        adds: What the dataset would add to the unit.
        expected: The change the agent expects from adding it.
        cost: Known cost as text, such as ``$179/month``, or None when unknown.
        impact: Expected impact, one of :data:`IMPACTS`.
    """

    dataset: str
    provider: str
    access: str
    adds: str
    expected: str
    cost: str | None = None
    impact: str = "medium"


@dataclass(frozen=True)
class Request:
    """One unit's request for a dataset, shown on the ranked page (#1039).

    Attributes:
        kind: ``"strategies"`` or ``"portfolios"``.
        unit: The unit's id.
        adds: What the dataset would add to this unit.
        expected: The change the agent expects for this unit.
        impact: Expected impact, one of :data:`IMPACTS`.
    """

    kind: str
    unit: str
    adds: str
    expected: str
    impact: str


@dataclass(frozen=True)
class Ranked:
    """One dataset aggregated across every unit that asks for it (#1039).

    Attributes:
        dataset: Display dataset id or name (from the first requesting unit).
        provider: Data provider.
        access: Access tier.
        cost: First known cost across requesting units, or None.
        requests: Requesting units, ordered by impact then unit id.
    """

    dataset: str
    provider: str
    access: str
    cost: str | None
    requests: tuple[Request, ...]

    @property
    def count(self) -> int:
        """How many units ask for this dataset."""
        return len(self.requests)

    @property
    def score(self) -> int:
        """Impact-weighted demand score across requesting units."""
        return sum(IMPACT_WEIGHT[r.impact] for r in self.requests)

    @property
    def high(self) -> int:
        """How many units rate this dataset's expected impact as high."""
        return sum(r.impact == "high" for r in self.requests)


def _text(path: Path, name: str, value: Any) -> str:
    """``value`` as a non-empty stripped string.

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.

    Returns:
        The stripped text.

    Raises:
        RegistryError: ``value`` is not a non-empty string.
    """
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{path}: wanted {name} must be a non-empty string")
    return value.strip()


def schema() -> dict[str, Any]:
    """The JSON schema of a unit's ``wanted`` list, by the rules that :func:`parse` checks.

    ``expr.schema`` puts it in ``registry/strategy.schema.json``, so an editor checks the field
    as the registry does (#1305).

    Returns:
        An array of objects. Each has ``dataset``, ``provider``, ``access``, ``adds`` and
        ``expected``, and may have ``cost`` and ``impact``, with no other keys.
    """
    text = {"type": "string", "pattern": "\\S"}  # not blank once stripped, as _text checks
    entry = {
        "type": "object",
        "required": ["dataset", "provider", "access", "adds", "expected"],
        "additionalProperties": False,
        "properties": {
            "dataset": text,
            "provider": text,
            "access": {"type": "string", "enum": list(ACCESS)},
            "adds": text,
            "expected": text,
            "cost": text,
            "impact": {"type": "string", "enum": list(IMPACTS)},
        },
    }
    return {"type": "array", "items": entry}


def parse(path: Path, data: Any) -> tuple[Wanted, ...]:
    """Read and check a unit's optional ``wanted`` dataset list (#1039).

    Args:
        path: The unit's file, for the error.
        data: The parsed ``wanted`` value (defaults to ``[]`` when omitted).

    Returns:
        The wanted datasets, in the file's order.

    Raises:
        RegistryError: ``data`` is not a list, an entry has missing/unknown/invalid fields,
            or the unit lists the same dataset twice.
    """
    if not isinstance(data, list):
        raise RegistryError(f"{path}: wanted is not a list")
    required = {"dataset", "provider", "access", "adds", "expected"}
    optional = {"cost", "impact"}
    seen: set[str] = set()
    out: list[Wanted] = []
    for item in data:
        f = read_fields(path, item, required, optional)
        dataset = _text(path, "dataset", f["dataset"])
        # Case-fold keys so one unit cannot double-count the same dataset.
        key = dataset.lower()
        if key in seen:
            raise RegistryError(f"{path}: wanted lists {dataset!r} twice")
        seen.add(key)
        # Missing impact defaults to medium so minimal entries still rank fairly.
        cost = _text(path, "cost", f["cost"]) if f.get("cost") is not None else None
        impact = choice(path, "impact", f.get("impact", "medium"), IMPACTS)
        out.append(
            Wanted(
                dataset=dataset,
                provider=_text(path, "provider", f["provider"]),
                access=choice(path, "access", f["access"], ACCESS),
                adds=_text(path, "adds", f["adds"]),
                expected=_text(path, "expected", f["expected"]),
                cost=cost,
                impact=impact,
            )
        )
    return tuple(out)


def rank(registry: Any) -> tuple[Ranked, ...]:
    """Rank wanted datasets across every strategy and portfolio in ``registry`` (#1039).

    Groups case-insensitively by dataset name/id and sorts by impact-weighted score,
    requesting unit count, high-impact count, and dataset name.

    Args:
        registry: The loaded registry (``units.Registry``).

    Returns:
        Ranked wanted datasets, highest demand first.
    """
    meta: dict[str, tuple[str, str, str, str | None]] = {}
    grouped: dict[str, list[Request]] = {}
    for kind in ("strategies", "portfolios"):
        for unit in getattr(registry, kind).values():
            for item in unit.wanted:
                key = item.dataset.lower()
                if key not in meta:
                    meta[key] = (item.dataset, item.provider, item.access, item.cost)
                elif meta[key][3] is None and item.cost is not None:
                    # Backfill cost when an earlier unit omitted it.
                    name, provider, access, _ = meta[key]
                    meta[key] = (name, provider, access, item.cost)
                grouped.setdefault(key, []).append(
                    Request(kind, unit.id, item.adds, item.expected, item.impact)
                )
    # Show highest-impact requests first inside each dataset row, then rank rows by demand.
    rows = [
        Ranked(
            dataset=meta[key][0],
            provider=meta[key][1],
            access=meta[key][2],
            cost=meta[key][3],
            requests=tuple(sorted(reqs, key=lambda r: (-IMPACT_WEIGHT[r.impact], r.kind, r.unit))),
        )
        for key, reqs in grouped.items()
    ]
    return tuple(sorted(rows, key=lambda r: (-r.score, -r.count, -r.high, r.dataset.lower())))
