"""The event study: entries after the news, controls, one family, a shut holdout (#3729)."""

# Reads data: units

import json
import math
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as cat  # noqa: E402
import event_study as study  # noqa: E402
import event_study_measures as em  # noqa: E402
from test_event_catalogue import _record, _registry, make, weekdays  # noqa: E402

SPREADS = {"S0": 4.0, "S1": 4.0, "SPY": 1.0}


def event(name, subject, public):
    return cat.Event(name, subject, public, public, "", False)


def after_close(day):
    return cat.moment(day, cat.CLOSE)


def test_a_company_event_enters_at_the_next_open_after_it_was_public(monkeypatch):
    panel = make()
    monkeypatch.setattr(study, "EVENTS", 2)
    monkeypatch.setattr(study, "DAYS", 2)
    fit = em.hedges(panel)
    value = fit.unexplained(panel.held(1))
    at_open = cat.moment(panel.days[300], cat.OPEN)  # can't be traded at that same open
    events = [event("late filing", "S0", at_open),
              event("late filing", "S0", after_close(panel.days[309])),
              event("late filing", "S1", after_close(panel.days[-1])),  # no session after it
              event("late filing", "S1", after_close(panel.days[200])),  # before the sample
              event("one", "S1", at_open)]  # fmt: skip
    rows = study.company_rows(events, panel, SPREADS, panel.days[250].isoformat())
    row = rows[0]
    assert (row["type"], row["holding"], row["events"], row["days"]) == (
        "late filing", "1 sessions", 2, 2)  # fmt: skip
    assert row["mean"] == pytest.approx((value[301, 0] + value[310, 0]) / 2)
    assert row["expected"] == -1
    beta = [abs(fit.market[t, 0]) * 1 + abs(fit.sector[t, 0]) * 2 for t in (301, 310)]
    assert row["cost"] == pytest.approx((4 + 1 + sum(beta) / 2) / 1e4)
    assert "p" not in rows[1]  # one event isn't enough to test
    assert len(rows) == 2 * len(study.HOLDINGS)


def test_the_correlation_is_pooled_over_the_pairs_that_share_a_day():
    panel = make()
    fit, daily = em.hedges(panel), panel.returns()
    both = em.likeness(daily, fit, 300, [0, 1])[0]
    assert study.pooled(daily, fit, [(300, 0), (300, 1), (310, 0)]) == pytest.approx(both)
    assert study.pooled(daily, fit, [(300, 0), (310, 1)]) == 0.0


def test_the_baseline_is_every_member_day():
    panel = make()
    inside = np.ones((len(panel.days), panel.market), dtype=bool)
    inside[:, 1] = False
    rows = study.baseline(panel, inside, panel.days[300].isoformat())
    value = em.hedges(panel).unexplained(panel.held(1))
    assert rows[0]["mean"] == pytest.approx(value[301:, 0].mean())
    assert [r["events"] for r in rows] == [119, 117, 115]
    assert "p" not in rows[0]


def hours(days, clocks, zone=study.ET, price=lambda k: 100.0 + k):
    """Hourly lines at the given New York clock times of each day."""
    out = []
    for day in days:
        for hour, minute in clocks:
            when = datetime(day.year, day.month, day.day, hour, minute, tzinfo=zone)
            k = len(out)
            out.append({"time": when.astimezone(UTC).isoformat(),
                        "values": {"Open": price(k), "Close": price(k) + 0.5}})  # fmt: skip
    return out


CLOCKS = ((9, 30), (10, 30), (11, 30))


def test_an_hourly_entry_is_the_first_bar_that_opens_after_the_event():
    bars = study.Intraday.of(hours(weekdays(3), CLOCKS), False, "2020-01-02")
    assert len(bars.start) == 6  # the third day is after the end
    assert bars.entry(bars.start[1]) == 2  # a bar that opens with the event is too early
    assert bars.entry(bars.start[1] - 1) == 1
    assert bars.entry(bars.start[-1]) == 6
    assert list(bars.last) == [2, 5]


