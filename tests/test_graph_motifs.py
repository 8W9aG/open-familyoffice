"""Unit tests for deterministic multi-legged motif extraction from dated graphs (#3039)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from open_familyoffice.research.graph_motifs import (
    GraphEdge,
    deduplicate_edges,
    extract_common_drivers,
    extract_lead_lag_pairs,
    extract_mediator_chains,
    load_usable_edges,
    tradable_ticker_map,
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
        "alt/A": "A",
        "yahoo-finance/B": "B",
        "yahoo-finance/C": "C",
        "yahoo-finance/D": "D",
    }
    edges = deduplicate_edges(
        [
            _edge("yahoo-finance/A", "yahoo-finance/A", lag=1, sign=1, size=0.9, q=0.0001),
            _edge("yahoo-finance/A", "alt/A", lag=1, sign=1, size=0.5, q=0.0005),
            _edge("yahoo-finance/A", "fred/GDP", lag=1, sign=1, size=0.5, q=0.0006),
            _edge("fred/ONLY_SAME", "yahoo-finance/A", lag=1, sign=1, size=0.4, q=0.0007),
            _edge("fred/ONLY_SAME", "alt/A", lag=1, sign=1, size=0.3, q=0.0008),
            _edge("yahoo-finance/A", "yahoo-finance/B", lag=1, sign=1, size=0.30, q=0.001),
            _edge("yahoo-finance/A", "yahoo-finance/B", lag=1, sign=-1, size=0.30, q=0.001),
            _edge("yahoo-finance/A", "yahoo-finance/B", lag=2, sign=1, size=0.10, q=0.02),
            _edge("yahoo-finance/B", "yahoo-finance/A", lag=1, sign=1, size=0.28, q=0.002),
            _edge("yahoo-finance/B", "yahoo-finance/C", lag=1, sign=-1, size=-0.25, q=0.005),
            _edge("yahoo-finance/C", "yahoo-finance/D", lag=1, sign=1, size=0.20, q=0.006),
            _edge("yahoo-finance/D", "yahoo-finance/B", lag=1, sign=1, size=0.18, q=0.007),
            _edge("fred/Z", "yahoo-finance/C", lag=1, sign=1, size=0.40, q=0.002),
            _edge("fred/Z", "yahoo-finance/D", lag=2, sign=1, size=0.15, q=0.008),
            _edge("fred/Z2", "yahoo-finance/C", lag=1, sign=1, size=0.35, q=0.003),
            _edge("fred/Z2", "yahoo-finance/D", lag=2, sign=1, size=0.12, q=0.009),
        ]
    )
    ab = [e for e in edges if e.source == "yahoo-finance/A" and e.target == "yahoo-finance/B"]
    assert len(ab) == 1 and ab[0].lag == 1 and ab[0].sign == 1

    # Lead-lag pairs with limit and unique_targets
    pairs = extract_lead_lag_pairs(edges, tradable)
    assert [(m.target_ticker, m.hedge_ticker, m.signal_sign) for m in pairs] == [
        ("B", "A", 1),
        ("C", "B", -1),
        ("D", "C", 1),
    ]
    assert len(extract_lead_lag_pairs(edges, tradable, limit=1)) == 1
    assert pairs[0].motif_id == "lead_lag:B_vs_A"
    # Duplicate target skips and continues to later edges
    skip_pairs = extract_lead_lag_pairs(
        [
            _edge("yahoo-finance/A", "yahoo-finance/B", q=0.001),
            _edge("yahoo-finance/D", "yahoo-finance/B", q=0.002),
            _edge("yahoo-finance/B", "yahoo-finance/C", q=0.003),
        ],
        tradable,
    )
    assert [(m.target_ticker, m.hedge_ticker) for m in skip_pairs] == [("B", "A"), ("C", "B")]

    # Common-driver motif: default unique_pairs=True deduplicates Z2 -> {C, D}
    drivers_uniq = extract_common_drivers(edges, tradable)
    assert len(drivers_uniq) == 3
    assert any(
        m.signal_source == "fred/Z" and (m.target_ticker, m.hedge_ticker) == ("C", "D")
        for m in drivers_uniq
    )
    drivers_all = extract_common_drivers(edges, tradable, unique_pairs=False)
    assert len(drivers_all) == 4
    assert len(extract_common_drivers(edges, tradable, limit=1, unique_pairs=False)) == 1

    # Mediator chains: A -> B -> C (sign -1) plus D -> B -> C deduplicated on {C, B}
    chains = extract_mediator_chains(edges, tradable)
    assert len(chains) >= 2
    assert chains[0].kind == "mediator_chain"
    assert chains[0].score_q == 0.005
    assert chains[0].lag == 1
    assert type(chains[0].signal_sign) is int
    assert chains[0].signal_source == "yahoo-finance/A"
    assert (chains[0].target_ticker, chains[0].hedge_ticker, chains[0].signal_sign) == (
        "C",
        "B",
        -1,
    )
    assert len(extract_mediator_chains(edges, tradable, limit=1)) == 1
    # Duplicate {C, B} mediator pair is skipped when unique_pairs=True
    dup_chains = extract_mediator_chains(
        [
            _edge("yahoo-finance/A", "yahoo-finance/B", q=0.001),
            _edge("yahoo-finance/D", "yahoo-finance/B", q=0.002),
            _edge("yahoo-finance/B", "yahoo-finance/C", q=0.003),
        ],
        tradable,
    )
    assert len(dup_chains) == 1


def test_load_usable_edges_filters_unusable_rows(tmp_path: Path) -> None:
    """load_usable_edges keeps only q <= 0.10, stable=True, held=True rows for method/freq."""
    path = tmp_path / "graph.jsonl"
    base = {
        "as_of": "2020-01-01T00:00:00+00:00",
        "method": "granger",
        "frequency": "daily",
        "source": "yahoo-finance/A",
        "lag": 1,
        "sign": 1,
        "size": 0.2,
        "q": 0.01,
        "stable": True,
        "held": True,
    }
    rows = [
        {**base, "target": "yahoo-finance/B", "q": 0.10, "sign": -1},  # boundary q=0.10 & sign=-1
        {**base, "target": "yahoo-finance/C", "stable": False},
        {**base, "target": "yahoo-finance/D", "q": 0.25},
        {**base, "target": "yahoo-finance/E", "held": False},
        {**base, "target": "yahoo-finance/F", "sign": 0},
        {**base, "target": "yahoo-finance/G", "method": "pcmci"},
        {**base, "target": "yahoo-finance/H", "frequency": "weekly"},
        {k: v for k, v in base.items() if k != "stable"} | {"target": "yahoo-finance/I"},
        {k: v for k, v in base.items() if k != "held"} | {"target": "yahoo-finance/J"},
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    loaded = load_usable_edges(path)
    assert len(loaded) == 1
    assert loaded[0].target == "yahoo-finance/B" and loaded[0].sign == -1
    assert loaded[0].as_of == "2020-01-01T00:00:00+00:00"
    assert loaded[0].frequency == "daily"
    assert loaded[0].method == "granger"


@dataclass
class _Src:
    dataset: str
    symbol: str


@dataclass
class _Ticker:
    tradable: bool
    sources: list[_Src]


@dataclass
class _Reg:
    tickers: dict[str, _Ticker]


def test_tradable_ticker_map_filters_and_deduplicates() -> None:
    """tradable_ticker_map keeps only tradable tickers and first deterministic ticker per key."""

    class _NoTradable:
        sources = [_Src("fred", "UNRATE")]

    reg = _Reg(
        tickers={
            "B_TKR": _Ticker(True, [_Src("yahoo-finance", "SHARED")]),
            "A_TKR": _Ticker(True, [_Src("yahoo-finance", "SHARED")]),
            "NO_TKR": _Ticker(False, [_Src("fred", "DGS10")]),
            "MISSING_ATTR": _NoTradable(),  # type: ignore[dict-item]
        }
    )
    tmap = tradable_ticker_map(reg)
    assert tmap == {"yahoo-finance/SHARED": "A_TKR"}
