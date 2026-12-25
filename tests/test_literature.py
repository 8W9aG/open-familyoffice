"""Tests for per-review literature metadata and index generation (#1086)."""

# Reads data: open_familyoffice/site

from __future__ import annotations

import runpy
import sys
from pathlib import Path

import pytest
import yaml
from labinacan.site.literature_pages import credits, review_rows, sections

from open_familyoffice.site import literature


def _write_review(
    folder: Path,
    slug: str,
    *,
    heading: str = "# Paper Title",
    credit: str = "Author, 2020",
    section: str = "Forecasts, calibration and scoring",
    status: str = "planned",
    why: str = "A short reason.",
    title: str | None = None,
) -> tuple[Path, Path]:
    """Create one review Markdown file and its companion YAML file."""
    page = folder / f"{slug}.md"
    page.write_text(f"{heading}\n\n## Summary\n\nText.\n", encoding="utf-8")
    data: dict[str, str] = {}
    if title is not None:
        data["title"] = title
    data.update(credit=credit, section=section, status=status, why=why)
    meta = folder / f"{slug}.yaml"
    meta.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return page, meta


def test_load_entry_uses_heading_by_default_and_honours_short_title(tmp_path):
    _, meta = _write_review(tmp_path, "one", heading="# Full Title of One")
    entry = literature.load_entry(meta)
    assert entry == literature.Entry(
        "one",
        "Full Title of One",
        "Author, 2020",
        "Forecasts, calibration and scoring",
        "planned",
        "A short reason.",
    )
    _, short_meta = _write_review(tmp_path, "two", heading="# Long Title", title="Short Title")
    assert literature.load_entry(short_meta).title == "Short Title"
    no_h1 = tmp_path / "three.md"
    no_h1.write_text("No heading here.\n", encoding="utf-8")
    (tmp_path / "three.yaml").write_text(
        "credit: C, 2021\nsection: S\nstatus: used\nwhy: W.\n", encoding="utf-8"
    )
    assert literature.load_entry(tmp_path / "three.yaml").title == "three"


@pytest.mark.parametrize(
    ("heading", "body", "needle"),
    [
        ("# Bad", "- not-a-mapping\n", "bad.yaml: expected a YAML mapping"),
        (
            "# Bad",
            "credit: A, 2020\nsection: S\nstatus: used\nwhy: W.\nalpha: 1\nbeta: 2\n",
            r"bad\.yaml: unknown field\(s\): alpha, beta",
        ),
        ("# Bad", "credit: 123\nsection: S\nstatus: used\nwhy: W.\n", "bad.yaml: credit must be"),
        (
            "# Bad",
            "credit: '   '\nsection: S\nstatus: used\nwhy: W.\n",
            "bad.yaml: credit must be one non-empty line",
        ),
        (
            "# Bad",
            "credit: A, 2020\nsection: '   '\nstatus: used\nwhy: W.\n",
            "bad.yaml: section must be one non-empty line",
        ),
        ("# Bad", "credit: 'A | B'\nsection: S\nstatus: used\nwhy: W.\n", "without '|'"),
        ("# Bad", "credit: A, 2020\nsection: S\nstatus: bogus\nwhy: W.\n", "status 'bogus' not in"),
        (
            "# Bad",
            "credit: A, 2020\nsection: S\nstatus: '   '\nwhy: W.\n",
            "bad.yaml: status must be one non-empty line",
        ),
        (
            "# Bad",
            'credit: A, 2020\nsection: S\nstatus: used\nwhy: "a\\nb"\n',
            "bad.yaml: why must be one non-empty line",
        ),
        (
            "# Bad",
            "title: '   '\ncredit: A, 2020\nsection: S\nstatus: used\nwhy: W.\n",
            "bad.yaml: title must be one non-empty line",
        ),
        (
            "# Bad | Pipe",
            "credit: A, 2020\nsection: S\nstatus: used\nwhy: W.\n",
            "bad.md: title must be one non-empty line",
        ),
        (
            "# Bad",
            "title: 'Bad ] Title'\ncredit: A, 2020\nsection: S\nstatus: used\nwhy: W.\n",
            "hold ']'",
        ),
    ],
)
def test_load_entry_rejects_invalid_metadata(tmp_path, heading, body, needle):
    (tmp_path / "bad.md").write_text(f"{heading}\n", encoding="utf-8")
    meta = tmp_path / "bad.yaml"
    meta.write_text(body, encoding="utf-8")
    with pytest.raises(ValueError, match=needle):
        literature.load_entry(meta)


def test_check_index_reports_missing_folder_missing_meta_orphans_and_bad_yaml(tmp_path):
    missing_dir = tmp_path / "missing"
    assert literature.check_index(missing_dir) == [f"{missing_dir}: folder does not exist"]

    (tmp_path / "unpaired.md").write_text("# Unpaired\n", encoding="utf-8")
    (tmp_path / "orphan.yaml").write_text(
        "credit: A, 2020\nsection: S\nstatus: used\nwhy: W.\n", encoding="utf-8"
    )
    (tmp_path / "broken.md").write_text("# Broken\n", encoding="utf-8")
    (tmp_path / "broken.yaml").write_text(": [unclosed\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Literature review\n", encoding="utf-8")

    problems = literature.check_index(tmp_path)
    assert any("missing metadata for unpaired.md" in p for p in problems)
    assert any("no matching orphan.md" in p for p in problems)
    assert len(problems) == 3
    with pytest.raises(ValueError) as exc:
        literature.load_all(tmp_path)
    assert str(exc.value) == "\n".join(problems)


