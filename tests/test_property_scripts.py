"""The pull and the study of homes, on small files whose results are known (#1714)."""

import importlib.util
import io
import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import duckdb
import numpy as np
import property_files as made
import pytest

from open_familyoffice.property import taxes
from open_familyoffice.store.store import KNOWN, Bar, Store

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import property_pull as pull  # noqa: E402

from open_familyoffice.property import files  # noqa: E402

LAST = date(2015, 9, 30)
MONTHS = 249


@pytest.fixture(scope="module")
def patched():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(pull, "LAST", LAST)
        patch.setattr(pull, "MONTHS", MONTHS)
        yield patch


@pytest.fixture(scope="module")
def study(patched):
    # The study reads MONTHS when it is imported, so it is imported after the change.
    spec = importlib.util.spec_from_file_location("property_study", SCRIPTS / "property_study.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    patched.setattr(module, "SAMPLE", 1)
    return module


EXTRA = [
    made.sale(0, 10, "new", new="Y"),
    made.sale(0, 30, "new", price=90_000),  # a new home that lost value
    made.sale(1, 10, "type"),
    made.sale(1, 30, "type", type="D"),  # another type: not the same home
    made.sale(2, 10, "soon"),
    made.sale(2, 15, "soon"),  # 5 months: too soon
    made.sale(3, 10, "lender"),
    made.sale(3, 30, "lender", category="B"),
    made.sale(4, 10, "twice"),
    made.sale(4, 30, "twice"),
    made.sale(4, 30, "twice", price=5),  # two sales on one day
    made.sale(5, 10, "place", postcode=""),
    made.sale(5, 30, "place", postcode=""),
    made.sale(6, 10, "flat", flat="1"),
    made.sale(6, 30, "flat", flat="2"),  # another flat of the building
    made.sale(7, 200, "late"),
    made.sale(7, 249, "late"),  # after the last month
]


@pytest.fixture(scope="module")
def root(tmp_path_factory, patched):
    top = tmp_path_factory.mktemp("homes") / "property"
    made.write(top, MONTHS, EXTRA)
    for step in ("pairs", "paths", "bars"):
        pull.main([step, "--root", str(top)])
    return top


@pytest.fixture(scope="module")
def paths(root):
    with np.load(root / "paths.npz") as kept:
        return {name: kept[name] for name in kept.files}


def _pairs(root):
    with duckdb.connect() as db:
        return db.execute("SELECT cell, bought, sold, price, sale, new FROM read_parquet(?)",
                          [str(root / "pairs.parquet")]).fetchall()  # fmt: skip


def test_only_two_full_sales_of_the_same_home_make_a_pair(root):
    rows = _pairs(root)
    regular = 40 * ((MONTHS - 7) + (MONTHS - 11))
    assert len(rows) == regular + 1  # of the extra homes, only the new one is a pair
    assert [r for r in rows if r[5]] == [(0, 10, 30, made.price(0, 10), 90_000, True)]
    assert {r[2] - r[1] for r in rows} == {7, 11, 20}
    assert rows == sorted(rows)
    counts = json.loads((root / "counts.json").read_text())
    assert counts["pairs"] == len(rows) and counts["unplaced"] == 0
    assert counts["sales"] == 40 * 2 * MONTHS + len(EXTRA)
    assert counts["at_full_price"] == counts["sales"] - 1
    assert (counts["first"], counts["last"]) == ("1995-01-01", "2015-10-01")


def test_every_sale_is_kept_as_it_was_published(root):
    with duckdb.connect() as db:
        found = db.execute(f"SELECT count(*), min(street) FROM '{root}/sales.parquet'").fetchone()
    assert found == (40 * 2 * MONTHS + len(EXTRA), "HIGH STREET")


def test_each_county_is_in_one_region():
    names = [c for group in files.COUNTIES.values() for c in group.split("|")]
    assert len(names) == len(set(names)) == 132
    assert len(pull.CODES) == len(pull.REGIONS) == 10


def test_the_index_leaves_out_the_new_home(paths):
    want = (1 + made.GROWTH) ** np.arange(MONTHS)
    assert paths["index"] == pytest.approx(np.tile(want, (40, 1)), rel=1e-4)
    assert paths["all"] == pytest.approx(want, rel=1e-4)
    assert paths["pairs"].tolist() == [2 * MONTHS - 18] * 40


def test_the_rents_go_back_by_the_region_and_then_by_the_country(paths):
    rent = paths["rent"]
    assert rent[:, 240] == pytest.approx(500 + 10 * np.arange(40))
    assert rent[5, 241] == pytest.approx(550 * 1.01)
    assert rent[5, 180] == pytest.approx(550 * 0.75)  # halfway from 50 to 100
    assert rent[5, 120] == pytest.approx(550 * 0.50)
    assert rent[5, 0] == pytest.approx(550 * 0.50 * 20 / 50)  # the national index: 20 to 50
    assert rent[38, 180] == pytest.approx(880 * 0.80)  # Wales starts in 2010
    assert rent[38, 0] == pytest.approx(880 * 0.80 * 20 / 65)


def test_the_rates_are_fractions_and_the_prices_are_pounds(paths):
    assert paths["mortgage"][[0, 100]].tolist() == pytest.approx([0.05, 0.06])
    assert paths["bills"][0] == 0.03 and paths["gilt"][0] == 0.04 and paths["dollars"][0] == 1.5
    assert paths["prices"][[0, 10]].tolist() == [146.0, 151.0]
    assert paths["average"][7, 3] == made.price(7, 3)
    for name in ("index", "average", "rent", "bills"):
        assert paths[name].shape[-1] == MONTHS


def test_a_month_with_no_value_stops_the_run(root, tmp_path):
    made.write(tmp_path, MONTHS)
    (tmp_path / "raw" / "bank.csv").write_text(
        made.bank(MONTHS).replace("30 Apr 1995,5.03", "30 Apr 1995,"))  # fmt: skip
    (tmp_path / "pairs.parquet").write_bytes((root / "pairs.parquet").read_bytes())
    with pytest.raises(ValueError, match="mortgage: a month has no value"):
        pull.paths(tmp_path)


def test_each_bar_says_when_its_value_was_public(root, paths):
    store = Store(root.parent)
    homes, rents, rate = (store.bars(s) for s in (pull.HOMES, pull.RENTS, pull.RATE))
    assert (len(homes), len(rents), len(rate)) == (MONTHS, MONTHS - 240, MONTHS)

    def known(bar):
        return datetime.fromtimestamp(bar.values[KNOWN], UTC).date()

    assert homes[0].time == "1995-01-31T00:00:00+00:00" and known(homes[0]) == date(1995, 5, 1)
    assert homes[5].values["london_flat"] == paths["index"][27, 5]
    assert homes[5].values["value"] == paths["all"][5] and len(homes[5].values) == 42
    assert rents[0].time == "2015-01-31T00:00:00+00:00" and known(rents[0]) == date(2024, 3, 20)
    assert rents[0].values["value"] == pytest.approx(500 + 10 * 19.5)
    assert rents[0].values["yorkshire_and_the_humber_detached"] == pytest.approx(580)
    assert known(rate[0]) == date(1995, 2, 10) and rate[0].values["value"] == 5.0


class _Reply(io.BytesIO):
    def __init__(self, data, said=None):
        super().__init__(data)
        self.headers = {} if said is None else {"Content-Length": str(said)}


def test_a_file_that_came_in_part_is_not_kept(tmp_path):
    path = tmp_path / "a.csv"
    note = pull.download("https://x", path, lambda url: _Reply(b"abc", 3))
    assert path.read_bytes() == b"abc" and (note["url"], note["bytes"]) == ("https://x", 3)
    assert datetime.fromisoformat(note["pulled"]).tzinfo == UTC
    assert pull.download("https://x", path, lambda url: _Reply(b"abcd"))["bytes"] == 4
    other = tmp_path / "b.csv"
    with pytest.raises(ValueError, match=r"b.csv: 3 bytes came of 5"):
        pull.download("https://x", other, lambda url: _Reply(b"abc", 5))
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.csv", "b.part"]


def test_a_file_over_the_limit_is_refused_and_leaves_nothing(tmp_path, monkeypatch):  # #4805
    monkeypatch.setattr(files, "LARGEST", 3)
    assert files.download("https://x", tmp_path / "a", lambda _: _Reply(b"abc"))["bytes"] == 3
    with pytest.raises(ValueError, match="^b.csv: more than 3 bytes came$"):
        files.download("https://x", tmp_path / "b.csv", lambda _: _Reply(b"abcd"))
    assert [p.name for p in tmp_path.iterdir()] == ["a"]


def test_every_file_is_pulled_over_https():
    urls = [*pull.FILES.values(), files.SALES, files.ONS, files.BANK]
    assert all(url.startswith("https://") for url in urls)


def test_a_page_is_opened_with_a_browser_s_name(monkeypatch):
    seen = []
    monkeypatch.setattr(files.urllib.request, "urlopen",
                        lambda request, timeout: seen.append((request, timeout)))  # fmt: skip
    files.opened("https://example.com/a")
    ((request, timeout),) = seen
    assert request.get_header("User-agent") == "Mozilla/5.0" and timeout == files.PAUSE


def test_the_pull_skips_the_files_that_it_has(tmp_path, monkeypatch):
    monkeypatch.setattr(pull, "FILES", {"a": "https://a", "b": "https://b"})
    asked = []

    def download(url, path):
        asked.append(url)
        path.write_text("x")
        return {"url": url}

    monkeypatch.setattr(pull, "download", download)
    bar = Bar("2020-01-02T00:00:00+00:00", {"Close": 1.0})
    monkeypatch.setitem(pull.FETCHERS, "yahoo-finance", lambda symbol, horizon, last: [bar])
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "pulled.json").write_text('{"a": {"url": "https://a"}}')
    pull.main(["raw", "--root", str(tmp_path)])
    assert asked == ["https://b"]
    assert set(json.loads((tmp_path / "raw" / "pulled.json").read_text())) == {"a", "b"}
    assert json.loads((tmp_path / "raw" / "IUKP.L.json").read_text()) == [[bar.time, bar.values]]
    fresh = tmp_path / "fresh"
    pull.main(["raw", "--root", str(fresh)])
    assert sorted(asked) == ["https://a", "https://b", "https://b"]


