"""Deterministic multi-legged motif extraction from dated dependency graphs (#3039).

Extracts pre-registered multi-asset motifs from a point-in-time dependency graph build:

- **Lead-lag pair** (``A -> B``): trades ``B`` on ``A``'s lagged change, hedged with ``A``.
- **Common-driver motif** (``Z -> {A, B}``): pairs two tradable targets of ``Z`` to hedge ``Z``.
- **Mediator chain** (``A -> B -> C``): trades ``C`` on ``A``'s chained sign, hedged with ``B``.

Usable edges (``q <= 0.10``, ``stable``, ``held``) keep only the strongest lag per pair.
They are ranked deterministically by ``(q, -abs(size), source, target, lag)``.
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice.graph import FDR

MOTIF_KINDS = ("lead_lag", "common_driver", "mediator_chain")


@dataclass(frozen=True)
class GraphEdge:
    """One usable directed edge from a dated dependency graph build."""

    source: str
    target: str
    method: str
    frequency: str
    lag: int
    sign: int
    size: float
    q: float
    as_of: str


@dataclass(frozen=True)
class MultiLegMotif:
    """A deterministic multi-legged trade motif extracted from a dated graph build.

    Attributes:
        kind: One of :data:`MOTIF_KINDS`.
        signal_source: Graph source key (``dataset/symbol``) whose lagged change drives the sign.
        target_ticker: Registered ticker ID of the target leg.
        hedge_ticker: Registered ticker ID of the hedge/control leg.
        signal_sign: ``+1`` or ``-1``, the expected sign of ``target`` on ``signal_source``.
        lag: Signal lookback lag in bars from the graph edge.
        score_q: Primary ranking q-value from the dated graph build.
        score_size: Primary effect size magnitude for tie-breaking.
        edges: Tuple of underlying :class:`GraphEdge` objects supporting the motif.
    """

    kind: str
    signal_source: str
    target_ticker: str
    hedge_ticker: str
    signal_sign: int
    lag: int
    score_q: float
    score_size: float
    edges: tuple[GraphEdge, ...]

    @property
    def motif_id(self) -> str:
        """Stable identifier for logging and reporting."""
        return f"{self.kind}:{self.target_ticker}_vs_{self.hedge_ticker}"


def tradable_ticker_map(registry: Any) -> dict[str, str]:
    """Map each tradable ticker's primary ``dataset/symbol`` key to its registered ticker ID.

    Args:
        registry: Loaded :class:`open_familyoffice.units.Registry`.

    Returns:
        Mapping from ``"dataset/symbol"`` to ticker ID (deterministic by ticker ID).
    """
    out: dict[str, str] = {}
    for ticker_id in sorted(registry.tickers):
        ticker = registry.tickers[ticker_id]
        if not getattr(ticker, "tradable", False):
            continue
        for src in ticker.sources:
            key = f"{src.dataset}/{src.symbol}"
            if key not in out:
                out[key] = ticker_id
    return out


def _is_usable(row: Mapping[str, Any]) -> bool:
    """Return True when a graph edge row meets the project's usability criteria.

    Args:
        row: Parsed JSONL edge dictionary.
    """
    return (
        float(row.get("q", 1.0)) <= FDR
        and bool(row.get("stable", False))
        and bool(row.get("held", False))
        and int(row.get("sign", 0)) in (-1, 1)
    )


def deduplicate_edges(edges: Iterable[GraphEdge]) -> list[GraphEdge]:
    """Keep the strongest lag per ordered ``(source, target)`` pair deterministically.

    Args:
        edges: Usable graph edges.

    Returns:
        Sorted list with at most one edge per ``(source, target)``.
    """
    best: dict[tuple[str, str], GraphEdge] = {}
    for edge in edges:
        if edge.source == edge.target:
            continue
        pair = (edge.source, edge.target)
        cur = best.get(pair)
        rank = (edge.q, -abs(edge.size), edge.lag)
        if cur is None or rank < (cur.q, -abs(cur.size), cur.lag):
            best[pair] = edge
    return sorted(
        best.values(),
        key=lambda e: (e.q, -abs(e.size), e.source, e.target, e.lag),
    )


def load_usable_edges(
    path: Path,
    *,
    method: str = "granger",
    frequency: str = "daily",
) -> list[GraphEdge]:
    """Read and deduplicate usable edges for one method and frequency from a graph JSONL.

    Args:
        path: Path to a dated graph JSONL file (for example ``all-2020-01-01.jsonl``).
        method: Graph method to keep (``"granger"`` or ``"pcmci"``).
        frequency: Edge frequency to keep (``"daily"`` or ``"weekly"``).

    Returns:
        Deduplicated list of usable :class:`GraphEdge` objects, strongest first.
    """
    raw: list[GraphEdge] = []
    # Filter to usable edges for the requested method and frequency before deduplicating lags.
    with path.open() as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("method") != method or row.get("frequency") != frequency:
                continue
            if not _is_usable(row):
                continue
            raw.append(
                GraphEdge(
                    source=str(row["source"]),
                    target=str(row["target"]),
                    method=str(row["method"]),
                    frequency=str(row["frequency"]),
                    lag=int(row["lag"]),
                    sign=int(row["sign"]),
                    size=float(row["size"]),
                    q=float(row["q"]),
                    as_of=str(row.get("as_of", "")),
                )
            )
    return deduplicate_edges(raw)


def extract_lead_lag_pairs(
    edges: Sequence[GraphEdge],
    tradable: Mapping[str, str],
    *,
    limit: int | None = None,
    unique_targets: bool = True,
) -> list[MultiLegMotif]:
    """Extract deterministic lead-lag spread motifs (``A -> B``) over distinct tradable tickers.

    Args:
        edges: Deduplicated usable graph edges, strongest first.
        tradable: Mapping from ``dataset/symbol`` to registered ticker ID.
        limit: Optional maximum number of motifs to return.
        unique_targets: When True, keep at most one lead-lag motif per target ticker so the
            resulting sleeves are not dominated by a single target.

    Returns:
        Ranked list of ``lead_lag`` :class:`MultiLegMotif` instances.
    """
    out: list[MultiLegMotif] = []
    seen_targets: set[str] = set()
    seen_pairs: set[frozenset[str]] = set()
    # Keep only distinct tradable pairs so each motif hedges a real cross-asset spread.
    for edge in edges:
        if edge.source not in tradable or edge.target not in tradable:
            continue
        src_t, tgt_t = tradable[edge.source], tradable[edge.target]
        if src_t == tgt_t:
            continue
        pair_key = frozenset((src_t, tgt_t))
        if pair_key in seen_pairs:
            continue
        if unique_targets and tgt_t in seen_targets:
            continue
        seen_targets.add(tgt_t)
        seen_pairs.add(pair_key)
        out.append(
            MultiLegMotif(
                kind="lead_lag",
                signal_source=edge.source,
                target_ticker=tgt_t,
                hedge_ticker=src_t,
                signal_sign=edge.sign,
                lag=edge.lag,
                score_q=edge.q,
                score_size=abs(edge.size),
                edges=(edge,),
            )
        )
        if limit is not None and len(out) >= limit:
            break
    return out


def extract_common_drivers(  # long-function: builds and deduplicates driver pairs in one pass
    edges: Sequence[GraphEdge],
    tradable: Mapping[str, str],
    *,
    limit: int | None = None,
    unique_pairs: bool = True,
) -> list[MultiLegMotif]:
    """Extract common-driver / confounder motifs (``Z -> {A, B}``) over distinct tradable legs.

    For each driver ``Z`` with two or more usable tradable targets, pairs the strongest target
    ``B`` with its next sibling ``A``. Trading ``B`` on ``Z``'s signal while hedging with ``A``
    isolates the differential response.

    Args:
        edges: Deduplicated usable graph edges, strongest first.
        tradable: Mapping from ``dataset/symbol`` to registered ticker ID.
        limit: Optional maximum number of motifs to return.
        unique_pairs: When True, each unordered ``{target, hedge}`` pair appears at most once.

    Returns:
        Ranked list of ``common_driver`` :class:`MultiLegMotif` instances.
    """
    by_driver: dict[str, list[GraphEdge]] = defaultdict(list)
    # Group outgoing usable edges by parent so shared-driver siblings can be paired.
    for edge in edges:
        if edge.target in tradable:
            by_driver[edge.source].append(edge)
    candidates: list[MultiLegMotif] = []
    for driver, children in by_driver.items():
        if len(children) < 2:
            continue
        ranked = sorted(children, key=lambda e: (e.q, -abs(e.size), e.target, e.lag))
        primary = ranked[0]
        tgt_t = tradable[primary.target]
        for sibling in ranked[1:]:
            hedge_t = tradable[sibling.target]
            if hedge_t == tgt_t or driver in (primary.target, sibling.target):
                continue
            candidates.append(
                MultiLegMotif(
                    kind="common_driver",
                    signal_source=driver,
                    target_ticker=tgt_t,
                    hedge_ticker=hedge_t,
                    signal_sign=primary.sign,
                    lag=primary.lag,
                    score_q=max(primary.q, sibling.q),
                    score_size=abs(primary.size) + abs(sibling.size),
                    edges=(primary, sibling),
                )
            )
            break
    candidates.sort(
        key=lambda m: (m.score_q, -m.score_size, m.target_ticker, m.hedge_ticker, m.signal_source)
    )
    out: list[MultiLegMotif] = []
    seen_pairs: set[frozenset[str]] = set()
    for motif in candidates:
        pair_key = frozenset((motif.target_ticker, motif.hedge_ticker))
        if unique_pairs and pair_key in seen_pairs:
            continue
        seen_pairs.add(pair_key)
        out.append(motif)
        if limit is not None and len(out) >= limit:
            break
    return out


def extract_mediator_chains(  # long-function: joins two-hop chains and deduplicates in one pass
    edges: Sequence[GraphEdge],
    tradable: Mapping[str, str],
    *,
    limit: int | None = None,
    unique_pairs: bool = True,
) -> list[MultiLegMotif]:
    """Extract mediator-chain motifs (``A -> B -> C``) over three distinct tradable tickers.

    Trades downstream target ``C`` on upstream driver ``A``'s lagged change. The signal uses the
    chained sign ``sign(A -> B) * sign(B -> C)``, hedged with mediator ``B``.

    Args:
        edges: Deduplicated usable graph edges, strongest first.
        tradable: Mapping from ``dataset/symbol`` to registered ticker ID.
        limit: Optional maximum number of motifs to return.
        unique_pairs: When True, each unordered ``{C, B}`` pair appears at most once.

    Returns:
        Ranked list of ``mediator_chain`` :class:`MultiLegMotif` instances.
    """
    outgoing: dict[str, list[GraphEdge]] = defaultdict(list)
    # Index tradable outgoing edges so each two-hop A -> B -> C chain joins deterministically.
    for edge in edges:
        if edge.source in tradable and edge.target in tradable:
            outgoing[edge.source].append(edge)
    candidates: list[MultiLegMotif] = []
    for e1 in edges:
        if e1.source not in tradable or e1.target not in tradable:
            continue
        a_t, b_t = tradable[e1.source], tradable[e1.target]
        if a_t == b_t:
            continue
        for e2 in outgoing.get(e1.target, ()):
            c_t = tradable[e2.target]
            if c_t in (a_t, b_t):
                continue
            candidates.append(
                MultiLegMotif(
                    kind="mediator_chain",
                    signal_source=e1.source,
                    target_ticker=c_t,
                    hedge_ticker=b_t,
                    signal_sign=e1.sign * e2.sign,
                    lag=e1.lag,
                    score_q=max(e1.q, e2.q),
                    score_size=abs(e1.size) * abs(e2.size),
                    edges=(e1, e2),
                )
            )
            break
    candidates.sort(
        key=lambda m: (m.score_q, -m.score_size, m.target_ticker, m.hedge_ticker, m.signal_source)
    )
    out: list[MultiLegMotif] = []
    seen_pairs: set[frozenset[str]] = set()
    for motif in candidates:
        pair_key = frozenset((motif.target_ticker, motif.hedge_ticker))
        if unique_pairs and pair_key in seen_pairs:
            continue
        seen_pairs.add(pair_key)
        out.append(motif)
        if limit is not None and len(out) >= limit:
            break
    return out
