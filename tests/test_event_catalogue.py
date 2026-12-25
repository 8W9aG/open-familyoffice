"""The event catalogue: no event is visible before it was public (#3729)."""

# Reads data: units

import json
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import event_catalogue as cat  # noqa: E402
from event_study_measures import Panel  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402


def at(text):
    return datetime.fromisoformat(text).replace(tzinfo=UTC).timestamp()


def weekdays(n, first=date(2020, 1, 1)):
    out = []
    while len(out) < n:
        if first.weekday() < 5:
            out.append(first)
        first += timedelta(days=1)
    return out


def make(n=420, seed=1, stocks=2):
    """Stocks that load on the market and on the first sector fund, with small noise."""
    rng = np.random.default_rng(seed)
    market, one, two = rng.normal(0, 0.01, (3, n))
    funds = [market + one, market + two]
    moves = [1.2 * market + 0.8 * funds[0] + rng.normal(0, 0.002, n) for _ in range(stocks)]
    returns = np.column_stack([*moves, market, *funds])
    close = 100 * np.cumprod(1 + returns, axis=0)
    opens = np.vstack([np.full((1, close.shape[1]), 100.0), close[:-1]]) * (
        1 + rng.normal(0, 0.0005, close.shape)
    )
    high, low = np.maximum(opens, close) * 1.001, np.minimum(opens, close) * 0.999
    volume = np.exp(rng.normal(10, 0.1, close.shape))
    names = (*[f"S{k}" for k in range(stocks)], "SPY", "XLK", "XLF")
    return Panel(names, tuple(weekdays(n)), opens, close, high, low, volume, stocks)


def test_a_filing_gives_an_event_an_item_at_its_acceptance_time_in_its_window():
    rows = [{"accepted": "2020-02-03T21:30:00+00:00", "form": form, "items": items,
             "accession": form} for form, items in
            (("8-K", ["2.02", "9.01"]), ("NT 10-K", []), ("SC 13D", []), ("SCHEDULE 13D/A", []),
             ("424B5", []))]  # fmt: skip
    rows.append({**rows[0], "accepted": "2021-02-03T21:30:00+00:00"})
    found = list(cat.filing_events(rows, "ACME", "7@..2020-12-31"))
    assert [e.type for e in found] == ["8-K 2.02", "late filing", "activist stake",
                                       "activist stake, amended", "share offering"]  # fmt: skip
    assert {e.public for e in found} == {at("2020-02-03T21:30:00")}
    assert not any(e.assumed for e in found)


def test_an_insider_s_day_is_public_when_the_series_says_so_and_once():
    blank = {"buys": 0.0, "sells": 0.0, "buy_value": 0.0, "sell_value": 0.0}
    lines = [
        {"time": "2020-02-03T00:00:00+00:00",
         "values": {**blank, "buys": 5.0, "buy_value": 50.0, "known": at("2020-02-04")}},
        {"time": "2020-02-03T00:00:00+00:00",
         "values": {**blank, "buys": 9.0, "buy_value": 90.0, "known": at("2020-03-04")}},
        {"time": "2020-02-05T00:00:00+00:00",
         "values": {**blank, "sells": 1.0, "sell_value": 7.0, "known": at("2020-02-05T21:00:00")}},
        {"time": "2020-02-06T00:00:00+00:00", "values": {**blank, "known": at("2020-02-07")}},
    ]  # fmt: skip
    found = list(cat.insider_events(lines, "ACME", "sec-insiders/7"))
    assert [(e.type, e.public, e.size, e.assumed) for e in found] == [
        ("insider buys", at("2020-02-04"), 50.0, True),
        ("insider sales", at("2020-02-05T21:00:00"), 7.0, False)]  # fmt: skip


