"""The spillover study: links as known, no company with news of its own, one family (#3734)."""

# Reads data: units

import json
import sys
from collections import Counter
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as cat  # noqa: E402
import event_spillover as spill  # noqa: E402
import event_study as study  # noqa: E402
import event_study_measures as em  # noqa: E402
import event_surprise as split  # noqa: E402
from test_event_catalogue import _record, _registry, at, make, weekdays  # noqa: E402

DAY = 86400.0
T = 300  # the entry session of most tests
MEMBER = [{"time": "2008-01-01T00:00:00+00:00", "values": {"known": 0.0, "member": 1.0}}]


def report(public, sic="3674", customers=()):
    return spill.Report(public, sic, frozenset(customers))


def world(panel, filed=None, own=None, index=None):
    names = panel.names[: panel.market]
    opens = study.stamps(panel)
    base = {n: [report(opens[T] - 30 * DAY, sic=str(k))] for k, n in enumerate(names)}
    return spill.World(panel, em.hedges(panel), panel.returns(), opens,
                       {n: MEMBER for n in names} | (index or {}), base | (filed or {}),
                       own or {})  # fmt: skip


def news(panel, t=T, subject="S0", name=split.SPREAD, size=2.0):
    """A source event after the close before session ``t``."""
    when = cat.moment(panel.days[t - 1], cat.CLOSE) + 60
    return cat.Event(name, subject, when, when, "", False, size)


def test_the_newest_report_counts_from_its_acceptance_and_for_550_days():
    old, new = report(100.0, "1"), report(200.0, "2")
    assert spill.latest([old, new], 99.0) is None
    assert spill.latest([old, new], 100.0) is old
    assert spill.latest([old, new], 199.0) is old
    assert spill.latest([old, new], 200.0) is new
    assert spill.latest([old], 100.0 + spill.FRESH) is old
    assert spill.latest([old], 100.0 + spill.FRESH + 1) is None
    assert spill.latest([], 5.0) is None


def test_a_link_is_used_only_once_its_report_was_public():
    panel = make(stocks=8)
    event = news(panel)
    early, late = event.public, event.public + 1
    got = world(panel, {
        "S0": [report(early, "9", ["S1"]), report(late, "8", ["S2"])],
        "S3": [report(early, "7", ["S0"])],
        "S4": [report(late, "7", ["S0"])],  # not public yet
        "S5": [report(early, "9")],
        "S6": [report(early, "8")],
        "S7": [report(early, None)],
    }).linked(event, T)  # fmt: skip
    assert got[spill.CUSTOMER] == ["S1"]
    assert got[spill.SUPPLIER] == ["S3"]
    assert got[spill.COMPETITOR] == ["S5"]
    some = {t for link in spill.LINKS for t in got[link]}
    assert set(got[spill.NONE]) == {f"S{k}" for k in range(1, 8)} - some


def test_no_sic_code_is_no_competitor():
    panel = make(stocks=3)
    event = news(panel)
    blank = [report(event.public, None)]
    assert world(panel, {"S0": blank, "S1": blank}).linked(event, T)[spill.COMPETITOR] == []


def test_only_members_at_the_event_are_linked():
    panel = make(stocks=3)
    event = news(panel)
    lines = [{"time": "2008-01-01T00:00:00+00:00",
              "values": {"known": event.public + 1, "member": 1.0}}]  # fmt: skip
    filed = {t: [report(event.public, "9", ["S0"])] for t in ("S0", "S1", "S2")}
    got = world(panel, filed, index={"S2": lines}).linked(event, T)
    assert got[spill.SUPPLIER] == got[spill.COMPETITOR] == ["S1"]


def twins():
    """Eight stocks, where the residual returns of S0, S3 and S5 are alike up to session T."""
    panel = make(stocks=8, seed=3)
    rng = np.random.default_rng(4)
    shared, close = rng.normal(0, 0.01, len(panel.days)), panel.close.copy()
    for k, weight in ((0, 1.0), (3, 1.0), (5, 0.3), (6, -1.0)):
        close[:, k] *= np.cumprod(1 + weight * shared)
    return replace(panel, close=close)


def test_the_most_alike_are_ranked_by_past_returns_alone():
    panel = twins()
    fit, daily = em.hedges(panel), panel.returns()
    best = spill.alike(daily, fit, T, 0, list(range(1, 8)))
    assert best[:2] == [3, 5]
    assert 6 not in best  # it moves the other way
    assert len(best) <= spill.PEERS
    later = daily.copy()
    later[T:] = 9.0
    assert spill.alike(later, fit, T, 0, list(range(1, 8))) == best
    earlier = daily.copy()
    earlier[: T - em.WINDOW] = 9.0
    assert spill.alike(earlier, fit, T, 0, list(range(1, 8))) == best
    assert spill.alike(daily, fit, T, 0, [6]) == []


