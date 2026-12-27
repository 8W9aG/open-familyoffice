"""What the live portfolio needs from each market, which weights a strategy draw (#4438)."""

# Reads data: registry/draws, units

import importlib.util
import json
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from open_familyoffice import draw as d
from open_familyoffice import units
from open_familyoffice.research import needs
from open_familyoffice.units import (
    Dataset,
    Holding,
    Portfolio,
    Registry,
    Source,
    Strategy,
    Ticker,
)

SCRIPT = Path(__file__).resolve().parents[1] / needs.SCRIPT
NOW = datetime(2026, 12, 27, 12, tzinfo=UTC)


def _script():
    spec = importlib.util.spec_from_file_location("portfolio_needs_script", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _registry(status="live", extra=()):
    prices = Dataset("prices", "prices", "D", "p", "https://example.org/", "free", ("daily",),
                     "free", "derived")  # fmt: skip
    tickers = {i: Ticker(i, i, market, "X", True, "USD", (Source("prices", i),), tradable=ok)
               for i, market, ok in (
                   ("AAA", "equities", True), ("GLD", "commodities", True),
                   ("CPI", "economic", True), ("MW-1", "art", True),
                   ("OLD", "bonds", False))}  # fmt: skip
    held = {"in": ("AAA",), "s2": ("GLD",)} | dict(extra)
    strategies = {i: Strategy(i, i, "D", "daily", "prelive", t, ()) for i, t in held.items()}
    live = Portfolio("live-one", "live-one", "D", status, (Holding("in", None),))
    return Registry({"prices": prices}, tickers, strategies, {"live-one": live})


def _needs(low, portfolio="live-one", as_of=NOW):
    return needs.Needs(portfolio, as_of.isoformat(), low)


# The need


def test_the_need_falls_with_each_strategy_that_can_add_a_source_down_to_its_floor():
    found = _needs({"fx": 0, "bonds": 3, "crypto": 15, "equities": 127})
    assert [found.of(m) for m in ("fx", "bonds", "crypto", "equities")] == [1.0, 0.5, 0.25, 0.25]
    assert found.of("options") == 1.0  # a market that the file doesn't name has none


def test_the_file_holds_the_needs_with_its_markets_in_order(tmp_path):
    path = tmp_path / "new" / "deep" / "needs.json"
    needs.write(path, _needs({"fx": 1, "bonds": 3}))
    needs.write(path, _needs({"fx": 2, "bonds": 3}))  # a second run writes over the first
    assert path.read_text() == ('{\n  "portfolio": "live-one",\n'
                                '  "as_of": "2026-12-27T12:00:00+00:00",\n'
                                '  "low": {\n    "bonds": 3,\n    "fx": 2\n  }\n}\n')  # fmt: skip
    assert needs.read(path) == _needs({"fx": 2, "bonds": 3})
    assert needs.read(tmp_path / "none.json") is None


def test_a_draw_reads_only_the_live_portfolio_s_needs_and_notes_an_old_file():
    found = _needs({})
    assert needs.usable(None, _registry(), NOW) == (None, [])
    assert needs.usable(found, _registry(), NOW + needs.OLD) == (found, [])
    kept, notes = needs.usable(found, _registry(), NOW + needs.OLD + timedelta(seconds=1))
    assert kept == found
    assert notes == ["market: draws/needs.json is more than 30 days old. "
                     "Run scripts/portfolio_needs.py"]  # fmt: skip
    assert needs.usable(found, _registry("prelive"), NOW) == (
        None, ["market: draws/needs.json is for live-one, which is not live, so no need weighs "
               "the market. Run scripts/portfolio_needs.py"])  # fmt: skip


def test_the_committed_file_names_a_portfolio_and_the_markets_that_a_draw_can_reach():
    found = needs.read(needs.FILE)
    registry = units.load()
    assert found.portfolio in registry.portfolios
    assert set(found.low) <= set(d.TRADED)
    assert all(n >= 0 for n in found.low.values())
    assert datetime.fromisoformat(found.as_of).tzinfo is not None


# The draw


def _markets(low, kind="strategies", n=3000):
    """The markets that ``n`` seeds draw for a kind, and the draws themselves."""
    seen = [x for seed in range(n)
            if (x := d.draw(_registry(), seed, NOW, needs=low)).kind == kind]  # fmt: skip
    return Counter(x.market for x in seen), seen


def test_a_market_that_needs_more_is_drawn_more_often():
    even, _ = _markets(None)
    tilted, seen = _markets(_needs({"equities": 15, "commodities": 0}))
    assert even["equities"] / even["commodities"] == pytest.approx(1, abs=0.15)
    assert tilted["equities"] / tilted["commodities"] == pytest.approx(0.25, abs=0.05)
    assert {x.market: x.need for x in seen} == {"equities": 0.25, "commodities": 1.0}


def test_with_no_needs_a_draw_is_as_before_and_records_none():
    _, seen = _markets(None, n=50)
    assert {x.need for x in seen} == {None} and not any("needs" in n for x in seen for n in x.notes)


def test_a_draw_leaves_out_the_needs_of_a_portfolio_that_is_not_live():
    other = _needs({"equities": 15}, portfolio="old-one")
    for seed in range(20):
        plain, found = d.draw(_registry(), seed, NOW), d.draw(_registry(), seed, NOW, needs=other)
        assert (found.kind, found.market, found.need) == (plain.kind, plain.market, None)
        noted = [n for n in found.notes if "old-one, which is not live" in n]
        assert len(noted) == (found.kind == "strategies")


def test_no_need_weighs_a_portfolio_s_market():
    even, _ = _markets(None, "portfolios")
    tilted, seen = _markets(_needs({"equities": 15}), "portfolios")
    assert tilted == even and {x.need for x in seen} == {None}


def test_the_command_reads_the_file_and_the_ledger_leaves_it_out(tmp_path, monkeypatch):
    from open_familyoffice import cli

    monkeypatch.setattr(units, "load", lambda root: _registry())
    needs.write(tmp_path / needs.IN_REGISTRY, _needs({"equities": 3, "commodities": 3}))
    args = ["draw", "--registry", str(tmp_path), "--seed"]
    seed = next(s for s in range(50) if d.draw(_registry(), s, NOW).kind == "strategies")
    result = CliRunner().invoke(cli.main, [*args, str(seed)])
    assert result.exit_code == 0, result.output
    (entry,) = d.entries(tmp_path / "draws")  # one draw: needs.json is not an entry
    assert entry["need"] == 0.5 and json.loads(result.output)["need"] == 0.5


# The script


def _series(sign, n=420):
    """A daily series: a wave that repeats each 3 weeks, times ``sign``, or a wave apart from it."""
    start = date(2020, 1, 6)
    wave = {1: lambda w: (w % 3) - 1, -1: lambda w: 1 - (w % 3), 0: lambda w: (w // 3 % 3) - 1}
    return [((start + timedelta(days=i)).isoformat(), 0.01 * wave[sign](i // 7) + 0.001, 0.0)
            for i in range(n)]  # fmt: skip


def _counted(monkeypatch, records, registry=None, live_series=1):
    script = _script()
    live = SimpleNamespace(series=_series(live_series) if live_series else [], bills=[])
    seen = []

    def load(unit, folder):
        seen.append((unit.id, folder))
        return records.get(unit.id)

    monkeypatch.setattr(script, "load", load)
    monkeypatch.setattr(script, "load_portfolio", lambda p, r, folder: seen.append(
        (p.id, folder)) or live)  # fmt: skip
    extra = {i: ("AAA",) if i != "both" else ("AAA", "GLD") for i in records if i != "s2"}
    found = script.count(registry or _registry(extra=extra), Path("kept"), NOW)
    return found, seen


def _record(sign, verdict="candidate", n=420):
    return SimpleNamespace(series=_series(sign, n), bills=[], record={"verdict": verdict})


def test_the_script_counts_the_strategies_that_can_add_a_source(monkeypatch):
    found, seen = _counted(monkeypatch, {
        "in": _record(0),  # held already
        "same": _record(1),  # the portfolio's own source
        "apart": _record(0),
        "against": _record(-1, "paper trade"),  # a negative correlation is low too
        "both": _record(0),
        "lost": _record(0, "rejected"),
        "short": _record(0, n=300),  # fewer weeks than a correlation needs
        "none": None,
    })  # fmt: skip
    assert found == needs.Needs("live-one", "2026-12-27T12:00:00+00:00",
                                {"equities": 3, "commodities": 1})  # fmt: skip
    assert seen[0] == ("live-one", Path("kept/portfolios"))
    assert ("in", Path("kept")) not in seen and ("same", Path("kept")) in seen


def test_the_script_stops_without_a_live_portfolio_or_its_series(monkeypatch):
    for case in ({"registry": _registry("prelive")}, {"live_series": 0}):
        with pytest.raises(SystemExit, match="no live portfolio with a recorded series"):
            _counted(monkeypatch, {}, **case)


def test_the_script_writes_the_file_and_prints_each_need(tmp_path, monkeypatch, capsys):
    script = _script()
    seen = []
    monkeypatch.setattr(script.units, "load", lambda: "registry")
    monkeypatch.setattr(script, "count", lambda *a: seen.append(a) or _needs({"fx": 0, "bonds": 3}))
    out = tmp_path / "needs.json"
    script.main(["--out", str(out), "--backtests", "kept"])
    assert seen[0][:2] == ("registry", Path("kept")) and seen[0][2].tzinfo is UTC
    assert needs.read(out) == _needs({"fx": 0, "bonds": 3})
    assert capsys.readouterr().out == (
        "bonds: 3 with a low correlation, need 0.50\nfx: 0 with a low correlation, need 1.00\n"
        f"against live-one -> {out}\n")  # fmt: skip
