"""Append a local dependency-graph build and its trial rows onto the Modal Volume (#1512).

The hourly tick and auto-evaluation write to strategy files under ``trials/``. They never
write to ``trials/graph-all.jsonl`` or ``graphs/all.jsonl``. Even so, a rebuild must never
overwrite earlier builds on the Volume. This script reads both current files from the Volume
and checks that each new method build is strictly newer. It then renumbers the new trial
rows, appends both files, and uploads only those two paths.

    uv run python scripts/upload_graph.py /tmp/ofo-graph-build
"""

from __future__ import annotations

import json
import sys
import tempfile
from collections.abc import Iterable, Sequence
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

from open_familyoffice.evaluation.trials import TRIALS
from open_familyoffice.graph.graph_versions import GRAPHS
from open_familyoffice.graph.panel import NAME
from open_familyoffice.store.store import VOLUME

GRAPH_REMOTE = f"{GRAPHS}/{NAME}.jsonl"
TRIALS_REMOTE = f"{TRIALS}/graph-{NAME}.jsonl"


class UploadBatch(Protocol):
    """Context manager returned by ``modal.Volume.batch_upload``."""

    def put_file(self, local_file: str | Path, remote_path: str) -> Any:
        """Queue one local file for upload to ``remote_path``.

        Args:
            local_file: Source path on disk.
            remote_path: Destination path on the Volume.
        """
        ...

    def __enter__(self) -> UploadBatch:
        """Enter the batch upload context."""
        ...

    def __exit__(self, *exc: object) -> object:
        """Commit the queued uploads on exit.

        Args:
            *exc: Exception info tuple if the block raised.
        """
        ...


class Volume(Protocol):
    """The part of ``modal.Volume`` that this uploader uses."""

    def listdir(self, path: str, *, recursive: bool = False) -> list[Any]:
        """List entries under ``path`` on the Volume.

        Args:
            path: Remote folder path.
            recursive: Whether to list nested folders.
        """
        ...

    def read_file(self, path: str) -> Iterable[bytes]:
        """Stream a file's contents from the Volume in chunks.

        Args:
            path: Remote file path.
        """
        ...

    def batch_upload(self, *, force: bool = False) -> UploadBatch:
        """Open a batch upload context on the Volume.

        Args:
            force: Whether to overwrite existing remote files.
        """
        ...


class UploadError(Exception):
    """The build output is missing, older than the Volume, or cannot be uploaded."""


def _remote_exists(volume: Volume, remote_path: str) -> bool:
    """Return True when ``remote_path`` exists inside its parent folder on the Volume.

    Args:
        volume: The Modal Volume.
        remote_path: POSIX path relative to the Volume root.

    Returns:
        True when the file is listed on the Volume.
    """
    parent = PurePosixPath(remote_path).parent.as_posix()
    top = {PurePosixPath(e.path.lstrip("/")).name for e in volume.listdir("/")}
    if parent not in top:
        return False
    entries = {PurePosixPath(e.path.lstrip("/")).as_posix() for e in volume.listdir(parent)}
    return remote_path in entries


def _read_lines(volume: Volume, remote_path: str) -> list[str]:
    """Read an existing JSONL file from the Volume, or return an empty list if absent.

    Args:
        volume: The Modal Volume.
        remote_path: POSIX path relative to the Volume root.

    Returns:
        Non-empty lines without trailing newlines.
    """
    if not _remote_exists(volume, remote_path):
        return []
    raw = b"".join(volume.read_file(remote_path)).decode("utf-8")
    return [line for line in raw.splitlines() if line.strip()]


def _merge_graph_lines(existing: Sequence[str], added: Sequence[str]) -> list[str]:
    """Append ``added`` graph edges to ``existing``, enforcing newer ``as_of`` per method.

    Args:
        existing: Existing JSONL lines from the Volume.
        added: New JSONL lines from the local build.

    Returns:
        Combined JSONL lines with ``existing`` followed by ``added``.

    Raises:
        UploadError: ``added`` is empty or repeats a method at an equal or older ``as_of``.
    """
    if not added:
        raise UploadError(f"local {GRAPH_REMOTE} has no edges to upload")
    latest: dict[str, datetime] = {}
    for raw in existing:
        row = json.loads(raw)
        at, method = datetime.fromisoformat(row["as_of"]), row["method"]
        if method not in latest or at > latest[method]:
            latest[method] = at
    for raw in added:
        row = json.loads(raw)
        at, method = datetime.fromisoformat(row["as_of"]), row["method"]
        if method in latest and at <= latest[method]:
            raise UploadError(
                f"{NAME} already has {method} as of {latest[method].isoformat()} on the Volume"
            )
    return [*existing, *added]


