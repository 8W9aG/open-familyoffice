"""Write the dependency graph paper's results from the graph's stored versions (#431).

The graph is built on the Modal Volume (``scripts/modal_app.py::build_graph``). Copy its
versions to a local folder, then summarise them:

    modal volume get open-familyoffice-data graphs/macro.jsonl <folder>/
    uv run python scripts/dependency_graph_results.py <folder>/macro.jsonl

Every value written is a statistic of the edges, so no series' values are in the results.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from open_familyoffice.graph import FDR, Edge  # noqa: E402
from open_familyoffice.graphs import GRAPHS, compare  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "papers" / "dependency-graph" / "results.jsonl"
# Each version's timing rule, and the pairs its build skipped, from the build's own output.
# A version's lines don't record its skips, so they are written here (#427).
VERSIONS = {
    "2026-11-28T20:42:17.450740+00:00": ("release date", 447),
    "2026-11-28T20:55:10.923656+00:00": ("release date, close on its own day", 447),
    "2026-11-28T21:17:36.402485+00:00": ("observation date", 376),
}
# The pairs whose lag-1 Granger edge showed a timing artefact in one version.
ARTEFACTS = (
    ("fred/VIXCLS", "yahoo-finance/QQQ"),
    ("fred/BAMLH0A0HYM2", "yahoo-finance/IWM"),
    ("yahoo-finance/TLT", "fred/DGS10"),
    ("yahoo-finance/CL=F", "fred/DCOILWTICO"),
)


def kind(edge: Edge) -> str:
    """The datasets an edge runs between, such as "fred -> yahoo-finance".

    Args:
        edge: The edge.

    Returns:
        The source's dataset and the target's.
    """
    return f"{edge.source.split('/')[0]} -> {edge.target.split('/')[0]}"


def pairs(edges: list[Edge]) -> set[tuple[str, str]]:
    """The ordered pairs that have at least one usable edge.

    Args:
        edges: The edges.

    Returns:
        The (source, target) pairs.
    """
    return {(e.source, e.target) for e in edges if e.usable}


def version(as_of: str, edges: list[Edge]) -> dict:
    """One version's counts: tests, discoveries, the checks they pass, and usable pairs.

    Args:
        as_of: The version's time.
        edges: Its edges.

    Returns:
        The results line.
    """
    found = [e for e in edges if e.q <= FDR]
    usable = pairs(edges)
    rule, skipped = VERSIONS[as_of]
    return {
        "experiment": "version", "as_of": as_of, "rule": rule, "skipped": skipped,
        "edges": len(edges), "methods": dict(Counter(e.method for e in edges)),
        "pairs_tested": {m: len({frozenset((e.source, e.target)) for e in edges if e.method == m})
                         for m in sorted({e.method for e in edges})},
        "discoveries": len(found), "stable": sum(e.stable for e in found),
        "held": sum(e.held for e in found), "usable_edges": sum(e.usable for e in edges),
        "usable_pairs": len(usable),
        "usable_kinds": dict(Counter(f"{s.split('/')[0]} -> {t.split('/')[0]}"
                                     for s, t in sorted(usable))),
    }  # fmt: skip


def artefacts(by_version: dict[str, list[Edge]]) -> list[dict]:
    """The lag-1 Granger q of each artefact pair, in each version.

    Args:
        by_version: Each version's edges.

    Returns:
        One line per pair.
    """
    out = []
    for source, target in ARTEFACTS:
        qs = {}
        for as_of, edges in by_version.items():
            hit = [e for e in edges if (e.source, e.target, e.lag, e.method)
                   == (source, target, 1, "granger")]  # fmt: skip
            qs[VERSIONS[as_of][0]] = hit[0].q if hit else None
        out.append({"experiment": "artefact", "source": source, "target": target, "q": qs})
    return out


def latest(edges: list[Edge]) -> list[dict]:
    """The last version's detail: frequencies, nodes, usable pairs and both methods.

    Each usable pair is listed with its strongest edge, by p-value, strongest first.

    Args:
        edges: The last version's edges.

    Returns:
        The results lines.
    """
    out = []
    for f in ("daily", "monthly", "quarterly"):
        at = [e for e in edges if e.frequency == f and e.method == "granger"]
        out.append({"experiment": "frequency", "frequency": f, "edges": len(at),
                    "usable_edges": sum(e.usable for e in at),
                    "usable_pairs": len(pairs(at))})  # fmt: skip
    usable = pairs(edges)
    degree: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for s, t in usable:
        degree[s][0] += 1
        degree[t][1] += 1
    for m in GRAPHS["macro"].members:
        out_degree, in_degree = degree.get(m.key, [0, 0])
        out.append({"experiment": "node", "node": m.key, "frequency": m.frequency,
                    "out": out_degree, "in": in_degree})  # fmt: skip
    best: dict[tuple[str, str], Edge] = {}
    for e in edges:
        if e.usable and ((e.source, e.target) not in best or e.p < best[e.source, e.target].p):
            best[e.source, e.target] = e
    for e in sorted(best.values(), key=lambda e: (e.p, e.source, e.target)):
        out.append({"experiment": "pair", "source": e.source, "target": e.target,
                    "lag": e.lag, "sign": e.sign, "size": e.size, "error": e.error,
                    "p": e.p, "q": e.q, "frequency": e.frequency, "start": e.start,
                    "end": e.end})  # fmt: skip
    granger = [e for e in edges if e.method == "granger"]
    pcmci = [e for e in edges if e.method == "pcmci"]
    found = [e for e in pcmci if e.q <= FDR]
    out.append({"experiment": "pcmci", "edges": len(pcmci), "discoveries": len(found),
                "stable": sum(e.stable for e in pcmci), "held": sum(e.held for e in pcmci),
                "usable_edges": sum(e.usable for e in pcmci),
                "start": min(e.start for e in pcmci),
                "end": max(e.end for e in pcmci)})  # fmt: skip
    c = compare(granger, pcmci)
    out.append({"experiment": "compare", "both": len(c.both), "only_granger": len(c.only_first),
                "only_pcmci": len(c.only_second)})  # fmt: skip
    return out


def summarise(lines: list[dict]) -> list[dict]:
    """Every results line, from the graph's stored lines.

    Args:
        lines: The graph's lines, each an edge with its version's ``as_of``.

    Returns:
        The results, in order: members, versions, artefacts, then the last version's detail.
    """
    by_version: dict[str, list[Edge]] = defaultdict(list)
    for line in lines:
        by_version[line["as_of"]].append(Edge.from_dict(line))
    members = GRAPHS["macro"].members
    out = [{"experiment": "members", "members": len(members),
            "datasets": dict(Counter(m.source.dataset for m in members)),
            "frequencies": dict(Counter(m.frequency for m in members)),
            "pairs": len(members) * (len(members) - 1) // 2}]  # fmt: skip
    out += [version(a, by_version[a]) for a in sorted(by_version)]
    out += artefacts({a: by_version[a] for a in sorted(by_version)})
    return out + latest(by_version[max(by_version)])


def main() -> None:
    """Read the graph's lines from the path given, and write the results file."""
    lines = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in summarise(lines)))


if __name__ == "__main__":
    main()
