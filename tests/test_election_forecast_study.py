"""The model and the statistics of the paper on election forecasts and markets (#4622)."""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import election_forecast_data as data  # noqa: E402
import election_forecast_model as em  # noqa: E402
import election_forecast_study as study  # noqa: E402

FIT = em.Fit({"senate": 1.0}, {"senate": 1.0}, 1.0, 3.0, 4.0, 2.0)
AT = datetime(2026, 11, 2)


def race(**change: object) -> em.Race:
    """A race with a one-poll lead of 4 points in a neutral state."""
    base = {
        "cycle": 2022,
        "office": "senate",
        "state": "PA",
        "polls": 1.0,
        "average": 4.0,
        "lean": 0.0,
        "national": 0.0,
        "actual": 2.0,
        "won": 1,
    }
    return em.Race(**{**base, **change})  # type: ignore[arg-type]


def test_average_keeps_the_newest_poll_of_each_pollster() -> None:
    polls = [em.Poll("A", 0, 600, 2), em.Poll("A", 5, 600, 50), em.Poll("B", 14, 600, 8)]
    mean, count = em.average(polls)
    assert count == pytest.approx(1.5)
    assert mean == pytest.approx((2 + 0.5 * 8) / 1.5)


def test_average_takes_the_mean_of_one_pollsters_questions_and_caps_the_sample() -> None:
    mean, count = em.average([em.Poll("A", 0, 6000, 2), em.Poll("A", 0, 6000, 4)])
    assert (mean, count) == (pytest.approx(3), pytest.approx(2.5**0.5))


def test_forecast_blends_the_polls_with_the_fundamentals() -> None:
    margin, error = em.forecast(FIT, race(lean=-6.0, national=2.0))
    assert margin == pytest.approx(0.5 * 4 + 0.5 * -4)
    assert error == pytest.approx((9 + 16 / 2) ** 0.5)
    assert em.chance(FIT, race(lean=-6.0, national=2.0)) == pytest.approx(0.5)


def test_train_recovers_weights_and_the_shared_error() -> None:
    rng = np.random.default_rng(0)
    races = []
    for cycle in range(1950, 2022, 2):
        shared = rng.normal(0, 3)
        for _ in range(40):
            lean, national = rng.normal(0, 10), rng.normal(0, 4)
            truth = lean + 0.5 * national
            final = truth + shared + rng.normal(0, 2)
            races.append(
                race(
                    cycle=cycle,
                    lean=lean,
                    national=national,
                    polls=5.0,
                    average=truth,
                    actual=final,
                    won=int(final > 0),
                )
            )
    fit = em.train(races)
    assert fit.lean["senate"] == pytest.approx(1, abs=0.05)
    assert fit.national["senate"] == pytest.approx(0.5, abs=0.1)
    assert fit.shared == pytest.approx(3, abs=0.8)


def test_train_on_one_cycle_has_no_shared_error() -> None:
    races = [race(lean=x, national=1.0 - x / 9, average=x, actual=x + (-1) ** x) for x in range(8)]
    assert em.train(races).shared == 0


def past(kind: str, state: str, cycle: str, lead: str, margin: float, **more: str) -> dict:
    """One row of FiveThirtyEight's poll file, with the Democrat first."""
    return {
        "cand1_party": "DEM",
        "cand2_party": "REP",
        "cycle": cycle,
        "location": state,
        "type_simple": kind,
        "race": f"{cycle}_{kind}_{state}",
        "cand1_actual": "48",
        "cand2_actual": "50",
        "partisan": "NA",
        "time_to_election": lead,
        "samplesize": "600",
        "pollster": "A",
        "cand1_pct": "40",
        "cand2_pct": str(40 + margin),
        **more,
    }


def test_past_races_need_a_president_a_generic_poll_and_no_later_poll() -> None:
    rows = [
        past("Pres-G", "PA", "2020", "5", 1),
        past("Pres-G", "US", "2020", "5", 1, cand2_actual="47"),
        past("House-G-US", "US", "2022", "9", 3),
        past("Sen-G", "PA", "2022", "9", 6),
        past("Sen-G", "PA", "2022", "2", 60),
        past("Sen-G", "PA", "2022", "8", 70, partisan="REP"),
        past("Sen-G", "OH", "2022", "9", 6),
        past("Gov-G", "PA", "2021", "9", 6),
        past("Sen-G", "PA", "2022", "9", 6, cand2_party="IND"),
    ]
    (only,) = em.past_races(rows, 7)
    assert (only.cycle, only.office, only.state, only.won) == (2022, "senate", "PA", 1)
    assert (only.average, only.national, only.lean) == (6, 3, 3)