@pytest.fixture(scope="module")
def lines(root, study):
    out = root / "out.jsonl"
    study.main(["--root", str(root), "--out", str(out)])
    return [json.loads(line) for line in out.read_text().splitlines()]


def _one(lines, **wanted):
    (found,) = [r for r in lines if all(r.get(k) == v for k, v in wanted.items())]
    return found


def test_the_typical_home_is_bought_in_every_month(lines):
    for years in (5, 10, 20):
        every = _one(lines, kind="home", owner="cash", years=years, bought="all")
        assert every["count"] == MONTHS - years * 12
        cell = _one(lines, kind="cell", years=years, region="London", type="flat")["owners"]
        assert list(cell) == ["cash", "mortgage", "company", "company, mortgage"]
        assert cell["mortgage"]["count"] == every["count"]
        assert cell["cash"]["mean"] != cell["mortgage"]["mean"]
    early = _one(lines, kind="home", owner="cash", years=10, bought="before 2005")
    late = _one(lines, kind="home", owner="cash", years=10, bought="since 2005")
    assert (early["count"], late["count"]) == (120, MONTHS - 240)
    assert not [r for r in lines if r["kind"] == "home" and r["count"] == 0]
    want = (early["mean"] * 120 + late["mean"] * 9) / 129
    every = _one(lines, kind="home", owner="cash", years=10, bought="all")
    assert every["mean"] == pytest.approx(want)


