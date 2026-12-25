"""Tests of the study behind the paper on the buy-write before FOMC statements (#4213)."""

# Reads data: backtests/buy-write-pre-fomc-high-vix.json
# Reads data: papers/buy-write-pre-fomc-high-vix, units

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import buy_write_fomc_model as model  # noqa: E402
import buy_write_fomc_runs as runs  # noqa: E402
import buy_write_fomc_study as study  # noqa: E402

from open_familyoffice import families, units  # noqa: E402
from open_familyoffice.backtests import BENCHMARK, NET  # noqa: E402

DAYS = [f"2020-01-{d:02d}" for d in range(1, 11)]


@pytest.fixture(scope="module")
def rows():
    text = study.OUT.read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


@pytest.fixture(scope="module")
def record():
    return json.loads((ROOT / "backtests" / f"{study.UNIT}.json").read_text(encoding="utf-8"))


def _one(rows, **keys):
    """The one row with the given values.

    Args:
        rows: The rows.
        keys: The values.
    """
    [row] = [r for r in rows if keys.items() <= r.items()]
    return row


def test_the_bill_accrues_over_the_weekend_at_the_rate_known_before():
    got = model.excess({"2020-01-03": 100.0, "2020-01-06": 100.0},
                       {"2020-01-02": 3.6, "2020-01-06": 9.0})  # fmt: skip
    assert got == {"2020-01-06": pytest.approx(-3.0)}


def test_the_vix_is_read_before_the_event_and_older_by_the_lag():
    vix = model.Vix(dict(zip(DAYS, [10, 10, 10, 10, 10, 10, 40, 10, 10, 99], strict=True)))
    assert vix.values[vix.at("2020-01-10", 0)] == 10  # the eve, never the event's own 99
    assert vix.high("2020-01-10", 2, 3) and not vix.high("2020-01-10", 0, 3)
    assert vix.rise("2020-01-08", 6) == 30
    with pytest.raises(ValueError, match="fewer than 20"):
        vix.high("2020-01-10", 0, 20)


def test_equal_closes_are_not_high():
    assert not model.Vix(dict.fromkeys(DAYS, 10.0)).high("2020-01-10", 0, 5)


def test_a_gap_uses_each_groups_own_variance():
    got = model.gap([4.0, 6.0], [1.0, 1.0, 4.0])
    assert got["gap"] == pytest.approx(3) and got["se"] == pytest.approx(2**0.5)


def test_relabelling_finds_a_real_gap_and_not_a_false_one():
    low = [0.0, 1.0, 2.0, 3.0] * 5
    assert model.relabelled([v + 10 for v in low], low, 500, 0) == pytest.approx(1 / 501)
    assert model.relabelled(low, low, 500, 0) > 0.3


def test_the_ratio_gap_has_an_interval_around_it():
    got = model.ratio_gap([1.0, 2.0, 3.0] * 10, [-1.0, 0.0, 1.0] * 10, 500, 0)
    assert got["lo"] < got["gap"] < got["hi"] and got["lo"] > 0


def test_power_is_the_level_with_no_effect():
    assert model.power(0, 1) == pytest.approx(0.05)
    assert model.power(1.645, 1) == pytest.approx(0.5, abs=1e-3)


def test_the_best_days_are_left_out():
    assert model.without_best([3.0, 1.0, 9.0], 1) == [1.0, 3.0]
    assert model.without_best([3.0, 1.0], 0) == [1.0, 3.0]


def test_the_years_fall_with_the_square_of_the_ratio():
    got = model.years_needed([0.0, 2.0], 4)  # mean 1, spread sqrt(2)
    assert got["ratio"] == pytest.approx(2**0.5)
    assert got["years"] == pytest.approx(model.NEED / 2)
    assert got["years_at_half"] == pytest.approx(4 * got["years"])
    group = {"sd": 1.0, "n": 10, "mean": 1.0}
    assert model.years_for_gap(group, group | {"mean": 0.0}, 10) == pytest.approx(2 * model.NEED)


def test_a_statement_day_is_new_yorks_and_leaves_out_the_misdated_meeting():
    def row(time, scheduled=1.0, statement=1.0):
        """One calendar row."""
        return {"time": time, "values": {"scheduled": scheduled, "statement": statement}}

    got = study.statement_days([row("2020-01-29T19:00:00+00:00"), row("2003-09-16T18:15:00+00:00"),
                                row("2020-03-03T15:00:00+00:00", scheduled=0.0),
                                row("1990-02-07T01:00:00+00:00"), row("2027-01-27T19:00:00+00:00"),
                                row("1990-03-07T19:00:00+00:00", statement=0.0)])  # fmt: skip
    assert got == ["1990-02-06", "2020-01-29"]