def answer(question: str, party: str, pct: str, **more: str) -> dict:
    """One answer in the Times's poll file."""
    return {
        "question_id": question,
        "poll_id": question,
        "stage": "general",
        "cycle": "2026",
        "created_at": "10/20/26 09:00",
        "end_date": "10/19/26",
        "partisan": "",
        "party": party,
        "internal": "",
        "seat_number": "",
        "pct": pct,
        "candidate_name": party,
        "state": "OH",
        "population": "lv",
        "sample_size": "600",
        "pollster": question,
        **more,
    }


def test_live_polls_read_only_what_was_entered_and_the_pair_tested_most() -> None:
    late = {"created_at": "11/02/26 00:01"}
    rows = [
        answer("1", "REP", "45"),
        answer("1", "DEM", "48"),
        answer("1", "NONE", "60"),
        answer("2", "REP", "45"),
        answer("2", "DEM", "40", candidate_name="Other"),
        answer("3", "REP", "44"),
        answer("3", "DEM", "45"),
        answer("4", "REP", "90", **late),
        answer("4", "DEM", "1", **late),
        answer("5", "REP", "90", partisan="REP"),
        answer("5", "DEM", "1", partisan="REP"),
        answer("6", "DEM", "50"),
    ]
    assert sorted(p.margin for p in em.live_polls(rows, AT)["OH"]) == [-3, -1]


def test_live_polls_prefer_likely_voters_and_drop_a_race_with_only_old_polls() -> None:
    rows = [
        answer("1", "REP", "45"),
        answer("1", "DEM", "48"),
        answer("2", "REP", "50", poll_id="1", population="rv"),
        answer("2", "DEM", "40", poll_id="1", population="rv"),
        answer("3", "REP", "45", state="TX", end_date="7/1/26"),
        answer("3", "DEM", "40", state="TX", end_date="7/1/26"),
    ]
    found = em.live_polls(rows, AT)
    assert [p.margin for p in found["OH"]] == [-3]
    assert "TX" not in found


def test_scores_and_slope() -> None:
    got = em.scores([0.8, 0.4], [1, 0])
    assert got["brier"] == pytest.approx((0.04 + 0.16) / 2)
    assert got["log"] == pytest.approx(-(np.log(0.8) + np.log(0.6)) / 2)
    chances = [0.7] * 10
    assert study.slope(chances, [1] * 7 + [0] * 3) == pytest.approx(1, abs=0.01)
    assert study.slope(chances, [1] * 9 + [0]) > 2


def test_past_races_split_specials_and_drop_runoffs_and_three_way_races() -> None:
    rows = [past("Pres-G", s, "2020", "5", 1) for s in ("PA", "GA", "ME", "US")]
    rows += [
        past("House-G-US", "US", "2022", "9", 3),
        past("Sen-G", "PA", "2022", "9", 6),
        past("Sen-G", "PA", "2022", "9", -4, race="2022_Sen-GS_PA", cand2_actual="40"),
        past("Sen-G", "GA", "2022", "9", 6),
        past("Sen-G", "GA", "2022", "9", 6, race="2022_Sen-R_GA"),
        past("Sen-G", "ME", "2022", "9", 6, cand1_actual="13", cand2_actual="30"),
    ]
    found = {r.state: (round(r.average, 9), r.won) for r in em.past_races(rows, 1)}
    assert found == {"PA": (6, 1), "PA-S": (-4, 0)}


def test_archive_reads_the_main_version_on_the_last_day_allowed() -> None:
    row = {
        "party": "R",
        "forecast_type": "deluxe",
        "election_date": "2022-11-08",
        "state": "PA",
        "special": "false",
        "forecast_date": "2022-11-01",
        "office": "Senate",
        "year": "2022",
        "probwin": "0.4",
        "probwin_outcome": "0",
    }
    rows = [
        row,
        row | {"probwin": "0.25", "probwin_outcome": "1"},
        row | {"forecast_date": "2022-10-30", "probwin": "0.1"},
        row | {"forecast_date": "2022-11-07", "probwin": "0.9"},
        row | {"forecast_type": "lite", "probwin": "0.2"},
        row | {"party": "D"},
    ]
    assert study.archive(rows, 7) == {(2022, "senate", "PA"): (0.65, 1)}
    other = row | {"office": "Governor", "state": "New York", "special": "true"}
    assert study.archive([other], 1) == {(2022, "governor", "NY-S"): (0.4, 0)}