def test_each_window_ends_at_its_bar_its_close_or_the_next_close_with_dividends():
    lines = hours(weekdays(2), CLOCKS)
    lines[0]["values"]["Dividends"] = 9.0  # paid before the entry at bar 1, or at the entry
    lines[3]["values"]["Dividends"] = 2.0
    bars = study.Intraday.of(lines, False, "2020-12-31")
    assert bars.held(1, "first hour") == pytest.approx(101.5 / 101 - 1)
    assert bars.held(1, "close") == pytest.approx(102.5 / 101 - 1)
    assert bars.held(1, "1 day") == pytest.approx((105.5 + 2) / 101 - 1)
    assert bars.held(0, "first hour") == pytest.approx(100.5 / 100 - 1)
    assert math.isnan(bars.held(4, "1 day"))


def test_a_currency_s_day_ends_at_five_and_a_sunday_belongs_to_monday():
    friday, sunday = date(2020, 1, 3), date(2020, 1, 5)
    lines = hours([friday], ((16, 0), (17, 0))) + hours([sunday], ((17, 0), (18, 0)))
    bars = study.Intraday.of(lines, True, "2020-01-31")
    assert list(bars.session) == [0, 1, 1, 1]
    assert list(study.Intraday.of(lines, False, "2020-01-31").session) == [0, 0, 1, 1]


