"""Tests for the measurements of Kalshi's match quotes (#3719)."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import kalshi_matches as km
from open_familyoffice.data.markets import football

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import kalshi_matches_study as study  # noqa: E402

PARAMS = {"alpha": 0.05, "unit_stake": 0.01}


def _side(bid: float, ask: float, traded: float) -> dict[str, float]:
    return {"bid": bid, "ask": ask, "traded": traded}


def _store(root: Path) -> None:
    """Two matches: one with a cheap home contract, and one with no offer on the draw."""
    rows, quotes = [], []
    for day, home_ask, draw in (("2026-12-05", 0.40, _side(0.24, 0.26, 10)),
                                ("2026-12-12", 0.50, _side(0.0, 1.0, 0))):  # fmt: skip
        rows.append({"division": "D1", "season": "2627", "date": day,
                     "kickoff": f"{day}T14:30:00+00:00", "home": "A", "away": "B",
                     "home_goals": 1, "away_goals": 0,
                     "odds": {"Avg.pre.H": 1.9, "Avg.pre.D": 3.8, "Avg.pre.A": 3.8}})  # fmt: skip
        sides = {"H": _side(home_ask - 0.02, home_ask, 5000), "D": draw,
                 "A": _side(0.24, 0.26, 20)}  # fmt: skip
        quotes.append({"date": day, "home": "A", "away": "B",
                       "quotes": {"pre": sides, "closing": sides}})  # fmt: skip
    now = datetime.now(UTC) - timedelta(hours=1)
    football.save(root, "D1", rows, now)
    km.save(root, "D1", quotes)


def test_a_division_counts_only_matches_with_three_offers(tmp_path: Path) -> None:
    _store(tmp_path)
    matches = betting.load_matches(tmp_path, ["D1"], datetime.now(UTC))
    line = study.division_line(tmp_path, "D1", matches)
    assert (line["matches"], line["first"], line["last"]) == (2, "2026-12-05", "2026-12-12")
    cost = 0.40 + 0.07 * 0.4 * 0.6 + 2 * (0.26 + 0.07 * 0.26 * 0.74)
    assert line["pre"] == {"offered": 1, "spread": 2.0, "traded": 5030,
                           "cost": pytest.approx(cost, abs=1e-4)}  # fmt: skip
    # The average is 0.5, 0.25 and 0.25 without its margin, against mids of 0.39, 0.25 and 0.25.
    assert line["gap"] == pytest.approx(11 / 3, abs=0.01)
    assert line["bias"] == pytest.approx(-11 / 3, abs=0.01)


def test_a_division_with_no_quotes_has_no_medians(tmp_path: Path) -> None:
    line = study.division_line(tmp_path, "D1", [])
    assert line["matches"] == 0
    assert line["first"] is None
    assert line["gap"] is None
    assert line["pre"] == {"offered": 0, "spread": None, "traded": None, "cost": None}


def test_the_bets_are_the_rules_and_count_what_had_traded(tmp_path: Path) -> None:
    _store(tmp_path)
    matches = betting.load_matches(tmp_path, ["D1"], datetime.now(UTC))
    line = study.bets_line(tmp_path, matches, PARAMS)
    # Only the first match has three offers. Its home contract costs 0.4168, under 1/1.9 - 0.05.
    price = 0.40 + 0.07 * 0.4 * 0.6
    assert (line["bets"], line["won"], line["price"]) == (1, 1, pytest.approx(price, abs=1e-4))
    assert line["roi"] == pytest.approx(1 / price - 1, abs=1e-4)
    assert line["expected"] == 0.5
    assert line["se"] is None  # one bet has no standard error
    # The stake of 1,000 buys 2,399 contracts, and 5,000 had traded.
    assert line["filled"]["bets"] == 1
    assert line["unfilled"] == {"bets": 0, "roi": None}
    assert list(line["by_division"]) == ["D1"]
    assert line["by_side"]["D"]["bets"] == 0


def test_two_bets_have_a_standard_error_and_no_bets_have_no_numbers(tmp_path: Path) -> None:
    _store(tmp_path)
    matches = betting.load_matches(tmp_path, ["D1"], datetime.now(UTC))
    line = study.bets_line(tmp_path, [matches[0], matches[0]], PARAMS)
    assert (line["bets"], line["se"]) == (2, 0.0)  # two equal bets
    none = study.bets_line(tmp_path, [], PARAMS)
    assert (none["bets"], none["roi"], none["se"], none["price"]) == (0, None, None, None)


def test_main_writes_a_line_per_division_and_one_for_the_bets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _store(tmp_path)

    class Unit:
        tickers = ("D1",)
        parameters = PARAMS

    class Found:
        strategies: dict[str, Any] = {"football-odds-dispersion-kalshi": Unit}

    out = tmp_path / "out.jsonl"
    monkeypatch.setattr(study, "OUT", out)
    monkeypatch.setattr(study.units, "load", Found)
    study.main([str(tmp_path)])
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    assert [x["kind"] for x in lines] == ["division", "bets"]
    assert capsys.readouterr().out == out.read_text()
