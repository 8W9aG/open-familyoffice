"""The page of the graph over every ticker, ``graph/index.html``, and each ticker's edges (#572).

The page lists the graph's usable edges in a table, so it says what the graph found without
JavaScript. With JavaScript, it also draws them with Cytoscape.js and filters them. The site
serves its own copy of the library (``vendor/cytoscape``), with its licence. The page reads
the edges from a data file beside it (:data:`DATA`). Each ticker's page lists the usable
edges into and out of it (:func:`by_ticker`).
"""

from __future__ import annotations

import json
import shutil
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.graph.graph import FDR, Edge
from open_familyoffice.graph.graph_versions import RECORD, Builds, merged, read_record
from open_familyoffice.graph.graphs import BUILDERS, Graph

FOLDER = "graph"  # the page's folder in the site
DATA = "edges.json"  # the page's data file, beside it
VENDOR = Path(__file__).resolve().parents[2] / "vendor" / "cytoscape"
LIBRARY = ("cytoscape.min.js", "LICENSE")  # the files the site serves from VENDOR
TITLE = "Dependency graph"  # the page's headline
SHOWN = 0.01  # the highest q that the drawing shows at first; the reader can raise it
DRAWN = 300  # the arrows that the drawing shows at first, the lowest q first (#2879)
HUBS = 12  # the members with the most edges, which keep their labels at every zoom (#2879)
LABELS = {"granger": "Granger", "pcmci": "PCMCI"}  # how the page names each method's build


@dataclass(frozen=True)
class Node:
    """One member of the graph, as the page shows it.

    Attributes:
        key: The member's series, such as "fred/DGS10".
        ticker: The ticker whose first source the series is, or None for no ticker.
        tradable: Whether a strategy may hold the ticker.
        frequency: The member's frequency.
    """

    key: str
    ticker: str | None
    tradable: bool
    frequency: str

    @property
    def label(self) -> str:
        """The name the page shows: the ticker, or the series' symbol without one."""
        return self.ticker or self.key.split("/", 1)[-1]


def nodes(registry: Any, graph: Graph) -> dict[str, Node]:
    """Each member of the graph, by its key, with the ticker it comes from.

    Args:
        registry: The registry.
        graph: The graph.

    Returns:
        The nodes, in the members' order.
    """
    tickers = {f"{t.sources[0].dataset}/{t.sources[0].symbol}": t
               for t in registry.tickers.values()}  # fmt: skip
    out = {}
    for m in graph.members:
        t = tickers.get(m.key)
        out[m.key] = Node(m.key, t.id if t else None, t.tradable if t else False, m.frequency)
    return out


def usable(edges: Sequence[Edge], found: dict[str, Node]) -> list[Edge]:
    """The usable edges between two members of the graph, with the lowest q first.

    Args:
        edges: A version's edges.
        found: The graph's nodes.

    Returns:
        The edges.
    """
    kept = [e for e in edges if e.usable and e.source in found and e.target in found]
    return sorted(kept, key=lambda e: (e.q, e.source, e.target, e.method, e.lag))


def data(as_of: datetime, found: dict[str, Node], edges: Sequence[Edge]) -> dict[str, Any]:
    """The page's data file: the nodes, then each edge by its nodes' places in that list.

    Args:
        as_of: The version's time.
        found: The graph's nodes.
        edges: The usable edges.

    Returns:
        The data, ready for JSON. Each edge is [source, target, method, lag, sign, q,
        frequency], with q to 3 significant figures.
    """
    at = {key: i for i, key in enumerate(found)}
    return {
        "as_of": as_of.isoformat(),
        "nodes": [
            {
                "key": n.key,
                "label": n.label,
                "ticker": n.ticker,
                "tradable": n.tradable,
                "frequency": n.frequency,
            }
            for n in found.values()
        ],  # fmt: skip
        "edges": [
            [at[e.source], at[e.target], e.method, e.lag, e.sign, float(f"{e.q:.3g}"), e.frequency]
            for e in edges
        ],  # fmt: skip
    }


Links = dict[
    str, list[tuple[Node, Edge]]
]  # a ticker's edges "out" and "in", each with its other end


def by_ticker(found: dict[str, Node], edges: Sequence[Edge]) -> dict[str, Links]:
    """Each ticker's usable edges: "out" to the members it moves, "in" from those that move it.

    Args:
        found: The graph's nodes.
        edges: The usable edges.

    Returns:
        For each ticker with an edge, its edges out and in, each as (the other node, edge).
    """
    out: dict[str, Links] = {}
    for e in edges:
        source, target = found[e.source], found[e.target]
        if source.ticker:
            out.setdefault(source.ticker, {"out": [], "in": []})["out"].append((target, e))
        if target.ticker:
            out.setdefault(target.ticker, {"out": [], "in": []})["in"].append((source, e))
    return out


def methods(builds: Builds) -> list[tuple[str, datetime | None]]:
    """Each method that builds the graph, with its latest build's time, or None for no build.

    Args:
        builds: Each method's latest build.

    Returns:
        (the method's name from :data:`LABELS`, time) for each method of
        :data:`graphs.BUILDERS`, in that order.
    """
    return [(LABELS[m], builds[m][0] if m in builds else None) for m in BUILDERS]


def pcmci_members(builds: Builds) -> int | None:
    """How many members the latest PCMCI build tested, or None with no PCMCI build (#1511).

    Args:
        builds: Each method's latest build.

    Returns:
        The count of distinct members in the latest PCMCI edges, or None.
    """
    if "pcmci" not in builds:
        return None
    return len({k for e in builds["pcmci"][1] for k in (e.source, e.target)})


def write(
    render: Any,
    found: dict[str, Node],
    builds: Builds,
    read_at: str | None,
    record: Path = RECORD,
) -> None:
    """Write the page, its data file and the library it draws with.

    The page shows the edges of each method's latest build. It says each build's date, or that
    a method has no build yet, so one method's build shows when another failed (#1510). It also
    states PCMCI's Granger screen and how many members the latest PCMCI build tested (#1511).
    Without a store build, it reads the last recorded build date from ``record`` (#1512).

    Args:
        render: labinacan's renderer, with the site's folder as ``output_dir``.
        found: The graph's nodes.
        builds: Each method's latest build (:meth:`Store.builds`), none when there is none.
        read_at: When the store was copied from the Volume, or None.
        record: Repo record path for the last build date without the Volume.
    """
    as_of, edges = merged(builds)
    folder = Path(render.output_dir) / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    for name in LIBRARY:
        shutil.copyfile(VENDOR / name, folder / name)
    kept = usable(edges, found)
    if as_of is not None:
        text = json.dumps(data(as_of, found, kept), separators=(",", ":"))
        # json.dumps writes ASCII, so every encoding writes the same bytes.
        (folder / DATA).write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent
    meta = read_record(record)
    last_build = str(meta["as_of"]) if meta and "as_of" in meta else None
    render(f"{FOLDER}/index.html", "_graph_all.html", title=TITLE, as_of=as_of, nodes=found,
           edges=kept, tested=len(edges), fdr=FDR, shown=SHOWN, drawn=DRAWN, hubs=HUBS,
           read_at=read_at,
           data_file=DATA, methods=methods(builds), pcmci_tested=pcmci_members(builds),
           last_build=last_build)  # fmt: skip