def _calm(n=60, jump=(), size=0.02):
    """Flat bars with small moves, and a jump in the entry hour of the given sessions."""
    rng = np.random.default_rng(5)
    lines = hours(weekdays(n), CLOCKS, price=lambda k: 100.0)
    for k, line in enumerate(lines):
        move = rng.normal(0, 0.001) + (size if k // 3 in jump and k % 3 == 1 else 0.0)
        line["values"]["Close"] = 100 * (1 + move)
    return study.Intraday.of(lines, False, "2020-12-31")


def test_an_event_is_measured_against_the_same_clock_window_on_quiet_sessions():
    bars = _calm(jump=(30, 35))
    entry = 30 * 3 + 1
    values, scaled, sessions = study.against_controls(bars, [entry], {30, 35}, "first hour")
    others = [bars.held(s * 3 + 1, "first hour") for s in range(9, 52) if s not in (30, 35)]
    assert values == [pytest.approx(bars.held(entry, "first hour") - np.mean(others))]
    assert scaled == [pytest.approx(values[0] / np.std(others, ddof=1))]
    assert sessions == [30]
    most = set(range(60)) - set(range(21, 30))  # 9 controls are left
    assert study.against_controls(bars, [entry], most, "first hour") == ([], [], [])


def test_macro_rows_keep_one_entry_a_session_and_the_sample(monkeypatch):
    monkeypatch.setattr(study, "MACRO_EVENTS", 3)
    bars = _calm(jump=(30, 40, 45))
    days = weekdays(60)
    at = [cat.moment(days[s], cat.OPEN) + 60 for s in (5, 30, 40, 45)]
    events = [event("CPI", "release.10", t) for t in [*at, at[1] + 3600]]  # a later bar, same day
    events.append(event("CPI", "release.10", at[-1] + 1e9))  # after the last bar
    rows = study.macro_rows(events, {"SPY": bars}, {"SPY": 1.0}, days[10].isoformat())
    row = next(r for r in rows if r["type"] == "CPI" and r["holding"] == "first hour")
    assert (row["events"], row["days"], row["instrument"], row["cost"]) == (3, 3, "SPY", 1e-4)
    assert row["mean"] == pytest.approx(0.02, abs=0.002)
    assert row["p"] < 0.01
    assert {r["type"] for r in rows} == {n for n, k in cat.MACRO.items() if "SPY" in k.instruments}
    assert "p" not in next(r for r in rows if r["type"] == "PPI")


def test_the_table_is_judged_as_one_family():
    rows = [{"p": p, "mean": m, "low": low, "high": high, "cost": 0.001} for p, m, low, high in
            ((0.001, 0.01, 0.005, 0.015), (0.002, -0.002, -0.0035, -0.0005),
             (0.003, 0.0005, 0.0001, 0.0009), (0.9, 0.01, -0.1, 0.1))]  # fmt: skip
    got = study.judged([{"type": "few"}, *rows])
    assert got[0] == {"type": "few"}
    assert [r["q"] for r in got[1:]] == pytest.approx([0.004, 0.004, 0.004, 0.9])
    assert all(r["q_by"] >= r["q"] for r in got[1:])
    assert [r["found"] for r in got[1:]] == [True, True, True, False]
    assert [r["clears"] for r in got[1:]] == [True, True, False, False]
    assert [r["firmly"] for r in got[1:]] == [True, False, False, False]
    assert study.judged([{"type": "few"}]) == [{"type": "few"}]


def test_each_direction_was_fixed_and_a_spread_falls_back_to_the_median():
    assert [study.expected(n) for n in ("8-K 4.02", "insider buys", "gap up")] == [-1, 1, 0]
    registry = study.units.load()
    got = study.spread_of(registry, ["AAPL", "SPY", "DTB3"])
    assert got["DTB3"] == pytest.approx((got["AAPL"] + got["SPY"]) / 2)


def test_uso_keeps_the_spread_that_the_study_assumed():
    # The registry gave USO a spread after the study ran (#4485).
    registry = study.units.load()
    assert registry.tickers["USO"].spread is not None
    assert study.macro_cost(registry.tickers["USO"]) == study.FUND_SPREAD
    assert study.macro_cost(registry.tickers["GLD"]) == registry.tickers["GLD"].spread.bps
    assert study.macro_cost(registry.tickers["QQQ"]) == study.FUND_SPREAD


def _hourly(store, registry):
    for ticker in {t for kind in cat.MACRO.values() for t in kind.instruments}:
        source = registry.tickers[ticker].hourly
        rows = [(x["time"], x["values"]) for x in hours(weekdays(5, date(2020, 2, 3)), CLOCKS)]
        _record(store, source, rows, "hourly")


def test_the_study_loads_no_later_price_and_the_holdout_stays_shut(tmp_path, monkeypatch, capsys):
    registry, store = _registry(tmp_path)
    full = study.units.load()
    for kind in cat.MACRO.values():
        registry.tickers.update({t: full.tickers[t] for t in kind.instruments})
    _hourly(store, registry)
    monkeypatch.setattr(study.units, "load", lambda: registry)
    cat.main(["--staging", str(tmp_path), "--store", str(tmp_path)])
    out = tmp_path / "out.jsonl"
    common = ["--staging", str(tmp_path), "--store", str(tmp_path), "--out", str(out)]
    seen = []
    plain = cat.panel
    monkeypatch.setattr(cat, "panel", lambda *a: seen.append(a[-1]) or plain(*a))
    study.main(common)
    assert seen == [study.LAST]
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    assert {r["sample"] for r in rows} == {"study"}
    assert not any("p" in r for r in rows)
    assert "0 trials, 0 found" in capsys.readouterr().out
    study.main([*common, "--holdout"])
    assert "stays shut" in capsys.readouterr().out
    assert seen == [study.LAST]

    passed = {"type": "8-K 5.02", "holding": "1 sessions", "sample": "study", "found": True}
    out.write_text(json.dumps(passed) + "\n")
    study.main([*common, "--holdout"])
    assert seen == [study.LAST, study.HELD_END]
    assert all(study.key(json.loads(x)) == study.key(passed) for x in out.read_text().splitlines())


def test_the_study_prints_its_smallest_p_values(tmp_path, monkeypatch, capsys):
    row = {"type": "x", "holding": "1 sessions", "events": 100, "days": 60, "mean": 0.001,
           "low": 0.0005, "high": 0.0015, "p": 0.001, "cost": 0.0005}  # fmt: skip
    monkeypatch.setattr(study, "read", lambda path: [])
    monkeypatch.setattr(study, "run", lambda *a: [row])
    out = tmp_path / "out.jsonl"
    study.main(["--out", str(out)])
    printed = capsys.readouterr().out
    assert "1 trials, 1 found at 10%, 1 clear their costs, 0 firmly" in printed
    assert "10.0 [    5.0,    15.0]" in printed
    study.main(["--out", str(out), "--table"])
    line = (
        "| x | hedged stock | 1 sessions | 100 | 60 | +10.0 | +5.0 to +15.0 | 0.001 | 10.0 | 5.0 |"
    )
    assert capsys.readouterr().out.splitlines()[2:] == [line]
    study.main(["--out", str(out), "--holdout"])
    study.main(["--out", str(out), "--holdout"])
    assert "read before" in capsys.readouterr().out
    assert [json.loads(x)["sample"] for x in out.read_text().splitlines()] == ["study", "holdout"]
