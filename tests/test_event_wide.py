"""The wide earnings study: its pull, its universe, its size groups and its record (#3733)."""

# Reads data: units

import json
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_catalogue as cat  # noqa: E402
import event_study as study  # noqa: E402
import event_surprise as split  # noqa: E402
import event_wide as wide  # noqa: E402
import event_wide_pull as pull  # noqa: E402
from test_event_catalogue import _record  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402


def row(symbol, name="A Company", gone="null", kind="Stock", exchange="NYSE"):
    return {"symbol": symbol, "name": name, "exchange": exchange, "assetType": kind,
            "ipoDate": "2000-01-01", "delistingDate": gone, "status": "Active"}  # fmt: skip


def test_the_listing_keeps_common_stocks_and_an_active_row_first():
    rows = [row("B"), row("A"), row("A", gone="2020-01-01"), row("OLD", gone="2013-12-31"),
            row("NEW", gone="2014-01-01"), row("F", kind="ETF"), row("X-P-A"), row("BC/PA"),
            row("ABCDW", exchange="NASDAQ"), row("ABCDW", exchange="NYSE"),
            row("ABCDE", exchange="NASDAQ"),
            row("SP", name="Big Acquisition Corp"), row("U", name="Thing - Units (1 Ord)"),
            row("UN", name="United Rentals")]  # fmt: skip
    got = pull.common(rows)
    assert [r["symbol"] for r in got] == ["A", "ABCDE", "ABCDW", "B", "NEW", "UN"]
    assert got[0]["delistingDate"] == "null"


def monthly(*bars):
    head = "timestamp,open,high,low,close,adjusted close,volume,dividend amount\n"
    return head + "".join(f"{d},1,1,1,{c},1,{v},0\n" for d, c, v in bars)


def test_a_year_ranks_by_the_value_traded_in_the_year_before():
    text = monthly(("2015-06-30", 9, 9), ("2014-12-31", 2, 10), ("2014-11-28", 3, 10))
    assert pull.traded(text) == {2014: 50.0}  # no bar in December 2015: it left the market
    assert pull.traded("") == {}
    years = pull.ranked({"A": {2014: 5.0, 2015: 1.0}, "B": {2014: 9.0}, "C": {2014: 1.0}}, top=2)
    assert (years[2015], years[2016], years[2017]) == (["B", "A"], ["A"], [])


def replies(*bodies):
    """A reader that gives each body in turn, and the last one for ever."""
    left = list(bodies)
    return lambda _: left.pop(0) if len(left) > 1 else left[0]


def test_a_refused_request_waits_and_the_message_leaves_out_the_key():
    waits = []
    good = b"timestamp,close\n2020-01-02,1\n"
    got = pull.asked(replies(b'{"Note": "slow SECRET"}', good), "SECRET", waits.append, symbol="A")
    assert (got, waits) == (good.decode(), [60.0])
    with pytest.raises(RuntimeError, match="slow <key>") as error:
        pull.asked(replies(b'{"Information": "slow SECRET"}'), "SECRET", waits.append)
    assert "SECRET" not in str(error.value)
    assert waits == [60.0, 60.0, 60.0, 120.0]


@pytest.mark.parametrize("empty", [b"{}", b'{"Error Message": "no"}', b"timestamp,close\n", b"",
                                   b'{"quarterlyEarnings": []}'])  # fmt: skip
def test_a_series_is_missing_only_when_it_is_empty_each_time(empty):
    waits = []
    assert pull.asked(replies(empty), "k", waits.append) == ""
    assert waits == list(pull.AGAIN)
    whole = b'{"quarterlyEarnings": [{}]}'
    assert pull.asked(replies(empty, empty, whole), "k", waits.append) == whole.decode()


def test_the_query_names_the_series_and_the_key():
    urls = []
    pull.asked(lambda url: urls.append(url) or b"a\nb\n", "k", print, function="F", symbol="A")
    assert urls == [f"{pull.URL}?function=F&symbol=A&apikey=k"]


def test_each_item_is_written_once_and_whole(tmp_path):
    made = []

    def make(item):
        made.append(item)
        if item == "bad":
            raise ValueError(item)
        return item * 2

    pull.each("things", ["a", "b"], tmp_path / "f", make)
    pull.each("things", ["a", "b", "c"], tmp_path / "f", make)
    assert sorted(made) == ["a", "b", "c"]
    assert (tmp_path / "f" / "c.txt").read_text() == "cc"
    with pytest.raises(ValueError, match="bad"):
        pull.each("things", ["bad"], tmp_path / "f", make)
    assert not (tmp_path / "f" / "bad.txt").exists()