def _merge_trial_lines(existing: Sequence[str], added: Sequence[str]) -> list[str]:
    """Append ``added`` trial rows to ``existing``, renumbering after the last existing trial.

    Args:
        existing: Existing JSONL trial lines from the Volume.
        added: New JSONL trial lines from the local build.

    Returns:
        Combined JSONL lines with sequential trial numbers.

    Raises:
        UploadError: ``added`` is empty.
    """
    if not added:
        raise UploadError(f"local {TRIALS_REMOTE} has no trial rows to upload")
    start = max((json.loads(raw)["number"] for raw in existing), default=0)
    renumbered = []
    for offset, raw in enumerate(added, start=1):
        row = json.loads(raw)
        row["number"] = start + offset
        renumbered.append(json.dumps(row, sort_keys=True))
    return [*existing, *renumbered]


def upload(volume: Volume, local_store: Path) -> tuple[int, int]:
    """Append a local build's graph and trial rows onto the Modal Volume (#1512).

    Args:
        volume: The Modal Volume.
        local_store: Local staging store produced by ``open-familyoffice graph``.

    Returns:
        ``(new_edges, new_trials)`` appended to the Volume.

    Raises:
        UploadError: Local files are missing or older than the Volume's latest version.
    """
    local_graph = local_store / GRAPH_REMOTE
    local_trials = local_store / TRIALS_REMOTE
    if not local_graph.is_file():
        raise UploadError(f"missing local graph file: {local_graph}")
    if not local_trials.is_file():
        raise UploadError(f"missing local trial ledger: {local_trials}")
    added_graph = [line for line in local_graph.read_text(encoding="utf-8").splitlines() if line]
    added_trials = [line for line in local_trials.read_text(encoding="utf-8").splitlines() if line]
    # Merge against the Volume's current files so earlier builds and strategy ledgers stay intact.
    merged_graph = _merge_graph_lines(_read_lines(volume, GRAPH_REMOTE), added_graph)
    merged_trials = _merge_trial_lines(_read_lines(volume, TRIALS_REMOTE), added_trials)
    # Upload only these two files in one batch. Never touch strategy files under trials/.
    with tempfile.TemporaryDirectory(prefix="ofo-graph-upload-") as tmp:
        stage = Path(tmp)
        graph_out = stage / "all.jsonl"
        trials_out = stage / "graph-all.jsonl"
        graph_out.write_text("\n".join(merged_graph) + "\n", encoding="utf-8")
        trials_out.write_text("\n".join(merged_trials) + "\n", encoding="utf-8")
        with volume.batch_upload(force=True) as batch:
            batch.put_file(graph_out, f"/{GRAPH_REMOTE}")
            batch.put_file(trials_out, f"/{TRIALS_REMOTE}")
    return len(added_graph), len(added_trials)


def main(argv: Sequence[str], volume: Volume | None = None) -> int:
    """Append a staged graph build onto the Modal Volume from the command line.

    Args:
        argv: Command-line arguments: the local staging store folder.
        volume: Optional Volume instance for tests. None opens :data:`VOLUME`.

    Returns:
        0 on success, 1 on upload error, 2 on bad arguments.
    """
    if len(argv) != 1:
        print("usage: upload_graph.py <staging-store>", file=sys.stderr)
        return 2
    if volume is None:  # pragma: no cover
        import modal  # noqa: PLC0415

        volume = modal.Volume.from_name(VOLUME)
    try:
        edges, trials = upload(volume, Path(argv[0]))
    except UploadError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"appended {edges} edges to {GRAPH_REMOTE} and {trials} trials to {TRIALS_REMOTE}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
