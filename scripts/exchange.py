"""Publish what papers and analyses read from ``exchange/``, and check that they do (#3255).

``exchange/`` is git-ignored working space. Anything in it that a paper, an analysis or a
script reads must be on a public Hugging Face dataset, at a pinned revision. That dataset is
the one that ``data/exchange-manifest.json`` names. Then others can reproduce the result.

    uv run python scripts/exchange.py stage            # copy the cited inputs, hash them
    uv run python scripts/exchange.py upload           # publish the staged copy, pin it
    uv run python scripts/exchange.py fetch [dir ...]  # download pinned files to exchange/
    uv run python scripts/exchange.py check            # CI: every cited input is pinned

``stage`` writes the copies to a staging folder. In text files it rewrites the local home
directory to ``~``, so no published file holds a local path. The manifest hashes those
copies, and ``fetch`` checks them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # repo_config, beside this script

from labinacan.config import config, use  # noqa: E402
from repo_config import exchange as exchange_config  # noqa: E402

use(Path(__file__).resolve().parents[1] / "pyproject.toml")  # this repository's values (#6629)

MANIFEST = Path("data/exchange-manifest.json")
EXCHANGE = Path("exchange")
STAGING = Path("exchange/.published")
REPO = config().hf_dataset
# The files that cite inputs: papers, analyses, scripts and the package.
CITING = ("papers", "docs", "scripts", config().package, ".claude")
# A path that starts at exchange/. A word before it cites nothing, as in a URL's
# "fileexchange/23271".
NAME = re.compile(r"(?<![A-Za-z0-9_-])exchange/([A-Za-z0-9._-]+)")
# The same for `git grep -E`, which has no lookbehind: the character before is matched too.
GREP = r"(^|[^A-Za-z0-9_-])exchange/[A-Za-z0-9._-]+"
# The project's part (scripts/repo_config.py, [tool.labinacan.exchange], #6631).
PROJECT = exchange_config(Path(__file__).resolve().parents[1])
# Names under exchange/ that are only outputs or working folders, never cited inputs. A
# command writes them, and no analysis reads them. The staging folder is one of them.
OUTPUTS = {*PROJECT["outputs"], ".published"}
# A case-insensitive file system, such as macOS's, opens a name in upper case as the same
# folder in lower case. So the names compare without case.
OUTPUTS_FOLDED = {name.casefold() for name in OUTPUTS}
OUTPUT_FILE = re.compile(r"^(ev|review|score)\.|\.(prompt\.md|response\.json)$", re.IGNORECASE)
# Inputs that stay unpublished, each with why, and how to make them again.
UNPUBLISHED = dict(PROJECT["unpublished"])
TEXT = {".json", ".jsonl", ".md", ".txt", ".log", ".csv"}
CARD = f"""---
license: other
pretty_name: {config().name} exchange inputs
---

# {config().name}: inputs of papers and analyses

The files that papers, analyses and scripts of
[{config().name}]({config().repo_url}) read from its
git-ignored `exchange/` folder. {PROJECT["contents"]} `data/exchange-manifest.json` in the
repository pins this dataset's revision and each file's SHA-256, and
`scripts/exchange.py fetch` downloads and checks them.

