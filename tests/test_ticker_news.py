"""Tests for the numbers of a report's quarter's news (#2435)."""

import fcntl
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import quote

import pytest

from open_familyoffice.data.macro import gdelt
from open_familyoffice.data.macro.emotions import EMOTIONS
from open_familyoffice.research import news
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.store.store import KNOWN, Bar, Store, series_key
from open_familyoffice.units import Dataset, Registry, Source, Ticker

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ticker_news as cli  # noqa: E402

AT = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def _day(when: str, mentions: float, words: float = 100.0, **scores: float) -> Bar:
    """A daily bar of :func:`emotions.daily`, with every emotion at ``scores`` or 1.0."""
    values = {"mentions": mentions, "words": words, KNOWN: 0.0}
    if words:
        values |= {e: scores.get(e, 1.0) for e in EMOTIONS}
    return Bar(f"{when}T00:00:00+00:00", values)


def test_quarter_names_the_utc_calendar_quarter():
    assert [news.quarter(date(2026, m, 1)) for m in (1, 3, 4, 6, 7, 9, 10, 12)] == [
        "2026Q1", "2026Q1", "2026Q2", "2026Q2", "2026Q3", "2026Q3", "2026Q4", "2026Q4"]  # fmt: skip


def test_windows_weight_each_day_by_its_words_and_share_all_articles():
    days = [_day("2026-09-30", 2, 100.0, anger=1.0),
            _day("2026-10-01", 3, 100.0, anger=2.0),
            _day("2026-10-02", 1, 300.0, anger=6.0),
            _day("2026-10-03", 4, 0.0)]  # fmt: skip
    articles = {date(2026, 9, 30): 1_000.0, date(2026, 10, 1): 2_000.0, date(2026, 10, 2): 2_000.0}
    q3, q4 = news.windows(days, articles)
    assert q3 == news.Window("2026Q3", 1, 2.0, 20.0, dict.fromkeys(EMOTIONS, 1.0))
    assert (q4.quarter, q4.days, q4.mentions) == ("2026Q4", 3, 8.0)
    assert q4.share == pytest.approx(10_000 * 8 / 4_000)
    assert q4.scores["anger"] == pytest.approx((2.0 * 100 + 6.0 * 300) / 400)
    assert q4.scores["joy"] == pytest.approx(1.0)


def test_windows_with_no_words_and_no_articles():
    (only,) = news.windows([_day("2026-10-03", 4, 0.0)], {})
    assert only == news.Window("2026Q4", 1, 4.0, None, {})


def test_busiest_takes_the_last_quarter_most_first_earlier_day_on_a_tie():
    days = [_day("2026-09-30", 99), _day("2026-10-01", 3), _day("2026-10-02", 5),
            _day("2026-10-03", 3), _day("2026-10-04", 1)]  # fmt: skip
    assert [b.time[:10] for b in news.busiest(days, 3)] == ["2026-10-02", "2026-10-01",
                                                           "2026-10-03"]  # fmt: skip
    assert len(news.busiest(days)) == 4
    assert news.busiest([]) == []


def test_articles_by_day_sums_the_batches_of_each_utc_day():
    bars = [Bar("2026-10-01T23:45:00+00:00", {"articles": 2.0, "words": 9.0}),
            Bar("2026-10-02T00:00:00+00:00", {"articles": 3.0}),
            Bar("2026-10-02T00:15:00+00:00", {"articles": 4.0}),
            Bar("2026-10-02T00:30:00+00:00", {"words": 1.0})]  # fmt: skip
    assert news.articles_by_day(bars) == {date(2026, 10, 1): 2.0, date(2026, 10, 2): 7.0}


def test_reactions_give_each_session_its_return_less_the_benchmark():
    own = {date(2026, 10, 1): 0.03, date(2026, 10, 2): -0.01}
    bench = {date(2026, 10, 1): 0.01}
    found = news.reactions(own, bench, [date(2026, 10, 2), date(2026, 10, 1), date(2026, 10, 3)])
    assert found[0] == news.Reaction(date(2026, 10, 2), -0.01, None)
    assert found[1].session == date(2026, 10, 1)
    assert found[1].excess == pytest.approx(0.02)
    assert found[2] == news.Reaction(date(2026, 10, 3), None, None)


