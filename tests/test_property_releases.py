"""The monthly releases of the homes' prices, the rents and the mortgage rate (#4570)."""

import io
import json
import shutil
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import property_files as made
import pytest

from open_familyoffice import tick
from open_familyoffice.data.markets.fetchers import FETCHERS, PARTIAL, FetchSkipped
from open_familyoffice.property import files, mortgage, releases
from open_familyoffice.schedule import DAILY
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Source

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import property_pull as script  # noqa: E402

MONTHS = 249  # the first history ends in September 2015
LAST = date(2015, 9, 30)
BASE = 253  # the sales of the first history end in January 2016: four months after
NOW = datetime(2016, 4, 2, 10, 30, tzinfo=UTC)
RENTS = f"/{releases.EDITIONS}"
PAGE = f"{files.ONS}{releases.EDITIONS}/data"


@pytest.fixture(scope="module")
def first(tmp_path_factory):
    """A store with the first history, as the script writes it."""
    root = tmp_path_factory.mktemp("first")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(script, "LAST", LAST)
        patch.setattr(script, "MONTHS", MONTHS)
        # The rents of the first history were first published on the day of the last edition.
        patch.setattr(script, "RENTS_PUBLIC", date(2015, 1, 1))
        made.write(root / "property", MONTHS)
        late = [made.sale(cell, n, f"{step}/{n % step}") for cell in range(40)
                for step in (7, 11) for n in range(MONTHS, BASE)]  # fmt: skip
        (root / "property/raw/pp-1996.csv").write_text(made._csv(late))
        for step in ("pairs", "paths", "bars"):
            script.main([step, "--root", str(root / "property")])
    shutil.rmtree(root / "property/raw")
    return root


@pytest.fixture
def root(first, tmp_path):
    shutil.copytree(first, tmp_path / "store")
    return tmp_path / "store"


class Reply(io.BytesIO):
    def __init__(self, data, **headers):
        super().__init__(data if isinstance(data, bytes) else data.encode())
        self.headers = headers


class Web:
    """The three publishers, as they are at one moment."""

    def __init__(self):
        self.asked = []
        self.pages = {}
        self.changed = "Fri, 26 Feb 2016 06:26:58 GMT"
        self.register(BASE)
        self.editions = {}
        self.edition("21october2015", 249)
        self.bank = made.bank(MONTHS - 1)

    def register(self, month, *more):
        """The register's file of the sales in a month."""
        new = [made.sale(cell, month, f"{step}/{month % step}") for cell in range(40)
               for step in (7, 11)]  # fmt: skip
        self.changes = made._csv([*new, *more])

    def edition(self, name, months, file="rents.xlsx"):
        self.editions[f"{RENTS}/{name}"] = (file, made.rents(months))

    def __call__(self, url):
        self.asked.append(url)
        if url == releases.CHANGES:
            return Reply(self.changes, **{"Last-Modified": self.changed})
        if url == files.BANK:
            return Reply(self.bank)
        if url == PAGE:
            return Reply(json.dumps({"datasets": [{"uri": u} for u in self.editions]}))
        for path, (file, data) in self.editions.items():
            if url == f"{files.ONS}{path}/data":
                return Reply(json.dumps({"downloads": [{"file": file}]}))
            if url == f"{files.ONS}file?uri={path}/{file}":
                return Reply(data)
        raise AssertionError(url)


@pytest.fixture
def web():
    return Web()


def _known(bar):
    return datetime.fromtimestamp(bar.values[KNOWN], UTC)


def _ends(bars):
    return [bar.time[:10] for bar in bars]


def test_a_new_release_is_kept_and_adds_one_month_of_prices(root, web):
    before = Store(root).bars(files.HOMES)
    (bar,) = releases.homes(root, NOW, web)
    folder = root / "property/releases/land-registry/2016-02-26"
    assert (folder / "changes.csv").read_bytes() == web.changes.encode()
    text = (folder / "note.json").read_text()
    note = json.loads(text)
    assert text == json.dumps(note, indent=1)  # one field on a line, to read by eye
    assert note["last"] == "2016-02-01" and note["file"] == "changes.csv"
    assert note["url"] == releases.CHANGES and note["bytes"] == len(web.changes)
    assert sorted(p.name for p in folder.iterdir()) == ["changes.csv", "note.json"]
    assert bar.time == "2015-10-31T00:00:00+00:00"
    assert _known(bar) == datetime(2016, 2, 27, tzinfo=UTC)
    last = before[-1].values
    assert set(bar.values) == set(last)
    for name in ("value", "london_flat", "wales_detached"):
        assert bar.values[name] / last[name] == pytest.approx(1 + made.GROWTH, rel=1e-4)


