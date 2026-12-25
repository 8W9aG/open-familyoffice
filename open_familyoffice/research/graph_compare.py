"""How two methods' usable edges of one dependency graph agree, pair by pair (#428)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from open_familyoffice.graph.graph import Edge


@dataclass(frozen=True)
class Comparison:
    """How two methods' usable edges agree, pair by pair (#428).

    Attributes:
        both: The (source, target) pairs that both methods find.
        only_first: The pairs only the first method finds.
        only_second: The pairs only the second method finds.
        same_sign: Of ``both``, the pairs whose strongest edges have the same sign.
        same_lag: Of ``both``, the pairs whose strongest edges have the same lag.
    """

    both: list[tuple[str, str]]
    only_first: list[tuple[str, str]]
    only_second: list[tuple[str, str]]
    same_sign: list[tuple[str, str]]
    same_lag: list[tuple[str, str]]


def _strongest(edges: Sequence[Edge]) -> dict[tuple[str, str], Edge]:
    """Each pair's usable edge with the lowest p-value.

    Args:
        edges: One method's edges.

    Returns:
        The edge of each pair that has a usable one.
    """
    best: dict[tuple[str, str], Edge] = {}
    for e in edges:
        if e.usable and ((e.source, e.target) not in best or e.p < best[e.source, e.target].p):
            best[e.source, e.target] = e
    return best


def compare(first: Sequence[Edge], second: Sequence[Edge]) -> Comparison:
    """Which pairs two methods find, such as Granger and PCMCI, and whether they agree.

    A pair is found when it has a usable edge (:attr:`Edge.usable`) at any lag. Where both
    find it, their strongest edges, by p-value, are compared for sign and lag.

    Args:
        first: One method's edges.
        second: The other's.

    Returns:
        The comparison, each list sorted.
    """
    a, b = _strongest(first), _strongest(second)
    both = sorted(set(a) & set(b))
    return Comparison(both, sorted(set(a) - set(b)), sorted(set(b) - set(a)),
                      [k for k in both if a[k].sign == b[k].sign],
                      [k for k in both if a[k].lag == b[k].lag])  # fmt: skip