def test_a_home_is_compared_only_where_a_fund_has_data(lines):
    found = _one(lines, kind="home", owner="cash", years=5, bought="all")["against"]
    assert found["equities"]["months"] == MONTHS - 60
    # A fund counts from the month of its first dividend: 106 and 206.
    assert found["US REITs"]["months"] == MONTHS - 60 - 105
    assert "UK REITs" not in found
    cash = _one(lines, kind="alternative", name="cash", years=5)
    assert cash["mean"] == pytest.approx((1 + 0.03 / 12 * 0.6) ** 12 - 1)
    assert found["cash"]["other"] == pytest.approx(cash["mean"])
    assert found["cash"]["beats"] == 1.0


def test_the_parts_add_up_to_the_result(lines):
    found = _one(lines, kind="parts", owner="company", years=5)
    # Cash pays interest on the rent that is left, so the final sum is a little more.
    simple = (1 + found["growth"]) * (1 - 0.023) + found["rent"] - found["costs"]
    simple -= found["income_tax"] + found["gains_tax"]
    assert simple < found["final"] < simple + 0.02
    assert found["paid"] == pytest.approx(1.01 + found["duty"]) and found["interest"] == 0


def test_the_starts_have_the_mean_of_each_year(lines):
    rows = [r for r in lines if r["kind"] == "start" and r["owner"] == "cash" and r["years"] == 10]
    assert [r["bought"] for r in rows] == list(range(1995, 2006))
    every = _one(lines, kind="home", owner="cash", years=10, bought="all")
    whole = sum(r["home"] * n for r, n in zip(rows, [12] * 10 + [9], strict=True)) / 129
    assert every["mean"] == pytest.approx(whole)
    assert "US REITs" not in rows[0] and "equities" in rows[1]