def test_the_correlation_matches_a_plain_calculation(monkeypatch):
    panel = twins()
    fit, daily = em.hedges(panel), panel.returns()
    span = slice(T - em.WINDOW, T)

    def left(n):
        fund = daily[span, fit.fund[T, n]]
        return (daily[span, n] - fit.constant[T, n] - fit.market[T, n] * daily[span, panel.market]
                - fit.sector[T, n] * fund)  # fmt: skip

    plain = {n: float(np.corrcoef(left(0), left(n))[0, 1]) for n in range(1, 8)}
    monkeypatch.setattr(spill, "PEERS", 3)
    want = [n for n in sorted(plain, key=lambda n: -plain[n])[:3] if plain[n] > 0]
    assert spill.alike(daily, fit, T, 0, list(range(1, 8))) == want


def test_a_stock_with_no_hedge_has_no_peers():
    panel = make(stocks=3)
    got = world(panel).linked(news(panel, t=60), 60)  # too few sessions to fit
    assert got[spill.ALIKE] == []


def test_a_company_is_quiet_with_no_event_from_the_session_before_to_the_last_held():
    panel = make(stocks=2)
    opens = study.stamps(panel)
    close = cat.moment(panel.days[T + spill.LONGEST - 1], cat.CLOSE)

    def quiet(*times):
        return world(panel, own={"S1": sorted(times)}).quiet("S1", T)

    assert quiet()
    assert world(panel).quiet("S1", T)  # no event at all
    assert not quiet(opens[T - 1])
    assert quiet(opens[T - 1] - 1)
    assert not quiet(close)
    assert quiet(close + 1)
    assert quiet(opens[T - 1] - 1, close + 1)
    last = len(opens) - 1
    assert world(panel, own={"S1": [opens[last]]}).quiet("S1", last) is False


@pytest.mark.parametrize(("name", "size", "sign"), [
    (split.MISS, -0.1, 1), (split.SPREAD, 1.5, 1), (split.SPREAD, -1.5, -1)])  # fmt: skip
def test_only_the_signed_group_is_turned_over(name, size, sign):
    assert spill.direction(cat.Event(name, "S0", 0.0, 0.0, "", False, size)) == sign


def linked(panel):
    """S1 names S0 and S2 as customers, and S3 names S2."""
    then = study.stamps(panel)[T] - 30 * DAY
    return {"S1": [report(then, "1", ["S0", "S2"])], "S3": [report(then, "3", ["S2"])]}


def supplied(events):
    return [(e.subject, e.type, e.size) for e in events if e.type.startswith("supplier")]


def test_two_sources_before_one_entry_give_one_observation():
    panel = make(stocks=4)
    here = world(panel, linked(panel))
    up, down = news(panel, size=2.0), news(panel, subject="S2", size=-2.0)
    name = f"supplier: {split.SPREAD}"
    same = spill.spillovers(here, [up, replace(down, size=3.0)], Counter())
    assert supplied(same) == [("S1", name, 1.0), ("S3", name, 1.0)]
    assert supplied(spill.spillovers(here, [up, down], Counter())) == [("S3", name, -1.0)]
    misses = [replace(e, type=split.MISS) for e in (up, down)]
    assert [x[2] for x in supplied(spill.spillovers(here, misses, Counter()))] == [1.0, 1.0]


def test_a_company_with_its_own_event_is_counted_and_left_out():
    panel = make(stocks=4)
    event, counts = news(panel, subject="S2"), Counter()
    here = world(panel, linked(panel), own={"S3": [event.public]})
    found = spill.spillovers(here, [event], counts)
    name = f"supplier: {split.SPREAD}"
    assert supplied(found) == [("S1", name, 1.0)]
    assert (counts[name, "kept"], counts[name, "own event"]) == (1, 1)
    assert {e.public for e in found} == {event.public}
    after = cat.Event(split.MISS, "S0", 0.0, study.stamps(panel)[-1] + DAY, "", False, -1.0)
    assert spill.spillovers(here, [after], counts) == []  # the prices end first


def test_the_reaction_is_signed_and_starts_at_the_close_before_the_entry():
    panel = make(stocks=2)
    here = world(panel)
    move = here.fit.unexplained(here.daily)
    name = f"supplier: {split.SPREAD}"
    events = [cat.Event(name, "S1", 0.0, study.stamps(panel)[t] - 1, "", False, sign)
              for t, sign in ((T, 1.0), (T + 9, -1.0), (T - 90, 1.0))]  # fmt: skip
    (row,) = spill.reactions(here, events, T - 5)
    assert (row["type"], row["holding"], row["expected"]) == (name, split.REACTION, 1)
    assert row["events"] == 2
    assert row["check"] is True
    assert row["mean"] == pytest.approx((move[T, 1] - move[T + 9, 1]) / 2)
    assert row["low"] < row["mean"] < row["high"]
    (plain,) = spill.reactions(here, events, T - 5, alone=True)
    less = here.daily[:, 1] - here.fit.alone[:, 1] * here.daily[:, panel.market]
    assert plain["holding"] == spill.MARKET_ONLY
    assert plain["mean"] == pytest.approx((less[T] - less[T + 9]) / 2)
    (one,) = spill.reactions(here, events[:1], T - 5)
    assert (one["events"], "mean" in one) == (1, False)