def test_each_shock_is_found_on_its_own_day_and_public_at_the_open_or_the_close():
    panel = make()
    quiet = {(e.type, e.public) for e in cat.shocks(panel) if e.subject == "S0"}
    t = 400
    panel.open[t, 0] = panel.close[t - 1, 0] * 1.05
    panel.volume[t + 1, 0] *= 10
    panel.high[t + 2, 0] = panel.low[t + 2, 0] * 1.5
    panel.close[t + 3 :, 0] *= 0.9
    new = [e for e in cat.shocks(panel)
           if e.subject == "S0" and (e.type, e.public) not in quiet]  # fmt: skip
    days = panel.days
    opened, closed = cat.OPEN, cat.CLOSE
    got = {(e.type, e.public) for e in new}
    assert {("gap up", cat.moment(days[t], opened)),
            ("volume spike", cat.moment(days[t + 1], closed)),
            ("volatility jump", cat.moment(days[t + 2], closed)),
            ("sector break down", cat.moment(days[t + 3], closed))} <= got  # fmt: skip
    assert all(abs(e.size) > cat.SIGMAS for e in new)
    assert not any(e.subject in ("SPY", "XLK") for e in cat.shocks(panel))


def test_a_shock_doesn_t_depend_on_any_later_session():
    panel, cut = make(), 390
    panel.open[380, 0] = panel.close[379, 0] * 1.05
    panel.volume[381, 1] *= 20
    short = Panel(panel.names, panel.days[:cut], *(a[:cut] for a in (
        panel.open, panel.close, panel.high, panel.low, panel.volume)), panel.market)  # fmt: skip
    end = cat.moment(panel.days[cut - 1], cat.CLOSE)
    early = {(e.type, e.subject, e.public, e.size) for e in cat.shocks(panel) if e.public <= end}
    assert early == {(e.type, e.subject, e.public, e.size) for e in cat.shocks(short)}
    assert ("gap up", "S0") in {e[:2] for e in early}


def test_a_macro_event_is_public_when_it_happens_not_when_its_date_was_known():
    kind = cat.Calendar("x.y", flags=("scheduled",))
    lines = [
        {"time": "2020-01-29T19:00:00+00:00", "values": {"scheduled": 1.0, "known": 5.0}},
        {"time": "2020-03-03T05:00:00+00:00", "values": {"scheduled": 0.0, "known": 5.0}},
        {"time": "2020-04-29T18:00:00+00:00",
         "values": {"scheduled": 1.0, "known": at("2020-04-30")}},
        {"time": "2030-01-29T19:00:00+00:00", "values": {"scheduled": 1.0, "known": 5.0}},
    ]  # fmt: skip
    found = list(cat.macro_events("X", kind, lines, at("2021-01-01")))
    assert [e.public for e in found] == [at("2020-01-29T19:00:00"), at("2020-04-30")]


def test_a_member_is_one_only_from_when_the_index_knew_it():
    lines = [{"values": {"known": 10.0, "member": 1.0}}, {"values": {"known": 20.0, "member": 0.0}}]
    assert [cat.members(lines, t) for t in (9, 10, 19, 20)] == [False, True, True, False]


def test_events_of_one_type_and_company_are_spaced_by_their_entries():
    days = [float(d) for d in range(0, 100, 10)]

    def event(name, subject, public):
        return cat.Event(name, subject, public, public, "", False)

    events = [event("a", "X", 5), event("a", "X", 25), event("a", "X", 35), event("b", "X", 25),
              event("a", "Y", 25)]  # fmt: skip
    kept = cat.spaced(events, days, 3)
    assert [(e.type, e.subject, e.public) for e in kept] == [
        ("a", "X", 5), ("a", "Y", 25), ("b", "X", 25), ("a", "X", 35)]  # fmt: skip


def _record(store, source, rows, horizon="daily"):
    path = store.root / store.file(source, horizon)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps({"time": t, "values": v, "seen_at": "2026-01-01T00:00:00Z"})
                            + "\n" for t, v in rows))  # fmt: skip


