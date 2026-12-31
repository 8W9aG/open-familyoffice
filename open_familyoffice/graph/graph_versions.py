"""The versions of each dependency graph in the store, one build for each method (#187, #1510).

Each line of a graph's file is one edge, with the time of its build. Each edge records its
method, so each method's edges are a build of their own. Granger's build is kept when Granger
ends, before PCMCI starts, so a PCMCI run that fails doesn't lose it (#1510).
:class:`GraphVersions` gives :class:`open_familyoffice.store.store.Store` these methods.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.panel import NAME
from open_familyoffice.store.records import _parsed
from open_familyoffice.units import REGISTRY

GRAPHS = "graphs"  # the folder of each dependency graph's versions (#187)
RECORDS = REGISTRY / GRAPHS  # the folder of each graph's latest build record (#1512)
RECORD = RECORDS / f"{NAME}.json"  # the repo record of the "all" graph's last build (#1512)
STALE_DAYS = 30  # days after which the graph is due for a rebuild (#1512)
REBUILD_PREFIX = "Rebuild the dependency graph"  # title prefix of a monthly rebuild issue
REBUILD_AREA = "area: code quality and tooling"  # label on a rebuild issue (#1512)

Builds = dict[str, tuple[datetime, list[Edge]]]  # each method's latest build: its time, edges


@dataclass(frozen=True)
class MethodBuild:
    """Summary of one method's graph build in the repo record (#1512).

    Attributes:
        as_of: When the method's build ran, ISO 8601 in UTC.
        edges: Total edges tested by this method.
        usable: Count of usable edges from this method.
        seconds: Elapsed seconds for this method's build.
    """

    as_of: str
    edges: int
    usable: int
    seconds: float


def write_record(
    path: Path,
    as_of: datetime,
    members: Sequence[str],
    methods: Mapping[str, MethodBuild],
) -> None:
    """Write the graph's last build summary to ``path`` atomically (#1512).

    Args:
        path: Destination JSON file, such as ``registry/graphs/all.json``.
        as_of: Build timestamp, with a time zone.
        members: Member keys in the graph, in order.
        methods: Each completed method's summary, keyed by method name.

    Raises:
        ValueError: ``as_of`` has no time zone.
    """
    if as_of.tzinfo is None:
        raise ValueError("as_of needs a time zone")
    payload = {
        "as_of": as_of.astimezone(UTC).isoformat(),
        "members": list(members),
        "methods": {name: asdict(info) for name, info in methods.items()},
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f"{path.name}.part")
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    part.write_text(text, encoding="utf-8")  # pragma: no mutate, equivalent: JSON is ASCII
    os.replace(part, path)


def record_method(
    path: Path,
    as_of: datetime,
    members: Sequence[str],
    summaries: dict[str, MethodBuild],
    method: str,
    edges: Sequence[Edge],
    elapsed: float,
) -> None:
    """Record one finished method in ``summaries`` and write ``path`` atomically (#1512).

    Args:
        path: Destination JSON file, such as ``registry/graphs/all.json``.
        as_of: Build timestamp, with a time zone.
        members: Member keys in the graph, in order.
        summaries: Running map of finished methods, updated in place.
        method: Completed method name.
        edges: Edges produced by ``method``.
        elapsed: Elapsed seconds for ``method``.
    """
    summaries[method] = MethodBuild(
        as_of.astimezone(UTC).isoformat(), len(edges), sum(e.usable for e in edges), elapsed
    )
    write_record(path, as_of, members, summaries)


def read_record(path: Path = RECORD) -> dict[str, Any] | None:
    """Read a graph's repo record from ``path``, or return None when missing (#1512).

    Args:
        path: JSON record path.

    Returns:
        The parsed record dictionary, or None when the file does not exist.
    """
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: JSON is ASCII
    data: dict[str, Any] = json.loads(text)
    return data


def stale_reason(
    path: Path = RECORD,
    now: datetime | None = None,
    max_days: float = STALE_DAYS,
) -> str | None:
    """Return a preflight line when the graph record is missing or older than ``max_days``.

    Args:
        path: Path to ``registry/graphs/all.json``.
        now: Current UTC timestamp. None reads the clock.
        max_days: Maximum allowed record age in days before a rebuild is due.

    Returns:
        A ``graph due: ...`` line when missing or stale, or None when fresh.
    """
    current = datetime.now(UTC) if now is None else now
    month = current.strftime("%Y-%m")
    record = read_record(path)
    if record is None:
        return f"graph due: {REBUILD_PREFIX} ({month}) (no record)"
    built_at = datetime.fromisoformat(str(record["as_of"]))
    age_days = (current - built_at).total_seconds() / 86400.0
    if age_days <= max_days:
        return None
    built_day = built_at.date().isoformat()
    return f"graph due: {REBUILD_PREFIX} ({month}) (last build {built_day}, {int(age_days)}d old)"


def rebuild_due(
    issues: Sequence[Mapping[str, Any]],
    path: Path = RECORD,
    now: datetime | None = None,
    max_days: float = STALE_DAYS,
) -> str | None:
    """Return a preflight line when a rebuild is due and no labelled issue is open (#1512).

    An open issue suppresses the line only when it carries :data:`REBUILD_AREA` and has the
    current month's rebuild title. Only the maintainer and agents can set labels.

    Args:
        issues: Open GitHub issues, each with ``title`` and ``labels``.
        path: Path to ``registry/graphs/all.json``.
        now: Current UTC timestamp. None reads the clock.
        max_days: Maximum allowed record age in days before a rebuild is due.

    Returns:
        The ``graph due: ...`` line when a new issue should be opened, else None.
    """
    current = datetime.now(UTC) if now is None else now
    line = stale_reason(path, current, max_days)
    if line is None:
        return None
    expected = f"{REBUILD_PREFIX} ({current.strftime('%Y-%m')})"
    for issue in issues:
        issue_labels = {lab["name"] for lab in issue["labels"]}
        if issue["title"] == expected and REBUILD_AREA in issue_labels:
            return None
    return line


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
    """The store's graphs. :class:`open_familyoffice.store.store.Store` gives the files."""

    root: Path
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
        if edges:
            stamp = as_of.isoformat()
            rows = ({"as_of": stamp, **edge.to_dict()} for edge in edges)
            self._append(self._graph(name), *rows)

    def builds(self, name: str, when: datetime, *, usable_only: bool = False) -> Builds:
        """The latest build of each method of a dependency graph as of ``when`` (#1510).

        Args:
            name: The graph's name.
            when: The moment of the reading, with a time zone.
            usable_only: Keep only usable edges, even if that leaves a method with none.

        Returns:
            For each method with a build as of ``when`` or earlier, in the order of the store's
            file: the build's "as of" time and its edges.
        """
        path = self._graph(name)
        latest: Builds = {}
        if (self.root / path).is_file():
            # The default encoding here and the uppercase spelling are also UTF-8.
            with (self.root / path).open(encoding="utf-8") as stream:  # pragma: no mutate
                for number, raw in enumerate(stream, 1):
                    line = _parsed(raw, f"{path}, line {number}")
                    at = datetime.fromisoformat(line["as_of"])
                    method = line["method"]
                    if at > when or (method in latest and at < latest[method][0]):
                        continue
                    # A new build supersedes the old one even if no edge is usable.
                    if method not in latest or at > latest[method][0]:
                        latest[method] = (at, [])
                    edge = Edge.from_dict(line)
                    if not usable_only or edge.usable:
                        latest[method][1].append(edge)
        return latest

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