ROW = {"type": f"supplier: {split.MISS}", "holding": "1 sessions", "expected": -1, "events": 100,
       "days": 60, "mean": -0.001, "low": -0.0015, "high": -0.0005, "p": 0.03,
       "cost": 0.0005}  # fmt: skip


@pytest.fixture
def stored(tmp_path, monkeypatch):
    """One company with one miss, no linked company, and the earlier studies' records."""
    registry, store = _registry(tmp_path)
    source = next(s for s in registry.tickers["AAPL"].sources if s.dataset == split.EARNINGS)
    stamps = [f"{d}T21:00:00+00:00" for d in weekdays(5, date(2020, 2, 3))]
    _record(store, source, [(stamps[1], {"eps": 1.0, "surprise": -0.1})])
    monkeypatch.setattr(spill.units, "load", lambda: registry)
    when = at("2020-02-04T12:00:00+00:00")
    path = tmp_path / cat.OUT
    path.parent.mkdir(exist_ok=True)
    path.write_text(cat.text(cat.Event(split.RELEASE, "AAPL", when, when, "a", False)))
    links = tmp_path / "links"
    links.mkdir()
    for cik in spill.spillover_links.owners(registry):
        (links / f"{cik}.jsonl").write_text("")
    (links / "320193.jsonl").write_text(json.dumps(
        {"accepted": "2019-11-01T12:00:00+00:00", "sic": "3571", "customers": {"T": "x"}}
    ) + "\n")  # fmt: skip
    early = tmp_path / "early.jsonl"
    early.write_text("".join(json.dumps(r) + "\n" for r in (
        {**ROW, "sample": "study", "p": 0.5}, {**ROW, "sample": "holdout"},
        {**ROW, "sample": "study", "check": True}, {"sample": "study"})))  # fmt: skip
    out = tmp_path / "paper" / "results.jsonl"
    paths = {"--staging": tmp_path, "--store": tmp_path, "--links": links,
             "--surprises": tmp_path, "--earlier": early, "--out": out}  # fmt: skip
    return out, [str(x) for pair in paths.items() for x in pair]


def test_the_study_reads_no_later_price_and_records_the_links(stored, monkeypatch, capsys):
    out, common = stored
    seen, plain = [], cat.panel
    monkeypatch.setattr(cat, "panel", lambda *a: seen.append(a[-1]) or plain(*a))
    spill.main(common)
    assert seen == [study.LAST]
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    assert rows[-1] == {"sample": "links", "type": "customer named", "supplier": "AAPL",
                        "customer": "T", "first": "2019", "last": "2019", "reports": 1}  # fmt: skip
    assert "0 trials beside 1 earlier ones, 0 found at 10%, 0 clear" in capsys.readouterr().out
    spill.main([*common, "--holdout"])
    assert "stays shut" in capsys.readouterr().out
    assert seen == [study.LAST]


def test_the_reports_of_a_ticker_follow_its_cik_s_window(tmp_path):
    registry = spill.units.load()
    for cik, days in (
        (6769, ("2020-02-01", "2021-03-02")),
        (1841666, ("2021-02-01", "2022-02-01")),
    ):
        (tmp_path / f"{cik}.jsonl").write_text("".join(json.dumps(
            {"accepted": f"{d}T00:00:00+00:00", "sic": str(cik), "customers": {}}
        ) + "\n" for d in days))  # fmt: skip
    got = spill.reports(registry, ["APA"], tmp_path)["APA"]
    assert [(r.public, r.sic) for r in got] == [(at("2020-02-01"), "6769"),
                                               (at("2022-02-01"), "1841666")]  # fmt: skip