def test_a_split_keeps_its_span_and_skips_a_day_with_no_return():
    got = study.split({"a": 1.0, "b": 2.0, "d": 4.0}, ["a", "b", "c", "d"], lambda d: d == "b",
                      ("a", "c"))  # fmt: skip
    assert got == ([2.0], [1.0])


def _record(net):
    """A record of four days that holds the second.

    Args:
        net: The net returns, in basis points.
    """
    return {"series": [[d, v / model.BP, 0.0] for d, v in zip(DAYS, net, strict=False)],
            "bills": [0.0] * 4, "exposures": [0, 1.0, 0, 0]}  # fmt: skip


def test_the_costs_of_the_entry_and_the_exit_are_read_from_the_record():
    got = study.matched(_record([0, 8, -3, 0]), {DAYS[1]: 10.0}, [DAYS[1]])
    assert got == {"entry": pytest.approx(2), "exit": pytest.approx(3)}


def test_the_match_refuses_other_days_and_a_return_with_no_trade():
    with pytest.raises(SystemExit, match="days differ"):
        study.matched(_record([0, 8, -3, 0]), {DAYS[2]: 10.0}, [DAYS[2]])
    with pytest.raises(SystemExit, match="no trade"):
        study.matched(_record([0, 8, -3, 5]), {DAYS[1]: 10.0}, [DAYS[1]])


def test_the_match_refuses_a_cost_that_changes():
    rec = {"series": [[d, v / model.BP, 0.0] for d, v in zip(DAYS, [8, -2, 5, -2, 0],
                                                             strict=False)],
           "bills": [0.0] * 5, "exposures": [1, 0, 1, 0, 0]}  # fmt: skip
    with pytest.raises(SystemExit, match="entry's cost is not steady"):
        study.matched(rec, {DAYS[0]: 10.0, DAYS[2]: 10.0}, [DAYS[0], DAYS[2]])


def test_a_holding_pays_its_exit_on_the_next_day():
    got = study.always(DAYS[:4], {DAYS[1]: 10.0}, [DAYS[1]], {"entry": 2.0, "exit": 3.0})
    assert [v * model.BP for v in got] == pytest.approx([0, 8, -3, 0])


def test_a_variant_changes_only_its_ticker_and_its_last_condition():
    unit = units.load().strategies[study.UNIT]
    assert runs.variant(unit, "CBOE-BXM", filtered=True) == unit
    bare = runs.variant(unit, "SPY", filtered=False)
    assert bare.tickers == ("SPY",)
    assert bare.rule["when"]["and"]["of"] == unit.rule["when"]["and"]["of"][:-1]
    assert len(unit.rule["when"]["and"]["of"]) == 3  # the registered rule is untouched
    with pytest.raises(ValueError, match="not the filter"):
        runs.variant(bare, "SPY", filtered=False)


def test_the_implied_variance_gives_back_the_records_ratio(record):
    own = [r[1] - b for r, b in zip(record["series"], record["bills"], strict=True)]
    variance = study.implied(record, own, 9)
    assert study.metrics.dsr(own, 9, variance) == pytest.approx(record["metrics"]["dsr"], abs=1e-6)


def test_the_study_is_of_the_committed_record(rows, record):
    # A later trial in the family changes the record's DSR, but not the rule's returns (#4220).
    # The eleventh trial took the DSR under its level, so the record's verdict is now "rejected"
    # (#4310). The study keeps the verdict of its own nine trials. The other gates still pass.
    row = _one(rows, kind="record")
    assert row["net"] == record[NET] and row["bills"] == record[BENCHMARK]
    assert row["held"] == record["metrics"]["in-market periods"]
    own = _one(rows, kind="harness", run=study.OWN)
    assert own["dsr"] == pytest.approx(row["dsr"])
    assert own["verdict"] == row["verdict"] == "paper trade"
    gates = {c["name"]: c["passed"] for c in record["checks"]}
    assert gates["StepM"] and gates["excess after costs and tax"] and gates["maximum drawdown"]
    assert (record["verdict"] == "paper trade") == gates["deflated Sharpe ratio"]