DAILY = ("timestamp,open,high,low,close,adjusted_close,volume,dividend_amount,split_coefficient\n"
         "2020-01-03,5,6,4,5,5,20,0.0,2.0\n2020-01-02,10,12,8,10,5,10,0.0,1.0\n"
         "2012-12-31,1,1,1,1,1,1,0.0,1.0\n")  # fmt: skip


def test_daily_bars_start_at_the_first_day_and_are_adjusted_for_splits():
    got = json.loads(pull.daily(DAILY))
    assert list(got) == ["2020-01-02", "2020-01-03"]
    assert (got["2020-01-02"]["Close"], got["2020-01-02"]["Volume"]) == (5.0, 20.0)
    assert json.loads(pull.daily("")) == {}


def page(*rows):
    return {"form": [r[0] for r in rows], "items": [r[1] for r in rows],
            "acceptanceDateTime": [r[2] for r in rows]}  # fmt: skip


def edgar(url):
    if url == pull.CIKS:
        listed = enumerate(("GOOD", "NONE", "INDEX"), 7)
        return json.dumps({str(n): {"cik_str": n, "ticker": t} for n, t in listed}).encode()
    assert "0000000007" in url  # only a company with a consensus
    late = ("8-K", "2.02,9.01", "2020-02-04T21:30:00.000Z")
    recent = page(late, ("8-K", "5.02", "2020-02-05T21:30:00.000Z"),
                  ("8-K/A", "2.02", "2020-02-06T21:30:00.000Z"))  # fmt: skip
    return json.dumps({"filings": {"recent": recent, "files": []}}).encode()


QUARTER = {"reportedDate": "2020-02-04", "reportTime": "post-market", "reportedEPS": "1.0",
           "estimatedEPS": "1.1", "surprise": "-0.1", "surprisePercentage": "-9"}  # fmt: skip


def test_the_pull_reads_each_part_for_the_stocks_that_rank(tmp_path):
    asked = []

    def ask(**query):
        asked.append((query["function"], query.get("symbol", query.get("state"))))
        if query["function"] == "LISTING_STATUS":
            names = ["GOOD", "NONE", "INDEX", "DEAD"] if query["state"] == "active" else ["GONE"]
            lines = [",".join(row(s, gone="2021-01-01" if s == "GONE" else "null").values())
                     for s in names]  # fmt: skip
            return "\n".join([",".join(row("x")), *lines])
        if query["function"] == "TIME_SERIES_MONTHLY_ADJUSTED":
            return "" if query["symbol"] == "DEAD" else monthly(("2014-12-31", 1, 1))
        if query["function"] == "EARNINGS":
            return json.dumps({"quarterlyEarnings": [QUARTER]}) if query["symbol"] == "GOOD" else ""
        return DAILY

    pull.pull(tmp_path, ask, edgar, frozenset({"INDEX"}))
    assert {s for f, s in asked if f == "EARNINGS"} == {"GOOD", "NONE", "GONE"}
    assert json.loads((tmp_path / "ciks.json").read_text()) == {"GOOD": "7", "NONE": "8"}
    filed = json.loads((tmp_path / "filings" / "7.txt").read_text())
    assert [t[:19] for t in filed] == ["2020-02-04T21:30:00"]
    assert [p.name for p in (tmp_path / "filings").iterdir()] == ["7.txt"]
    count = len(asked)
    pull.pull(tmp_path, ask, edgar, frozenset({"INDEX"}))
    assert len(asked) == count  # a second run asks for nothing


def test_the_command_reads_the_keys_and_the_index_s_members(tmp_path, monkeypatch):
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "k")
    seen = []
    monkeypatch.setattr(pull, "pull", lambda *a: seen.append(a))
    pull.main(["--root", str(tmp_path)])
    root, ask, _, leave = seen[0]
    assert root == tmp_path
    assert {"AAPL", "GOOG", "TWX"} <= leave
    assert "SPY" not in leave
    monkeypatch.setattr(pull.urllib.request, "urlopen", lambda *a, **k: _Reply(b"csv"))
    assert pull.plain("https://x") == b"csv"
    assert ask.args[1] == "k"


class _Reply:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self):
        return self.body


