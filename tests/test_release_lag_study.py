"""The companies that file their earnings 8-K after the release (#2696)."""

# Reads data: docs/analyses/release-lag.jsonl, docs/analyses/release-lag.md, units

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import release_lag_study as script  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings import earnings  # noqa: E402
from open_familyoffice.store.store import KNOWN, Bar, Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

NOW = datetime(2026, 12, 1, tzinfo=UTC)
# Thursday 2026-10-15 moves 10% and Friday moves 1%, against a market that doesn't move.
STOCK = {"2026-10-14": 100.0, "2026-10-15": 110.0, "2026-10-16": 111.1}
MARKET = dict.fromkeys(STOCK, 50.0)


def _close(day: str) -> float:
    return datetime.fromisoformat(f"{day}T16:00:00").replace(tzinfo=earnings.NEW_YORK).timestamp()


def _filed(time: str) -> Bar:
    close = earnings.first_close(datetime.fromisoformat(time))
    return Bar(time, {earnings.RELEASE_ITEM: 1.0, earnings.RELEASE_CLOSE: close})


AFTER = _filed("2026-10-15T20:18:01+00:00")  # 16:18 in New York


def _release(filed: float, reacting: float, reported: float | None) -> script.Release:
    return script.Release("t", filed, reacting, 100.0, reported)


def test_closes_leaves_out_a_bar_with_no_adjusted_close():
    bars = [Bar("2026-10-14T04:00:00+00:00", {"Adj Close": 5.0}),
            Bar("2026-10-15T04:00:00+00:00", {"Close": 6.0})]  # fmt: skip
    assert script.closes(bars) == {"2026-10-14": 5.0}


def test_hedged_needs_both_closes_on_both_days():
    assert script.hedged(STOCK, MARKET, "2026-10-15") == pytest.approx(0.1)
    assert script.hedged(STOCK, MARKET, "2026-10-14") is None  # no session before it
    assert script.hedged(STOCK, MARKET, "2026-10-17") is None  # after the last session
    assert script.hedged({"2026-10-14": 1.0, "2026-10-16": 1.0}, MARKET, "2026-10-15") is None
    assert script.hedged(STOCK, {"2026-10-15": 50.0}, "2026-10-15") is None


def test_a_release_after_the_close_has_both_moves_and_the_reported_close():
    reported = [_close("2026-07-16"), _close("2026-10-15")]
    [found] = script.late_releases([AFTER], STOCK, MARKET, reported)
    assert (found.filed, found.reacting) == (pytest.approx(0.1), pytest.approx(0.01))
    assert (found.close, found.reported) == (_close("2026-10-16"), _close("2026-10-15"))
    assert found.moved and found.early


def test_a_quarter_too_far_from_the_release_is_not_its_own():
    [far] = script.late_releases([AFTER], STOCK, MARKET, [_close("2026-07-16")])
    [none] = script.late_releases([AFTER], STOCK, MARKET, [])
    assert far.reported is None and none.reported is None
    assert not far.early


def test_only_a_weekday_release_after_the_close_with_prices_counts():
    others = [
        _filed("2026-10-15T19:59:59+00:00"),  # 15:59:59 in New York
        _filed("2026-10-17T21:00:00+00:00"),  # a Saturday
        _filed("2026-10-16T21:00:00+00:00"),  # Friday: no price on Monday
        _filed("2026-10-13T21:00:00+00:00"),  # no price on the filing day
        Bar("2026-10-15T21:00:00+00:00", {"8-K 5.01": 1.0}),  # not a release
    ]
    assert script.late_releases(others, STOCK, MARKET, []) == []


def test_a_late_filer_needs_both_sources_and_enough_releases():
    both, price = _release(0.1, 0.01, 50.0), _release(0.1, 0.01, 100.0)
    alpha, neither = _release(0.01, 0.1, 50.0), _release(0.01, 0.1, None)
    assert script.is_late_filer([both, both, neither, neither])  # half is enough
    assert not script.is_late_filer([both, neither, neither, neither])
    assert not script.is_late_filer([both] * 3)
    assert not script.is_late_filer([price] * 4)
    assert not script.is_late_filer([alpha] * 4)


