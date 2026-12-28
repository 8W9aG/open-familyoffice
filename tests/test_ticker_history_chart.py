"""Tests for the chart of a ticker's history on its page, and the series that feed it (#2433)."""

# Reads data: units

import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
from test_store_from_volume import NOW, FakeVolume
from test_ticker_profile import AT, _registry, _seed_store

from open_familyoffice.research import history_chart as hc
from open_familyoffice.research import profile as tp
from open_familyoffice.research import profile_format as pf
from open_familyoffice.research import reports as tr
from open_familyoffice.units import Source

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "store_from_volume.py"
_SPEC = importlib.util.spec_from_file_location("store_from_volume_2433", SCRIPT)
sfv = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(sfv)
EVERY = "".join(f"## {n}. {t}\n\nText.\n\n" for n, t in enumerate(tr.SECTIONS, 1))


def _days(values):
    return [(f"2020-01-{d:02d}", v) for d, v in enumerate(values, 1)]


def test_thin_keeps_every_point_up_to_the_limit_and_always_the_last():
    points = _days(range(1, 8))
    assert hc.thin(points, 7) == points
    assert hc.thin(points, 3) == [points[0], points[3], points[6]]
    assert hc.thin(points, 2) == [points[0], points[4], points[6]]
    assert len(hc.thin([(str(i), 1.0) for i in range(2000)])) <= hc.POINTS + 1


def test_chart_of_a_growth_of_1_is_on_a_log_scale_and_labels_the_values():
    svg = hc.chart("Alpha", _days([1.0, 10.0, 100.0]), "returns")
    assert svg is not None
    assert "Alpha: the growth of 1 in total return, 2020-01-01 to 2020-01-03" in svg
    assert "Growth of 1, log scale" in svg and "It ends at 100.00." in svg
    assert '<text x="53.0" y="312.0" class="small" text-anchor="end">1</text>' in svg
    assert ">100</text>" in svg
    # On a log scale, 10 sits halfway between 1 and 100.
    path = svg.split('<path class="line sc1" d="M')[1].split('"')[0]
    ys = [float(p.split()[1]) for p in path.split("L")]
    assert ys[1] == pytest.approx((ys[0] + ys[2]) / 2)


def test_chart_of_a_level_is_linear_and_says_its_range():
    svg = hc.chart("Spread", _days([3.0, 1.0, 4.0, 2.0]), "changes")
    assert svg is not None
    assert "Spread: the level, 2020-01-01 to 2020-01-04" in svg and ">Level<" in svg
    assert "It starts at 3 and ends at 2, with a low of 1 and a high of 4." in svg
    assert hc.chart("Spread", _days([3.0]), "changes") is None
    assert hc.chart("Flat", _days([2.0, 2.0]), "changes") is not None


def test_place_puts_the_figure_under_section_4_only():
    html, sections = tr._render(EVERY, None)
    placed = tr.place(html, sections, tr.Markup("<svg/>"))
    head = '<h2 id="4-how-it-behaves">4. How it behaves</h2>'
    assert f'{head}<div class="{tr.CHART_PANEL}"><svg/></div>' in placed
    assert tr.place(html, sections, None) == html
    assert tr.place(html, sections[:3], tr.Markup("<svg/>")) == html  # no section 4
    s = [("a", "a"), ("b", "b"), ("b2", "b2"), ("c", "c")]
    twice = tr.Markup('<h2 id="c">C</h2><p>x</p><h2>D</h2><p id="c">y</p>')
    panel = f'<div class="{tr.CHART_PANEL}"><i/></div>'
    assert tr.place(twice, s, tr.Markup("<i/>")) == (
        f'<h2 id="c">C</h2>{panel}<p>x</p><h2>D</h2><p id="c">y</p>'
    )
    assert tr.CHART_SECTION == 3
    view = tr.render(_report(), NOW, figure=tr.Markup("<svg/>"))
    assert "<svg/>" in view.html


def _report(summary="Sum."):
    return tr.Report("AAA", NOW, "2026Q4", "2026-11-30", None, ("s",), EVERY, summary)


def test_problems_wants_a_summary():
    assert tr.problems(_report()) == []
    assert tr.problems(_report("")) == ["AAA: the front matter has no summary"]


def test_profile_history_feeds_the_chart_in_section_3(tmp_path):
    reg = _registry()
    ctx = tp.context(reg, _seed_store(tmp_path), AT, first=16, step=10)
    prof = tp.compute(reg.tickers["AAA"], ctx)
    assert prof is not None and len(prof.history) == prof.bars and prof.history[0][1] == 1.0
    assert prof.history[0][0] == prof.start and prof.history[-1][0] == prof.end
    cpi = tp.compute(reg.tickers["CPI"], ctx)
    assert cpi is not None and len(cpi.history) == cpi.bars
    backtests = tmp_path / "bt"
    backtests.mkdir()
    out = pf.ticker_extras("tickers", reg.tickers["AAA"], {"AAA": _report()}, ctx, AT,
                           (NS(**{**vars(reg), "strategies": {}}), backtests))  # fmt: skip
    assert f"{reg.tickers['AAA'].name}: the growth of 1 in total return" in out["report"].html
    assert out["span"] == (prof.start, prof.end, prof.bars)
    level = pf.ticker_extras("tickers", reg.tickers["CPI"], {"CPI": _report()}, ctx, AT,
                             (NS(**{**vars(reg), "strategies": {}}), backtests))  # fmt: skip
    assert "the level" in level["report"].html
    assert cpi.used_bills is False and ctx.bills
    plain = pf.ticker_extras("tickers", reg.tickers["AAA"], {"AAA": _report()}, None, AT)
    assert "the growth of 1" not in plain["report"].html
    assert "not-prose" not in plain["report"].html