def test_a_release_that_is_kept_is_not_pulled_again(root, web):
    Store(root).record(files.HOMES, releases.homes(root, NOW, web), NOW)
    web.asked.clear()
    assert releases.homes(root, NOW, web) == []
    assert web.asked == [releases.CHANGES]  # only its date was read


def test_a_pull_cut_off_after_the_file_makes_the_bar_the_next_time(root, web):
    (bar,) = releases.homes(root, NOW, web)  # nothing recorded it
    web.asked.clear()
    assert releases.homes(root, NOW, web) == [bar]
    assert web.asked == [releases.CHANGES]


def test_a_file_with_no_note_is_pulled_again(root, web):
    folder = root / "property/releases/land-registry/2016-02-26"
    folder.mkdir(parents=True)
    (folder / "changes.csv").write_text("half")
    assert len(releases.homes(root, NOW, web)) == 1
    assert (folder / "changes.csv").read_bytes() == web.changes.encode()


def test_a_reader_stops_before_the_month_that_it_is_given():
    levels = files.rent_levels(made.rents(250), 249)
    assert levels.shape == (40, 249) and np.isfinite(levels[:, 240:]).all()
    assert np.isnan(levels[:, :240]).all()
    rates = files.bank(made.bank(250), 249)[files.MORTGAGE]
    assert len(rates) == 249 and rates[-1] == 5 + 248 / 100


def test_a_later_release_leaves_the_bars_that_are_known(root, web):
    store = Store(root)
    store.record(files.HOMES, releases.homes(root, NOW, web), NOW)
    before = store.bars(files.HOMES)
    # The next release doubles the price of many sales in the months that are known.
    revised = [made.sale(cell, n, f"7/{n % 7}", price=2 * made.price(cell, n), status="C")
               for cell in range(40) for n in range(200, 249)]  # fmt: skip
    web.changed = "Wed, 30 Mar 2016 06:00:00 GMT"
    web.register(BASE + 1, *revised)
    new, changed = store.record(files.HOMES, releases.homes(root, NOW, web), NOW)
    assert (new, changed) == (1, 0)
    after = store.bars(files.HOMES)
    assert after[:-1] == before and after[-1].time[:10] == "2015-11-30"
    assert list(releases.kept(root, "land-registry")) == [date(2016, 2, 26), date(2016, 3, 30)]
    fit = releases._fit(root, MONTHS + 2)
    want = fit[:, -1] / fit[:, -2]  # only the growth of the new fit counts
    names = (*files.NAMES, "value")
    got = [after[-1].values[n] / before[-1].values[n] for n in names]
    assert got == pytest.approx(want)
    assert fit[0, 248] / fit[0, 100] != pytest.approx(
        before[248].values[files.NAMES[0]] / before[100].values[files.NAMES[0]], rel=0.01
    )  # the new fit did move the past


def _sales(root):
    import duckdb

    with duckdb.connect() as db:
        rows = db.execute(f"SELECT id, price, status FROM ({releases.sales(root)})").fetchall()
    assert len(rows) == len({r[0] for r in rows})
    return {r[0]: r[1:] for r in rows}


def test_the_newest_release_decides_what_a_sale_is(root, web):
    base = _sales(root)
    assert len(base) == 80 * BASE
    first, second, third = ("{0-10-7/3}", "{0-11-7/4}", "{0-12-7/5}")
    web.register(BASE, made.sale(0, 10, "7/3", price=1, status="C"),
                 made.sale(0, 11, "7/4", price=2, status="C"),
                 made.sale(0, 12, "7/5", status="D"))  # fmt: skip
    releases.homes(root, NOW, web)
    web.changed = "Wed, 30 Mar 2016 06:00:00 GMT"
    web.register(BASE + 1, made.sale(0, 11, "7/4", price=3, status="C"),
                 made.sale(0, 12, "7/5", price=4), made.sale(0, 10, "7/3", status="D"))  # fmt: skip
    releases.homes(root, NOW, web)
    found = _sales(root)
    assert first not in found and found[second] == ("3", "C") and found[third] == ("4", "A")
    assert len(found) == 80 * (BASE + 2) - 1
    same = set(base) - {first, second, third}
    assert all(found[k] == base[k] for k in same)