def test_first_vintages_keeps_what_was_filed_first():
    lines = [{"time": "2026-06-30", "values": {"value": 2.0, KNOWN: 9.0}},
             {"time": "2026-06-30", "values": {"value": 1.0, KNOWN: 5.0}},
             {"time": "2026-03-31", "values": {"value": 3.0, KNOWN: 1.0}}]  # fmt: skip
    assert [(b.time, b.values["value"]) for b in script.first_vintages(lines)] == [
        ("2026-03-31", 3.0),
        ("2026-06-30", 1.0),
    ]


def _eps(known: float) -> list[Bar]:
    return [Bar("2025-09-30T00:00:00+00:00", {"value": 1.0, KNOWN: _close("2025-11-06")}),
            Bar("2026-09-30T00:00:00+00:00", {"value": 1.5, KNOWN: known})]  # fmt: skip


def test_the_earlier_close_changes_a_bar_only_when_its_eps_was_known():
    releases = script.late_releases([AFTER], STOCK, MARKET, [_close("2026-10-15")])
    assert script.changed([AFTER], _eps(_close("2026-10-14")), releases) == (1, 1)
    # The 10-Q comes three weeks later, so both clocks stamp the surprise at its filing.
    assert script.changed([AFTER], _eps(_close("2026-11-06")), releases) == (0, 1)


def test_with_closes_moves_only_the_releases_it_is_given():
    other = {"time": "2026-10-15T20:18:01+00:00", "values": {"8-K 5.01": 1.0}}
    line = {"time": AFTER.time, "values": dict(AFTER.values), "seen_at": "x"}
    [moved, same] = script.with_closes([line, other], {AFTER.time: 7.0})
    assert moved["values"][earnings.RELEASE_CLOSE] == 7.0 and moved["seen_at"] == "x"
    assert same == other
    assert line["values"] == AFTER.values
    assert script.with_closes([line], {}) == [line]


def test_the_command_writes_a_line_for_each_company_with_a_late_release(
    tmp_path, monkeypatch, capsys
):
    registry = units.load(ROOT / "registry")
    store, reports = Store(tmp_path / "store"), Store(tmp_path / "reports")

    def prices(days: dict[str, float]) -> list[Bar]:
        return [Bar(f"{d}T04:00:00+00:00", {"Adj Close": v}) for d, v in days.items()]

    store.record(script.MARKET, prices(MARKET), NOW)
    [edgar] = script.series(registry.tickers["SCHW"], "sec-edgar")
    store.record(Source("yahoo-finance", "SCHW"), prices(STOCK), NOW)
    store.record(edgar, [AFTER], NOW)
    store.record(
        Source("sec-xbrl", f"{edgar.symbol}.eps_diluted_q"), _eps(_close("2026-11-06")), NOW
    )
    reported = datetime.fromtimestamp(_close("2026-10-15"), UTC).isoformat()
    reports.record(Source(script.ALPHA, "SCHW"), [Bar(reported, {"eps": 1.5})], NOW)
    monkeypatch.setattr(script, "OUT", tmp_path / "out.jsonl")

    script.main(["--store", str(store.root), "--earnings", str(reports.root)])

    [line] = [json.loads(x) for x in (tmp_path / "out.jsonl").read_text().splitlines()]
    assert line == {
        "ticker": "SCHW",
        "releases": 1,
        "moved more on the filing day": 1,
        "earlier in alpha-vantage-earnings": 1,
        "no quarter in alpha-vantage-earnings": 0,
        "median move, filing day": 0.1,
        "median move, reacting day": 0.01,
        "late filer": False,
        "surprise bars changed": 0,
        "surprise bars": 1,
    }
    assert "companies: 1\nlate filers: []" in capsys.readouterr().out


def test_the_dataset_and_the_page_name_the_late_filers():
    rows = [json.loads(x) for x in script.OUT.read_text().splitlines()]
    late = [r["ticker"] for r in rows if r["late filer"]]
    page = script.OUT.with_suffix(".md").read_text()
    text = units.load(ROOT / "registry").datasets["sec-edgar"].description
    assert late == ["BRK-B", "FCX", "SCHW"]
    assert all(f"`{t}`" in text and f"| `{t}` |" in page for t in late)