def test_run_keeps_trials_apart_from_the_members_with_no_link(monkeypatch):
    monkeypatch.setattr(study, "EVENTS", 2)
    monkeypatch.setattr(study, "DAYS", 2)
    panel = make(stocks=4)
    here = world(panel, linked(panel))
    events = [news(panel, t, "S0", name) for t in (T, T + 20)
              for name in (split.SPREAD, split.MISS, split.BEAT)]  # fmt: skip
    events.append(news(panel, T - 60))  # before the sample
    monkeypatch.setattr(spill, "world_of", lambda *a: here)
    monkeypatch.setattr(split, "surprises", lambda *a: events)
    monkeypatch.setattr(study, "spread_of", lambda _, names: dict.fromkeys(names, 4.0))
    first = panel.days[T - 10].isoformat()
    trials, checks = spill.run(None, None, [], Path(), first, "")
    assert not [r for r in trials if r["type"].startswith(spill.NONE)]
    row = next(r for r in trials if r["type"] == f"supplier: {split.SPREAD}")
    assert (row["events"], row["days"], row["expected"]) == (2, 2, 1)
    assert "p" in row
    miss = next(r for r in trials if r["type"] == f"supplier: {split.MISS}")
    assert miss["expected"] == -1
    assert all(r["check"] for r in checks)
    kinds = {r["holding"] for r in checks if r["type"] == f"{spill.NONE}: {split.SPREAD}"}
    assert kinds == {"1 sessions", "3 sessions", "5 sessions", split.REACTION, spill.MARKET_ONLY,
                     ""}  # fmt: skip
    tally = next(r for r in checks if r["type"] == row["type"] and r["holding"] == "")
    assert (tally["events"], tally["own event"]) == (2, 0)
    assert (tally["sources"], tally["companies"]) == (2, 1)
    assert not [r for r in (*trials, *checks) if split.BEAT in r["type"]]


def test_the_signed_returns_of_the_linked_company_are_measured(monkeypatch):
    monkeypatch.setattr(study, "EVENTS", 2)
    monkeypatch.setattr(study, "DAYS", 2)
    panel = make(stocks=4)
    here = world(panel, linked(panel))
    events = [news(panel, T, size=2.0), news(panel, T + 20, size=-2.0)]
    monkeypatch.setattr(spill, "world_of", lambda *a: here)
    monkeypatch.setattr(split, "surprises", lambda *a: events)
    monkeypatch.setattr(study, "spread_of", lambda _, names: dict.fromkeys(names, 4.0))
    trials, _ = spill.run(None, None, [], Path(), panel.days[T - 10].isoformat(), "")
    held = here.fit.unexplained(panel.held(3))
    wanted = (f"supplier: {split.SPREAD}", "", "3 sessions")
    row = next(r for r in trials if study.key(r) == wanted)
    assert row["mean"] == pytest.approx((held[T, 1] - held[T + 20, 1]) / 2)


def test_only_a_company_s_own_filings_and_news_make_it_loud(stored, monkeypatch):
    _, common = stored
    given = spill.options(common)
    registry = spill.units.load()
    reader = cat.Reader([spill.Store(given.store)])
    kinds = ("8-K 5.02", cat.LATE_FILING, cat.STAKE, cat.OFFERING, cat.INSIDER_BUYS, cat.GAP_UP,
             cat.VOLUME, cat.BREAK_DOWN)  # fmt: skip
    events = [cat.Event(k, "AAPL", n, float(n), "", False) for n, k in enumerate(kinds)]
    events.insert(0, cat.Event("CPI", "release.10", 9.0, 9.0, "", True))
    got = spill.world_of(registry, reader, events, study.LAST, given.links)
    assert got.own == {"AAPL": [0.0, 1.0, 2.0, 3.0]}
    assert [r.sic for r in got.filed["AAPL"]] == ["3571"]


def test_the_trials_of_all_studies_are_one_family_and_the_holdout_opens_once(
        stored, monkeypatch, capsys):  # fmt: skip
    out, common = stored
    asked = []
    other = {**ROW, "type": f"customer: {split.MISS}", "p": 0.9}
    check = {**ROW, "type": f"{spill.NONE}: {split.MISS}", "check": True}
    monkeypatch.setattr(spill, "run", lambda *a: asked.append(a[-2:]) or ([ROW, other], [check]))
    spill.main(common)
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    assert len(rows) == 4  # two trials, the check and the link
    assert rows[0]["q"] == pytest.approx(0.03 * 3)
    assert "q" not in rows[2]
    assert "2 trials beside 1 earlier ones, 1 found at 10%, 1 clear" in capsys.readouterr().out
    spill.main([*common, "--table"])
    table = capsys.readouterr().out.splitlines()
    assert [x.split(" | ")[0] for x in table[2:]] == ["| supplier: miss", "| customer: miss"]
    spill.main([*common, "--holdout"])
    assert asked == [(study.FIRST, study.LAST), (study.HELD_OUT, study.HELD_END)]
    last = [json.loads(x) for x in out.read_text().splitlines()][4:]
    assert [(r["sample"], r["type"]) for r in last] == [("holdout", ROW["type"])]
    capsys.readouterr()
    spill.main([*common, "--holdout"])
    assert "read before" in capsys.readouterr().out
    assert len(asked) == 2
