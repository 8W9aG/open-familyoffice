"""The Monte Carlo path chart: its two halves, its paths and its script's data (#4992)."""

# Reads data: open_familyoffice/charts/path_sweep.js, tests/fixtures/path_sweep.svg
# Reads data: tests/fixtures/path_sweep.json

from __future__ import annotations

import json
import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from markupsafe import Markup

from open_familyoffice.charts import path_sweep, zoom
from open_familyoffice.charts.time_axis import time_ticks
from open_familyoffice.evaluation.stats import bootstrap

DRAWING = Path(__file__).parent / "fixtures" / "path_sweep.svg"  # with its data in .json
LABEL = re.compile(r'<text x="([0-9.]+)" y="([0-9.]+)" class="small" text-anchor="middle">([^<]+)<')


def _times(count, step=timedelta(days=1)):
    start = datetime(2020, 1, 1, tzinfo=UTC)
    return [(start + i * step).isoformat() for i in range(count)]


def _mc(count=1200, mean=0.0004, reps=400):
    rng = np.random.default_rng(5)
    returns = rng.normal(mean, 0.01, size=count).tolist()
    return bootstrap.monte_carlo(returns, [0.0002] * count, reps=reps, seed=0)


def _heights(svg):
    """Each path's absolute pixels down, read from its data as the script reads it."""
    group = svg.split(f'<g class="{path_sweep.PATHS}"')[1].split("</g>")[0]
    out = []
    for d in re.findall(r'<path d="([^"]+)"/>', group):
        n = [int(v) for v in re.findall(r"-?\d+", d)]
        ys = [n[1]]
        for step in n[3::2]:
            ys.append(ys[-1] + step)
        out.append(ys)
    return out


def test_the_bootstrap_keeps_paths_that_stand_for_all_of_them():
    mc = _mc()
    assert len(mc.paths) == bootstrap.SHOWN_PATHS
    assert mc.steps[0] == 0 and mc.steps[-1] == len(mc.xs) - 1
    assert len(mc.steps) == bootstrap.SHOWN_STEPS + 1
    assert all(len(p) == len(mc.steps) and p[0] == 1.0 for p in mc.paths)
    ends = [p[-1] for p in mc.paths]
    assert ends == sorted(ends)  # by rank of final wealth
    assert np.mean([e < 1.0 for e in ends]) == pytest.approx(mc.below_start, abs=0.01)
    assert np.median(ends) == pytest.approx(mc.p50[-1], rel=0.01)


def test_the_bootstrap_keeps_every_path_and_step_of_a_small_run():
    returns = [0.10, -0.20, 0.05]
    mc = bootstrap.monte_carlo(returns, [0.0] * 3, block=1, reps=4, seed=0)
    starts = np.random.default_rng(0).integers(0, 3, size=(4, 3), dtype=np.int32)
    wealth = np.cumprod(1.0 + np.asarray(returns)[starts], axis=1)
    order = np.argsort(wealth[:, -1], kind="stable")
    assert mc.steps == (0, 1, 2, 3)
    assert mc.paths == tuple((1.0, *(float(f"{v:.6g}") for v in wealth[i])) for i in order)


def test_the_kept_ranks_sit_in_the_middle_of_equal_shares(monkeypatch):
    monkeypatch.setattr(bootstrap, "SHOWN_PATHS", 2)
    monkeypatch.setattr(bootstrap, "SHOWN_STEPS", 1)
    final = np.array([7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0, 0.5])
    steps, paths = bootstrap._shown(np.column_stack([final * 2, final]), final)
    assert steps == (0, 2)
    assert paths == ((1.0, 2.0), (1.0, 6.0))  # ranks 2 and 6 of 0 to 7


def test_the_whole_drawing_and_its_data():
    svg, data = path_sweep.draw(_mc(80, reps=12), _times(80))
    assert str(svg) == DRAWING.read_text(encoding="utf-8")
    assert data == json.loads(DRAWING.with_suffix(".json").read_text(encoding="utf-8"))


def test_the_two_halves_meet_at_the_backtest_s_end():
    mc, times = _mc(), _times(1200)
    svg, data = path_sweep.draw(mc, times)
    assert isinstance(svg, Markup) and svg.startswith("<svg")
    left, top, width, height = (float(v) for v in data["box"])
    assert (left, width, height) == (390.0, 330.0, 240.0)
    own = re.search(r'<path class="curve" d="M([^"]+)"/>', svg)
    assert own is not None
    assert own.group(1).startswith("60.0 ")
    assert own.group(1).split("L")[-1] == f"{left} {data['base']}"
    assert f'<circle class="ink ring" cx="390.0" cy="{data["base"]}" r="5"/>' in svg
    assert (
        f'<path class="line sneutral mc-dots" d="M390.0 {data["base"]}L720.0 {data["base"]}"' in svg
    )
    assert f'<path class="line sneutral mc-edge" d="M390.0 {top}L390.0 {top + height}"/>' in svg
    assert f'<path class="fneutral" fill-opacity="0.09" d="M390.0 {top}L720.0 {top}L' in svg
    # The dates sit under the left half, and the elapsed time under the right half.
    labels = [(float(x), y, text) for x, y, text in LABEL.findall(svg)]
    dates = [(round(60 + i / 1200 * 330, 1), t) for i, t in time_ticks(times, 330.0)]
    assert [(x, t) for x, _, t in labels if x < 390] == dates
    per_day = 330 / 1200
    ahead = [(round(390 + n * 365.25 * per_day, 1), f"+{n}y") for n in (1, 2, 3)]
    assert [(x, t) for x, _, t in labels if x > 390] == ahead
    assert {y for _, y, _ in labels} == {f"{top + height + 15:.1f}"}