def test_the_rule_passes_without_its_filter_and_the_rebuilt_ratio_agrees(rows):
    bare = _one(rows, kind="harness", run="no filter")
    assert bare["verdict"] == "paper trade"
    rebuilt = _one(rows, kind="trials", counted="the family", rule="BXM, no filter")
    assert rebuilt["dsr"] == pytest.approx(bare["dsr"], abs=1e-3)


def test_the_unseen_span_has_66_events_and_no_clear_gap(rows):
    unseen = _one(rows, kind="split", asset="BXMD", span="unseen", days="statement")
    assert unseen["high"]["n"] + unseen["low"]["n"] == 66 and abs(unseen["t"]) < 1


def test_every_event_is_in_one_group(rows):
    events = [r for r in rows if r["kind"] == "event"]
    split = _one(rows, kind="split", asset="BXMD", span="all", days="statement")
    assert sum(r["high"] for r in events) == split["high"]["n"]
    assert len(events) == split["all"]["n"] and not {r["day"] for r in events} & study.MISDATED


def test_the_days_that_the_filter_skips_do_not_pass_alone(rows):
    alone = _one(rows, kind="trials", counted="the family", rule="BXM, low VIX only")
    assert alone["dsr"] < 0.5


def test_the_filter_lowers_the_ratio_before_costs(rows):
    kept, every = (_one(rows, kind="trials", counted="the family", rule=f"BXM, {k}, before costs")
                   for k in ("filter", "no filter"))  # fmt: skip
    assert kept["sharpe"] < every["sharpe"]


@pytest.fixture
def fake():
    """Made-up series of 90 days from the record's first day, with an event every tenth day."""
    first = date.fromisoformat(study.FIRST)
    days = [(first + timedelta(days=d)).isoformat() for d in range(90)]
    spy = {d: 10.0 * ((i * 7) % 11 - 4) for i, d in enumerate(days)}
    events = days[30::10]
    bxm = {d: 0.5 * v + (3.0 if d in events else 0.0) for d, v in spy.items()}
    closes = {d: 10.0 + (i // 10) % 2 for i, d in enumerate(days)}
    return SimpleNamespace(returns={study.BXM: bxm, study.BXMD: bxm, study.SPY: spy},
                           events=events, vix=model.Vix(closes))  # fmt: skip


def test_the_premium_is_what_the_beta_leaves(fake):
    got = {r["beta_from"]: r for r in study.premium_rows(fake, fake.events[:4], fake.events[4:])}
    assert len(got) == 3 and got["other days"]["beta"] == pytest.approx(0.5)
    assert got["other days"]["mean"] == pytest.approx(3.0)
    for row in got.values():
        total = [fake.returns[study.BXM][d] for d in fake.events[:4]]
        assert row["equity"] + row["mean"] == pytest.approx(sum(total) / 4)


@pytest.mark.filterwarnings("ignore:divide by zero", "ignore:invalid value")
def test_the_event_rows_pay_both_fills(fake, monkeypatch):
    monkeypatch.setattr(study, "DROPS", range(2))
    held, skipped = fake.events[:3], fake.events[3:]
    fake.returns[study.BXM]["2020-02-01"] = 5.0
    fake.returns[study.BXM]["2020-02-02"] = 9.0
    got = study.event_rows(fake, [*held, "2020-02-01", "2020-02-02"], skipped,
                           {"entry": 2.0, "exit": 3.0}, 2.0)  # fmt: skip
    cost = _one(got, kind="cost")
    gross = [fake.returns[study.BXM][d] for d in [*held, "2020-02-01", "2020-02-02"]]
    assert cost["trip"] == 5 and cost["net"]["mean"] == pytest.approx(sum(gross) / 5 - 5)
    assert cost["breakeven"] == pytest.approx(sum(gross) / 10)
    assert _one(got, kind="drop", count=1)["net"] < _one(got, kind="drop", count=0)["net"]
    assert _one(got, kind="length", of="the rule")["a_year"] == 2.5
    assert [r["day"] for r in got if r["kind"] == "event"] == fake.events


def test_more_trials_lower_the_deflated_ratio(record):
    own = [r[1] - b for r, b in zip(record["series"], record["bills"], strict=True)]
    got = study.trial_rows(record, {"twice the bills": own})
    values = [r["dsr"] for r in got if r["rule"] == study.OWN]
    assert values == sorted(values, reverse=True)
    registry = units.load().strategies
    others = families.members(registry, registry[study.UNIT])  # the family without the rule
    assert got[0]["trials"] == len(others) + 1
