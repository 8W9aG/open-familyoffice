"""Tests for the pull and the study of Kalshi's Rotten Tomatoes markets (#4996)."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import kalshi_rotten_tomatoes_pull as pull  # noqa: E402
import kalshi_rotten_tomatoes_study as study  # noqa: E402

RULES = "If F has a Tomatometer score of above 60 on Jun 15, 2026 at 10:00 AM ET, then it is Yes."


def _record(ticker: str = "KXRT-F-60", **changes: Any) -> dict[str, Any]:
    return {"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0], "title": "F score?",
            "open_time": "2026-05-01T14:00:00Z", "close_time": "2026-06-15T14:00:00Z",
            "rules_primary": RULES, "result": "no", "settlement_value_dollars": "0.0000",
            "floor_strike": 60, "strike_type": "greater",
            "volume_fp": "10.00"} | changes  # fmt: skip


def _trade(when: str, price: str, yes: bool, size: str = "10.00", **more: Any) -> dict[str, Any]:
    return {"trade_id": f"{when}{price}", "created_time": when, "yes_price_dollars": price,
            "count_fp": size, "taker_outcome_side": "yes" if yes else "no"} | more  # fmt: skip


def _row(film: str = "a", days: int = 7, price: float = 0.65, paid: float = 0.0,
         fill: float | None = 0.6, **more: Any) -> study.Row:  # fmt: skip
    return study.Row(**{"film": film, "fresh": True, "series": True, "days": days, "price": price,
                        "paid": paid, "fill": fill, "size": 50.0} | more)  # fmt: skip


class _Kalshi:
    """A fake of Kalshi's API: two series, each with one settled market, and one open market."""

    def __init__(self) -> None:
        self.asked: list[str] = []

    def __call__(self, url: str) -> Any:
        self.asked.append(url)
        if "/series?" in url:
            sources = [{"name": "Rotten Tomatoes"}]
            return {"series": [{"ticker": "KXRT", "settlement_sources": sources},
                               {"ticker": "KXRTF1", "title": "F1 Rotten Tomatoes score"},
                               {"ticker": "KXOSCARS", "title": "Best picture"}]}  # fmt: skip
        if url.endswith("/historical/cutoff"):
            return {"trades_created_ts": "2026-06-01T00:00:00Z"}
        if "trades" in url:
            return {
                "trades": [
                    _trade("2026-05-03T00:00:00Z", "0.6000", False),
                    _trade("2026-05-02T00:00:00Z", "0.7000", True),
                    _trade("2026-05-04T00:00:00Z", "0.9", True, is_block_trade=True),
                ]
            }
        if "/historical/" in url:
            return {"markets": []}
        done = {"settlement_ts": "2026-06-15T15:00:00Z"}
        if "KXRTF1" in url:
            return {"markets": [_record("KXRTF1-60", close_time="2026-05-20T14:00:00Z") | done]}
        return {"markets": [_record() | done, _record("KXRT-G-50", settlement_value_dollars=None)]}


def test_the_pull_keeps_settled_markets_and_their_book_trades(tmp_path):
    read = _Kalshi()
    assert pull.pull(tmp_path, read) == (2, 2)
    kept = json.loads((tmp_path / "series/KXRT.json").read_text())
    assert [m["ticker"] for m in kept] == ["KXRT-F-60"]
    assert "settlement_ts" not in kept[0]
    assert json.loads((tmp_path / "trades/KXRT-F-60.json").read_text()) == [
        ["2026-05-02T00:00:00Z", 0.7, 10.0, True],
        ["2026-05-03T00:00:00Z", 0.6, 10.0, False],
    ]
    assert not any("KXOSCARS" in url for url in read.asked)


def test_the_live_tier_is_asked_only_for_a_market_closed_after_the_cutoff(tmp_path):
    read = _Kalshi()
    pull.pull(tmp_path, read)
    live = [url for url in read.asked if url.startswith(pull.LIVE_TRADES)]
    assert len(live) == 1
    assert "KXRT-F-60" in live[0]


def test_a_second_pull_reads_no_market_again(tmp_path):
    pull.pull(tmp_path, _Kalshi())
    again = _Kalshi()
    assert pull.pull(tmp_path, again) == (2, 2)
    assert not any("markets" in url or "trades?" in url for url in again.asked)


