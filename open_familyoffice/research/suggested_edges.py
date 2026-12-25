"""The dependency-graph edges that an explore strategy draw suggests (#2456).

The latest build of the graph saw every day up to its date. So a strategy that rests on one of
its edges has no window after the build to be judged on (``docs/soundness.md`` O10). The
suggestions therefore come from an earlier build, as of :data:`AS_OF`. The Volume keeps it as a
graph of its own name, :data:`GRAPH`. A separate name keeps the rule that the builds of one
graph only grow in time (``Store.save_graph``). It also lets the evaluation find a named edge
(``edges.check``), because a strategy names the graph in ``edges``.

The draw runs offline from the registry, and the build is only on the Volume. So
``scripts/suggested_edges.py`` writes the few candidate edges to a small committed file,
:data:`FILE`. The file holds only what the build knew: no refit after the build, so a draw can't
prefer the edges that happened to hold.

**The draw suggests no edge now** (:data:`SUGGESTED`, #4088). ``papers/graph-edges-draw/`` refits
the edges that a draw would list, after builds as of 2013 and 2020. The control is edges of the
same source, lag and frequency that were not discoveries. A frequency keeps its edges on two
conditions. They replicate more often than the control after both builds. The 95% interval of the
difference is above 0 after at least one. The test leaves out the edges that no draw would list,
because one mutual fund is the target of many. A monthly source is moved one more month back,
because it is released after its month. No frequency passes:

- **Daily** edges replicate 6.4% of the time after 2013 and 9.4% after 2020, against 5.5% and
  6.9%. The interval of each difference includes 0.
- **Monthly** edges do so 13.9% and 26.3% of the time, against 10.1% and 31.2%.
- **Weekly and quarterly** edges are fewer than ten, too few to tell.

A frequency that passes the same test on a later build goes back into :data:`SUGGESTED`. An edge
whose source is released after the target's period starts isn't usable (``releases.py``, #4111).
So it is no candidate at any frequency. Nor is a daily or weekly edge onto a stale price
(``stale_prices.py``, #4112).
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Collection, Iterable, Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.graph_versions import GRAPHS
from open_familyoffice.units import REGISTRY, Registry

AS_OF = "2020-01-01T00:00:00+00:00"  # the build's time: the out-of-time paper's (#2437)
GRAPH = "all-2020-01-01"  # the build's graph name in the store
IN_REGISTRY = Path(GRAPHS) / "suggested-edges.json"  # the candidates' file in a registry folder
FILE = REGISTRY / IN_REGISTRY  # the committed candidates
METHOD = "granger"  # its lift beat PCMCI's at 4 of 5 build dates (#2437, #2598, #2726)
MAX_Q = 0.001  # the best q bin of #2437's paper, before the overlaps were left out
SUGGESTED: tuple[str, ...] = ()  # the frequencies whose edges beat their control: none (#4088)
PER_TARGET = 3  # the most candidates onto one target, so the file stays small
KEYS = ("source", "target", "lag", "sign", "method", "frequency", "q")  # each candidate's fields
RULE = (f"{', '.join(SUGGESTED) or 'no frequency'}: usable {METHOD} edges onto a tradable "
        f"ticker with q <= {MAX_Q}, one lag a pair, at most {PER_TARGET} sources a target, the "
        "smallest q first")  # fmt: skip


def tradable_keys(registry: Registry) -> set[str]:
    """The member keys of the registry's tradable tickers.

    Args:
        registry: The registry.

    Returns:
        Each source of a tradable ticker, as "<dataset>/<symbol>".
    """
    return {f"{s.dataset}/{s.symbol}" for t in registry.tickers.values() if t.tradable
            for s in t.sources}  # fmt: skip


def choose(edges: Iterable[Edge], tradable: set[str],
           frequencies: Collection[str] = SUGGESTED,
           marked: bool = False) -> list[Edge]:  # fmt: skip
    """The candidate edges of a build, by :data:`RULE`.

    Args:
        edges: The build's edges.
        tradable: The member keys of the tradable tickers, such as "yahoo-finance/SPY".
        frequencies: The frequencies whose edges may be candidates.
        marked: Keep an edge with a late source (``Edge.late``) or a stale target
            (``Edge.stale_price``), as the paper of #4088 did before the graph marked them.

    Returns:
        The candidates, by target, then by q, then by source and lag. Each pair of source and
        target keeps only its lag with the smallest q, so the targets' places go to sources.
    """
    fit = sorted((e for e in edges if e.method == METHOD and e.q <= MAX_Q
                  and (e.usable or (marked and e.found and not e.clock))
                  and e.target in tradable and e.frequency in frequencies),
                 key=lambda e: (e.target, e.q, e.source, e.lag))  # fmt: skip
    kept: list[Edge] = []
    onto: Counter[str] = Counter()
    pairs: set[tuple[str, str]] = set()
    for edge in fit:
        if onto[edge.target] < PER_TARGET and (edge.source, edge.target) not in pairs:
            kept.append(edge)
            onto[edge.target] += 1
            pairs.add((edge.source, edge.target))
    return kept


def write(path: Path, built: datetime, edges: Iterable[Edge]) -> None:
    """Write the candidates to ``path``, with the graph, the build's time and the rule.

    Args:
        path: The file, such as :data:`FILE`.
        built: The build's time.
        edges: The candidates (:func:`choose`).
    """
    found = [{k: e.to_dict()[k] for k in KEYS} for e in edges]
    body = {"graph": GRAPH, "as_of": built.isoformat(), "rule": RULE, "edges": found}
    path.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")


def load(path: Path = FILE) -> dict[str, Any]:
    """The committed candidates.

    Args:
        path: The file.

    Returns:
        The file's contents, or no edges when there is no file.
    """
    if not path.exists():
        return {"edges": []}
    text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8
    return dict(json.loads(text))


def describe(edge: Mapping[str, Any], graph: str, as_of: str) -> str:
    """One candidate as a line of the draw's suggestions.

    Args:
        edge: The candidate, with :data:`KEYS`.
        graph: The build's graph name, which a strategy names in ``edges``.
        as_of: The build's time, ISO 8601, which a strategy sets as ``source.published``.

    Returns:
        Such as "fred/X -> yahoo-finance/Y: lag 2, sign -1, granger, daily, q 3e-05; graph
        all-2020-01-01, built 2020-01-01".
    """
    return (f"{edge['source']} -> {edge['target']}: lag {edge['lag']}, sign {edge['sign']}, "
            f"{edge['method']}, {edge['frequency']}, q {edge['q']:.1e}; graph {graph}, "
            f"built {as_of[:10]}")  # fmt: skip


def onto(candidates: Mapping[str, Any], keys: Mapping[str, str]) -> dict[str, str]:
    """The candidates that predict one of some tickers, each as a line of the draw.

    Args:
        candidates: The candidates (:func:`load`).
        keys: Each member key of the tickers, such as "yahoo-finance/SPY", to its ticker.

    Returns:
        Each candidate's line (:func:`describe`) to the ticker it predicts, in the file's order.
    """
    return {describe(e, candidates["graph"], candidates["as_of"]): keys[e["target"]]
            for e in candidates.get("edges", []) if e["target"] in keys}  # fmt: skip