def test_quote_reads_the_last_two_sided_hour() -> None:
    now = AT.timestamp()
    side = {"yes_bid": {"close": "0.40"}, "yes_ask": {"close_dollars": "0.44"}}
    candles = [
        {"end_period_ts": now - 7200, **side},
        {"end_period_ts": now, "yes_bid": {}},
        {"end_period_ts": now + 1, "yes_bid": {"close": "0.9"}, "yes_ask": {"close": "0.95"}},
    ]
    assert study.quote(candles, AT) == (0.40, 0.44)
    assert study.quote(candles[1:], AT) is None


def test_bought_takes_the_side_with_the_gap_and_pays_the_fee() -> None:
    row = {"bid": 0.48, "ask": 0.50, "won": 0}
    assert study.bought(row | {"model": 0.54}) is None
    yes = study.bought(row | {"model": 0.60})
    no = study.bought(row | {"model": 0.40})
    assert yes == {"cost": pytest.approx(0.5175), "paid": 0, "yes": 1}
    assert no == {"cost": pytest.approx(0.5375), "paid": 1, "yes": 0}


def test_shared_wins_keep_each_chance_and_move_together() -> None:
    rng = np.random.default_rng(1)
    won = study.shared_wins(np.array([0.3, 0.7]), 0.8, rng)
    assert won.mean(axis=0) == pytest.approx([0.3, 0.7], abs=0.02)
    assert np.corrcoef(won.T)[0, 1] > 0.3
    alone = study.shared_wins(np.array([0.3, 0.7]), 0.0, rng)
    assert np.corrcoef(alone.T)[0, 1] == pytest.approx(0, abs=0.03)


def test_cycles_needed() -> None:
    assert study.cycles_needed(-1.0, 1.0) == pytest.approx(6.18, abs=0.01)
    assert study.cycles_needed(0.0, 1.0) == float("inf")
    # Twice the distance needs a quarter of the cycles, and a wide null needs more.
    assert study.cycles_needed(-1.0, 1.0, 1.0) == pytest.approx(6.18 / 4, abs=0.01)
    assert study.cycles_needed(-1.0, 1.0, 1.0, 2.0) > study.cycles_needed(-1.0, 1.0, 1.0)


def test_profits_trade_on_the_truth_and_pay_the_costs() -> None:
    rows = [{"bid": 0.48, "ask": 0.5, "won": 0}] * 3
    won = np.array([[1.0, 1.0, 0.0], [0.0, 1.0, 1.0]])
    count, money = study.profits(rows, np.array([0.7, 0.5, 0.3]), won)
    assert count == 2
    assert money == pytest.approx([2 - 0.5175 - 0.5375, -0.5175 - 0.5375])


def test_compare_scores_both_and_places_the_gap() -> None:
    rows = [
        {"state": s, "model": m, "market": k, "won": w}
        for s, m, k, w in (("PA", 0.9, 0.6, 1), ("PA", 0.2, 0.4, 0), ("OH", 0.5, 0.5, 1))
    ]
    got = study.compare(rows, 0.3)
    assert got["gap"] == pytest.approx(got["model_brier"] - got["market_brier"])
    assert got["gap"] < 0 and got["low"] <= got["gap"] <= got["high"]
    assert (got["n"], got["states"], got["wins"]) == (3, 2, 2)
    assert got["if_model"]["mean"] < 0 < got["if_market"]["mean"]


def test_traded_and_no_trade() -> None:
    row = {"state": "PA", "bid": 0.48, "ask": 0.5, "market": 0.49, "won": 1}
    got = study.traded([row | {"model": 0.7}], 0.3)
    assert (got["trades"], got["won"]) == (1, 1)
    assert got["return"] == pytest.approx(1 / 0.5175 - 1)
    assert got["if_market"]["mean"] < 0
    assert study.traded([row | {"model": 0.5}], 0.3) == {"trades": 0}