def test_markdown_gives_the_whole_block():
    found = [news.Window("2026Q3", 1, 2.0, None, {}),
             news.Window("2026Q4", 3, 1234.0, 12.345, dict.fromkeys(EMOTIONS, 1.5))]  # fmt: skip
    top = [_day("2026-10-02", 1000), _day("2026-10-01", 3)]
    moves = [news.Reaction(date(2026, 10, 2), 0.0125, -0.005),
             news.Reaction(date(2026, 10, 3), None, None)]  # fmt: skip
    out = news.markdown("AAA", found, top, moves, "SPY", date(2026, 10, 4))
    names = " | ".join(EMOTIONS)
    assert out == "\n".join([
        "### News numbers: AAA", "",
        "Mentions in `gdelt`, by UTC quarter, to 2026-10-04. Share: mentions per 10,000 articles"
        " of `_all` on the days with a mention. Emotions: words per 1,000 words.", "",
        f"| Quarter | Days | Mentions | Share | {names} |",
        "|---|---:|---:|---:|" + "---:|" * len(EMOTIONS),
        "| 2026Q3 | 1 | 2 | - | " + " | ".join(["-"] * len(EMOTIONS)) + " |",
        "| 2026Q4 | 3 | 1,234 | 12.3 | " + " | ".join(["1.50"] * len(EMOTIONS)) + " |", "",
        "Busiest days of 2026Q4: 2026-10-02 (1,000), 2026-10-01 (3).", "",
        "| Session | Return | Less SPY |", "|---|---:|---:|",
        "| 2026-10-02 | +1.25% | -0.50% |", "| 2026-10-03 | no bar | no bar |", ""])  # fmt: skip


def test_markdown_with_no_mention_and_no_event():
    out = news.markdown("T", [], [], [], "SPY", None)
    assert out == "### News numbers: T\n\n`gdelt` has no mention of this ticker.\n"


def _registry() -> Registry:
    ds = Dataset("yahoo-finance", "Yahoo", "D", "P", "https://example.com", "free", ("daily",),
                 "free", "raw")  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "X", True, "USD", (Source("yahoo-finance", t),))
               for t in ("AAA", "SPY")}  # fmt: skip
    return Registry({"yahoo-finance": ds}, tickers, {}, {})


def _closes(start: float, step: float) -> list[Bar]:
    days = ("2026-10-01", "2026-10-02", "2026-10-05")
    return [Bar(f"{d}T21:00:00+00:00", {"Close": start + i * step}) for i, d in enumerate(days)]


def _seed(root: Path) -> Store:
    store = Store(root)
    store.record(Source("yahoo-finance", "AAA"), _closes(100.0, 10.0), AT)
    store.record(Source("yahoo-finance", "SPY"), _closes(100.0, 1.0), AT)
    batch = {"mentions": 2.0, "words": 100.0} | dict.fromkeys(gdelt.DIMENSIONS, 1.0)
    store.record(Source(gdelt.DATASET, "AAA"),
                 [Bar("2026-10-02T14:00:00+00:00", batch)], AT, HOURLY)  # fmt: skip
    store.record(Source(gdelt.DATASET, gdelt.ALL),
                 [Bar("2026-10-02T14:00:00+00:00", {"articles": 50.0, "words": 900.0})], AT,
                 HOURLY)  # fmt: skip
    return store


def test_series_lists_the_gdelt_and_price_series():
    reg = _registry()
    assert cli.series(reg.tickers["AAA"], reg.tickers["SPY"]) == [
        (Source("gdelt", "AAA"), HOURLY), (Source("gdelt", "_all"), HOURLY),
        (Source("yahoo-finance", "AAA"), DAILY),
        (Source("yahoo-finance", "SPY"), DAILY)]  # fmt: skip