def test_higher_costs_and_a_longer_sale_leave_less(lines):
    def mean(owner, change):
        return _one(lines, kind="check", owner=owner, change=change)["mean"]

    for owner in ("cash", "mortgage"):
        usual = mean(owner, "as in the study")
        every = _one(lines, kind="home", owner=owner, years=10, bought="all")
        assert usual == pytest.approx(every["mean"])
        assert mean(owner, "running costs a quarter lower") > usual
        assert mean(owner, "running costs a quarter higher") < usual
        assert mean(owner, "8 months to sell") < usual
        assert mean(owner, "rents of 1995 a quarter lower") < usual
    assert mean("mortgage", "no margin on the loan") > mean("mortgage", "as in the study")
    assert mean("cash", "no margin on the loan") == mean("cash", "as in the study")
    assert mean("mortgage", "half of the price borrowed") != mean("mortgage", "as in the study")


def test_single_homes_are_split_into_new_and_not_new(root, study, paths):
    new = np.array([True, False, False])
    homes = study.Homes(np.zeros(3, np.int64), np.array([10, 10, 0]), np.array([68, 72, 60]),
                        np.full(3, 1e5), np.array([5e4, 6e5, 6e5]))  # fmt: skip
    m = study.market(paths)
    shares = study.alternatives(root / "raw", paths)["equities"]
    lines = study.singles(m, homes, new, shares)
    assert {r["years"] for r in lines} == {5}  # none was held for 10 or 20 years
    groups = {r["group"]: r for r in lines if r["owner"] == "cash"}
    assert [groups[g]["count"] for g in ("all", "new", "not new")] == [3, 1, 2]
    assert groups["new"]["lost_money"] == 1 and groups["not new"]["lost_money"] == 0
    assert groups["all"]["lost_money"] == pytest.approx(1 / 3)
    assert groups["all"]["typical_lost_money"] == 0
    level = (1 + made.GROWTH) ** 58
    assert groups["new"]["median_gap"] == pytest.approx(np.log(0.5 / level), rel=1e-3)
    assert groups["new"]["beats_equities"] == 0 and groups["not new"]["beats_equities"] == 1
    loan = next(r for r in lines if r["owner"] == "mortgage" and r["group"] == "new")
    assert loan["lost_all"] == 1


