"""Tests for building ``papers/README.md`` from each paper's ``paper.yml`` (#1087)."""

# Reads data: open_familyoffice/site, papers

from __future__ import annotations

import runpy
import shutil
import sys
from pathlib import Path

import pytest
import yaml
from labinacan.site.research import load_papers

from open_familyoffice.site import paper_index
from open_familyoffice.site.paper_index import Entry, check_index, load_entries, main, render_index

REPO_PAPERS = Path(__file__).parents[1] / "papers"


def _make_paper(root: Path, slug: str, title: str, date: str) -> None:
    folder = root / slug
    folder.mkdir(parents=True)
    (folder / "README.md").write_text(
        f"# {title}\n\nAbstract.\n\n**Status:** Preprint. Work left: #1.\n", encoding="utf-8"
    )
    meta = {"type": "article", "title": title, "date-released": date, "version": "preprint"}
    (folder / "paper.yml").write_text(yaml.safe_dump(meta, sort_keys=False), encoding="utf-8")


def test_real_papers_all_have_valid_metadata_and_generated_index_matches(tmp_path):
    assert check_index(REPO_PAPERS) == []
    entries = load_entries(REPO_PAPERS)
    folders = sorted(p.parent.name for p in REPO_PAPERS.glob("*/README.md"))
    assert sorted(e.slug for e in entries) == folders
    # Entries sort newest-first by date-released, and alphabetically by slug on equal dates.
    assert [e.date for e in entries] == sorted((e.date for e in entries), reverse=True)
    for i in range(len(entries) - 1):
        if entries[i].date == entries[i + 1].date:
            assert entries[i].slug < entries[i + 1].slug
    # Each entry matches its paper.yml date-released and title verbatim.
    for entry in entries:
        meta = yaml.safe_load((REPO_PAPERS / entry.slug / "paper.yml").read_text(encoding="utf-8"))
        assert entry.date == str(meta["date-released"])
        assert entry.title == meta["title"]
    # Generated README.md loads cleanly through labinacan.site.research.load_papers.
    copy = tmp_path / "papers"
    copy.mkdir()
    for slug in folders[:2]:
        shutil.copytree(REPO_PAPERS / slug, copy / slug)
    written = paper_index.write_index(copy)
    assert written == copy / "README.md"
    loaded = load_papers(copy, "https://github.com/8W9aG/open-familyoffice")
    assert [p.slug for p in loaded] == [e.slug for e in load_entries(copy)]
    assert [p.published for p in loaded] == [e.date for e in load_entries(copy)]


def test_render_index_and_ordering(tmp_path):
    assert render_index([]) == paper_index.HEADER + "\n"
    _make_paper(tmp_path, "zeta", "Zeta Study", "2026-12-01")
    _make_paper(tmp_path, "alpha", "Alpha Study", "2026-12-01")
    _make_paper(tmp_path, "older", "Older Study", "2026-11-28")
    # Non-paper folders without README.md (such as awaiting_review/) are ignored.
    (tmp_path / "awaiting_review").mkdir()
    (tmp_path / "awaiting_review" / ".gitkeep").write_text("", encoding="utf-8")

    entries = load_entries(tmp_path)
    assert entries == [
        Entry("alpha", "2026-12-01", "Alpha Study"),
        Entry("zeta", "2026-12-01", "Zeta Study"),
        Entry("older", "2026-11-28", "Older Study"),
    ]
    text = render_index(entries)
    assert text.startswith(paper_index.HEADER + "\n\n")
    assert text.splitlines()[-3:] == [
        "- 2026-12-01: [Alpha Study](alpha/README.md)",
        "- 2026-12-01: [Zeta Study](zeta/README.md)",
        "- 2026-11-28: [Older Study](older/README.md)",
    ]


def test_validation_catches_missing_and_invalid_metadata(tmp_path):
    (tmp_path / "missing").mkdir()
    (tmp_path / "missing" / "README.md").write_text("# Missing\n", encoding="utf-8")

    (tmp_path / "not_map").mkdir()
    (tmp_path / "not_map" / "README.md").write_text("# NotMap\n", encoding="utf-8")
    (tmp_path / "not_map" / "paper.yml").write_text("- a list\n", encoding="utf-8")

    (tmp_path / "bad_fields").mkdir()
    (tmp_path / "bad_fields" / "README.md").write_text("# Bad\n", encoding="utf-8")
    (tmp_path / "bad_fields" / "paper.yml").write_text(
        "date-released: tomorrow\ntitle: 123\n", encoding="utf-8"
    )
    # Write a real multi-line title and missing date in another folder.
    (tmp_path / "multiline").mkdir()
    (tmp_path / "multiline" / "README.md").write_text("# Multi\n", encoding="utf-8")
    (tmp_path / "multiline" / "paper.yml").write_text(
        "title: |\n  First\n  Second\n", encoding="utf-8"
    )

    problems = check_index(tmp_path)
    assert "missing: missing paper.yml (run scripts/papers.py new)" in problems
    assert "not_map: paper.yml must be a YAML mapping" in problems
    assert "bad_fields: paper.yml date-released must be YYYY-MM-DD" in problems
    assert "bad_fields: paper.yml title must be a non-empty single-line string" in problems
    assert "multiline: paper.yml date-released must be YYYY-MM-DD" in problems
    assert "multiline: paper.yml title must be a non-empty single-line string" in problems
    with pytest.raises(ValueError, match="missing paper.yml"):
        load_entries(tmp_path)


def test_cli_check_and_write(tmp_path, capsys, monkeypatch):
    _make_paper(tmp_path, "one", "Paper One", "2026-12-02")
    assert main(["--check", "--folder", str(tmp_path)]) == 0
    assert not (tmp_path / "README.md").exists()

    assert main(["--folder", str(tmp_path)]) == 0
    assert "- 2026-12-02: [Paper One](one/README.md)" in (tmp_path / "README.md").read_text()

    # Custom metadata filename (--meta) is forwarded to both check and write.
    cff_dir = tmp_path / "cff"
    (cff_dir / "two").mkdir(parents=True)
    (cff_dir / "two" / "README.md").write_text("# Two\n", encoding="utf-8")
    (cff_dir / "two" / "CITATION.cff").write_text(
        "title: Paper Two\ndate-released: '2026-12-02'\n", encoding="utf-8"
    )
    assert main(["--folder", str(cff_dir), "--meta", "CITATION.cff"]) == 0
    assert "- 2026-12-02: [Paper Two](two/README.md)" in (cff_dir / "README.md").read_text()

    # Default --folder and sys.argv=None work against the real repo papers/ folder.
    monkeypatch.setattr("sys.argv", ["paper_index", "--check"])
    assert main() == 0

    with pytest.raises(SystemExit):
        main(["--help"])
    help_text = capsys.readouterr().out
    assert "\nBuild papers/README.md from paper metadata.\n" in help_text
    assert "  Validate metadata without writing.\n" in help_text

    (tmp_path / "broken").mkdir()
    (tmp_path / "broken" / "README.md").write_text("# Broken\n", encoding="utf-8")
    assert main(["--check", "--folder", str(tmp_path)]) == 1
    assert "broken: missing paper.yml" in capsys.readouterr().err

    monkeypatch.setattr(sys, "argv", ["paper_index", "--check", "--folder", str(tmp_path)])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(paper_index.__file__, run_name="__main__")
    assert exc.value.code == 1
