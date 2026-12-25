"""Literature reviews never edit shared index or map files (#1086)."""

# Reads data: .claude, docs/literature, tests

from __future__ import annotations

import hashlib
import importlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
from labinacan.literature_map_io import missing_from_map
from labinacan.site.literature_pages import credits, map_text, review_rows, sections

from open_familyoffice.site import literature

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
build_map_mod = importlib.import_module("build_literature_map")


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def test_shared_literature_files_are_untracked_and_gitignored():
    # #1086: committing README.md or map.json makes parallel literature PRs conflict.
    for rel in ("docs/literature/README.md", "docs/literature/map.json"):
        assert _git("ls-files", "--error-unmatch", rel).returncode != 0, f"{rel} tracked"
        assert _git("check-ignore", "-q", rel).returncode == 0, f"{rel} not gitignored"


def test_every_review_has_valid_metadata_and_round_trips_through_labinacan(tmp_path):
    folder = ROOT / literature.LITERATURE
    assert literature.check_index(folder) == []
    entries = literature.load_all(folder)
    assert len(entries) >= 250
    (tmp_path / "README.md").write_text(literature.render_index(entries), encoding="utf-8")
    expected = {entry.slug for entry in entries}
    assert set(review_rows(tmp_path)) == expected
    assert set(credits(tmp_path)) == expected
    assert set(sections(tmp_path)) == expected


def test_adding_two_reviews_in_parallel_touches_no_shared_file(tmp_path):
    # Each review adds only its own <slug>.md and <slug>.yaml; existing files never change.
    (tmp_path / "first.md").write_text("# First\n\n## Summary\n\nOne.\n", encoding="utf-8")
    (tmp_path / "first.yaml").write_text(
        "credit: A, 2020\nsection: Market power\nstatus: used\nwhy: First.\n", encoding="utf-8"
    )
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}

    (tmp_path / "second.md").write_text("# Second\n\n## Summary\n\nTwo.\n", encoding="utf-8")
    (tmp_path / "second.yaml").write_text(
        "credit: B, 2021\nsection: Market power\nstatus: planned\nwhy: Second.\n", encoding="utf-8"
    )
    after = {p.name: p.read_bytes() for p in tmp_path.iterdir()}

    assert set(after) - set(before) == {"second.md", "second.yaml"}
    for name, content in before.items():
        assert after[name] == content
    assert [e.slug for e in literature.load_all(tmp_path)] == ["first", "second"]


def test_literature_review_skill_does_not_bring_back_shared_file_edits():
    skill = (ROOT / ".claude" / "skills" / "literature-review" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "docs/literature/README.md" not in skill
    assert "docs/literature/map.json" not in skill
    assert "docs/literature/<short-slug>.yaml" in skill


def test_every_review_is_on_the_map_when_built():
    # When the map is present (after `make literature-map` or `make deploy-prepare`), verify it.
    if (ROOT / literature.LITERATURE / literature.MAP).is_file():
        assert missing_from_map(ROOT) == []


def _fake_map(folder: Path, slugs: list[str]) -> dict[str, object]:
    rows = []
    for slug in slugs:
        text = map_text(folder / f"{slug}.md")
        assert text is not None
        rows.append(
            {
                "name": slug,
                "x": 0.5,
                "y": 0.5,
                "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "region": 1,
                "neighbours": [],
            }
        )
    return {
        "model": build_map_mod.MODEL,
        "layout": "umap seed 1",
        "compactness": 1.0,
        "regions": [{"number": 1, "name": "Topic", "x": 0.5, "y": 0.5, "size": len(rows)}],
        "reviews": rows,
        "queued": [],
    }


def test_build_literature_map_caches_and_verifies_coverage(tmp_path):
    folder = tmp_path / "docs" / "literature"
    folder.mkdir(parents=True)
    (folder / "one.md").write_text("# One\n\n## Summary\n\nText.\n", encoding="utf-8")
    (folder / "one.yaml").write_text(
        "credit: A, 2020\nsection: Topic\nstatus: used\nwhy: Reason.\n", encoding="utf-8"
    )
    cache = tmp_path / "cache"
    calls = 0

    def fake_gen(root: Path) -> None:
        nonlocal calls
        calls += 1
        out = root / literature.LITERATURE / literature.MAP
        out.write_text(json.dumps(_fake_map(folder, ["one"])), encoding="utf-8")

    # First run builds and caches the map; second run reuses the cache without calling generator.
    out = build_map_mod.build_map(tmp_path, cache, generator=fake_gen, queue_loader=list)
    assert out.is_file() and calls == 1
    assert (folder / "README.md").is_file()
    build_map_mod.build_map(tmp_path, cache, generator=fake_gen, queue_loader=list)
    assert calls == 1

    # Adding a review invalidates the cache, and an incomplete map fails verification.
    (folder / "two.md").write_text("# Two\n\n## Summary\n\nMore.\n", encoding="utf-8")
    (folder / "two.yaml").write_text(
        "credit: B, 2021\nsection: Topic\nstatus: planned\nwhy: Second.\n", encoding="utf-8"
    )
    with pytest.raises(RuntimeError, match="two"):
        build_map_mod.build_map(tmp_path, cache, generator=fake_gen, queue_loader=list)
    assert calls == 2


def test_run_generator_strips_modal_credentials(tmp_path, monkeypatch):
    seen: dict[str, dict[str, str]] = {}

    def fake_run(cmd, cwd, env, check):
        seen["env"] = dict(env)

    monkeypatch.setenv("MODAL_TOKEN_ID", "ak-test")
    monkeypatch.setenv("MODAL_TOKEN_SECRET", "as-test")
    monkeypatch.setattr(build_map_mod.subprocess, "run", fake_run)
    build_map_mod.run_generator(tmp_path)
    assert "MODAL_TOKEN_ID" not in seen["env"]
    assert "MODAL_TOKEN_SECRET" not in seen["env"]