def test_a_release_that_the_first_history_has_is_kept_but_not_applied(root, web):
    web.changed = "Fri, 29 Jan 2016 06:00:00 GMT"
    web.register(BASE - 1, made.sale(0, 10, "7/3", price=1, status="C"))
    assert releases.homes(root, datetime(2016, 2, 1, tzinfo=UTC), web) == []
    assert list(releases.kept(root, "land-registry")) == [date(2016, 1, 29)]
    assert _sales(root)["{0-10-7/3}"] == (str(made.price(0, 10)), "A")


@pytest.mark.parametrize(
    "wrong",
    [
        {"day": "2062-07-15 00:00"},
        {"day": "2016-02-30 00:00"},
        {"day": "infinity"},
        {"day": ""},
        {"price": "1O0"},
        {"price": "0"},
        {"price": "-5"},
        {"price": "inf"},
        {"price": "nan"},
        {"price": ""},
    ],
)
def test_one_wrong_row_changes_nothing_in_a_release(root, web, wrong):
    web.register(BASE, made.sale(0, 100, "9/1"))
    folder = root / "property/releases/land-registry/2016-02-26"
    want = releases.homes(root, NOW, web)
    shutil.rmtree(folder)
    web.register(BASE, made.sale(0, 100, "9/1"), made.sale(0, 110, "9/1", **wrong))
    assert releases.homes(root, NOW, web) == want
    assert json.loads((folder / "note.json").read_text())["last"] == "2016-02-01"


def test_a_release_with_no_usable_sale_is_not_kept(root, web):
    good, web.changes = web.changes, web.changes.replace("2016-", "2062-")
    with pytest.raises(ValueError, match="^the register's release of 2016-02-26 has no usable"):
        releases.homes(root, NOW, web)
    assert releases.kept(root, "land-registry") == {}
    web.changes = good
    assert len(releases.homes(root, NOW, web)) == 1


def test_a_missed_release_stops_the_pull(root, web):
    web.changed = "Wed, 30 Mar 2016 06:00:00 GMT"
    web.register(BASE + 1)
    with pytest.raises(ValueError, match="no release of February 2016 was kept"):
        releases.homes(root, NOW, web)
    with pytest.raises(ValueError, match="no release of February 2016 was kept"):
        releases.homes(root, NOW, web)  # the file is kept, and the gap stays an error


def test_an_overdue_release_is_an_error(root, web):  # #4616
    last = datetime(2016, 4, 11, 23, tzinfo=UTC)  # 45 days after the newest release
    assert len(releases.homes(root, last, web)) == 1
    why = (r"^the register's newest release is of 2016-02-26, more than 45 days ago: "
           f"check that {releases.CHANGES} is still the current file$")  # fmt: skip
    with pytest.raises(ValueError, match=why):
        releases.homes(root, datetime(2016, 4, 12, tzinfo=UTC), web)


def test_an_overdue_release_shows_in_the_daily_pull(root, web):  # #4616
    statuses, holes = releases.pull(root, datetime(2016, 4, 12, 10, tzinfo=UTC), web)
    assert "more than 45 days ago" in statuses["land-registry-prices/UK-HOMES"]
    assert holes == ["land-registry-prices/UK-HOMES"]
    assert releases.kept(root, "land-registry") == {}


def test_the_register_is_read_at_its_own_host():  # #4616
    assert releases.CHANGES == (
        "https://price-paid-data.publicdata.landregistry.gov.uk/pp-monthly-update-new-version.csv"
    )  # a bucket's own name can hold an old copy


def test_a_release_with_no_new_month_for_the_index_fits_nothing(root, web, monkeypatch):
    Store(root).record(files.HOMES, releases.homes(root, NOW, web), NOW)
    monkeypatch.setattr(releases, "_fit", lambda *_: pytest.fail("it fitted the index"))
    web.changed = "Sat, 27 Feb 2016 06:00:00 GMT"  # the same month, published again
    assert releases.homes(root, NOW, web) == []
    assert len(releases.kept(root, "land-registry")) == 2


