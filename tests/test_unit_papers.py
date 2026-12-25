"""A paper, or an issue for one, for each unit with the verdict "paper trade" (#1846)."""

# Reads data: backtests, papers

import json

from open_familyoffice.evaluation.evaluation import PROMOTED, VERDICTS
from open_familyoffice.site import unit_papers


def test_every_promoted_unit_has_a_paper_or_waits_for_one():
    assert unit_papers.problems() == []


def test_the_rule_reads_the_one_verdict():
    assert PROMOTED == "paper trade" and PROMOTED in VERDICTS


def _tree(tmp_path):
    """Backtests of four units, of which three are promoted, and empty papers."""
    strategies, portfolios = tmp_path / "backtests", tmp_path / "backtests" / "portfolios"
    portfolios.mkdir(parents=True)
    for folder, unit, verdict in [
        (strategies, "a", PROMOTED),
        (strategies, "b", "candidate"),
        (strategies, "c", PROMOTED),
        (portfolios, "p", PROMOTED),
    ]:
        (folder / f"{unit}.json").write_text(json.dumps({"verdict": verdict}))
    (strategies / "d.json").write_text(json.dumps({}))  # a record with no verdict
    papers = tmp_path / "papers"
    (papers / "awaiting_paper").mkdir(parents=True)
    return {"strategies": strategies, "portfolios": portfolios}, papers, papers / "awaiting_paper"


def test_promoted_lists_each_kind_sorted(tmp_path):
    folders, _, _ = _tree(tmp_path)
    assert unit_papers.promoted(folders) == [
        ("portfolios", "p"),
        ("strategies", "a"),
        ("strategies", "c"),
    ]


def test_a_promoted_unit_with_neither_paper_nor_issue_fails(tmp_path):
    folders, papers, folder = _tree(tmp_path)
    assert unit_papers.missing(folders, papers, folder) == [
        ("portfolios", "p"),
        ("strategies", "a"),
        ("strategies", "c"),
    ]
    found = unit_papers.problems(folders, papers, folder)
    assert found[0] == (
        "portfolios/p: its verdict is 'paper trade' and it has no papers/p/README.md; open an "
        "issue for its paper and add awaiting_paper/p.txt with the line 'portfolios/p #<issue>'"
    )
    assert len(found) == 3


def test_a_paper_or_an_awaiting_file_covers_a_unit(tmp_path):
    folders, papers, folder = _tree(tmp_path)
    (papers / "a").mkdir()
    (papers / "a" / "README.md").write_text("# A\n\nIts page: strategies/a.html.\n")
    (folder / "c.txt").write_text("strategies/c #12\n")
    (folder / "p.txt").write_text("portfolios/p #13\n")
    assert unit_papers.missing(folders, papers, folder) == []
    assert unit_papers.problems(folders, papers, folder) == []
    assert unit_papers.awaiting(folder) == {"c.txt": ("strategies", "c"),
                                            "p.txt": ("portfolios", "p")}  # fmt: skip


def test_a_stale_wrong_or_malformed_awaiting_file_fails(tmp_path):
    folders, papers, folder = _tree(tmp_path)
    (papers / "a").mkdir()
    (papers / "a" / "README.md").write_text("# A\n\nIts page: strategies/a.html.\n")
    (folder / "a.txt").write_text("strategies/a #1\n")  # a has its paper now
    (folder / "b.txt").write_text("strategies/b #2\n")  # b is a candidate
    (folder / "x.txt").write_text("strategies/c #3\n")  # the wrong name
    (folder / "p.txt").write_text("p #4\n")  # no kind
    assert unit_papers.problems(folders, papers, folder) == [
        "portfolios/p: its verdict is 'paper trade' and it has no papers/p/README.md; open an "
        "issue for its paper and add awaiting_paper/p.txt with the line 'portfolios/p #<issue>'",
        "awaiting_paper/a.txt: a has its paper now; delete the file",
        "awaiting_paper/b.txt: strategies/b is not 'paper trade'; delete it",
        "awaiting_paper/p.txt: write one line '<kind>/<unit-id> #<issue>'",
        "awaiting_paper/x.txt: name the file c.txt",
    ]


def test_a_paper_must_link_to_its_units_page(tmp_path):
    folders, papers, folder = _tree(tmp_path)
    (papers / "a").mkdir()
    (papers / "a" / "README.md").write_text("# A\n\nNo link.\n")
    (folder / "c.txt").write_text("strategies/c #12\n")
    (folder / "p.txt").write_text("portfolios/p #13\n")
    assert unit_papers.problems(folders, papers, folder) == [
        "papers/a/README.md: link to the unit's page, strategies/a.html"
    ]


def test_published_needs_the_metadata_file(tmp_path):
    (tmp_path / "a").mkdir()
    assert not unit_papers.paper("a", tmp_path) and not unit_papers.published("a", tmp_path)
    (tmp_path / "a" / "README.md").write_text("# A\n")
    assert unit_papers.paper("a", tmp_path) and not unit_papers.published("a", tmp_path)
    (tmp_path / "a" / "paper.yml").write_text("title: A\n")
    assert unit_papers.published("a", tmp_path)
    assert unit_papers.page("portfolios", "p") == "portfolios/p.html"


def test_links_name_only_published_papers(tmp_path):
    for unit, files in {"a": ("README.md", "paper.yml"), "b": ("README.md",)}.items():
        (tmp_path / unit).mkdir()
        for name in files:
            (tmp_path / unit / name).write_text("x\n")
    assert unit_papers.links(["a", "b", "c"], tmp_path) == {"a": "research/a/index.html"}
