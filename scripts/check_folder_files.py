"""Fail if any package folder holds more than 25 tracked files (issue #1518).

Each folder inside a configured package may hold at most :data:`MAX_FILES`
tracked files directly. Files in subfolders count toward their own folder, not
toward the parent. ``__pycache__`` entries never count.

The rule is ratcheted in with :data:`BASELINE`, one ``<count> <folder>`` line
for each folder that starts over the limit. A listed folder may shrink but
never grow. When a pull request moves modules out, it lowers the line with
``--write-baseline``. At :data:`MAX_FILES`, the line is removed.

Run with ``make lint``. CI runs it in the lint step.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections import Counter
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repo_config import packages  # noqa: E402  (a script beside this one)

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "scripts" / "folder_files_baseline.txt"
MAX_FILES = 25


def tracked_files(root: Path = ROOT) -> list[str]:
    """Every tracked file that exists inside the configured packages.

    Args:
        root: The repository root.

    Returns:
        Paths relative to ``root`` using POSIX separators.
    """
    pkgs = packages(root)
    if not pkgs:
        return []
    out = subprocess.run(
        ["git", "ls-files", "--", *pkgs],
        capture_output=True,
        text=True,
        check=True,
        cwd=root,
    ).stdout
    return [rel for rel in out.splitlines() if rel and (root / rel).is_file()]


def folder_counts(paths: Iterable[str]) -> dict[str, int]:
    """Count tracked files directly inside each folder.

    Subfolder files count only toward their own immediate parent folder. Any
    path inside ``__pycache__`` is skipped.

    Args:
        paths: Relative file paths inside the repository.

    Returns:
        Sorted mapping of folder POSIX path to direct file count.
    """
    counts: Counter[str] = Counter()
    for raw in paths:
        parts = PurePosixPath(raw.replace("\\", "/")).parts
        if len(parts) < 2 or "__pycache__" in parts:
            continue
        folder = PurePosixPath(*parts[:-1]).as_posix()
        counts[folder] += 1
    return dict(sorted(counts.items()))


def read_baseline(path: Path = BASELINE) -> dict[str, int]:
    """Read the folder-count baseline from ``path``.

    Each non-empty, non-comment line has the form ``<count> <folder>``.

    Args:
        path: The baseline file.

    Returns:
        Mapping of folder POSIX path to maximum allowed file count.
    """
    if not path.exists():
        return {}
    allowed: dict[str, int] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        count_text, folder = line.split(maxsplit=1)
        allowed[folder] = int(count_text)
    return allowed


def write_baseline(counts: dict[str, int], path: Path = BASELINE) -> int:
    """Write every folder over :data:`MAX_FILES` to ``path``.

    Args:
        counts: Mapping of folder POSIX path to direct file count.
        path: The baseline file to overwrite.

    Returns:
        The number of folders written to the baseline.
    """
    head = (
        f"# Tracked files allowed directly in each package folder over {MAX_FILES} "
        "(scripts/check_folder_files.py, #1518).\n"
        f"# <files> <folder>. Lower a line as modules move out. Remove it at {MAX_FILES}.\n"
    )
    rows = sorted(
        ((folder, count) for folder, count in counts.items() if count > MAX_FILES),
        key=lambda item: (-item[1], item[0]),
    )
    path.write_text(
        head + "".join(f"{count} {folder}\n" for folder, count in rows), encoding="utf-8"
    )
    return len(rows)


def check(counts: dict[str, int], baseline: dict[str, int]) -> tuple[list[str], list[str]]:
    """Compare direct folder counts against :data:`MAX_FILES` and ``baseline``.

    Args:
        counts: Mapping of folder POSIX path to current direct file count.
        baseline: Mapping of folder POSIX path to allowed baseline count.

    Returns:
        A pair ``(over, stale)`` of error messages for folders over their limit
        and baseline entries that can shrink or be removed.
    """
    over: list[str] = []
    for folder, count in sorted(counts.items()):
        limit = max(MAX_FILES, baseline.get(folder, MAX_FILES))
        if count <= limit:
            continue
        if folder in baseline and baseline[folder] > MAX_FILES:
            over.append(
                f"{folder}: {count} files (baseline allows {limit}, max {MAX_FILES}). "
                "Split it into subpackages."
            )
        else:
            over.append(f"{folder}: {count} files (max {MAX_FILES}). Split it into subpackages.")
    stale: list[str] = []
    # Fail on stale baseline lines so every split lowers the ratchet in the same pull request.
    for folder, allowed in sorted(baseline.items()):
        now = counts.get(folder, 0)
        if allowed <= MAX_FILES or now <= MAX_FILES:
            stale.append(
                f"{folder}: {now} files (baseline allows {allowed}). "
                "Remove its line with --write-baseline."
            )
        elif now < allowed:
            stale.append(
                f"{folder}: {now} files (baseline allows {allowed}). "
                "Lower its line with --write-baseline."
            )
    return over, stale


def main(
    argv: list[str] | None = None,
    root: Path = ROOT,
    baseline: Path | None = None,
) -> int:
    """Check package folders against the limit, or write the baseline.

    Args:
        argv: Command-line arguments, or None to read ``sys.argv``.
        root: The repository root.
        baseline: Override path for the baseline file, or None for the default.

    Returns:
        Exit code: 0 on pass or baseline write, 1 when any folder or baseline fails.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--write-baseline",
        action="store_true",
        help="Write the baseline from the current folder counts.",
    )
    args = parser.parse_args(argv)
    baseline_path = baseline if baseline is not None else root / BASELINE.relative_to(ROOT)
    counts = folder_counts(tracked_files(root))
    if args.write_baseline:
        written = write_baseline(counts, baseline_path)
        print(f"Wrote {written} folders to {baseline_path.name}")
        return 0
    over, stale = check(counts, read_baseline(baseline_path))
    for message in (*over, *stale):
        print(message)
    return 1 if over or stale else 0


if __name__ == "__main__":
    sys.exit(main())
