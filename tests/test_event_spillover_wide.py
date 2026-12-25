"""The supplier link on 1,000 stocks a year: who counts, what it pays, one family (#3884)."""

# Reads data: docs/analyses, papers/event-spillovers-sp100, units

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as cat  # noqa: E402
import event_spillover as spill  # noqa: E402
import event_spillover_wide as mine  # noqa: E402
import event_study as study  # noqa: E402
import event_study_measures as em  # noqa: E402
import event_surprise as split  # noqa: E402
from test_event_catalogue import at, make  # noqa: E402

DAY = 86400.0
T = 300  # the entry session of most tests, in 2021
NAME = f"supplier: {split.SPREAD}"


def news(panel, t=T, subject="WMT", name=split.SPREAD, size=2.0):
    """A customer's news after the close before session ``t``."""
    when = cat.moment(panel.days[t - 1], cat.CLOSE) + 60
    return cat.Event(name, subject, when, when, "", False, size)


def world(panel, customers, yearly=None, own=None):
    """The suppliers, whose 10-Ks of 30 days before session T name these customers."""
    opens = study.stamps(panel)
    filed = {s: [spill.Report(opens[T] - 30 * DAY, None, frozenset(c))]
             for s, c in customers.items()}  # fmt: skip
    ranks = {s: k + 1 for k, s in enumerate(customers)}
    return mine.Suppliers(panel, em.hedges(panel), panel.returns(), opens, {}, filed, own or {},
                          yearly or {2020: ranks, 2021: ranks})  # fmt: skip


def test_a_supplier_counts_in_its_years_with_a_report_that_names_the_customer():
    panel = make(stocks=3)
    named = {"S0": ["WMT"], "S1": ["TGT"], "S2": ["WMT"]}
    event = news(panel)
    assert mine.year(event) == 2021
    assert world(panel, named).linked(event, T) == {"supplier": ["S0", "S2"]}
    only = {2020: {"S0": 1, "S2": 2}, 2021: {"S2": 900}}
    assert world(panel, named, only).linked(event, T) == {"supplier": ["S2"]}
    assert world(panel, named, {2020: {"S0": 1}}).linked(event, T) == {"supplier": []}
    assert world(panel, named).linked(news(panel, T - 40), T - 40) == {"supplier": []}


def test_the_year_of_an_event_is_new_york_s():
    late = cat.Event("miss", "A", 0.0, at("2021-01-01T03:00:00"), "", False)
    assert mine.year(late) == 2020


def test_a_supplier_with_no_judged_customer_has_no_reports():
    rows = [{"supplier": s, "accepted": f"{y}-02-01T00:00:00+00:00", "customers": c}
            for s, y, c in (("B", 2020, ["WMT"]), ("B", 2019, []), ("A", 2020, []))]  # fmt: skip
    got = mine.reports(rows)
    assert list(got) == ["B"]
    assert [r.customers for r in got["B"]] == [frozenset(), frozenset({"WMT"})]
    assert got["B"][1].public == at("2020-02-01")


def test_a_company_with_two_classes_is_in_a_year_once_by_its_more_traded_one():
    ranks = {2020: {"A": 9, "AB": 3, "C": 5, "D": 1}, 2021: {"A": 2}}
    names = {"A": 7, "AB": 7, "C": 8}
    assert mine.universe(ranks, names) == {2020: {"AB": 3, "C": 5}, 2021: {"A": 2}}