def test_a_series_with_no_history_says_what_to_run(tmp_path, web):
    with pytest.raises(ValueError, match=r"UK-HOMES has no first history: run scripts/prop"):
        releases.homes(tmp_path, NOW, web)


def test_each_edition_of_the_rents_adds_its_month(root, web):
    web.edition("18november2015", 250, "november.xlsx")
    web.edition("16december2015", 251)
    bars = releases.rents(root, web)
    assert _ends(bars) == ["2015-10-31", "2015-11-30"]
    assert [_known(b) for b in bars] == [datetime(2015, 11, 19, tzinfo=UTC),
                                         datetime(2015, 12, 17, tzinfo=UTC)]  # fmt: skip
    assert bars[1].values["yorkshire_and_the_humber_detached"] == pytest.approx(580 * 1.01**10)
    last = Store(root).bars(files.RENTS)[-1].values
    assert set(bars[0].values) == set(last)
    assert bars[0].values["value"] == pytest.approx(last["value"] * 1.01)
    found = releases.kept(root, "ons-rents")
    assert list(found) == [date(2015, 11, 18), date(2015, 12, 16)]  # October's is known already
    path = f"{RENTS}/18november2015/november.xlsx"
    assert found[date(2015, 11, 18)]["url"] == f"{files.ONS}file?uri={path}"
    kept = root / "property/releases/ons-rents/2015-11-18/rents.xlsx"
    assert kept.read_bytes() == web.editions[f"{RENTS}/18november2015"][1]
    assert sorted(p.name for p in kept.parent.iterdir()) == ["note.json", "rents.xlsx"]


def test_the_rents_are_pulled_once(root, web):
    web.edition("18november2015", 250)
    (bar,) = releases.rents(root, web)
    web.asked.clear()
    assert releases.rents(root, web) == [bar]  # nothing recorded it, so it comes again
    assert web.asked == [PAGE]
    Store(root).record(files.RENTS, [bar], NOW)
    shutil.rmtree(root / "property/releases")
    web.asked.clear()
    assert releases.rents(root, web) == [] and web.asked == [PAGE]  # its month is known


def test_an_edition_with_no_new_month_adds_no_bar(root, web):
    web.edition("18november2015", 249)
    assert releases.rents(root, web) == []
    assert list(releases.kept(root, "ons-rents")) == [date(2015, 11, 18)]


def test_an_edition_with_no_date_in_its_address_is_an_error(root, web):
    web.edition("current", 250)
    with pytest.raises(ValueError, match="an edition of the rents has no date: .*/current"):
        releases.rents(root, web)


def test_a_corrected_edition_has_its_date(web):
    web.edition("16december2015v2", 251)
    assert list(releases._editions(web)) == [date(2015, 10, 21), date(2015, 12, 16)]


def test_the_rate_is_known_when_it_was_first_seen(root, web):
    assert releases.rate(root, NOW, web) == []
    assert not (root / "property/releases").exists()
    # The last row has the other rates of a month whose mortgage rate isn't out.
    web.bank = made.bank(MONTHS + 1) + "31 Dec 2015,,3,4,1.5\n"
    bars = releases.rate(root, NOW, web)
    assert _ends(bars) == ["2015-10-31", "2015-11-30"]
    assert [b.values for b in bars] == [{"value": 7.49, KNOWN: NOW.timestamp()},
                                        {"value": 7.5, KNOWN: NOW.timestamp()}]  # fmt: skip
    folder = root / "property/releases/bank-of-england/2016-04-02"
    assert (folder / "bank.csv").read_text() == web.bank
    assert sorted(p.name for p in folder.iterdir()) == ["bank.csv", "note.json"]
    note = releases.kept(root, "bank-of-england")[NOW.date()]
    assert note == {"file": "bank.csv", "url": files.BANK, "pulled": NOW.isoformat()}


def test_the_rate_of_a_month_is_read_in_the_next_one(root, web):
    web.bank = made.bank(MONTHS + 1)
    bars = releases.rate(root, datetime(2015, 12, 2, tzinfo=UTC), web)
    assert _ends(bars) == ["2015-10-31", "2015-11-30"]