def test_every_path_is_drawn_from_the_start_and_inside_the_panel():
    mc = _mc()
    svg, data = path_sweep.draw(mc, _times(1200))
    _, top, _, height = data["box"]
    paths = _heights(svg)
    assert len(paths) == 150 and all(len(p) == len(data["x"]) for p in paths)
    assert {p[0] for p in paths} == {round(data["base"])}
    assert all(top <= y <= top + height for p in paths for y in p)
    # A path that ends with more wealth than it had at the start ends above the base line.
    for path, drawn in zip(mc.paths, paths, strict=True):
        if abs(path[-1] - 1.0) > 0.02:
            assert (drawn[-1] < data["base"]) == (path[-1] > 1.0)


def test_the_colour_changes_at_the_start_s_height():
    svg, data = path_sweep.draw(_mc(), _times(1200))
    side = (data["base"] - data["box"][1]) / 240
    found = re.search(r'<linearGradient id="(mc-side-\d+)" gradientUnits="userSpaceOnUse" x1="0" '
                      r'x2="0" y1="(\d+)" y2="(\d+)"><stop class="mc-up" offset="([0-9.]+)"/>'
                      r'<stop class="mc-down" offset="([0-9.]+)"/>', svg)  # fmt: skip
    assert found is not None
    name, y1, y2, up, down = found.groups()
    assert (int(y1), int(y2)) == (data["box"][1], data["box"][1] + 240)
    assert up == down and float(up) == pytest.approx(side, abs=0.001)
    assert name == f"mc-side-{float(up) * 1e4:.0f}"
    assert f'<g class="mc-paths" stroke="url(#{name})">' in svg


def test_the_data_follow_the_median():
    mc = _mc()
    svg, data = path_sweep.draw(mc, _times(1200))
    assert len(data["x"]) == len(data["y"]) == len(data["text"]) == len(mc.steps)
    assert (data["x"][0], data["x"][-1]) == (390.0, 720.0) and data["y"][0] == data["base"]
    points = "L".join(f"{x} {y}" for x, y in zip(data["x"], data["y"], strict=True))
    assert f'<path class="mc-halo" d="M{points}"/>' in svg
    assert f'<path class="mc-median" d="M{points}"/>' in svg
    assert data["text"][0] == "+0.0 years · median 1.00× (+0.0%)"
    last = mc.p50[-1]
    assert data["text"][-1] == f"+3.3 years · median {last:.2f}× ({last - 1:+.1%})"
    assert f'class="head mc-readout" text-anchor="end">{data["text"][-1]}</text>' in svg
    assert svg.count('class="line sneutral mc-edge"') == 3  # 5%, 95% and the divider
    assert svg.count('class="line sc1"') == 1


def test_the_text_says_what_the_chart_shows():
    mc = _mc()
    svg, _ = path_sweep.draw(mc, _times(1200))
    title = svg.split("<title>")[1].split("</title>")[0]
    assert title.startswith("From 2020 to 2023: The backtest&#x27;s wealth, then 150 of 400 Monte")
    assert f"5-95% band is {mc.p05[-1]:.2f} to {mc.p95[-1]:.2f}, its 25-75% band" in title
    assert f"{mc.p25[-1]:.2f} to {mc.p75[-1]:.2f}, and its median {mc.p50[-1]:.2f}." in title
    assert f"{mc.below_start:.1%} of paths end below the start." in title
    assert f"({mc.actual_final:.2f}) sits at the " in title
    assert f"150 of 400 paths shown, block {mc.block}, seed 0" in svg
    for name in ("Backtest, then median path", "Above the start", "Below it", "5-95% of paths",
                 "Buy-and-hold median"):  # fmt: skip
        assert f">{name}</text>" in svg
    assert path_sweep.CSS in svg


def _pills(svg):
    """The top of the median's label and of the callout, in the group that shows at the end."""
    final = svg.split(f'<g class="{path_sweep.FINAL}">')[1].split("</g>")[0]
    assert ">median</text>" in final and "of paths end below the start</text>" in final
    found = re.findall(
        r'<rect class="mc-pill" x="([0-9.]+)" y="([0-9.]+)" width="([0-9.]+)"', final
    )
    assert [float(x) for x, _, _ in found] == [658.0, 398.0]
    assert float(found[0][2]) == pytest.approx(53.2)
    return [float(y) for _, y, _ in found]


