"""Long pulls say how far they are, so a slow one is never silent (#1120)."""

import itertools
from datetime import date

from labinacan.progress import QUIET_ENV

from open_familyoffice import tick
from open_familyoffice.data.filings import spinoffs
from open_familyoffice.store.store import Store
from open_familyoffice.units import load
from tests.test_spinoffs import FakeSec
from tests.test_tick import T0, T1, Fetchers, _status
from tests.test_units import root  # noqa: F401  (a fixture)


def _lines(capsys):
    return capsys.readouterr().err.splitlines()


def test_a_pull_says_when_each_due_series_starts_and_how_it_ended(root, tmp_path, monkeypatch,  # noqa: F811
                                                                  capsys):  # fmt: skip
    _status(root, "hold-a", "prelive", "hourly")
    _status(root, "pair", "prelive", "daily")
    monkeypatch.setattr(tick, "_clock", itertools.count(0, 5).__next__)  # 5s a reading
    monkeypatch.delenv(QUIET_ENV, raising=False)
    reg, store, fetchers = load(root), Store(tmp_path / "data"), Fetchers()
    tick.run(reg, store, T0, fetchers)
    assert _lines(capsys) == [
        "[1/4] pulling prices/AAA@hourly", "prices/AAA@hourly: ok in 5s",
        "[2/4] pulling rates/DGS10@hourly", "rates/DGS10@hourly: ok in 5s",
        "[3/4] pulling prices/AAA", "prices/AAA: ok in 5s",
        "[4/4] pulling prices/BBB", "prices/BBB: ok in 5s",
    ]  # fmt: skip
    aaa = next(s for s, _ in tick.needs(reg) if s.symbol == "AAA")
    assert store.last_pull(aaa, "hourly") == T0 and store.last_pull(aaa) == T0  # each horizon
    tick.run(reg, store, T1, fetchers)  # an hour later only the hourly ones are due
    assert _lines(capsys) == [
        "[1/2] pulling prices/AAA@hourly", "prices/AAA@hourly: ok in 5s",
        "[2/2] pulling rates/DGS10@hourly", "rates/DGS10@hourly: ok in 5s",
    ]  # fmt: skip


def test_the_quiet_option_silences_the_pull_lines(root, tmp_path, monkeypatch, capsys):  # noqa: F811
    _status(root, "pair", "prelive", "daily")
    monkeypatch.setenv(QUIET_ENV, "1")
    tick.run(load(root), Store(tmp_path / "data"), T0, Fetchers())
    assert _lines(capsys) == []


class Counted:
    """A stand-in for labinacan's Progress that records its total and each step."""

    made = []

    def __init__(self, what, total):
        self.what, self.total, self.done = what, total, 0
        Counted.made.append(self)

    def step(self, n=1):
        self.done += n


def test_the_spin_off_reader_counts_its_indexes_and_its_filers(monkeypatch):
    Counted.made = []
    monkeypatch.setattr(spinoffs, "Progress", Counted)
    spinoffs.index_filers(FakeSec(), date(2024, 11, 1), date(2024, 12, 31))
    spinoffs.bars(FakeSec(), date(2024, 11, 1), date(2025, 1, 31))
    assert [(c.what, c.total, c.done) for c in Counted.made] == [
        ("EDGAR quarterly indexes read", 1, 1),
        ("candidate spin-off filers read", 2, 2),
    ]


def test_a_congress_pull_counts_each_chamber_and_keeps_a_scan_as_paper(tmp_path, monkeypatch):
    import json

    from open_familyoffice.data.filings import congress
    from tests.test_congress import NOW, _house_get, _senate

    Counted.made = []
    monkeypatch.setattr(congress, "Progress", Counted)
    congress.pull(Store(tmp_path), 2025, _house_get(missing=("404",)), _senate(), NOW)
    counts = [(c.what, c.total, c.done) for c in Counted.made]
    assert counts[0] == ("House reports of 2025 read", 4, 4)
    assert ("Senate reports read", 3, 3) in counts
    kept = {p.stem: json.loads(p.read_text())["report"]["paper"]
            for p in (tmp_path / congress.FOLDER / "house").glob("*.json")}  # fmt: skip
    assert True in kept.values() and False in kept.values()  # the scan, and the text report


def test_a_13f_pull_counts_its_files_and_reads_from_100_days_before_the_last_bar(monkeypatch):
    from open_familyoffice.data.filings import holdings

    Counted.made, floors = [], []
    monkeypatch.setattr(holdings, "Progress", Counted)
    monkeypatch.setattr(
        holdings, "catalog", lambda get: [("2023-12-31", "u1"), ("2024-03-31", "u2")]
    )
    monkeypatch.setattr(holdings, "_download", lambda get, url: url)
    monkeypatch.setattr(holdings, "parse_zip", lambda raw, cusip: [])
    monkeypatch.setattr(holdings, "bars_from_events", lambda ev, floor: floors.append(floor) or [])
    holdings.fetch("037833100", "quarterly", "2024-01-15T00:00:00+00:00", lambda u: b"")
    assert [(c.what, c.total, c.done) for c in Counted.made] == [
        ("13F quarterly files read for 037833100", 2, 2)]  # fmt: skip
    assert floors == ["2023-10-07"]  # 100 days before the last bar


def test_wikipedia_s_revisions_say_their_count_every_400(monkeypatch, capsys):
    from open_familyoffice.data.macro import membership

    monkeypatch.delenv(QUIET_ENV, raising=False)
    for n in (399, 400, 401, 800):
        membership._counted("List_of_S&P_100_companies", n)
    assert _lines(capsys) == ["List_of_S&P_100_companies: 400 revisions read",
                              "List_of_S&P_100_companies: 800 revisions read"]  # fmt: skip
    assert membership.EVERY == 400


def test_the_spinco_pull_counts_each_company_it_resolves(tmp_path, monkeypatch):
    from open_familyoffice.data.filings import spincos
    from tests.test_spincos import NOW, _world

    Counted.made = []
    monkeypatch.setattr(spincos, "Progress", Counted)
    store, sec, history = _world(tmp_path)
    outcomes = spincos.pull(store, sec, history, NOW)
    n = sum(outcomes.values())
    counts = [(c.what, c.total, c.done) for c in Counted.made]
    assert counts == [("spin-off companies resolved", n, n)]
