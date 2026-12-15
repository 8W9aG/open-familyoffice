"""Unit tests for deterministic multi-legged motif extraction from dated graphs (#3039)."""

from __future__ import annotations

import json
from pathlib import Path

from open_familyoffice.research.graph_motifs import (
    GraphEdge,
    deduplicate_edges,
    extract_common_drivers,
    extract_lead_lag_pairs,
    extract_mediator_chains,
    load_usable_edges,
)


def _edge(
    source: str,
    target: str,
    *,
    lag: int = 1,
    sign: int = 1,
    size: float = 0.2,
    q: float = 0.01,
) -> GraphEdge:
    return GraphEdge(
        source=source,
        target=target,
        method="granger",
        frequency="daily",
        lag=lag,
        sign=sign,
        size=size,
        q=q,
        as_of="2020-01-01T00:00:00+00:00",
    )


def test_deduplicate_and_extract_all_three_motifs() -> None:
    """Deduplication keeps the strongest lag per pair and all three motifs extract cleanly."""
    tradable = {
        "yahoo-finance/A": "A",
        "yahoo-finance/B": "B",
        "yahoo-finance/C": "C",
        "yahoo-finance/D": "D",
    }
    edges = deduplicate_edges(
        [
            _edge("yahoo-finance/A", "yahoo-finance/B", lag=2, sign=1, size=0.10, q=0.02),
            _edge("yahoo-finance/A", "yahoo-finance/B", lag=1, sign=1, size=0.30, q=0.001),
            _edge("yahoo-finance/B", "yahoo-finance/C", lag=1, sign=-1, size=-0.25, q=0.005),
            _edge("fred/Z", "yahoo-finance/C", lag=1, sign=1, size=0.40, q=0.002),
            _edge("fred/Z", "yahoo-finance/D", lag=2, sign=1, size=0.15, q=0.008),
        ]
    )
    # Only lag=1 kept for A -> B
    ab = [e for e in edges if e.source == "yahoo-finance/A" and e.target == "yahoo-finance/B"]
    assert len(ab) == 1 and ab[0].lag == 1

    # Lead-lag pairs
    pairs = extract_lead_lag_pairs(edges, tradable)
    assert [(m.target_ticker, m.hedge_ticker, m.signal_sign) for m in pairs] == [
        ("B", "A", 1),
        ("C", "B", -1),
    ]

    # Common-driver motif: fred/Z -> {C, D}
    drivers = extract_common_drivers(edges, tradable)
    assert len(drivers) == 1
    assert drivers[0].signal_source == "fred/Z"
    assert (drivers[0].target_ticker, drivers[0].hedge_ticker) == ("C", "D")

    # Mediator chain: A -> B -> C with chained sign (+1 * -1 = -1)
    chains = extract_mediator_chains(edges, tradable)
    assert len(chains) == 1
    assert chains[0].signal_source == "yahoo-finance/A"
    assert (chains[0].target_ticker, chains[0].hedge_ticker, chains[0].signal_sign) == (
        "C",
        "B",
        -1,
    )


def test_load_usable_edges_filters_unusable_rows(tmp_path: Path) -> None:
    """load_usable_edges keeps only q <= 0.10, stable=True, held=True rows for method/freq."""
    path = tmp_path / "graph.jsonl"
    rows = [
        {
            "as_of": "2020-01-01T00:00:00+00:00",
            "method": "granger",
            "frequency": "daily",
            "source": "yahoo-finance/A",
            "target": "yahoo-finance/B",
            "lag": 1,
            "sign": 1,
            "size": 0.2,
            "q": 0.01,
            "stable": True,
            "held": True,
        },
        {
            "as_of": "2020-01-01T00:00:00+00:00",
            "method": "granger",
            "frequency": "daily",
            "source": "yahoo-finance/A",
            "target": "yahoo-finance/C",
            "lag": 1,
            "sign": 1,
            "size": 0.2,
            "q": 0.01,
            "stable": False,
            "held": True,
        },
        {
            "as_of": "2020-01-01T00:00:00+00:00",
            "method": "granger",
            "frequency": "daily",
            "source": "yahoo-finance/A",
            "target": "yahoo-finance/D",
            "lag": 1,
            "sign": 1,
            "size": 0.2,
            "q": 0.25,
            "stable": True,
            "held": True,
        },
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    loaded = load_usable_edges(path, method="granger", frequency="daily")
    assert len(loaded) == 1
    assert loaded[0].target == "yahoo-finance/B"
