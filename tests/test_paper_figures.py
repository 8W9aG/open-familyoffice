"""The papers' figures agree with their results, and the animated ones move safely."""

# Reads data: papers

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))

import paper_figures  # noqa: E402

FIGURES = sorted(paper_figures.FIGURES, key=str)


@pytest.mark.parametrize("path", FIGURES, ids=lambda p: p.name)
def test_each_figure_is_drawn_from_its_results(path):
    draw = paper_figures.FIGURES[path]
    expected = draw(paper_figures.results(path.parents[1]))
    assert path.read_text() == expected, f"run scripts/paper_figures.py: {path.name} is stale"


@pytest.mark.parametrize("path", FIGURES, ids=lambda p: p.name)
def test_an_animated_figure_loops_briefly_rests_on_its_last_frame_and_stays_small(path):
    svg = path.read_text()
    assert path.stat().st_size <= 200_000
    assert "prefers-reduced-motion" in svg
    cycles = [float(s) for s in re.findall(r"animation:\S+ ([\d.]+)s ", svg)]
    for cycle in cycles:
        assert 4 <= cycle <= 15
    for rule in re.findall(r"\.(\w+)\{animation:[^}]*\}", svg):
        assert re.search(rf"\.{rule}\{{animation:[^}}]*infinite;[^}}]*opacity", svg), rule


def test_the_calibration_paper_has_an_animated_figure():
    assert "@keyframes" in (paper_figures.CALIBRATION / "media" / "power.svg").read_text()


def test_results_read_each_study_s_file_after_the_paper_s_own(tmp_path):
    (tmp_path / "results.jsonl").write_text('{"a": 1}\n')
    (tmp_path / "results-z.jsonl").write_text('{"z": 1}\n')
    (tmp_path / "results-b.jsonl").write_text('{"b": 1}\n{"b": 2}\n')
    (tmp_path / "other.jsonl").write_text('{"x": 1}\n')
    assert paper_figures.results(tmp_path) == [{"a": 1}, {"b": 1}, {"b": 2}, {"z": 1}]
