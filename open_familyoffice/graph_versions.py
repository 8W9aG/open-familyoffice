"""The versions of each dependency graph in the store, one build for each method (#187, #1510).

Each line of a graph's file is one edge, with the time of its build. Each edge records its
method, so each method's edges are a build of their own. Granger's build is kept when Granger
ends, before PCMCI starts, so a PCMCI run that fails doesn't lose it (#1510).
:class:`GraphVersions` gives :class:`open_familyoffice.store.Store` these methods.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from open_familyoffice.graph import Edge

GRAPHS = "graphs"  # the folder of each dependency graph's versions (#187)

Builds = dict[str, tuple[datetime, list[Edge]]]  # each method's latest build: its time, edges


def merged(builds: Builds) -> tuple[datetime | None, list[Edge]]:
    """Each method's build as one version: the latest of their times, and every edge.

    Args:
        builds: Each method's build.

    Returns:
        The latest time and the edges, in the order of ``builds``, or None and no edges when
        there is no build.
    """
    if not builds:
        return None, []
    return max(at for at, _ in builds.values()), [e for _, got in builds.values() for e in got]


class GraphVersions:
    """The store's dependency graphs. :class:`open_familyoffice.store.Store` gives the files."""

    _append: Callable[..., None]  # appends records to a JSON-lines file under the root
    _lines: Callable[[Path], list[dict[str, Any]]]  # a JSON-lines file's records

    def save_graph(self, name: str, as_of: datetime, edges: list[Edge]) -> None:
        """Keep a build of a dependency graph for each method in ``edges``, after earlier ones.

        Each method's edges are a build of their own (#1510). So one method's edges can be
        kept when that method ends, before the next method starts, and at the same time.

        Args:
            name: The graph's name, such as "macro".
            as_of: The time whose data the graph was estimated on, with a time zone.
            edges: Every edge of the search, the unusable ones too.

        Raises:
            ValueError: ``as_of`` has no time zone, or a method of ``edges`` has a version as
                of that time or later kept already.
        """
        if as_of.tzinfo is None:
            raise ValueError("as_of needs a time zone")
        methods = {e.method for e in edges}
        lines = self._lines(self._graph(name))
        kept = [(datetime.fromisoformat(line["as_of"]), line["method"])
                for line in lines if line["method"] in methods]  # fmt: skip
        if kept and max(kept)[0] >= as_of:
            at, method = max(kept)
            raise ValueError(f"{name} has a {method} version as of {at.isoformat()} already")
        for edge in edges:
            self._append(self._graph(name), {"as_of": as_of.isoformat(), **edge.to_dict()})

    def builds(self, name: str, when: datetime) -> Builds:
        """The latest build of each method of a dependency graph as of ``when`` (#1510).

        Args:
            name: The graph's name.
            when: The moment of the reading, with a time zone.

        Returns:
            For each method with a build as of ``when`` or earlier, in the order of the store's
            file: the build's "as of" time and its edges.
        """
        lines = [(datetime.fromisoformat(line["as_of"]), line)
                 for line in self._lines(self._graph(name))]  # fmt: skip
        latest: dict[str, datetime] = {}
        for at, line in lines:
            method = line["method"]
            if at <= when and (method not in latest or at > latest[method]):
                latest[method] = at
        return {m: (at, [Edge.from_dict(line) for t, line in lines
                         if line["method"] == m and t == at])
                for m, at in latest.items()}  # fmt: skip

    def graph(self, name: str, when: datetime) -> tuple[datetime | None, list[Edge]]:
        """Each method's latest build of a dependency graph as of ``when``, as one version.

        Args:
            name: The graph's name.
            when: The moment of the reading, with a time zone.

        Returns:
            The latest "as of" time of the builds, and the edges of each method's latest build
            (:meth:`builds`), or None and no edges when no build is as of ``when`` or earlier.
        """
        return merged(self.builds(name, when))

    def _graph(self, name: str) -> Path:
        """The file of a graph's versions.

        Args:
            name: The graph's name.

        Returns:
            The path, relative to the root.
        """
        # Every reserved character is escaped, "/" too, so a name is one file.
        return Path(GRAPHS) / f"{quote(name, safe='')}.jsonl"  # pragma: no mutate