def test_the_reader_takes_the_first_store_that_has_the_series(tmp_path):
    first, second = Store(tmp_path / "a"), Store(tmp_path / "b")
    source = Source("fred", "X")
    _record(second, source, [("2020-01-01T00:00:00+00:00", {"value": 2.0})])
    reader = cat.Reader([first, second])
    assert reader.lines(source)[0]["values"] == {"value": 2.0}
    _record(first, source, [("2020-01-01T00:00:00+00:00", {"value": 1.0})])
    assert reader.lines(source)[0]["values"] == {"value": 1.0}
    with pytest.raises(FileNotFoundError, match=r"no store has fred/Y \(daily\)"):
        reader.lines(Source("fred", "Y"))


def _registry(tmp_path):
    """A store with one company and every macro series, and a registry of that company."""
    full = units.load()
    store = Store(tmp_path)
    days = weekdays(5, date(2020, 2, 3))
    price = {"Open": 10.0, "High": 11.0, "Low": 9.0, "Close": 10.0, "Adj Close": 5.0,
             "Volume": 3.0}  # fmt: skip
    rows = [(f"{d}T14:30:00+00:00", price) for d in days]
    for name in ("AAPL", cat.MARKET, *cat.SECTORS):
        _record(store, Source("yahoo-finance", name), rows)
    joined = {"known": at("2020-02-04"), "member": 1.0}
    _record(store, Source("index-history", "sp100.AAPL"), [("2020-02-04T00:00:00+00:00", joined)])
    blank = {"buys": 1.0, "sells": 0.0, "buy_value": 2.0, "sell_value": 0.0}
    _record(store, Source("sec-insiders", "320193"),
            [("2020-02-04T00:00:00+00:00", {**blank, "known": at("2020-02-05")})])  # fmt: skip
    for kind in cat.MACRO.values():
        flags = dict.fromkeys(kind.flags, 1.0)
        _record(store, Source(cat.MACRO_DATASET, kind.symbol),
                [("2020-02-05T13:30:00+00:00", {**flags, "known": 5.0})], kind.horizon)  # fmt: skip
    filings = tmp_path / cat.FOLDER
    filings.mkdir(parents=True)
    (filings / "320193.jsonl").write_text("".join(json.dumps(
        {"accepted": f"2020-02-0{d}T21:30:00+00:00", "form": "8-K", "items": ["5.02"],
         "accession": str(d)}) + "\n" for d in (3, 6)))  # fmt: skip
    registry = units.Registry(**{**vars(full), "tickers": {
        t: full.tickers[t] for t in ("AAPL", "GOOG", "SPY", "DTB3")}})  # fmt: skip
    return registry, store


def test_the_catalogue_joins_the_members_events_and_the_macro_events(tmp_path, monkeypatch, capsys):
    registry, _ = _registry(tmp_path)
    assert cat.tickers(registry) == ["AAPL"]  # not GOOG, and no fund or series
    monkeypatch.setattr(cat.units, "load", lambda: registry)
    cat.main(["--store", str(tmp_path / "none"), "--staging", str(tmp_path)])
    rows = [json.loads(x) for x in (tmp_path / cat.OUT).read_text().splitlines()]
    company = [(r["type"], r["public"]) for r in rows if r["subject"] == "AAPL"]
    assert company == [("insider buys", "2020-02-05T00:00:00+00:00"),
                       ("8-K 5.02", "2020-02-06T21:30:00+00:00")]  # fmt: skip
    assert {r["type"] for r in rows} - {t for t, _ in company} == set(cat.MACRO)
    assert all(r["public"] >= r["happened"] for r in rows)
    assert "1  8-K 5.02" in capsys.readouterr().out


def test_the_panel_stops_at_its_last_day_and_reads_only_price_series(tmp_path):
    registry, store = _registry(tmp_path)
    reader = cat.Reader([store])
    panel = cat.panel(registry, reader, ["AAPL"], "2020-02-05")
    assert [d.isoformat() for d in panel.days] == ["2020-02-03", "2020-02-04", "2020-02-05"]
    assert panel.names[panel.market] == "SPY"
    assert panel.open[0, 0] == 5.0  # on the adjusted close's basis
    with pytest.raises(ValueError, match="fred/DTB3 isn't a daily price series"):
        cat.panel(registry, reader, ["DTB3"], "2020-02-05")