def test_history_scores_the_shared_races_and_stops_when_the_winners_differ() -> None:
    mine = [
        {"cycle": 2018, "office": "senate", "state": "PA", "model": 0.8, "won": 1},
        {"cycle": 2020, "office": "senate", "state": "ME", "model": 0.6, "won": 0},
        {"cycle": 2020, "office": "senate", "state": "OH", "model": 0.9, "won": 1},
    ]
    silver = {(2018, "senate", "PA"): (0.9, 1), (2020, "senate", "ME"): (0.5, 0)}
    first, *rest = study.history(mine, silver)
    assert (first["kind"], first["n"]) == ("left-out", 3)
    assert {r["cycle"]: r["n"] for r in rest} == {2018: 1, 2020: 1, "all": 2}
    whole = next(r for r in rest if r["cycle"] == "all")
    assert whole["silver"]["brier"] == pytest.approx((0.01 + 0.25) / 2)
    assert whole["model"]["brier"] == pytest.approx((0.04 + 0.36) / 2)
    with pytest.raises(ValueError, match="disagree"):
        study.history(mine, {(2018, "senate", "PA"): (0.9, 0)})


def test_versus_leaves_out_races_and_power_falls_with_the_edge() -> None:
    base = {"kept": True, "bid": 0.48, "ask": 0.5, "won": 1}
    races = [
        base | {"state": "PA", "model": 0.8, "market": 0.5},
        base | {"state": "OH", "model": 0.99, "market": 0.95},
        {"state": "WY", "kept": False},
    ]
    got = study.versus(races, 0.3)
    assert sum(r["kind"] == "race" for r in got) == 3
    assert [r["n"] for r in got if r["kind"] == "compare"] == [2, 1]
    rows = [r for r in got if r["kind"] == "power" and r["rho"] == 0]
    needed = [r["better"] for r in rows]
    assert needed == sorted(needed, reverse=True)
    assert all(r["reject"] < r["better"] for r in rows)
    assert study.power([races[1] | {"bid": 0.94, "ask": 0.96}], 0.3)[0]["profit"] is None


def test_bins_and_rounded() -> None:
    first, last = study.bins([0.01, 0.03, 1.0], [0, 1, 1])
    assert (first["n"], first["won"], last["n"]) == (2, 0.5, 1)
    assert study.rounded({"a": [0.1234567], "b": 2}) == {"a": [0.12346], "b": 2}


def market(ticker: str, title: str = "", **more: str) -> dict:
    """A Kalshi market's record, settled for the Republican."""
    return {
        "ticker": ticker,
        "title": f"Will Republicans win the race in {title}?",
        "close_time": "2026-11-04T05:00:00Z",
        "result": "yes",
        "volume_fp": "5.00",
        **more,
    }


def test_races_read_the_state_from_the_title_and_keep_the_larger_market() -> None:
    mislabelled = market("SENATELA-26-R", "Kentucky", volume_fp="40.00")
    small = market("SENATEKY-26-R", "Kentucky", volume_fp="9.00")
    west = market("SENATEWV-26-R", "West Virginia")
    dropped = [
        market("SENATEME-26-D", "Maine"),
        market("SENATETX-26-R", "Texas", result=""),
        market("GOVPARTYVA-25-R", "Virginia", close_time="2025-11-07T00:00:00Z"),
        market("KXHOUSERACE-WV01-26-R", "West Virginia"),
    ]
    want = {("senate", "KY"): mislabelled, ("senate", "WV"): west}
    assert data.races([small, mislabelled, west, *dropped]) == want
    assert data.races([mislabelled, small, west]) == want
    with pytest.raises(ValueError, match="names no state"):
        data.races([market("SENATEME-26-R", "Nowhere")])


def test_lean_2024_reads_every_state_or_fails() -> None:
    line = "<tr><td>{}[5]</td><td>{}%</td><td>{}%</td></tr>"
    names = [n.replace("_", " ") for n in data.STATES]
    table = "".join(line.format(n, "60.00", "40.00") for n in names)
    total = line.format("Total", "49.80", "48.30")
    page = {"parse": {"text": {"*": table + total}}}
    assert data.lean_2024(page)["TX"] == pytest.approx(18.5)
    with pytest.raises(ValueError, match="US"):
        data.lean_2024({"parse": {"text": {"*": table}}})


def test_the_election_is_a_day_after_the_primary_decision() -> None:
    assert (data.ELECTION - timedelta(days=study.PRIMARY)).date().isoformat() == "2026-11-02"