def test_history_compounds_the_returns_and_a_drawdown_is_a_fraction(tmp_path):
    days = [datetime(2026, 1, d, tzinfo=UTC) for d in (1, 2, 3, 4)]
    found = tp._history(days, days[1:], [0.5, -0.5, 1.0], [], "returns")
    assert [v for _, v in found] == [1.0, 1.5, 0.75, 1.5]
    reg = _registry()
    ctx = tp.context(reg, _seed_store(tmp_path), AT, first=16, step=10)
    prof = tp.compute(reg.tickers["AAA"], ctx)
    assert prof is not None and prof.drawdown is not None and prof.drawdown.max_loss < 1.0


def test_a_level_shows_only_when_its_dataset_publishes_raw_values():
    raw = NS(datasets={"fred": NS(publish="raw")})
    kept = NS(datasets={"fred": NS(publish="derived")})
    unit = NS(price={"daily": Source("fred", "X")}.__getitem__)
    assert pf.shows_history(None, unit, "returns") is True
    assert pf.shows_history(None, unit, "changes") is False
    assert pf.shows_history((raw, Path()), unit, "changes") is True
    assert pf.shows_history((kept, Path()), unit, "changes") is False
    ice = NS(price=lambda horizon: Source("fred", "BAMLC0A0CM"))  # ICE forbids it (#1716)
    assert pf.shows_history((raw, Path()), ice, "changes") is False
    assert pf.shows_history((raw, Path()), ice, "returns") is True


def test_profile_inputs_are_the_fixed_series_then_the_tickers_once():
    reg = _registry()
    found = tp.inputs(reg, ["AAA", "SPY", "nothing"])
    assert found == [
        Source("fred", "DTB3"),
        Source("fred", "VIXCLS"),
        Source("fred", "T10Y2Y"),
        Source("yahoo-finance", "SPY"),
        Source("yahoo-finance", "AGG"),
        Source("yahoo-finance", "AAA"),
    ]


def test_copy_series_copies_the_files_on_the_volume_and_replaces_the_old_copy(tmp_path):
    old = tmp_path / "observations" / "fred" / "OLD.jsonl"
    old.parent.mkdir(parents=True)
    old.write_text("{}\n")
    volume = FakeVolume({"observations/fred/DTB3.jsonl": b'{"a": 1}\n',
                         "observations/fred/OTHER.jsonl": b"{}\n"})  # fmt: skip
    files = ["observations/fred/DTB3.jsonl", "observations/yahoo-finance/GONE.jsonl"]
    assert sfv.copy_series(volume, tmp_path, files) == "observations/: 1 of 2 series"
    assert (tmp_path / files[0]).read_bytes() == b'{"a": 1}\n'
    assert not old.exists() and volume.reads == [files[0]]


@pytest.mark.parametrize("path", ["observations/../state.json", "ledgers/x.jsonl"])
def test_copy_series_refuses_a_file_outside_the_observations(tmp_path, path):
    with pytest.raises(sfv.VolumeError, match=f"^{path} is not inside observations/$"):
        sfv.copy_series(FakeVolume({}), tmp_path, [path])


def test_series_names_the_files_of_the_reported_tickers(tmp_path):
    reports = tmp_path / "docs"
    reports.mkdir()
    (reports / "MSFT.md").write_text(
        "---\nticker: MSFT\nwritten: 2026-12-01T00:00:00Z\nquarter: 2026Q4\n"
        "data_through: 2026-11-30\nsources: [s]\n---\nBody\n"
    )
    found = sfv.series(folder=reports)
    assert found[0] == "observations/fred/DTB3.jsonl"
    assert "observations/yahoo-finance/MSFT.jsonl" in found


def test_main_copies_the_series_too(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(sfv, "series", lambda: ["observations/fred/DTB3.jsonl"])
    volume = FakeVolume({"observations/fred/DTB3.jsonl": b"{}\n"})
    assert sfv.main([str(tmp_path)], volume) == 0
    assert capsys.readouterr().out.endswith("observations/: 1 of 1 series\n")
    assert json.loads((tmp_path / "observations/fred/DTB3.jsonl").read_text()) == {}


def test_series_names_the_membership_of_the_index_baskets_members(tmp_path):
    found = sfv.series(folder=tmp_path)  # no reports: only the baskets' series (#3591)
    assert "observations/index-history/sp100.AAPL.jsonl" in found
    assert len(found) == len(set(found))
