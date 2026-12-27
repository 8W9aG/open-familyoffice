"""The study that buys every Masterworks painting at its offering (#1710)."""

import importlib.util
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from open_familyoffice.art import replay
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "masterworks_study.py"
spec = importlib.util.spec_from_file_location("masterworks_study", SCRIPT)
ms = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ms)

START = datetime(2020, 1, 1, tzinfo=UTC)
YEAR = timedelta(days=ms.YEAR)
END = START + 4 * YEAR
TERMS = {"offer_price": 20.0, "raised": 1e6}


def _registry(**symbols):
    units = {name: SimpleNamespace(market="art", sources=[Source("mw", s) for s in found])
             for name, found in symbols.items()}  # fmt: skip
    return SimpleNamespace(tickers={**units, "SPY": SimpleNamespace(market="equities", sources=[])})


def _store(tmp_path, **bars):
    store = Store(tmp_path)
    for symbol, rows in bars.items():
        store.record(Source("mw", symbol.strip("_")),
                     [Bar(when.isoformat(), values) for when, values in rows], END)  # fmt: skip
    store.record(Source("fred", "DTB3"), [Bar((START - YEAR).isoformat(), {"value": 0.0})], START)
    return store


def _two(tmp_path):
    """One painting sold for twice its price after a year, and one unsold and stated at 24."""
    store = _store(tmp_path, _1=[(START, TERMS)], _2=[
        (START + YEAR / 2, {"nav": 32.0}),
        (START + YEAR, {"distribution": 40.0, "net_return": 0.9})],
                   _3=[(START, TERMS), (START + YEAR, {"nav": 24.0})],
                   _4=[(START, {"nav": 20.0})],
                   _5=[(END + YEAR, TERMS)])  # fmt: skip
    return _registry(A=["1", "2"], B=["3"], C=["4"], D=["5"]), store


def test_the_paintings_join_their_issuers_and_know_nothing_later(tmp_path):
    registry, store = _two(tmp_path)
    found = ms.paintings(registry, store, END)
    assert [p.id for p in found] == ["A", "B"]  # C states no terms, and D is offered later
    assert found[0].paid == 40.0 and found[1].paid is None
    early = ms.paintings(registry, store, START + timedelta(days=9))
    assert early[0].paid is None and early[1].values == ()
    assert [p.id for p in ms.paintings(registry, store, START)] == ["A", "B"]


def test_the_pooled_rate_is_the_internal_rate_of_return():
    assert ms.pooled([(2.0, 1.21)]) == pytest.approx(0.1)
    assert ms.pooled([(1.0, 0.9), (1.0, 0.7)]) == pytest.approx(-0.2)
    # 1.5 / (1 + r) + 0.5 / (1 + r)^2 = 2 at r = 0: half the money comes back late.
    assert ms.pooled([(1.0, 1.5), (2.0, 0.5)]) == pytest.approx(0.0, abs=1e-9)


def test_the_study_has_a_line_for_each_mark_the_sales_and_each_painting(tmp_path):
    lines = ms.study(*_two(tmp_path), END)
    by = {(line["kind"], line.get("mark") or line.get("id")): line for line in lines}
    assert list(by) == [("replay", "cost"), ("replay", "stated"), ("replay", "haircut"),
                        ("bills", None), ("sold", None), ("unsold", None),
                        ("paintings", None)]  # fmt: skip
    assert by["sold", None] == {
        "kind": "sold", "count": 1, "of": 2, "pooled": pytest.approx(1.0), "mean_multiple": 2.0,
        "mean_years": pytest.approx(1.0), "bills_multiple": 1.0, "with_value": 1,
        "above_value": 1, "paid_over_value": 1.25}  # fmt: skip
    assert by["unsold", None] == {
        "kind": "unsold", "count": 1, "with_value": 1, "below_price": 0, "median_multiple": 1.2,
        "lowest": 1.2, "highest": 1.2}  # fmt: skip
    assert by["bills", None] == {"kind": "bills", "pooled": pytest.approx(0, abs=1e-9),
                                 "mean_multiple": 1.0}  # fmt: skip
    for mark, worth in (("cost", 1.0), ("stated", 1.2), ("haircut", 0.96)):
        line = by["replay", mark]
        assert line["mean_multiple"] == pytest.approx((2 + worth) / 2)
        assert line["pooled"] == pytest.approx(ms.pooled([(1.0, 2.0), (4.0, worth)]))
        assert (line["bought"], line["missed"], line["sold"]) == (2, 0, 1)
        assert line["as_of"] == END.isoformat() and isinstance(line["metrics"]["sharpe"], float)
        assert isinstance(line["verdict"], str)
    assert by["paintings", None]["offered"] == 2020
    first, second = by["paintings", None]["paintings"]
    assert first == {
        "id": "A", "offered": START.isoformat(), "raised": 1e6, "cost": None,
        "sold": (START + YEAR).isoformat(), "years": 1.0, "multiple": 2.0, "last_nav": 1.6,
        "stated_return": 0.9}  # fmt: skip
    assert (second["id"], second["years"], second["sold"]) == ("B", 4.0, None)
    assert second["multiple"] == second["last_nav"] == 1.2


def test_a_dollar_in_bills_grows_at_the_rate_known_each_day():
    bills = [{"time": "2019-12-01T00:00:00+00:00", "values": {"value": 3.6},
              "seen_at": "2019-12-02T00:00:00+00:00"}]  # fmt: skip
    level = ms.bill_levels(bills, START + timedelta(hours=9), START + timedelta(days=2, hours=1))
    assert list(level) == [(START + timedelta(days=n)).date() for n in range(3)]
    assert list(level.values()) == pytest.approx([1.0, 1.0001, 1.0001**2], abs=1e-12)


def test_the_stake_leaves_cash_for_every_offering(tmp_path, monkeypatch):
    registry, store = _two(tmp_path)
    seen = []
    real = replay.replay

    def spy(rows, choose, *args, **kwargs):
        seen.append(choose(END, rows[0]))
        return real(rows, choose, *args, **kwargs)

    monkeypatch.setattr(replay, "replay", spy)
    ms.study(registry, store, END)
    assert seen == [ms.STAKE] * 3


def test_the_command_writes_the_lines_and_prints_the_totals(tmp_path, monkeypatch, capsys):
    registry, _ = _two(tmp_path / "store")
    monkeypatch.setattr(ms.units, "load", lambda: registry)
    out = tmp_path / "out.jsonl"
    args = ["--store", str(tmp_path / "store"), "--out", str(out)]
    ms.main([*args, "--as-of", END.isoformat()])
    lines = [json.loads(line) for line in out.read_text().splitlines()]
    assert len(lines) == 7 and lines[0]["as_of"] == END.isoformat()
    printed = capsys.readouterr().out
    assert '"kind": "sold"' in printed and '"paintings"' not in printed
    ms.main(args)  # without a time, the end is now
    now = json.loads(out.read_text().splitlines()[0])["as_of"]
    assert datetime.fromisoformat(now) > END