def sessions():
    day, out = date(2018, 1, 1), []
    while day < date(2020, 7, 1):
        if day.weekday() < 5:
            out.append(day)
        day += timedelta(days=1)
    return out


@pytest.fixture
def staged(tmp_path):
    """Two stocks with a consensus, a twin class, a delisted one and one of the index's."""
    root, rng, days = tmp_path / "wide", np.random.default_rng(3), sessions()
    for folder in ("daily", "earnings", "filings"):
        (root / folder).mkdir(parents=True)
    listing = [row(s) for s in ("BIG", "BIGB", "SMALL", "IDX")] + [row("GONE", gone="2021-01-01")]
    (root / "listing.json").write_text(json.dumps(listing))
    (root / "ciks.json").write_text(
        json.dumps({"BIG": "1", "BIGB": "1", "SMALL": "2", "GONE": "3"})
    )
    names = ["IDX", "BIG", "BIGB", *[f"N{k}" for k in range(700)], "SMALL", "GONE"]
    (root / "universe.json").write_text(json.dumps({"2019": names[:2], "2020": names}))
    base = rng.normal(0, 0.01, len(days))

    def bars(noise):
        close = 100 * np.cumprod(1 + base + rng.normal(0, noise, len(days)))
        return {d.isoformat(): {"Open": c, "High": c, "Low": c, "Close": c, "Volume": 1.0}
                for d, c in zip(days, close, strict=True)}  # fmt: skip

    store = Store(tmp_path / "store")
    for fund in (cat.MARKET, *cat.SECTORS):
        noise = 0.0 if fund == cat.MARKET else 0.003
        _record(store, cat.Source("yahoo-finance", fund),
                [(f"{d}T05:00:00+00:00", v) for d, v in bars(noise).items()])  # fmt: skip
    stamp = "2020-02-04T21:00:00+00:00"
    line = {"time": stamp, "values": {"eps": 1.0, "surprise": -0.1}}
    old = {"time": "2019-02-05T21:00:00+00:00", "values": {"eps": 1.0, "surprise": 0.2}}
    for name, lines in (
        ("BIG", [old, line]),
        ("BIGB", [line]),
        ("SMALL", [old, line]),
        ("GONE", []),
    ):
        (root / "earnings" / f"{name}.txt").write_text(json.dumps(lines))
        (root / "daily" / f"{name}.txt").write_text(json.dumps(bars(0.01)))
    for cik in "12":
        times = ["2019-02-05T12:00:00+00:00", "2020-02-04T12:00:00+00:00"]
        (root / "filings" / f"{cik}.txt").write_text(json.dumps(times))
    return wide.Staged.read(root, frozenset({"IDX"})), cat.Reader([store]), tmp_path


def test_the_universe_has_one_class_a_company_and_not_the_index_s(staged):
    data, _, _ = staged
    assert data.ranks[2019] == {"BIG": 2}
    assert "BIGB" not in data.ranks[2020]
    assert (data.ranks[2020]["BIG"], data.ranks[2020]["SMALL"]) == (2, 704)  # the first rank stays
    assert data.followed() == ["BIG", "SMALL"]
    rows = {r["type"]: r for r in wide.coverage(data, data.followed())}
    assert (rows["universe 2020"]["events"], rows["universe 2020"]["no consensus"],
            rows["universe 2020"]["later delisted"]) == (703, 701, 1)  # fmt: skip


def test_an_event_counts_only_in_a_year_its_stock_ranked_and_a_miss_has_a_size(staged):
    data, reader, _ = staged
    names = data.followed()
    prices = wide.panel(data, reader, names, "2020-06-30")
    found = wide.events(data, names, study.stamps(prices))
    got = [(e.subject, e.type, datetime.fromtimestamp(e.public, UTC).year) for e in found]
    assert got == [("BIG", "beat", 2019), ("BIG", "miss", 2020),
                   ("BIG", "miss, rank 1 to 333", 2020),
                   ("SMALL", "miss", 2020), ("SMALL", "miss, rank 668 to 1000", 2020)]  # fmt: skip
    assert [wide.group(r) for r in (1, 333, 334, 667, 668, 1000)] == [0, 0, 1, 1, 2, 2]


def test_the_panel_ends_where_the_sample_does(staged):
    data, reader, _ = staged
    prices = wide.panel(data, reader, ["BIG"], "2019-12-31")
    assert prices.days[-1] == date(2019, 12, 31)
    assert prices.names[prices.market] == "SPY"
    assert np.isfinite(prices.close[-1]).all()