def test_render_and_write_index_orders_sections_and_round_trips_through_labinacan(tmp_path):
    _write_review(
        tmp_path,
        "z-paper",
        heading="# Zebra",
        credit="Zed, 2024",
        section="Market power",
        status="not applicable",
        why="Outside scope.",
    )
    _write_review(
        tmp_path,
        "a-paper",
        heading="# Alpha",
        credit="Ada, 2023",
        section="Evaluation: Sharpe inference and overfitting",
        status="used",
        why="Core metric.",
    )
    _write_review(
        tmp_path,
        "custom-b",
        heading="# Beta",
        credit="Bee, 2022",
        section="Zeta custom topic",
        status="planned",
        why="Custom section comes after preferred ones.",
    )
    _write_review(
        tmp_path,
        "custom-a",
        heading="# Aardvark",
        credit="Ant, 2021",
        section="Alpha custom topic",
        status="used",
        why="Extra sections sort alphabetically.",
    )
    _write_review(
        tmp_path,
        "under-paper",
        heading="# _Underscore",
        credit="Uni, 2024",
        section="Market power",
        status="used",
        why="Underscore sorts before letters under lower() but after under upper().",
    )
    out = literature.write_index(tmp_path)
    text = out.read_text(encoding="utf-8")
    assert text.startswith(literature.HEADER + "\n\n")
    assert "## Market power\n\n| Page | Status | Why |\n| --- | --- | --- |\n" in text
    assert text.index("_Underscore") < text.index("Zebra")
    assert text.index("## Evaluation: Sharpe inference and overfitting") < text.index(
        "## Market power"
    )
    assert text.index("## Market power") < text.index("## Alpha custom topic")
    assert text.index("## Alpha custom topic") < text.index("## Zeta custom topic")
    assert review_rows(tmp_path) == {
        "a-paper": ("used", "Core metric."),
        "under-paper": (
            "used",
            "Underscore sorts before letters under lower() but after under upper().",
        ),
        "z-paper": ("not applicable", "Outside scope."),
        "custom-a": ("used", "Extra sections sort alphabetically."),
        "custom-b": ("planned", "Custom section comes after preferred ones."),
    }
    assert credits(tmp_path) == {
        "a-paper": "Ada, 2023",
        "under-paper": "Uni, 2024",
        "z-paper": "Zed, 2024",
        "custom-a": "Ant, 2021",
        "custom-b": "Bee, 2022",
    }
    assert sections(tmp_path) == {
        "a-paper": "Evaluation: Sharpe inference and overfitting",
        "under-paper": "Market power",
        "z-paper": "Market power",
        "custom-a": "Alpha custom topic",
        "custom-b": "Zeta custom topic",
    }


def test_patch_source_link_rewrites_only_when_present(tmp_path):
    literature.patch_source_link(tmp_path)  # missing index page is a no-op
    page = tmp_path / "research" / "literature" / "index.html"
    page.parent.mkdir(parents=True)
    page.write_text('<a href="https://example.org/other">Source</a>', encoding="utf-8")
    literature.patch_source_link(tmp_path)
    assert page.read_text(encoding="utf-8") == '<a href="https://example.org/other">Source</a>'
    page.write_text(
        '<a href="https://github.com/o/r/blob/main/docs/literature/README.md">Source</a>',
        encoding="utf-8",
    )
    literature.patch_source_link(tmp_path)
    assert (
        page.read_text(encoding="utf-8")
        == '<a href="https://github.com/o/r/tree/main/docs/literature">Source</a>'
    )


def test_cli_check_and_write_and_module_entrypoint(tmp_path, capsys, monkeypatch):
    _write_review(tmp_path, "good")
    assert literature.main(["--check", "--folder", str(tmp_path)]) == 0
    assert not (tmp_path / "README.md").exists()
    assert literature.main(["--folder", str(tmp_path)]) == 0
    assert (tmp_path / "README.md").is_file()

    # Default --folder checks LITERATURE, and None argv reads sys.argv.
    monkeypatch.setattr(literature, "LITERATURE", tmp_path)
    monkeypatch.setattr(sys, "argv", ["literature", "--check"])
    assert literature.main() == 0

    with pytest.raises(SystemExit) as help_exc:
        literature.main(["--help"])
    assert help_exc.value.code == 0
    help_text = capsys.readouterr().out
    assert "Build the literature review index" in help_text
    assert "Validate metadata without writing." in help_text

    (tmp_path / "bad.md").write_text("# Bad\n", encoding="utf-8")
    assert literature.main(["--check", "--folder", str(tmp_path)]) == 1
    assert "missing metadata for bad.md" in capsys.readouterr().err

    monkeypatch.setattr(sys, "argv", ["literature", "--check", "--folder", str(tmp_path)])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(literature.__file__, run_name="__main__")
    assert exc.value.code == 1


@pytest.mark.parametrize("slug", ["index", "readme", "Upper", "bad:slug#", "-leading"])
def test_rejects_invalid_and_reserved_slugs(tmp_path, slug):
    _write_review(tmp_path, slug)
    with pytest.raises(ValueError, match="invalid review slug"):
        literature.load_entry(tmp_path / f"{slug}.yaml")
    problems = literature.check_index(tmp_path)
    assert any("invalid review slug" in p for p in problems)


def test_rejects_carriage_return_in_cell(tmp_path):
    (tmp_path / "cr.md").write_text("# Good\n", encoding="utf-8")
    meta = tmp_path / "cr.yaml"
    meta.write_text('credit: "A, 2020"\nsection: S\nstatus: used\nwhy: "a\\rb"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="one non-empty line"):
        literature.load_entry(meta)