def test_the_data_line_and_the_cells_say_what_was_used(lines):
    data = _one(lines, kind="data")
    assert data["used_pairs"] == data["pairs"] and data["months"] == MONTHS
    cell = _one(lines, kind="index", region="London", type="flat")
    assert cell["growth"] == pytest.approx((1 + made.GROWTH) ** 12 - 1, rel=1e-3)
    assert cell["official_growth"] == pytest.approx(cell["growth"], rel=1e-3)
    assert cell["yield_2015"] == pytest.approx(770 * 12 / made.price(27, 240))


def test_the_shares_of_the_world_are_in_pounds(study):
    dollars = np.full(MONTHS, 1.5)
    dollars[6:] = 1.2  # the pound falls by a fifth in July
    fund = study.equities("199501,1,0,0,0.2\n199506,1,0,0,0.2\n199507,1,0,0,0.2\n1995,1,0,0,1\n",
                          dollars)  # fmt: skip
    total = fund.growth + fund.payout
    assert total[5] == pytest.approx(0.012) and total[6] == pytest.approx(1.012 * 1.25 - 1)
    assert np.isnan(total[0]) and np.isnan(total[7])


def test_a_bond_gains_when_its_yield_falls(study):
    yields = np.full(MONTHS, 0.04)
    yields[2:] = 0.03
    fund = study.gilts(yields)
    assert fund.growth[1] == pytest.approx(0) and fund.payout[2] == pytest.approx(0.04 / 12)
    left = 1.015 ** -(2 * (10 - 1 / 12))
    assert fund.growth[2] == pytest.approx(0.04 / 0.03 * (1 - left) + left - 1)
    assert fund.exempt and fund.interest


def test_a_listed_fund_counts_from_its_first_dividend(study):
    def day(month, close, paid=0.0):
        return [f"{made.month(month)}T00:00:00+00:00", {"Close": close, "Dividends": paid}]

    bars = [day(3, 10.0), day(4, 20.0), day(5, 22.0, 2.0), day(6, 11.0), day(MONTHS, 1.0),
            [f"{made.month(6).replace(day=9)}T00:00:00+00:00", {"Close": np.nan}]]  # fmt: skip
    fund = study.listed(bars)
    assert np.isnan(fund.growth[4])  # it has no dividend yet
    assert fund.growth[5] == pytest.approx(0.1) and fund.payout[5] == pytest.approx(0.1)
    assert fund.growth[6] == pytest.approx(-0.5) and np.isnan(fund.growth[7])
    dollars = np.full(MONTHS, 2.0)
    dollars[5:] = 1.0
    assert study.listed(bars, dollars).growth[5] == pytest.approx(1.2)
    assert study.listed(bars, dollars).payout[5] == pytest.approx(0.2)


def test_the_months_are_those_of_the_taxes():
    assert pull.first_of(0) == date(1995, 1, 1) and pull.first_of(243) == date(2015, 4, 1)
    assert taxes.number(LAST) + 1 == MONTHS


def test_the_buying_rules_script_runs_and_caches_vintages(root, patched, tmp_path):
    spec = importlib.util.spec_from_file_location("property_rules", SCRIPTS / "property_rules.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    patched.setattr(module, "HOLDS", (1,))
    patched.setattr(module, "ERAS", {"all": slice(None)})
    out = tmp_path / "rules.jsonl"
    module.main(["--root", str(root), "--out", str(out), "--workers", "1"])
    assert (root / "vintages.npz").exists()
    module.main(["--root", str(root), "--out", str(out), "--workers", "1"])
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert {r["rule"] for r in rows if r["kind"] == "trial"} == {
        "yield-spread",
        "regional-fall",
        "reits-up",
    }
    assert any(r["kind"] == "revision_summary" for r in rows)
    assert any(r["kind"] == "diagnostic" for r in rows)
