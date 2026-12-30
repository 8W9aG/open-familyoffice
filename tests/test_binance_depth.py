"""Tests for the depth of Binance's perpetual futures (#4696)."""

# Reads data: units, open_familyoffice/order_books/binance.py

from __future__ import annotations

import io
import json
import runpy
import urllib.error
import zipfile
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.order_books import binance, snapshots
from open_familyoffice.storage.pull_holes import stale
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

DAY = date(2026, 12, 27)
NOW = datetime(2026, 12, 28, 11, 7, tzinfo=UTC)
PUBLISHED = 1798454022.0
BTC = "binance-book-depth/BTC-USD"


def archive(*lines: str, header: str = binance.HEADER, files: int = 1) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for n in range(files):
            z.writestr(f"{n}.csv", "\n".join((header, *lines)) + "\n")
    return out.getvalue()


def day_file(day: date, hours: int = 2) -> bytes:
    return archive(*(f"{day} {h:02}:00:0{s},{p},{h + 1}.5,{h + 1}00.25"
                     for h in range(hours) for s in (1, 2) for p in ("-1.00", "1.00")))  # fmt: skip


class Site:
    """A fake Binance: the files of some days, and a 404 or another error for the rest."""

    def __init__(self, *days: date, code: int = 404) -> None:
        self.days, self.code, self.asked = set(days), code, []

    def __call__(self, url: str) -> tuple[bytes, float]:
        self.asked.append(url)
        day = date.fromisoformat(url[-14:-4])
        if day not in self.days:
            raise urllib.error.HTTPError(url, self.code, "no", {}, None)  # type: ignore[arg-type]
        return day_file(day), PUBLISHED


def back(first: int, last: int = 1) -> list[date]:
    """The days from ``first`` to ``last`` days before NOW."""
    return [NOW.date() - timedelta(days=n) for n in range(first, last - 1, -1)]


@pytest.fixture
def only_btc(monkeypatch):
    monkeypatch.setattr(binance, "products", lambda _: ["BTC-USD"])


def test_the_products_are_coinbases_without_those_that_have_no_new_file(monkeypatch):
    listed = ["BTC-USD", "REP-USD", "EOS-USD", "OXT-USD", "XRP-USD"]
    monkeypatch.setattr(snapshots, "wanted", lambda _: {"coinbase": listed, "kalshi": ["KXFED"]})
    assert binance.products(None) == ["BTC-USD", "XRP-USD"]
    monkeypatch.setattr(snapshots, "wanted", lambda _: {})
    assert binance.products(None) == []


def test_the_exceptions_are_registered_products():
    listed = snapshots.wanted(units.load())["coinbase"]
    assert set(listed) >= binance.NEVER | binance.ENDED
    assert "BTC-USD" in binance.products(units.load())


def test_a_url_names_the_future_and_the_day():
    assert binance.url("ETH-USD", DAY) == (
        "https://data.binance.vision/data/futures/um/daily/bookDepth/ETHUSDT/"
        "ETHUSDT-bookDepth-2026-12-27.zip")  # fmt: skip


LINES = ("2026-12-27 09:00:31,-1.00,7,70", "2026-12-27 09:00:31,1.00,8,80",
         "2026-12-27 09:00:01,-5,3.5,30.25", "2026-12-27 09:00:01,-0.20,0,0",
         "2026-12-27 09:00:01,0.20,2,20", "2026-12-27 10:00:05,1,9,90")  # fmt: skip


def test_the_first_snapshot_of_each_hour_is_kept_whatever_the_order_of_the_lines():
    assert binance.read_snapshots(archive(*LINES), DAY, "f") == [
        {"at": "2026-12-27T09:00:01+00:00", "bids": {"5": [3.5, 30.25], "0.2": [0, 0]},
         "asks": {"0.2": [2, 20]}},
        {"at": "2026-12-27T10:00:05+00:00", "bids": {}, "asks": {"1": [9, 90]}},
    ]  # fmt: skip


