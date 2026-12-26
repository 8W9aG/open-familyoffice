"""The study split by surprise: matches, groups, no early entry, and one family (#3848)."""

# Reads data: units

import json
import sys
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as cat  # noqa: E402
import event_study as study  # noqa: E402
import event_study_measures as em  # noqa: E402
import event_surprise as split  # noqa: E402
from test_event_catalogue import _record, _registry, make, weekdays  # noqa: E402

DAY = 86400.0
USUAL = (1.0, 3.0, 1.0, 3.0, 1.0, 3.0, 1.0, 3.0)  # mean 2, sample deviation 1.069


def at(text):
    return datetime.fromisoformat(text).timestamp()


def release(public, subject="S0"):
    return cat.Event(split.RELEASE, subject, public, public, "a", False)


def history(*last, past=USUAL):
    """Quarters 90 days apart that end with ``last``, the last on Tuesday 2020-02-04's close."""
    end, values = at("2020-02-04T21:00:00+00:00"), [*past, *last]
    return [(end - 90 * DAY * (len(values) - 1 - k), v) for k, v in enumerate(values)]


def groups(events):
    return [e.type for e in events]


MORNING = "2020-02-04T12:00:00+00:00"  # before the open of the quarter's session


@pytest.mark.parametrize(("surprise", "expected"), [
    (0.5, ["beat", "worse than usual", "better less worse"]),
    (-0.5, ["miss", "worse than usual", "better less worse"]),
    (0.0, ["meet", "worse than usual", "better less worse"]),
    (3.5, ["beat", "better than usual", "better less worse"]),
    (3.0, ["beat"]),  # 0.94 deviations above the usual
])  # fmt: skip
def test_a_release_is_split_by_its_sign_and_by_what_is_usual(surprise, expected):
    got = list(split.matched([release(at(MORNING))], history(surprise)))
    assert groups(got) == expected
    assert got[0].size == surprise
    assert [e.size for e in got[1:]] == [pytest.approx((surprise - 2) / np.std(USUAL, ddof=1))] * (
        len(got) - 1)  # fmt: skip


def test_what_is_usual_needs_eight_earlier_surprises_that_vary():
    one = [release(at(MORNING))]
    assert groups(split.matched(one, history(9.0, past=USUAL[1:]))) == ["beat"]
    assert groups(split.matched(one, history(9.0, past=(1.0,) * 8))) == ["beat"]
    assert groups(split.matched(one, history(9.0, past=(None, *USUAL[1:])))) == ["beat"]
    older = history(9.0, past=(500.0, *USUAL))  # only the last eight count
    assert list(split.matched(one, older)) == list(split.matched(one, history(9.0)))
    later = [*history(9.0), (at("2020-05-05T20:00:00+00:00"), -500.0)]
    assert list(split.matched(one, later)) == list(split.matched(one, history(9.0)))


def test_an_event_is_public_only_once_both_the_filing_and_the_surprise_are():
    def public(when):
        return [e.public for e in split.matched([release(at(when))], history(1.0, past=()))]

    assert public(MORNING) == [at(MORNING)]
    late = "2020-02-06T12:00:00+00:00"  # the dataset is early: the filing's time counts
    assert public(late) == [at(late)]
    assert public("2020-02-03T12:00:00+00:00") == [at("2020-02-04T21:00:00+00:00")]


def test_a_quarter_counts_once_and_only_near_its_filing():
    near, again = release(at(MORNING)), release(at("2020-02-06T12:00:00+00:00"))
    assert len(list(split.matched([near, again], history(1.0, past=())))) == 1
    edge = release(at("2020-02-09T12:00:00+00:00"))  # Sunday: it reacts on Monday, 6 days later
    assert list(split.matched([edge], history(1.0, past=()))) == []
    five = release(at("2020-01-30T12:00:00+00:00"))  # Thursday, exactly 5 days earlier
    assert groups(split.matched([five], history(1.0, past=()))) == ["beat"]
    assert list(split.matched([near], history(None, past=()))) == []
    assert list(split.matched([near], [])) == []