{PROJECT["terms"]}
"""


def cited() -> set[str]:
    """The names under ``exchange/`` that tracked papers, analyses and scripts read."""
    out = subprocess.run(["git", "grep", "-ohE", GREP, "--", *CITING],
                         capture_output=True, text=True, check=False).stdout  # fmt: skip
    names = {m.group(1).rstrip(".") for m in NAME.finditer(out)}
    return {n for n in names if _citable(n)}


def _citable(name: str) -> bool:
    """Whether ``name`` can be a cited input under ``exchange/``.

    An empty name or a name that starts with "." comes from prose such as "exchange/."
    and would stage the whole folder, so it is refused.
    """
    if not name or name.startswith("."):
        return False
    return name.casefold() not in OUTPUTS_FOLDED and not OUTPUT_FILE.search(name)


def write_manifest(manifest: dict) -> None:
    """Write ``manifest`` with one line per folder, so that it stays short to review."""
    groups: dict[str, dict[str, str]] = {}
    for rel, digest in sorted(manifest["files"].items()):
        folder, _, name = rel.partition("/")
        groups.setdefault(folder, {})[name] = digest
    head = {k: v for k, v in manifest.items() if k != "files"}
    lines = [
        f"  {json.dumps(k)}: {json.dumps(v, sort_keys=True)}," for k, v in sorted(head.items())
    ]
    body = [f"    {json.dumps(f)}: {json.dumps(g, sort_keys=True)}" for f, g in groups.items()]
    text = "{\n" + "\n".join(lines) + '\n  "folders": {\n' + ",\n".join(body) + "\n  }\n}\n"
    MANIFEST.write_text(text, encoding="utf-8")


def read_manifest() -> dict:
    """The manifest, with ``files`` as ``{path: sha256}``; empty if there is none."""
    if not MANIFEST.exists():
        return {"revision": None, "files": {}}
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    folders = data.pop("folders", {})
    files = {f"{f}/{n}" if n else f: d for f, g in folders.items() for n, d in g.items()}
    return {**data, "files": files}


def _excluded(rel: str) -> bool:
    """Whether a file under ``exchange/`` must never be staged.

    That is an unpublished input, a file in an output folder (``bench`` holds the
    benchmark's private test split), or any ``*.private.*`` file.
    """
    parts = Path(rel).parts
    if parts and parts[0].casefold() in OUTPUTS_FOLDED or ".private." in Path(rel).name.casefold():
        return True
    return any(Path(rel).match(pattern) for pattern in UNPUBLISHED)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def stage(home: str) -> dict:
    """Copy every cited input to the staging folder, with ``home`` rewritten to ``~``."""
    if STAGING.exists():
        shutil.rmtree(STAGING)
    files: dict[str, str] = {}
    for name in sorted(cited()):
        source = EXCHANGE / name
        if (
            source.resolve() == EXCHANGE.resolve()
            or EXCHANGE.resolve() not in source.resolve().parents
        ):
            raise SystemExit(f"exchange/{name}: not a name inside exchange/")
        paths = [source] if source.is_file() else sorted(source.rglob("*"))
        # A link could point outside exchange/, and a dot-file is local state, so neither goes.
        paths = [
            path
            for path in paths
            if path.is_file()
            and not path.is_symlink()
            and not any(part.startswith(".") for part in path.relative_to(EXCHANGE).parts)
        ]
        for path in paths:
            rel = path.relative_to(EXCHANGE).as_posix()
            if _excluded(rel):
                continue
            target = STAGING / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if path.suffix in TEXT:  # bytes, so that nothing but the home folder changes
                target.write_bytes(path.read_bytes().replace(home.encode(), b"~"))
            else:
                shutil.copyfile(path, target)
            files[rel] = _sha256(target)
    (STAGING / "README.md").write_text(CARD, encoding="utf-8")
    return {"repo": REPO, "revision": None, "unpublished": UNPUBLISHED, "files": files}


def missing() -> list[str]:
    """Cited names that are neither in the manifest nor unpublished on purpose."""
    published = {rel.split("/", 1)[0] for rel in read_manifest()["files"]}
    kept_back = {pattern.split("/", 1)[0] for pattern in UNPUBLISHED}
    return sorted(cited() - published - kept_back)


def upload(manifest: dict) -> str:
    """Publish the staging folder to the public dataset.

    Each staged file is hashed again against ``manifest`` first, so a file changed since
    ``stage`` is never published. Files on the dataset that aren't staged are deleted.

    Args:
        manifest: The manifest that ``stage`` wrote, with each staged file's hash.

    Returns:
        The new commit's id.

    Raises:
        SystemExit: The staged files no longer match the manifest.
    """
    from huggingface_hub import HfApi

    # fetch checks each file against the manifest's hash, so publish only files that match it.
    staged = {
        path.relative_to(STAGING).as_posix(): _sha256(path)
        for path in STAGING.rglob("*")
        if path.is_file() and path != STAGING / "README.md"
    }
    if staged != manifest["files"]:
        raise SystemExit(f"{STAGING} no longer matches {MANIFEST}: run `exchange.py stage` again")
    api = HfApi()
    # delete_patterns drops dataset files that are no longer staged, so the dataset is the stage.
    api.create_repo(REPO, repo_type="dataset", private=False, exist_ok=True)
    message = "Inputs that papers and analyses read (#3255)"
    info = api.upload_folder(
        repo_id=REPO,
        repo_type="dataset",
        folder_path=str(STAGING),
        commit_message=message,
        delete_patterns="*",
    )
    return info.oid


def fetch(names: list[str]) -> int:
    """Download the pinned files of ``names`` (default: all) into ``exchange/``, checked."""
    from huggingface_hub import hf_hub_download

    manifest = read_manifest()
    bad = 0
    for rel, digest in manifest["files"].items():
        if names and rel.split("/", 1)[0] not in names:
            continue
        target = EXCHANGE / rel
        if EXCHANGE.resolve() not in target.resolve().parents:
            print(f"refused: {rel} leaves exchange/")
            bad += 1
            continue
        local = Path(hf_hub_download(manifest["repo"], rel, repo_type="dataset",
                                     revision=manifest["revision"]))  # fmt: skip
        if _sha256(local) != digest:  # checked before anything is written
            print(f"hash mismatch: {rel}")
            bad += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(local, target)
    return 1 if bad else 0


def main() -> int:
    """Run one subcommand."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("stage")
    sub.add_parser("upload")
    sub.add_parser("check")
    fetching = sub.add_parser("fetch")
    fetching.add_argument("names", nargs="*")
    opts = parser.parse_args()
    if opts.command == "stage":
        manifest = stage(str(Path.home()))
        write_manifest(manifest)
        print(f"staged {len(manifest['files'])} files in {STAGING}; manifest has no revision yet")
        return 0
    if opts.command == "upload":
        manifest = read_manifest()
        manifest["revision"] = upload(manifest)
        write_manifest(manifest)
        print(f"published {REPO} at {manifest['revision']}")
        return 0
    if opts.command == "fetch":
        return fetch(opts.names)
    gaps = missing()
    if MANIFEST.exists() and read_manifest()["revision"] is None:
        print(f"{MANIFEST} has no revision: run scripts/exchange.py upload")
        return 1
    for name in gaps:
        print(f"exchange/{name} is cited but not published: run `exchange.py stage`, then `upload`")
    return 1 if gaps else 0


if __name__ == "__main__":
    sys.exit(main())