def test_every_snapshot_can_be_read_too():
    rows = binance.read_snapshots(archive(*LINES), DAY, "f", binance.SECOND)
    assert [r["at"][11:19] for r in rows] == ["09:00:01", "09:00:31", "10:00:05"]
    assert rows[1] == {"at": "2026-12-27T09:00:31+00:00", "bids": {"1": [7, 70]},
                       "asks": {"1": [8, 80]}}  # fmt: skip


@pytest.mark.parametrize(
    "line",
    [
        "2026-12-26 09:00:01,1,2,20",
        "2026-12-27 09:00:01,1,-2,20",
        "2026-12-27 09:00:01,1,2,inf",
        "2026-12-27 09:00:01,1,nan,20",
        "2026-12-27 09:00:01,nan,2,20",
        "2026-12-27 09:00:01,-inf,2,20",
        "2026-12-27 24:00:01,1,2,20",
        "2026-12-27 99:00:01,1,2,20",
        "2026-12-27T09:00:01,1,2,20",
    ],
)
def test_a_row_of_another_day_or_with_a_bad_value_is_refused(line):
    with pytest.raises(ValueError, match=f"^f: a bad row, {line}$"):
        binance.read_snapshots(archive(line), DAY, "f")


def test_a_file_of_another_form_is_refused():
    with pytest.raises(ValueError, match=r"^f: no snapshot$"):
        binance.read_snapshots(archive(), DAY, "f")
    with pytest.raises(ValueError, match=r"^f: the columns are a,b$"):
        binance.read_snapshots(archive(header="a,b"), DAY, "f")
    with pytest.raises(ValueError, match=r"^f: the zip file has 2 files, not 1$"):
        binance.read_snapshots(archive(files=2), DAY, "f")


def test_a_file_that_is_too_large_is_refused(monkeypatch):
    monkeypatch.setattr(binance, "MAX", 50)
    with pytest.raises(ValueError, match=r"^f is over 50 bytes$"):
        binance.read_snapshots(archive(*LINES), DAY, "f")


def test_a_days_rows_have_the_time_that_the_file_was_published():
    site = Site(DAY)
    rows = binance.fetch_day("BTC-USD", DAY, site)
    assert rows == [
        {"at": f"2026-12-27T0{h}:00:01+00:00", "bids": {"1": [h + 1.5, h * 100 + 100.25]},
         "asks": {"1": [h + 1.5, h * 100 + 100.25]}, "known": PUBLISHED} for h in (0, 1)
    ]  # fmt: skip
    assert site.asked == [binance.url("BTC-USD", DAY)]


def test_a_missing_file_gives_no_row_and_another_error_is_raised():
    assert binance.fetch_day("BTC-USD", DAY, Site()) == []
    with pytest.raises(urllib.error.HTTPError, match="503"):
        binance.fetch_day("BTC-USD", DAY, Site(code=503))


def test_a_bad_file_s_error_names_its_url():
    with pytest.raises(ValueError, match="BTCUSDT-bookDepth-2026-12-27.zip: no snapshot"):
        binance.fetch_day("BTC-USD", DAY, lambda _: (archive(), PUBLISHED))


def row(at: str, known: float = 1.0) -> dict:
    return {"at": at, "bids": {}, "asks": {}, "known": known}


def test_rows_are_kept_by_month_in_order_and_an_earlier_row_stays(tmp_path):
    january, late, early = (row(f"{d}T00:00:01+00:00") for d in
                            ("2027-01-01", "2026-12-31", "2026-12-30"))  # fmt: skip
    binance.save(tmp_path, "BTC-USD", [january, late])
    binance.save(tmp_path, "BTC-USD", [early, late | {"known": 2.0}])
    assert binance.read_rows(tmp_path, "BTC-USD", "2026-12") == [early, late]
    assert binance.read_rows(tmp_path, "BTC-USD", "2027-01") == [january]
    assert binance.read_rows(tmp_path, "BTC-USD", "2026-11") == []
    assert sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*.gz")) == [
        "binance_depth/BTC-USD/2026-12.jsonl.gz",
        "binance_depth/BTC-USD/2027-01.jsonl.gz",
    ]