def test_the_tick_pulls_the_rate_as_the_daily_pull_does(root, web, monkeypatch):
    monkeypatch.setattr(files, "opened", web)
    web.bank = made.bank(MONTHS + 1)
    before = datetime.now(UTC)
    statuses = tick.pull(Store(root), FETCHERS, {(files.RATE, DAILY): DAILY}, before)
    assert statuses == {"bank-of-england-rates/IUMBV34": "ok"}
    bars = Store(root).bars(files.RATE)[-2:]
    assert _ends(bars) == ["2015-10-31", "2015-11-30"]
    # A month's rate is public from the pull that first saw it.
    assert all(before <= _known(bar) <= datetime.now(UTC) for bar in bars)
    (note,) = releases.kept(root, "bank-of-england").values()  # the file is kept too
    assert note["pulled"].endswith("+00:00")
    web.asked.clear()
    assert releases.pull(root, before, web)[0]["bank-of-england-rates/IUMBV34"] == "not due"
    assert files.BANK not in web.asked


def test_the_bank_has_no_other_series_here(root, web, monkeypatch):
    monkeypatch.setattr(files, "opened", web)
    with pytest.raises(ValueError, match="no series 'IUMBEDR', only IUMBV34"):
        mortgage.fetch("IUMBEDR", DAILY, None, root)
    assert web.asked == []


def test_a_store_with_no_first_history_says_how_to_make_it(tmp_path, web, monkeypatch):
    monkeypatch.setattr(files, "opened", web)
    source = Source(mortgage.DATASET, files.MORTGAGE)
    statuses = tick.pull(Store(tmp_path), FETCHERS, {(source, DAILY): DAILY}, NOW)
    assert "run scripts/property_pull.py" in statuses["bank-of-england-rates/IUMBV34"]


def test_a_row_of_rates_that_was_cut_is_an_error():
    with pytest.raises(ValueError, match="shorter"):
        files.bank("DATE,IUMBV34,IUMBEDR\n31 Jan 1995,5\n", 3)


def test_a_large_workbook_can_be_read(monkeypatch):
    seen = []
    monkeypatch.setattr(files.aqr, "cells", lambda data, name, cap: seen.append(cap) or [])
    assert files.sheet(b"", "B") == [] and seen == [512 * 1024 * 1024]


def test_each_cell_has_the_index_of_its_own_homes(tmp_path):
    import duckdb

    rates = [0.001 * cell for cell in range(40)]
    rows = [(cell, n, n + held, float(np.exp(rates[cell] * held)))
            for cell in range(40) for held in (6, 7) for n in range(13)]  # fmt: skip
    text = ", ".join(map(str, rows))
    path = tmp_path / "pairs.parquet"
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT cell, bought, sold, 1.0 AS price, sale, false AS new "
                   f"FROM (VALUES {text}) t(cell, bought, sold, sale)) TO '{path}'")  # fmt: skip
        cells, every = files.indices(db, path, 20)
    grown = [np.log(index.levels[-1]) / 19 for index in cells]
    assert grown == pytest.approx(rates, abs=1e-6)
    assert np.log(every.levels[-1]) / 19 == pytest.approx(np.mean(rates), abs=1e-3)


def test_a_day_pulls_each_series_once_and_logs_it(root, web):
    web.edition("18november2015", 250)
    keys = ["land-registry-prices/UK-HOMES", "ons-private-rents/UK-RENTS",
            "bank-of-england-rates/IUMBV34"]  # fmt: skip
    statuses, holes = releases.pull(root, NOW, web)
    assert statuses == dict.fromkeys(keys, "ok") and holes == []
    log = [(p["symbol"], p["status"], p["new"]) for p in Store(root).pulls()]
    assert log == [("UK-HOMES", "ok", 1), ("UK-RENTS", "ok", 1), ("IUMBV34", "ok", 0)]
    web.asked.clear()
    assert releases.pull(root, NOW.replace(hour=23), web)[0] == dict.fromkeys(keys, "not due")
    assert web.asked == []
    assert releases.pull(root, NOW.replace(day=3), web)[0] == dict.fromkeys(keys, "ok")
    assert web.asked == [releases.CHANGES, PAGE, files.BANK]


def test_one_source_that_fails_does_not_stop_the_others(root, web):
    web.bank = "not a table"
    statuses, holes = releases.pull(root, NOW, web)
    assert statuses["bank-of-england-rates/IUMBV34"].startswith("error: ")
    assert statuses["land-registry-prices/UK-HOMES"] == "ok"
    assert holes == ["bank-of-england-rates/IUMBV34"]