def test_the_labels_stay_clear_of_the_lines():
    # A backtest that rose, then paths that only fall: they start at the top of the panel, so
    # the callout is at the bottom. The median ends at the bottom, with room above it.
    down = bootstrap.monte_carlo([-0.01] * 30, [0.0] * 30, reps=20, seed=0)
    svg, data = path_sweep.draw(replace(down, actual=tuple(1.0 + 0.005 * i for i in range(31))))
    top = data["box"][1]
    assert data["base"] < top + 60 and data["y"][-1] > top + 180
    assert _pills(svg) == [pytest.approx(data["y"][-1] - 30, abs=0.1), top + 212]
    # The opposite: the paths rise from the bottom, so the callout is at the top, and the
    # median's label is below its end.
    up = bootstrap.monte_carlo([0.01] * 30, [0.0] * 30, reps=20, seed=0)
    svg, data = path_sweep.draw(replace(up, actual=tuple(1.0 - 0.005 * i for i in range(31))))
    assert data["base"] > top + 180 and data["y"][-1] < top + 34
    assert _pills(svg) == [pytest.approx(data["y"][-1] + 10, abs=0.1), top + 8]


def test_a_ruined_path_stops_at_the_floor():
    returns = [0.02, -1.0, 0.01, 0.03] * 5
    mc = bootstrap.monte_carlo(returns, [0.0] * 20, reps=50, seed=0)
    svg, data = path_sweep.draw(mc)
    assert "nan" not in svg and "inf" not in svg
    # The backtest is at the floor from its second period, and its paths fall as far again.
    assert ">−8.00</text>" in svg
    assert all(data["box"][1] <= y <= data["box"][1] + 240 for p in _heights(svg) for y in p)


def test_flat_wealth_draws_in_the_panel():
    mc = bootstrap.monte_carlo([0.0] * 10, [0.0] * 10, reps=20, seed=0)
    svg, data = path_sweep.draw(mc)
    assert data["base"] == data["box"][1] + 120  # the middle
    assert ">0.0% of paths end below the start</text>" in svg


@pytest.mark.parametrize(
    ("count", "step", "short", "readout"),
    [
        (2, timedelta(days=365), "y", "+2.0 years"),
        (3, timedelta(days=30), "mo", "+3.0 months"),
        (20, timedelta(hours=12), "d", "+10.0 days"),
        (60, timedelta(days=1), "mo", "+2.0 months"),
        (59, timedelta(days=1), "d", "+59.0 days"),
        (1, timedelta(days=1), " periods", "+1 periods"),
    ],
)
def test_elapsed_time_has_the_unit_that_suits_the_horizon(count, step, short, readout):
    unit = path_sweep._scale(_times(count, step), count)
    assert unit[1] == short
    mc = replace(_mc(20), xs=(0, count), steps=(0, 1))
    assert path_sweep._readouts(mc, unit)[1].startswith(f"{readout} · median ")


def test_the_axis_counts_periods_without_dates():
    svg, data = path_sweep.draw(_mc(1200))
    assert [t for _, _, t in LABEL.findall(svg)] == ["+500 periods", "+1,000 periods"]
    assert data["text"][-1].startswith("+1,200 periods · median ")


@pytest.mark.parametrize(
    ("total", "ticks"),
    [(0.9, []), (1.0, [1]), (4.9, [1, 2, 3, 4]), (5.0, [2, 4]), (10.0, [5, 10]), (26.0, [10, 20]),
     (99.0, [20, 40, 60, 80]), (100.0, [50, 100]), (300.0, [100, 200, 300])],
)  # fmt: skip
def test_elapsed_ticks_are_round_and_few(total, ticks):
    assert path_sweep.elapsed_ticks(total) == ticks


def test_the_chart_s_size_is_bounded():
    small, _ = path_sweep.draw(_mc(600), _times(600))
    large, _ = path_sweep.draw(_mc(20_000, reps=160), _times(20_000))
    assert len(large) < 46_000 and len(small) < 46_000


def test_the_section_copies_the_script(tmp_path):
    path_sweep.section(SimpleNamespace(output_dir=tmp_path))
    assert (tmp_path / path_sweep.SERVED).read_text() == path_sweep.SCRIPT.read_text()
    assert not (tmp_path / zoom.SERVED).exists()


def test_the_script_names_the_chart_s_marks():
    script = path_sweep.SCRIPT.read_text()
    for name in (path_sweep.SWEEP, path_sweep.FINAL):
        assert f'"g.{name}"' in script
    assert f'"g.{path_sweep.PATHS} path"' in script and f'"text.{path_sweep.READOUT}"' in script
    assert "data-sweep" in script and "prefers-reduced-motion: reduce" in script