def test_the_pull_command_prints_its_counts(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(pull, "pull", lambda cache: (3, 2) if cache == tmp_path else None)
    pull.main(["--cache", str(tmp_path)])
    assert capsys.readouterr().out == "3 settled markets in 2 events\n"


@pytest.mark.parametrize(("text", "hour"), [
    ("on Jun 15, 2026 at 10:00 AM ET", 14), ("on June 15, 2026 at 11:30AM ET", 15),
    ("on Jun, 15, 2026 at 1:00 PM ET", 17), ("on Jun 15, 2026, then", 14)])  # fmt: skip
def test_the_score_time_comes_from_the_rules(text, hour):
    found = study.score_time(_record(rules_primary=f"above 60 {text}", close_time="bad"))
    assert found.astimezone(UTC).date().isoformat() == "2026-06-15"
    assert found.astimezone(UTC).hour == hour


def test_rules_with_no_date_use_the_close():
    record = _record(rules_primary="above 60 on the Monday after wide release at 10:00 AM ET")
    assert study.score_time(record) == datetime(2026, 6, 15, 14, tzinfo=UTC)


@pytest.mark.parametrize(
    ("rules", "name"),
    [
        ("If Black Phone 2 has a Tomatometer score of above 9", "blackphone2"),
        ("If Deadpool 3 has an 80 or more", "deadpoolwolverine"),
        ("If Deadpool & Wolverine has a score", "deadpoolwolverine"),
        ("The film scores above 9", "KXRT-F"),
    ],
)
def test_a_film_is_the_title_in_the_rules(rules, name):
    assert study.film(_record(rules_primary=rules)) == name


def test_a_snapshot_reads_the_last_price_and_the_next_yes_sale():
    trades = [
        ["2026-06-08T10:00:00Z", 0.50, 5.0, False],
        ["2026-06-08T13:00:00Z", 0.65, 5.0, True],  # the last before 7 days to the score
        ["2026-06-08T15:00:00Z", 0.66, 5.0, True],  # a buyer of yes, so no fill for a seller
        ["2026-06-08T16:00:00Z", 0.62, 20.0, False],  # the fill
        ["2026-06-08T17:00:00Z", 0.61, 40.0, False],  # a worse price, so not in the size
        ["2026-06-08T18:00:00Z", 0.63, 30.0, False],
        ["2026-06-09T15:00:00Z", 0.64, 99.0, False],  # more than a day later
    ]
    assert study.snapshots(_record(), trades, "f", True, False) == [
        study.Row("f", True, False, 7, 0.65, 0.0, 0.62, 50.0)]  # fmt: skip


def test_a_snapshot_needs_an_open_market_and_a_price_of_the_last_day():
    trades = [["2026-06-07T13:00:00Z", 0.65, 5.0, True]]
    assert study.snapshots(_record(), trades, "f", True, True) == []
    trades = [["2026-06-08T13:00:00Z", 0.65, 5.0, True]]
    late = _record(open_time="2026-06-08T14:30:00Z")
    assert study.snapshots(late, trades, "f", True, True) == []
    (row,) = study.snapshots(_record(), trades, "f", True, True)
    assert (row.fill, row.size, row.profit) == (None, 0, None)


def test_the_profit_pays_the_taker_fee():
    row = _row(fill=0.5, paid=0.0)
    assert row.gap == -0.65
    assert row.profit == pytest.approx(0.5 - 0.0175)  # 0.07 x 100 x 0.25 = 1.75 on 100 contracts


@pytest.mark.parametrize(("price", "bucket"), [(0.09, 0), (0.1, 1), (0.29, 2), (0.7, 7), (1, 9)])
def test_a_price_on_an_edge_is_in_the_upper_range(price, bucket):
    assert study.decile(price) == bucket


def test_films_can_weigh_the_same():
    values, films = [1.0, 1.0, 1.0, 0.0], ["a", "a", "a", "b"]
    assert study.estimate(values, films)["mean"] == 75.0
    assert study.estimate(values, films, equal=True)["mean"] == 50.0


def test_an_interval_counts_films_and_not_markets():
    values = [0.4, -0.2, 0.3, 0.1] * 5
    alone = study.estimate(values, [str(k) for k in range(20)])
    four = study.estimate(values, ["a", "b", "c", "d"] * 5)
    assert four["high"] - four["low"] > 1.5 * (alone["high"] - alone["low"])
    assert (four["n"], four["films"]) == (20, 4)


def test_an_estimate_with_too_little_data_has_no_interval():
    assert study.estimate([], []) == {"n": 0, "films": 0}
    assert study.estimate([0.5, 0.5], ["a", "a"]) == {"n": 2, "films": 1, "mean": 50.0}


def test_a_cell_needs_ten_films_and_five_of_each_result():
    mixed = [_row(str(k), paid=float(k < 5)) for k in range(10)]
    assert study.testable(mixed)
    assert not study.testable(mixed[1:])
    assert not study.testable([_row(str(k), paid=float(k < 4)) for k in range(10)])
    assert not study.testable([_row(str(k), paid=float(k < 6)) for k in range(10)])


def test_the_correction_raises_each_p_value():
    def cell(wins: int) -> list[study.Row]:
        return [_row(str(k), paid=float(k >= wins)) for k in range(20)]

    alone = study.corrected([cell(11)])[0]
    with_others = study.corrected([cell(11), cell(9), cell(10), cell(8), cell(12)])[0]
    assert 0.05 < alone < with_others


def test_the_result_has_each_sample_and_each_cell():
    rows = [_row(str(k), paid=float(k < 5), fresh=k % 2 == 0, series=k < 6) for k in range(12)]
    rows += [_row("x", price=0.95), _row("y", price=0.45), _row("z", days=3)]
    lines = study.results(rows)
    main = {(x["sample"], x["equal"]): x["gap"]["n"] for x in lines if x["kind"] == "main"}
    assert main[("fresh", False)] == main[("csv", False)] == 6
    assert main[("all", True)] == 12
    assert main[("kxrt", True)] == main[("one-film series", True)] == 6
    grid = {(x["range"], x["days"]): x for x in lines if x["kind"] == "grid"}
    assert len(grid) == 50
    assert grid[(6, 7)]["corrected"] is not None
    assert grid[(6, 3)]["corrected"] is None
    assert grid[(6, 7)]["size"] == 50
    assert grid[(0, 7)]["size"] == 0


def test_a_surviving_cell_is_measured_in_each_sample():
    rows = [_row(str(k), paid=float(k < 5), fresh=k % 2 == 0, series=k < 30) for k in range(40)]
    found = [x for x in study.results(rows) if x["kind"] == "survivor"]
    assert {(x["range"], x["days"]) for x in found} == {(6, 7)}
    assert {x["sample"]: x["gap"]["n"] for x in found} == {
        "fresh": 20, "all": 40, "kxrt": 30, "csv": 20, "one-film series": 10}  # fmt: skip


def test_a_result_with_no_testable_cell_corrects_nothing():
    assert all(x.get("corrected") is None for x in study.results([_row()]))


def test_the_study_reads_the_cache_and_writes_its_lines(tmp_path, capsys):
    for folder in ("series", "trades"):
        (tmp_path / folder).mkdir()
    records = [_record(), _record("KXRT-A-VS", strike_type=None)]  # one compares two films
    (tmp_path / "series/KXRT.json").write_text(json.dumps(records))
    # The same film in a series of its own is not fresh, though the CSV lacks this event.
    (tmp_path / "series/KXRTF.json").write_text(json.dumps([_record("KXRTF-60")]))
    trades = [["2026-06-08T13:00:00Z", 0.65, 5.0, True]]
    for ticker in ("KXRT-F-60", "KXRTF-60"):
        (tmp_path / f"trades/{ticker}.json").write_text(json.dumps(trades))
    csv, out = tmp_path / "accuracy.csv", tmp_path / "out.jsonl"
    csv.write_text("market_ticker,event_ticker\nKXRT-F-60,KXRT-F\n")
    study.main(["--csv", str(csv), "--cache", str(tmp_path), "--out", str(out)])
    lines = [json.loads(line) for line in out.read_text().splitlines()]
    counts = {x["sample"]: x["gap"]["n"] for x in lines if x["kind"] == "main"}
    assert counts == {"fresh": 0, "all": 2, "kxrt": 1, "csv": 2, "one-film series": 1}
    assert capsys.readouterr().out == out.read_text()