def test_the_command_prints_the_statuses(root, monkeypatch, capsys):
    seen = []

    def pull(where, now):
        seen.append((where, now.tzinfo))
        return {"b": "ok", "a": "ok"}, ["hole"]

    monkeypatch.setattr(releases, "pull", pull)
    assert releases.main(root) == ["hole"] and seen == [(root, UTC)]
    assert capsys.readouterr().out == '{"a": "ok", "b": "ok"}\n'


def test_the_fit_says_how_far_it_is(root, capsys):
    releases._fit(root, MONTHS)
    lines = capsys.readouterr().err.splitlines()
    assert [n for n in lines if n[:3] in ("[1/", "[2/", "[3/")] == [
        "[1/3] sales", "[2/3] pairs", "[3/3] index"]  # fmt: skip


def test_the_last_day_of_a_month():
    assert files.last_of(0) == date(1995, 1, 31) and files.last_of(253) == date(2016, 2, 29)
    assert np.array(files.CELLS).shape == (40, 2) and files.NAMES[27] == "london_flat"


def _marked(months, *gaps):
    """The rents with a marker in the first type's cell of a region, or with no cell there."""
    data = made.rents(months)
    rows = files.aqr.cells(data, "Table 1")
    for month, code, text in gaps:
        for row in rows:
            if row.get("A") == made._serial(month) and row.get("B") == code:
                row.pop("AB") if text is None else row.update(AB=text)
    cells = [[(f"{c}{n}", t, not t.replace(".", "").isdigit()) for c, t in row.items()]
             for n, row in enumerate(rows, 1)]  # fmt: skip
    return made.workbook(cells, sheet="Table 1")


@pytest.mark.parametrize("text", ["[x]", "..", None])
def test_a_marker_in_the_rents_reads_as_no_value(text):  # #4805
    whole = files.rent_levels(made.rents(250), 250)
    levels = files.rent_levels(_marked(250, (245, made.CODES[1], text)), 250)
    assert np.isnan(levels[4, 245])
    levels[4, 245] = whole[4, 245]
    np.testing.assert_array_equal(levels, whole)


def test_a_marker_in_an_old_month_does_not_stop_the_rents(root, web):
    web.edition("18november2015", 250)
    path = f"{RENTS}/18november2015"
    web.editions[path] = ("rents.xlsx", _marked(250, (240, made.CODES[0], "[x]")))
    assert _ends(releases.rents(root, web)) == ["2015-10-31"]


def test_a_new_month_that_lacks_a_rent_waits_for_an_edition_that_has_it(root, web):
    why = "the rents of October 2015 lack 1 of 40, such as north_east_detached"
    path = f"{RENTS}/18november2015"
    web.editions[path] = ("rents.xlsx", _marked(250, (249, made.CODES[0], "[x]")))
    with pytest.raises(ValueError, match=f"^{why}$"):
        releases.rents(root, web)
    web.edition("16december2015", 251)  # the next edition has both months
    bars = releases.rents(root, web)
    assert _ends(bars) == ["2015-10-31", "2015-11-30"]
    assert {_known(b) for b in bars} == {datetime(2015, 12, 17, tzinfo=UTC)}


def test_the_months_before_a_gap_are_kept(root, web):
    web.edition("18november2015", 250)
    gap = _marked(251, (250, made.CODES[0], None))
    web.editions[f"{RENTS}/16december2015"] = ("rents.xlsx", gap)
    with pytest.raises(FetchSkipped, match=f"^{PARTIAL}the rents of November 2015 lack 1") as why:
        releases.rents(root, web)
    assert _ends(why.value.bars) == ["2015-10-31"]


def test_each_rent_is_in_the_row_of_its_region_and_type():
    levels = files.rent_levels(made.rents(242), 242)
    want = [made.RENT + 10 * cell for cell in range(len(files.CELLS))]
    assert levels[:, 240].tolist() == pytest.approx(want)


def test_a_gap_is_of_one_month_only():
    levels = np.ones((40, 5))
    levels[3, 2] = levels[5, 3] = np.nan
    levels[:, 4] = np.nan
    assert releases._gap(levels, 1) == releases._gap(levels, 4) == releases._gap(levels, 5) == ""
    assert releases._gap(levels, 2) == (
        f"the rents of March 1995 lack 1 of 40, such as {files.NAMES[3]}")  # fmt: skip
