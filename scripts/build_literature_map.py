"""Build and verify ``docs/literature/map.json`` outside literature review PRs (#1086).

The deploy runs this script through ``make deploy-prepare`` before ``make build``. It
first builds ``docs/literature/README.md`` from the ``docs/literature/*.yaml`` files. It
then checks a fingerprinted cache under the project cache folder. When reviews and the
queue did not change, it reuses ``map.json`` at once. On a cache miss it runs
``labinacan.literature_map`` and verifies that every review sits on the map
(:func:`labinacan.literature_map_io.missing_from_map`).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from labinacan.config import config
from labinacan.literature_map import MODEL
from labinacan.literature_map_io import missing_from_map, queue_source, queued
from labinacan.site.literature_pages import map_text

from open_familyoffice.site import literature

ROOT = Path(__file__).resolve().parents[1]
CACHE_SUBDIR = "literature-map"
FINGERPRINT_FILE = "fingerprint.txt"


def default_cache_dir() -> Path:
    """The cache folder for ``map.json``, inside the deploy's cached directory.

    Returns:
        ``~/.cache/<command>/literature-map``.
    """
    return Path.home() / ".cache" / config().command / CACHE_SUBDIR


def fingerprint(folder: Path, queue: Sequence[dict[str, object]]) -> str:
    """Hash every review's embedded text, index section and the open queue.

    Args:
        folder: The ``docs/literature`` directory.
        queue: The open literature issues from :func:`labinacan.literature_map_io.queued`.

    Returns:
        A SHA-256 hex digest that changes whenever any map input changes.
    """
    entries = {entry.slug: entry.section for entry in literature.load_all(folder)}
    reviews = []
    for slug in sorted(entries):
        text = map_text(folder / f"{slug}.md")
        if text is not None:
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            reviews.append([slug, entries[slug], digest])
    payload = {"model": MODEL, "reviews": reviews, "queue": list(queue)}
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def run_generator(root: Path) -> None:
    """Invoke ``labinacan.literature_map`` in ``root``, installing the map extra if needed.

    Args:
        root: Repository root containing ``docs/literature/``.
    """
    env = os.environ.copy()
    env.pop("UV_NO_SYNC", None)
    # The map generator never calls Modal, so keep Modal tokens out of its environment.
    for secret in ("MODAL_TOKEN_ID", "MODAL_TOKEN_SECRET"):
        env.pop(secret, None)
    if "GH_TOKEN" not in env and "GITHUB_TOKEN" in env:
        env["GH_TOKEN"] = env["GITHUB_TOKEN"]
    if importlib.util.find_spec("sentence_transformers") is not None:
        cmd = [sys.executable, "-m", "labinacan.literature_map"]
    else:
        cmd = [
            "uv",
            "run",
            "--frozen",
            "--extra",
            "map",
            "python",
            "-m",
            "labinacan.literature_map",
        ]
    subprocess.run(cmd, cwd=root, env=env, check=True)


def build_map(
    root: Path = ROOT,
    cache_dir: Path | None = None,
    generator: Callable[[Path], None] = run_generator,
    queue_loader: Callable[[], list[dict[str, object]]] | None = None,
) -> Path:
    """Generate or restore ``docs/literature/map.json`` and verify every review is on it.

    Args:
        root: Repository root.
        cache_dir: Folder holding cached ``map.json`` and ``fingerprint.txt``, or None for
            :func:`default_cache_dir`.
        generator: Callable that writes ``docs/literature/map.json`` on a cache miss.
        queue_loader: Callable returning open literature issues, or None to query GitHub.

    Returns:
        Path to the verified ``docs/literature/map.json``.

    Raises:
        RuntimeError: Any review in ``docs/literature/`` is missing from the built map.
    """
    folder = root / literature.LITERATURE
    # labinacan reads section headings from README.md while building the map.
    literature.write_index(folder)
    queue = queue_loader() if queue_loader is not None else queued(*queue_source())
    key = fingerprint(folder, queue)
    cache = cache_dir if cache_dir is not None else default_cache_dir()
    cached_map, cached_key = cache / literature.MAP, cache / FINGERPRINT_FILE
    out = folder / literature.MAP
    if (
        cached_map.is_file()
        and cached_key.is_file()
        and cached_key.read_text(encoding="utf-8").strip() == key
    ):
        shutil.copy2(cached_map, out)
        if not missing_from_map(root):
            print(f"Reused cached literature map ({key[:12]}) -> {out}")
            return out
    generator(root)
    missing = missing_from_map(root)
    if missing:
        raise RuntimeError(f"reviews missing from {out}: {missing}")
    cache.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out, cached_map)
    cached_key.write_text(key + "\n", encoding="utf-8")
    return out


def main(argv: Sequence[str] | None = None) -> int:
    """Build and verify the literature map from the command line.

    Args:
        argv: Command-line arguments, or None for ``sys.argv[1:]``.

    Returns:
        0 on success, 1 on verification failure.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--cache-dir", type=Path, default=None)
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        build_map(args.root, args.cache_dir)
    except RuntimeError as error:
        print(f"literature-map: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