def test_quarters_keep_the_last_version_in_time_order():
    new, old = "2020-02-04T21:00:00+00:00", "2019-11-04T21:00:00+00:00"
    lines = [{"time": new, "values": {"eps": 1.0, "surprise": 0.1}},
             {"time": old, "values": {"eps": 1.0}},
             {"time": new, "values": {"eps": 1.0, "surprise": 0.2}}]  # fmt: skip
    assert split.quarters(lines) == [(at("2019-11-04T21:00:00+00:00"), None),
                                     (at("2020-02-04T21:00:00+00:00"), 0.2)]  # fmt: skip


def sized(name, subject, public, size):
    return cat.Event(name, subject, public, public, "", False, size)


def test_the_signed_group_turns_bad_news_over(monkeypatch):
    monkeypatch.setattr(study, "EVENTS", 2)
    monkeypatch.setattr(study, "DAYS", 2)
    panel = make()
    value = em.hedges(panel).unexplained(panel.held(1))
    scaled = value / em.hedges(panel).risk
    closes = [cat.moment(panel.days[t], cat.CLOSE) for t in (299, 309)]
    events = [sized(name, s, t, z) for name in (split.SPREAD, split.BETTER)
              for s, t, z in (("S0", closes[0], 2.0), ("S1", closes[1], -2.0))]  # fmt: skip
    first = panel.days[250].isoformat()
    rows = study.company_rows(
        events, panel, {"S0": 4.0, "S1": 4.0, "SPY": 1.0}, first, (split.SPREAD,)
    )
    signed, plain = rows[:2]
    assert (signed["type"], plain["type"]) == (split.SPREAD, split.BETTER)
    assert signed["mean"] == pytest.approx((value[300, 0] - value[310, 1]) / 2)
    assert plain["mean"] == pytest.approx((value[300, 0] + value[310, 1]) / 2)
    both = np.array([scaled[300, 0], -scaled[310, 1]])
    assert signed["t_bmp"] == pytest.approx(both.mean() / (both.std(ddof=1) / np.sqrt(2)))
    assert signed["cost"] == plain["cost"]


def test_the_reaction_is_the_entry_session_from_the_close_before_it():
    panel = make()
    move = em.hedges(panel).unexplained(panel.returns())
    close = [cat.moment(d, cat.CLOSE) for d in panel.days]
    events = [sized(split.BEAT, "S0", close[299], 1.0), sized(split.SPREAD, "S1", close[309], -2.0),
              sized(split.SPREAD, "S0", close[299], 2.0),
              sized(split.MISS, "S0", close[200], -1.0),  # before the sample
              sized(split.MISS, "S0", close[-1], -1.0)]  # fmt: skip
    rows = {r["type"]: r for r in split.reactions(events, panel, panel.days[250].isoformat())}
    assert list(rows) == list(split.EXPECTED)
    assert rows["beat"]["mean"] == pytest.approx(move[300, 0])
    spread = rows[split.SPREAD]
    assert (spread["events"], spread["expected"]) == (2, 1)
    assert spread["mean"] == pytest.approx((move[300, 0] - move[310, 1]) / 2)
    assert (rows["miss"]["events"], rows["miss"]["mean"]) == (0, 0.0)
    assert {r["holding"] for r in rows.values()} == {split.REACTION}