def test_a_trial_pays_the_spread_of_its_sizes(staged, monkeypatch):
    monkeypatch.setattr(study, "EVENTS", 1)
    monkeypatch.setattr(study, "DAYS", 1)
    monkeypatch.setattr(study, "tested", lambda *a: {"p": 0.5})
    data, reader, _ = staged
    trials, checks = wide.run(data, reader, "2020-01-01", "2020-06-30")
    rows = {r["type"]: r for r in trials if r["holding"] == "1 sessions"}
    assert set(rows) == {"miss", "miss, rank 1 to 333", "miss, rank 668 to 1000"}  # not 2019's beat
    first, last = rows["miss, rank 1 to 333"], rows["miss, rank 668 to 1000"]
    assert first["expected"] == -1
    assert rows["miss"]["cost"] == pytest.approx((first["cost"] + last["cost"]) / 2)
    assert first["cost"] * 1e4 > 5 + study.COMMISSION
    assert last["cost"] * 1e4 > 20 + study.COMMISSION
    kinds = [r["holding"] for r in checks]
    assert kinds.count(split.REACTION) == len(split.EXPECTED)
    assert next(r for r in checks if r["type"] == study.BASELINE)["events"] > 0
    monkeypatch.setattr(study, "EVENTS", 2)
    few = {r["type"]: r for r in wide.run(data, reader, "2020-01-01", "2020-06-30")[0]}
    assert ("cost" in few["miss"], "cost" in few["miss, rank 1 to 333"]) == (True, False)


ROW = {"type": "miss", "holding": "3 sessions", "expected": -1, "events": 900, "days": 600,
       "mean": -0.005, "low": -0.007, "high": -0.003, "p": 0.001, "cost": 0.001}  # fmt: skip


def test_the_record_is_one_family_with_the_earlier_studies(staged, monkeypatch, capsys):
    data, _, tmp_path = staged
    asked = []
    monkeypatch.setattr(wide, "run", lambda *a: asked.append(a[-2:]) or ([ROW], [{"type": "c"}]))
    for name, rows in (
        ("a", [{**ROW, "sample": "study"}, {**ROW, "sample": "holdout"}]),
        ("b", [{**ROW, "sample": "study"}, {**ROW, "sample": "study", "check": True}]),
    ):
        (tmp_path / name).write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = tmp_path / "out.jsonl"
    common = ["--root", str(data.root), "--stores", str(tmp_path), "--out", str(out),
              "--earlier", str(tmp_path / "a"), str(tmp_path / "b")]  # fmt: skip
    wide.main(common)
    assert "1 trials beside 2 earlier ones, 1 found at 10%, 1 clear" in capsys.readouterr().out
    wide.main([*common, "--holdout"])
    assert asked == [(wide.FIRST, study.LAST), (study.HELD_OUT, study.HELD_END)]
    assert [json.loads(x)["sample"] for x in out.read_text().splitlines()] == [
        "study", "study", "holdout"]  # fmt: skip
    capsys.readouterr()
    wide.main([*common, "--table"])
    assert len(capsys.readouterr().out.splitlines()) == 3
    assert units.load is wide.units.load


def test_malformed_ciks_are_ignored_before_becoming_file_names(tmp_path):
    def ask(**query):
        if query["function"] == "LISTING_STATUS":
            names = ["GOOD", "EVIL", "NONASCII"] if query["state"] == "active" else []
            lines = [",".join(row(s).values()) for s in names]
            return "\n".join([",".join(row("x")), *lines])
        if query["function"] == "TIME_SERIES_MONTHLY_ADJUSTED":
            return monthly(("2014-12-31", 1, 1))
        if query["function"] == "EARNINGS":
            return json.dumps({"quarterlyEarnings": [QUARTER]})
        return DAILY

    def bad_edgar(url):
        if url == pull.CIKS:
            return json.dumps(
                {
                    "0": {"cik_str": 7, "ticker": "GOOD"},
                    "1": {"cik_str": "../evil", "ticker": "EVIL"},
                    "2": {"cik_str": "²", "ticker": "NONASCII"},
                }
            ).encode()
        return edgar(url)

    pull.pull(tmp_path, ask, bad_edgar, frozenset())
    assert json.loads((tmp_path / "ciks.json").read_text()) == {"GOOD": "7"}
    assert [p.name for p in (tmp_path / "filings").iterdir()] == ["7.txt"]
    assert not (tmp_path / "evil.txt").exists()
