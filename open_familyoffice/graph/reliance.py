"""The dependency-graph edges that a strategy rests on, as its registry file names them (#430).

The maintainer decided that a strategy may rest on predictive or causal edges, and that its
verdict shows the kind (#187, 1a). A strategy names its edges in the registry, and this module
reads them. ``edges.check`` reports them in the verdict.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError
from open_familyoffice.graph.graph import METHODS

KEYS = {"graph", "source", "target", "method"}  # an entry's keys; "method" may be left out


@dataclass(frozen=True)
class Reliance:
    """One edge that a strategy rests on: its graph, its two series, and maybe its method."""

    graph: str  # a graph's name: graphs.NAME, or "macro" for the first graph's builds
    source: str  # such as "fred/DGS10"
    target: str
    method: str | None = None  # one of graph.METHODS, or None for any method's edge


def parse(path: Path, items: Any, dated: bool = True) -> tuple[Reliance, ...]:
    """A strategy's ``edges``: a list of ``{graph, source, target}``, each maybe with a method.

    Args:
        path: The strategy's file, for the error.
        items: The parsed ``edges`` value.
        dated: Whether the strategy names a ``source``, whose date is the graph build's. The
            verdict reads only the periods after that date (#2744).

    Returns:
        The edges, in the file's order.

    Raises:
        RegistryError: The value isn't a list of such entries, a method isn't one of
            ``graph.METHODS``, or the list names an edge and the strategy has no source.
    """
    if not isinstance(items, list):
        raise RegistryError(f"{path}: edges is not a list")
    if items and not dated:
        raise RegistryError(f"{path}: edges need a source whose date is the graph build's")
    found = []
    for item in items:
        if (not isinstance(item, dict) or not {"graph", "source", "target"} <= item.keys()
                or not item.keys() <= KEYS
                or not all(isinstance(v, str) for v in item.values())):  # fmt: skip
            raise RegistryError(f"{path}: an edge needs graph, source and target, as text, "
                                f"and may name a method: {item!r}")  # fmt: skip
        method = item.get("method")
        if method is not None and method not in METHODS:
            raise RegistryError(f"{path}: method {method!r} is not one of {', '.join(METHODS)}")
        found.append(Reliance(item["graph"], item["source"], item["target"], method))
    return tuple(found)