def test_the_same_rows_make_the_same_compact_file(tmp_path, monkeypatch):
    monkeypatch.setattr("time.time", lambda: 1e9)
    binance.save(tmp_path / "a", "X-USD", [row("2026-12-31T00:00:01+00:00")])
    monkeypatch.setattr("time.time", lambda: 2e9)
    binance.save(tmp_path / "b", "X-USD", [row("2026-12-31T00:00:01+00:00")])
    a, b = (binance._file(tmp_path / x, "X-USD", "2026-12").read_bytes() for x in "ab")
    assert a == b
    text = binance.gzip.decompress(a).decode()
    assert text == json.dumps(json.loads(text), separators=(",", ":")) + "\n"


def test_the_missing_days_are_those_with_no_row_in_any_month(tmp_path):
    days = [date(2026, 12, 30), date(2026, 12, 31), date(2027, 1, 1), date(2027, 1, 2)]
    binance.save(tmp_path, "BTC-USD", [row(f"{days[n]}T05:00:01+00:00") for n in (1, 2)])
    assert binance.missing(tmp_path, "BTC-USD", days) == [days[0], days[3]]
    assert binance.missing(tmp_path, "ETH-USD", days) == days


def test_a_pull_asks_for_the_days_that_are_missing_and_is_then_not_due(tmp_path, only_btc):
    store = Store(tmp_path)
    binance.save(tmp_path, "BTC-USD", [row(f"{back(3)[0]}T00:00:01+00:00")])
    site = Site(*back(7))
    assert binance.pull(None, store, NOW, site) == {BTC: "ok"}
    assert site.asked == [binance.url("BTC-USD", d) for d in back(7) if d != back(3)[0]]
    assert binance.missing(tmp_path, "BTC-USD", back(8)) == back(8, 8)
    assert store.last_pull(Source("binance-book-depth", "BTC-USD")) == NOW
    [logged] = store.pulls()
    assert (logged["status"], logged["new"], logged["at"]) == ("ok", 12, NOW.isoformat())
    assert binance.pull(None, store, NOW + timedelta(hours=1), site) == {BTC: "not due"}
    assert len(site.asked) == 6
    assert len(store.pulls()) == 1
    assert binance.pull(None, store, NOW + timedelta(days=1), site) != {BTC: "not due"}


def test_a_late_file_is_asked_for_again_in_the_next_hour(tmp_path, only_btc):
    store = Store(tmp_path)
    assert binance.pull(None, store, NOW, Site(*back(7, 2))) == {
        BTC: "the file of 2026-12-27 is not out yet"}  # fmt: skip
    assert store.pulls()[0]["new"] == 12
    site = Site(*back(1))
    assert binance.pull(None, store, NOW + timedelta(hours=1), site) == {BTC: "ok"}
    assert site.asked == [binance.url("BTC-USD", DAY)]


def test_a_day_is_utc_whatever_the_zone_of_the_ticks_time(tmp_path, only_btc):
    late = datetime(2026, 12, 28, 23, 30, tzinfo=UTC).astimezone(
        datetime.strptime("+1000", "%z").tzinfo)  # fmt: skip
    assert binance.pull(None, Store(tmp_path), late, Site(*back(7))) == {BTC: "ok"}


def test_no_file_for_three_days_is_an_error_that_the_tick_reports(tmp_path, only_btc):
    store = Store(tmp_path)
    assert binance.pull(None, store, NOW, Site(*back(7, 3))) == {
        BTC: "the file of 2026-12-27 is not out yet"}  # fmt: skip
    other = Store(tmp_path / "other")
    assert binance.pull(None, other, NOW, Site(*back(7, 4))) == {
        BTC: "error: no file for the last 3 days"}  # fmt: skip
    assert other.pulls()[0]["new"] == 8
    assert stale(other.pulls(), NOW, {BTC}) == [BTC]