def test_a_supplier_s_own_filings_are_its_events_but_not_a_list_of_exhibits(tmp_path):
    rows = [{"accepted": f"2020-02-0{d}T00:00:00+00:00", "form": form, "items": items,
             "accession": str(d)} for d, form, items in
            ((5, "NT 10-K", []), (3, "8-K", ["5.02", "9.01"]), (4, "8-K", ["9.01"]))]  # fmt: skip
    (tmp_path / "7.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    want = [at("2020-02-03"), at("2020-02-05")]
    assert mine.own_events(tmp_path, {"A": 7, "AB": 7}) == {"A": want, "AB": want}


def test_an_event_pays_its_supplier_s_spread_in_the_sample_only():
    panel = make(stocks=2)
    yearly = {2020: {"S0": 1000, "S1": 1000}, 2021: {"S0": 333, "S1": 334}}
    here = world(panel, {"S0": ["WMT"], "S1": ["WMT"]}, yearly)
    found = [cat.Event(NAME, s, 0.0, news(panel, t).public, "", False, 1.0)
             for s, t in (("S0", T), ("S1", T), ("S0", 100))]  # fmt: skip
    after = cat.Event(NAME, "S0", 0.0, here.opens[-1] + 1, "", False, 1.0)
    assert mine.costs([*found, after], here, T) == {NAME: 7.5}
    assert mine.costs(found, here, 100) == {NAME: pytest.approx(35 / 3)}


@pytest.fixture
def few(monkeypatch):
    """Tests with two events on two days."""
    monkeypatch.setattr(study, "EVENTS", 2)
    monkeypatch.setattr(study, "DAYS", 2)


class Staged:
    """The staged data, with a fixed world and fixed news."""

    def __init__(self, here, events):
        self.here, self.events, self.asked = here, events, []
        self.rows = [{"supplier": "S0", "accepted": f"{y}-02-01", "customers": c}
                     for y, c in (("2020", ["WMT", "OLD"]), ("2019", ["WMT"]))]  # fmt: skip

    def world(self, last):
        self.asked.append(last)
        return self.here

    def sources(self, opens, start):
        assert opens is self.here.opens
        return [e for e in self.events if e.public >= opens[start - 1]]


def test_the_trials_are_the_suppliers_signed_returns_after_the_news(few):
    panel = make(stocks=3)
    here = world(panel, {"S0": ["WMT"], "S1": []})
    events = [news(panel, T, size=2.0), news(panel, T + 20, size=-2.0), news(panel, T - 60)]
    data = Staged(here, events)
    trials, checks, pairs = mine.run(data, panel.days[T - 10].isoformat(), "2021-12-31")
    assert data.asked == ["2021-12-31"]
    held = here.fit.unexplained(panel.held(3))
    row = next(r for r in trials if r["holding"] == "3 sessions")
    assert (row["type"], row["events"], row["days"], row["expected"]) == (NAME, 2, 2, 1)
    assert row["mean"] == pytest.approx((held[T, 0] - held[T + 20, 0]) / 2)
    assert row["cost"] * 1e4 > 5 + study.COMMISSION  # rank 1 pays 5 basis points, and the hedges
    assert row["cost"] * 1e4 < 5 + study.COMMISSION + 10
    assert [r["holding"] for r in checks[:2]] == [split.REACTION, spill.MARKET_ONLY]
    base = next(r for r in checks if r["type"] == study.BASELINE)
    assert base["events"] == 2 * (len(panel.days) - T + 9)  # S0 and S1, from the first day on
    assert pairs == [{"sample": "links", "type": "customer named", "supplier": "S0",
                      "customer": "WMT", "first": "2019", "last": "2020",
                      "reports": 2}]  # fmt: skip
    assert checks[-1] == {"type": NAME, "holding": "", "check": True, "events": 2, "own event": 0,
                          "entries": 2, "sources": 2, "suppliers": 1,
                          "largest": ["WMT", 2]}  # fmt: skip


def test_the_dispersion_is_that_of_the_signed_returns_in_the_sample():
    panel = make(stocks=2)
    here = world(panel, {"S0": ["WMT"], "S1": ["WMT"]})
    found = [cat.Event(NAME, s, 0.0, news(panel, t).public, "", False, size)
             for s, t, size in (("S0", T, 1.0), ("S1", T, -1.0), ("S0", 280, 1.0))]  # fmt: skip
    after = cat.Event(NAME, "S0", 0.0, here.opens[-1] + 1, "", False, 1.0)
    rows = mine.dispersion(here, [*found, after], T, "old, ")
    held = here.fit.unexplained(panel.held(1))
    assert [r["holding"] for r in rows] == [f"spread, {n} sessions" for n in study.HOLDINGS]
    assert (rows[0]["type"], rows[0]["events"], rows[0]["check"]) == (f"old, {NAME}", 2, True)
    assert rows[0]["deviation"] == pytest.approx(abs(held[T, 0] + held[T, 1]) / 2)


def test_the_largest_customer_is_the_one_behind_most_of_the_events_kept():
    panel = make(stocks=3)
    named = {"S0": ["WMT", "TGT"], "S1": ["TGT"], "S2": ["WMT"]}
    own = {"S2": [news(panel).public]}
    here = world(panel, named, own=own)
    sources = [news(panel), news(panel, subject="TGT"), news(panel, T + 9, name=split.MISS)]
    assert mine.largest(here, sources, NAME) == ("TGT", 2)
    assert mine.largest(here, sources, f"supplier: {split.MISS}") == ("WMT", 2)


def test_the_first_study_s_spread_is_of_its_suppliers_only(monkeypatch):
    panel = make(stocks=2)
    here = world(panel, {"S0": ["WMT"]})
    asked = []
    monkeypatch.setattr(spill, "world_of", lambda *a: asked.append(a[3:]) or here)
    event = news(panel)
    monkeypatch.setattr(split, "surprises", lambda *_: [event, news(panel, name=split.BEAT)])
    other = cat.Event(f"customer: {split.SPREAD}", "S1", 0.0, event.public, "", False, 1.0)
    ours = cat.Event(NAME, "S0", 0.0, event.public, "", False, 1.0)
    given = []
    monkeypatch.setattr(spill, "spillovers", lambda w, n, c: given.extend(n) or [other, ours])
    rows = mine.first_study(mine.Data(None, None, None, [], [], Path()), Path("links"))
    assert (asked, given) == ([(study.LAST, Path("links"))], [event])
    assert {(r["type"], r["events"]) for r in rows} == {(f"S&P 100, {NAME}", 1)}


def test_too_few_events_have_no_test_and_no_cost():
    panel = make(stocks=2)
    data = Staged(world(panel, {"S0": ["WMT"]}), [news(panel)])
    trials, _, _ = mine.run(data, panel.days[T - 10].isoformat(), "2021-12-31")
    assert [("p" in r, "cost" in r) for r in trials] == [(False, False)] * 3


def test_two_customers_before_one_entry_count_once():
    panel = make(stocks=1)
    here = world(panel, {"S0": ["WMT", "TGT"]})
    counts = Counter()
    both = [news(panel), news(panel, subject="TGT")]
    assert len(spill.spillovers(here, both, counts)) == 1
    assert counts[NAME, "kept"] == 2


def test_the_sources_are_both_studies_events_in_the_two_groups(monkeypatch):
    panel = make(stocks=1)
    opens = study.stamps(panel)
    large = [news(panel, name=n, subject="WMT") for n in (split.MISS, split.BEAT)]
    small = [news(panel, name=n, subject="ZEN") for n in (split.SPREAD, "miss, rank 1 to 333")]
    old = news(panel, T - 9, subject="OLD")
    monkeypatch.setattr(split, "surprises", lambda *_: [*large, old])
    monkeypatch.setattr(mine.wide, "events", lambda *_: small)

    class Wide:
        def followed(self):
            return ["ZEN"]

    data = mine.Data(Wide(), None, None, [], [], Path())
    assert [e.subject for e in data.sources(opens, T)] == ["WMT", "ZEN"]
    assert [e.subject for e in data.sources(opens, T - 9)] == ["WMT", "OLD", "ZEN"]


def test_the_world_holds_the_suppliers_that_name_a_customer(tmp_path, monkeypatch):
    panel = make(stocks=1)
    seen = []
    monkeypatch.setattr(mine.wide, "panel", lambda *a: seen.append(a[2:]) or panel)
    rows = [{"supplier": s, "cik": k, "accepted": "2020-02-01T00:00:00+00:00", "customers": c}
            for s, k, c in (("S0", 7, ["WMT"]), ("NO", 8, []))]  # fmt: skip
    (tmp_path / "7.jsonl").write_text("")

    class Wide:
        ranks = {2021: {"S0": 4, "NO": 2}}

    got = mine.Data(Wide(), None, None, [], rows, tmp_path).world("2021-12-31")
    assert seen == [(["S0"], "2021-12-31")]
    assert (list(got.filed), got.own, got.yearly) == (["S0"], {"S0": []}, {2021: {"S0": 4}})


ROW = {"type": NAME, "holding": "5 sessions", "expected": 1, "events": 900, "days": 600,
       "mean": 0.005, "low": 0.003, "high": 0.007, "p": 0.001, "cost": 0.001}  # fmt: skip


def test_the_five_studies_are_one_family_and_the_holdout_opens_once(tmp_path, monkeypatch, capsys):
    asked = []
    monkeypatch.setattr(mine, "load", lambda _: "data")
    monkeypatch.setattr(
        mine,
        "run",
        lambda *a: asked.append(a) or ([ROW], [{"check": True}], [{"sample": "links"}]),
    )
    monkeypatch.setattr(mine, "first_study", lambda *_: [{"type": "first", "check": True}])
    early = tmp_path / "early.jsonl"
    early.write_text(json.dumps({**ROW, "sample": "study"}) + "\n")
    out = tmp_path / "out.jsonl"
    common = ["--out", str(out), "--earlier", str(early), str(early)]
    mine.main(common)
    assert "1 trials beside 2 earlier ones, 1 found at 10%, 1 clear" in capsys.readouterr().out
    kinds = [json.loads(x)["sample"] for x in out.read_text().splitlines()]
    assert kinds == ["study"] * 3 + ["links"]
    mine.main([*common, "--table"])
    assert len(capsys.readouterr().out.splitlines()) == 3
    for _ in range(2):
        mine.main([*common, "--holdout"])
    assert asked == [("data", "2015-01-01", study.LAST), ("data", study.HELD_OUT, study.HELD_END)]
    assert "read before" in capsys.readouterr().out


def test_the_earlier_records_hold_198_trials():
    rows = [r for path in mine.EARLIER for r in split.recorded(path)]
    assert len(split.tested(rows)) == 135 + 18 + 27 + 18


def test_loading_keeps_only_the_judged_customers(tmp_path, monkeypatch):
    row = {"supplier": "ZEN", "cik": 7, "accepted": "2020-02-01T00:00:00+00:00", "accession": "a",
           "customers": {"WMT": "x", "TGT": "y"}}  # fmt: skip
    (tmp_path / mine.links.LINKS).write_text(json.dumps(row) + "\n")
    pairs = tmp_path / "pairs.jsonl"
    pairs.write_text("".join(json.dumps({"supplier": "ZEN", "customer": c, "buys": c == "WMT"})
                             + "\n" for c in ("WMT", "TGT")))  # fmt: skip
    monkeypatch.setattr(mine.wide.Staged, "read", lambda root, leave: (root, "AAPL" in leave))
    (tmp_path / cat.OUT).parent.mkdir()
    (tmp_path / cat.OUT).write_text("")
    given = mine.options(["--root", str(tmp_path), "--wide", str(tmp_path), "--staging",
                          str(tmp_path), "--pairs", str(pairs)])  # fmt: skip
    data = mine.load(given)
    assert data.staged == (tmp_path, True)
    assert [r["customers"] for r in data.rows] == [["WMT"]]
    assert data.filings == tmp_path / "events" / "filings"


assert date(2021, 1, 1) < make().days[T]  # the tests' session T is in 2021