@pytest.fixture
def stored(tmp_path, monkeypatch):
    """One company's two releases with their surprises, and each macro surprise."""
    registry, store = _registry(tmp_path)
    source = next(s for s in registry.tickers["AAPL"].sources if s.dataset == split.EARNINGS)
    stamps = [f"{d}T21:00:00+00:00" for d in weekdays(5, date(2020, 2, 3))]
    _record(store, source, [(stamps[1], {"eps": 1.0, "surprise": 0.1})])
    for family in split.FAMILIES:
        rows = [("2020-01-01T13:30:00+00:00", {"surprise": 0.0, "forecast_time": 0.0}),
                ("2023-12-31T13:30:00+00:00", {"surprise": 0.2, "forecast_time": 0.0}),
                ("2024-01-01T13:30:00+00:00", {"surprise": 0.2, "forecast_time": 0.0})]  # fmt: skip
        _record(store, cat.Source(split.FORECASTS, f"{family}.surprise"), rows)
    monkeypatch.setattr(split.units, "load", lambda: registry)
    path = tmp_path / cat.OUT
    path.parent.mkdir(exist_ok=True)
    events = [release(at("2020-02-04T12:00:00+00:00"), "AAPL"),
              cat.Event("8-K 5.02", "AAPL", 1.0, 1.0, "b", False)]  # fmt: skip
    path.write_text("".join(map(cat.text, events)))
    early = tmp_path / "early.jsonl"
    early.write_text(json.dumps({"sample": "study", "p": 0.5, "mean": 0.1, "low": 0.0, "high": 0.2,
                                 "cost": 0.0}) + "\n" + json.dumps({"sample": "holdout", "p": 0.1})
                     + "\n" + json.dumps({"sample": "study"}) + "\n")  # fmt: skip
    out = tmp_path / "out.jsonl"
    return out, ["--staging", str(tmp_path), "--store", str(tmp_path), "--surprises", str(tmp_path),
                 "--first-study", str(early), "--out", str(out)]  # fmt: skip


def test_the_study_writes_its_rows_and_loads_no_later_price(stored, monkeypatch, capsys):
    out, common = stored
    seen, plain = [], cat.panel
    monkeypatch.setattr(cat, "panel", lambda *a: seen.append(a[-1]) or plain(*a))
    split.main(common)
    assert seen == [study.LAST]
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    assert {r["sample"] for r in rows} == {"study"}
    assert [(r["type"], r["expected"]) for r in rows[:1]] == [("beat", 1)]
    assert [r["type"] for r in rows if r.get("check")] == [split.RELEASE] * 3
    assert [(r["type"], r["events"], r["not zero"]) for r in rows[-4:]] == [
        (f"{f} surprise", 2, 1) for f in split.FAMILIES]  # fmt: skip
    assert "0 trials beside 1 earlier ones, 0 found at 10%, 0 clear" in capsys.readouterr().out
    split.main([*common, "--holdout"])
    assert "stays shut" in capsys.readouterr().out
    assert seen == [study.LAST]


ROW = {"type": "beat", "holding": "1 sessions", "expected": 1, "events": 100, "days": 60,
       "mean": 0.001, "low": 0.0005, "high": 0.0015, "p": 0.03, "cost": 0.0005}  # fmt: skip


def test_the_new_trials_and_the_first_study_s_are_one_family(stored, monkeypatch, capsys):
    out, common = stored
    asked = []
    other = {**ROW, "type": "miss", "p": 0.9}
    check = {**ROW, "type": split.RELEASE, "check": True}
    monkeypatch.setattr(split, "run", lambda *a: asked.append(a[-2:]) or ([ROW, other], [check]))
    split.main(common)
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    assert len(rows) == 3  # the first study's row isn't written again
    assert rows[0]["q"] == pytest.approx(0.03 * 3)
    assert "q" not in rows[2]
    assert "2 trials beside 1 earlier ones, 1 found at 10%, 1 clear" in capsys.readouterr().out
    split.main([*common, "--table"])
    table = capsys.readouterr().out.splitlines()
    assert [x.split(" | ")[0] for x in table[2:]] == ["| beat", "| miss"]
    split.main([*common, "--holdout"])
    assert asked == [(study.FIRST, study.LAST), (study.HELD_OUT, study.HELD_END)]
    last = [json.loads(x) for x in out.read_text().splitlines()][3:]
    assert [(r["sample"], r["type"]) for r in last] == [("holdout", "beat")]
    assert '"holdout"' in capsys.readouterr().out
    split.main([*common, "--holdout"])
    assert "read before" in capsys.readouterr().out
    assert len(asked) == 2
    split.main([*common, "--table"])
    assert capsys.readouterr().out.splitlines() == table  # the holdout's row isn't a trial