def test_block_reads_the_store(tmp_path):
    reg = _registry()
    store = _seed(tmp_path)
    out = cli.block(reg.tickers["AAA"], reg.tickers["SPY"], store, store,
                    [date(2026, 10, 2)], AT)  # fmt: skip
    assert "by UTC quarter, to 2026-10-02." in out
    assert "| 2026Q4 | 1 | 2 | 400.0 |" in out
    assert "| 2026-10-02 | +10.00% | +9.00% |" in out
    empty = cli.block(reg.tickers["SPY"], reg.tickers["AAA"], store, store, [], AT)
    assert "`gdelt` has no mention of this ticker." in empty


def test_main_reads_a_store_and_refuses_an_unknown_ticker(tmp_path, monkeypatch, capsys):
    _seed(tmp_path)
    monkeypatch.setattr(cli.units, "load", _registry)
    assert cli.main(["AAA", "--no-pull", "--store", str(tmp_path), "--event", "2026-10-05"],
                    now=AT) == 0  # fmt: skip
    assert "| 2026-10-05 | +9.09% | +8.10% |" in capsys.readouterr().out
    for argv in (["NOPE"], ["AAA", "--benchmark", "NOPE"]):
        with pytest.raises(SystemExit, match="unknown ticker: NOPE"):
            cli.main(argv)


def test_main_pulls_the_prices_and_seeds_from_the_volume(tmp_path, monkeypatch, capsys):
    from open_familyoffice.store import volume_seed

    _seed(tmp_path / "shared")
    monkeypatch.setattr(cli.units, "load", _registry)
    monkeypatch.setattr(cli, "CACHE", tmp_path)
    monkeypatch.setattr(cli, "FETCHERS", {"yahoo-finance": lambda symbol, since, until: _closes(
        100.0, 10.0 if symbol == "AAA" else 1.0)})  # fmt: skip

    def seed(shared, needed):
        """Check that this process holds the lock of each series, also the ones it won't pull."""
        assert len(needed) == 4
        for source, horizon in needed:
            name = quote(series_key(source, horizon), safe="")
            with (shared.root / "locks" / f"{name}.lock").open("a") as f, pytest.raises(OSError):
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return {"n": len(needed)}

    monkeypatch.setattr(volume_seed, "from_env", lambda: object())
    monkeypatch.setattr(volume_seed, "seed_apart", seed)
    monkeypatch.setattr(volume_seed, "report", lambda statuses: f"seeded {statuses['n']}")
    assert cli.main(["AAA", "--event", "2026-10-02"], now=AT) == 0
    got = capsys.readouterr()
    assert got.err.startswith("seeded 4\n")
    assert "| 2026-10-02 | +10.00% | +9.00% |" in got.out
    assert "| 2026Q4 | 1 | 2 | 400.0 |" in got.out
    assert (tmp_path / "news").is_dir()
    monkeypatch.setattr(volume_seed, "from_env", lambda: None)
    assert cli.main(["AAA"], now=AT) == 0
    assert "seeded" not in capsys.readouterr().err


def test_main_reads_its_time_after_the_pull(tmp_path, monkeypatch, capsys):
    from open_familyoffice.store import volume_seed

    _seed(tmp_path / "shared")
    monkeypatch.setattr(cli.units, "load", _registry)
    monkeypatch.setattr(cli, "CACHE", tmp_path)
    monkeypatch.setattr(cli, "FETCHERS", {"yahoo-finance": lambda *_: _closes(100.0, 1.0)})
    monkeypatch.setattr(volume_seed, "from_env", lambda: None)
    monkeypatch.setattr(cli, "block", lambda *args: f"{args[-1].isoformat()}\n")
    start = datetime.now(UTC)
    assert cli.main(["AAA"]) == 0  # no pinned time (#4390)
    at = datetime.fromisoformat(capsys.readouterr().out.strip())
    pulls = Store(tmp_path / "shared").pulls()
    assert pulls and all(start <= datetime.fromisoformat(p["at"]) <= at for p in pulls)