def test_a_product_that_fails_doesnt_stop_the_next_one(tmp_path, monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "sesame")
    monkeypatch.setattr(binance, "products", lambda _: ["BTC-USD", "ETH-USD"])
    site = Site(*back(7))

    def read(url: str) -> tuple[bytes, float]:
        if "BTC" in url:
            raise ValueError("sesame " + "x" * 400)
        return site(url)

    store = Store(tmp_path)
    found = binance.pull(None, store, NOW, read)
    assert found == {BTC: ("error: ValueError: *** " + "x" * 400)[:300],
                     "binance-book-depth/ETH-USD": "ok"}  # fmt: skip
    assert [(p["symbol"], p["status"], p["new"]) for p in store.pulls()] == [
        ("BTC-USD", found[BTC], 0), ("ETH-USD", "ok", 14)]  # fmt: skip
    assert store.last_pull(Source("binance-book-depth", "BTC-USD")) is None


def test_a_history_goes_on_from_what_is_there_and_reports_its_steps(tmp_path, monkeypatch):
    bars, saved = [], []

    class Bar:
        def __init__(self, what: str, total: int) -> None:
            self.bar = [what, total, 0]
            bars.append(self.bar)

        def step(self) -> None:
            self.bar[2] += 1

    monkeypatch.setattr(binance, "Progress", Bar)
    save = binance.save
    days = [date(2026, 11, 29) + timedelta(days=n) for n in range(4)]
    save(tmp_path, "BTC-USD", [row(f"{days[0]}T00:00:01+00:00")])
    monkeypatch.setattr(binance, "save", lambda *a: (saved.append(a[1]), save(*a)))
    site = Site(days[0], days[1], days[3])
    assert binance.history(tmp_path, "BTC-USD", days, site) == [days[2]]
    assert sorted(site.asked) == [binance.url("BTC-USD", d) for d in days[1:]]
    assert bars == [["Binance depth files of BTC-USD", 3, 3]]
    assert saved == ["BTC-USD"] * 2  # once for each month
    assert binance.missing(tmp_path, "BTC-USD", days) == [days[2]]


def test_the_command_pulls_each_product_and_prints_the_days_with_no_file(tmp_path, monkeypatch,
                                                                         capsys):  # fmt: skip
    monkeypatch.setattr(binance.dtcc, "read", Site(date(2026, 12, 1), date(2026, 12, 3)))
    binance.main(["BTC-USD", "ETH-USD", "--root", str(tmp_path), "--since", "2026-12-01",
                  "--until", "2026-12-03"])  # fmt: skip
    assert capsys.readouterr().out == "".join(
        f"{p}-USD: no file for 1 of 3 days: 2026-12-02\n" for p in ("BTC", "ETH"))  # fmt: skip
    assert len(binance.read_rows(tmp_path, "ETH-USD", "2026-12")) == 4


def test_the_command_starts_with_the_oldest_file(tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr(binance, "history", lambda *a: asked.append(a) or [])
    binance.main(["BTC-USD", "--root", str(tmp_path), "--until", "2023-01-02"])
    assert asked == [(tmp_path, "BTC-USD", [date(2023, 1, 1), date(2023, 1, 2)], binance.dtcc.read)]


def test_the_command_needs_a_folder_and_a_last_day_and_explains_each_argument(capsys, monkeypatch):
    for missing_one in (["--root", "x"], ["--until", "2026-12-01"]):
        with pytest.raises(SystemExit):
            binance.main(["BTC-USD", *missing_one])
        assert "the following arguments are required" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        binance.main(["--root", "x", "--until", "2026-12-01"])
    capsys.readouterr()
    monkeypatch.setenv("COLUMNS", "200")
    with pytest.raises(SystemExit):
        binance.main(["--help"])
    lines = [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]
    for wanted in ("Pull Binance's daily depth files (#4696).",
                   "products Coinbase products, such as BTC-USD",
                   "--root ROOT the staging store's folder", "--since SINCE the first day",
                   "--until UNTIL the last day"):  # fmt: skip
        assert wanted in lines


def test_the_module_runs_as_a_command(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["binance", "--help"])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(binance.__file__, run_name="__main__")
    assert done.value.code == 0
    assert "Pull Binance's daily depth files" in capsys.readouterr().out
