"""Write the dependency-graph edges that explore strategy draws suggest (#2456).

It reads the build of :data:`suggested_edges.GRAPH` from a store, chooses the candidates by
:data:`suggested_edges.RULE`, and writes them to :data:`suggested_edges.FILE`. The build is the
``all`` graph as of :data:`suggested_edges.AS_OF`, kept on the Volume under its own name.
``papers/graph-edges-out-of-time/README.md`` (Addenda, 2026-12-11) says how to make it.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from open_familyoffice import units  # noqa: E402
from open_familyoffice.research import suggested_edges  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402


def main(argv: Sequence[str] | None = None) -> None:
    """Choose the candidate edges of the build, and write them.

    Args:
        argv: The arguments, or None for the command line's.

    Raises:
        SystemExit: The store has no build of the graph as of :data:`suggested_edges.AS_OF`.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, required=True,
                        help=f"a store with graphs/{suggested_edges.GRAPH}.jsonl")  # fmt: skip
    parser.add_argument("--out", type=Path, default=suggested_edges.FILE)
    args = parser.parse_args(argv)
    as_of = datetime.fromisoformat(suggested_edges.AS_OF)
    built, edges = Store(args.store).graph(suggested_edges.GRAPH, as_of)
    if built is None:
        raise SystemExit(f"no build of {suggested_edges.GRAPH} as of {suggested_edges.AS_OF} "
                         f"in {args.store}")  # fmt: skip
    tradable = suggested_edges.tradable_keys(units.load())
    chosen = suggested_edges.choose(edges, tradable, suggested_edges.SUGGESTED)
    suggested_edges.write(args.out, built, chosen)
    targets = len({e.target for e in chosen})
    print(f"{len(chosen)} edges onto {targets} targets, of {len(edges)} -> {args.out}")


if __name__ == "__main__":
    main()
