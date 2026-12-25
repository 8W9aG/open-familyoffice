"""The rules of capital, the prices and the splits of the capped shared pool's paper (#3781)."""

# Reads data: papers/commodities-daily-four-drawn-rules-shared-pool, units

import json
import sys
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from open_familyoffice import units
from open_familyoffice.betting import betting

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import idle_capital_study as study  # noqa: E402
from idle_capital_pool import (  # noqa: E402
    AVERAGE,
    CAPPED,
    CREDIT,
    FOOTBALL,
    MEMBERS,
    PARENT,
    TAKEN,
    UNDER,
    UNIT,
    Book,
    at_price,
    quarters,
    repriced,
    swapped,
)

DAYS = 400
MEAN = (2.0, 3.4, 4.0)
MAX = (2.2, 3.6, 4.4)


@pytest.fixture(scope="module")
def book():
    start = datetime(2020, 1, 1, tzinfo=UTC)
    times = [(start + timedelta(days=d)).isoformat() for d in range(DAYS)]
    rng = np.random.default_rng(0)
    use = dict.fromkeys(MEMBERS, 1.0) | {FOOTBALL: 0.05}  # bets use little capital
    runs = {
        s: SimpleNamespace(times=times, returns=list(rng.normal(0.001, 0.01, DAYS)),
                           exposures=[use[s]] * DAYS, bills=None)
        for s in MEMBERS
    }  # fmt: skip
    return Book({"replays": runs, "bills": []})


@pytest.fixture(scope="module")
def rows():
    text = (ROOT / "papers" / UNIT / "results.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def test_the_cap_limits_the_price_members_and_not_the_bets(book):
    path = book.hold(units.load().portfolios[UNIT])
    assert path.weights[FOOTBALL] == pytest.approx(np.ones(DAYS))
    assert path.weights[CREDIT] == pytest.approx(np.full(DAYS, 0.25))
    assert path.report["pool scaled down"] == 0 and path.cost == pytest.approx(0)
    assert path.returns == pytest.approx(swapped(book.bills, book.excess, path.weights))


def test_the_parent_and_the_quarters_hold_weights_that_sum_to_one(book):
    folios = units.load().portfolios
    for folio in (folios[PARENT], quarters(folios[UNIT])):
        path = book.hold(folio)
        assert sum(path.weights.values()) == pytest.approx(np.ones(DAYS))
        assert path.report == {}
    assert path.weights[FOOTBALL] == pytest.approx(np.full(DAYS, 0.25), abs=0.02)


BET = betting.Bet(0, 1.0, "B365", 2.5)


@pytest.mark.parametrize(
    ("price", "best", "odds", "book"),
    [
        (TAKEN, MAX, 2.5, "B365"),
        (CAPPED, MAX, 2.2, "Max"),
        (CAPPED, (2.5, 3.6, 4.4), 2.5, "B365"),  # at the maximum already
        (CAPPED, None, 2.5, "B365"),
        (UNDER, None, 2.5, "B365"),
        (UNDER, (2.5, 3.6, 4.4), 2.5, "B365"),
        (AVERAGE, MAX, 2.0, "Avg"),
    ],
)
def test_a_bet_at_another_price_names_the_column_of_that_price(price, best, odds, book):
    bet = repriced(BET, best, MEAN, price)
    assert (bet.odds, bet.bookmaker, bet.stake, bet.outcome) == (odds, book, 1.0, 0)


def test_a_bet_above_the_maximum_has_no_place_under_it_and_a_wrong_price_fails():
    assert repriced(BET, MAX, MEAN, UNDER) is None
    with pytest.raises(ValueError, match="no price 'closing'"):
        repriced(BET, MAX, MEAN, "closing")


def test_the_step_keeps_the_forecasts_and_the_state_and_reprices_the_bets():
    odds = {f"{b}.pre.{o}": q[i] for b, q in (("Avg", MEAN), ("Max", MAX))
            for i, o in enumerate("HDA")}  # fmt: skip
    match = betting.Match("E0", "1920", date(2020, 1, 4), "A", "B", 1, 0, odds)
    fc = betting.Forecast(match.key, (0.5, 0.3, 0.2), (BET, replace(BET, outcome=1, odds=3.5)))
    step = at_price(lambda *_: ([fc], "state"), UNDER)
    (out,), state = step([], [match], {})
    assert state == "state" and out.probs == fc.probs
    assert [b.outcome for b in out.bets] == [1]  # 2.5 is above 2.2, and 3.5 is under 3.6


def test_the_two_parts_of_the_split_sum_to_the_gain():
    old, new = study.MINVAR, study.POOL
    ratio = {(old, old): 0.3, (new, old): 0.7, (old, new): 0.5, (new, new): 0.8}
    got = study.split(ratio)
    assert got == pytest.approx({"gain": 0.5, "football": 0.35, "others": 0.15})


def test_the_shares_of_the_risk_and_the_return_sum_to_one():
    risk, back = study.shares({"a": np.array([0.02, 0.0, 0.04]), "b": np.array([0.0, 0.01, 0.0])})
    assert sum(risk.values()) == pytest.approx(1) and sum(back.values()) == pytest.approx(1)
    assert back["a"] == pytest.approx(6 / 7)


def test_a_sharpe_ratio_of_returns_that_never_vary_is_zero():
    assert study.sharpe(np.zeros(5), 252) == 0
    assert study.sharpe(np.array([0.0, 0.02]), 1) == pytest.approx(0.5**0.5)


def test_the_bet_dates_count_only_dates_with_a_stake():
    times = [f"{d}T00:00:00+00:00" for d in ("2024-12-30", "2025-01-02", "2025-01-03")]
    row = study.bet_dates(SimpleNamespace(times=times, exposures=[0.01, 0.02, 0.0]))
    assert row["years"] == {"2024": 1, "2025": 1}
    assert (row["last_bet"], row["last_match"]) == ("2025-01-02", "2025-01-03")


def test_the_paper_rests_on_the_recorded_run(rows):
    by = {k: [r for r in rows if r["kind"] == k] for k in ("replay", "split", "price", "parts")}
    (replay,) = by["replay"]
    assert replay["periods"] == 11677 and replay["largest_gap"] < study.SAME
    assert replay["parent"]["same"] == 1
    for r in by["split"]:
        assert r["football"] + r["others"] == pytest.approx(r["gain"])
    verdicts = {r["price"]: r["verdict"] for r in by["price"]}
    assert verdicts[TAKEN] == "paper trade"
    assert verdicts[UNDER] == "rejected" and verdicts[AVERAGE] == "rejected"
    full = next(r for r in by["parts"] if r["span"] == "full")
    assert full["return"][FOOTBALL] == pytest.approx(0.944, abs=0.001)
