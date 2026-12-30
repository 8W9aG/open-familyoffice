"""The command that pulls, measures and registers the NFT collections (#1711)."""

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta

import pytest
import yaml

from open_familyoffice.nft import collections
from open_familyoffice.nft.chain import DayMissing, Sale
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source
from scripts import nft_collections as script
from tests.nft_chain import ANN, APES, BOB, CAT, CATS, DAN, stamp

NEW_YEAR = date(2021, 12, 31)


def _sale(day, collection, token, seller, buyer, eth, venue="opensea"):
    when = stamp(datetime(day.year, day.month, day.day, 12))
    return Sale(when, venue, collection, float(token), seller, buyer, eth)


@pytest.fixture
def threads(monkeypatch):
    """Threads in place of processes, so that the test's own fakes hold in the workers."""
    monkeypatch.setattr(script, "ProcessPoolExecutor", lambda n, mp_context: ThreadPoolExecutor(n))
    monkeypatch.setattr(collections, "FIRST", NEW_YEAR)


@pytest.fixture
def store(tmp_path, threads):
    a, b = NEW_YEAR, NEW_YEAR + timedelta(1)
    collections.keep(
        tmp_path, a, [_sale(a, CATS, 1, ANN, BOB, 5.0), _sale(a, APES, 1, ANN, BOB, 1.0)]
    )
    collections.keep(tmp_path, b, [_sale(b, APES, 1, BOB, ANN, 9.0, "blur"),  # it came back
                                   _sale(b, APES, 2, CAT, DAN, 2.0, "blur"),
                                   _sale(b, CATS, 2, CAT, CAT, 7.0)])  # fmt: skip
    return tmp_path


def test_a_pull_reads_only_the_days_that_are_not_kept(store, monkeypatch, capsys):
    asked = []

    def read(day):
        asked.append(day)
        if day.day == 3:
            raise DayMissing("no logs for 2022-01-03")
        return []

    monkeypatch.setattr(script.chain, "read", read)
    script.main(["pull", "--store", str(store), "--until", "2022-01-03", "--workers", "1"])
    assert asked == [date(2022, 1, 2), date(2022, 1, 3)]
    assert collections.newest(store) == date(2022, 1, 2)
    said = capsys.readouterr().out
    assert "2022-01-03: DayMissing: no logs for 2022-01-03" in said
    assert "1 day(s) failed: 2022-01-03" in said


def test_each_sale_is_counted_by_year_venue_and_reason(store):
    whole = script.measure(store, date(2022, 1, 1), 2)
    assert whole.venues == {(2021, "opensea"): {"": (2, 6.0)},
                            (2022, "opensea"): {"self": (1, 7.0)},
                            (2022, "blur"): {"returned": (1, 9.0), "": (1, 2.0)}}  # fmt: skip
    assert whole.collections[2022, APES] == {"returned": (1, 9.0), "": (1, 2.0)}
    assert script.top(whole) == {2021: [CATS, APES], 2022: [APES, CATS]}


def test_the_last_days_show_what_became_of_a_collection(store, monkeypatch):
    monkeypatch.setattr(script, "RECENT", timedelta(1))
    whole = script.measure(store, date(2022, 1, 1), 1)
    assert whole.recent == {APES: {"returned": (1, 9.0), "": (1, 2.0)}, CATS: {"self": (1, 7.0)}}
    now = [r["now"]["sales"] for r in script.records(whole) if "now" in r]
    assert now == [0, 1, 1, 0]
    whole.recent.clear()  # no sale at all
    assert script.records(whole)[-1]["now"] == {"sales": 0, "eth": 0.0, "flagged": {}}


def test_a_years_top_is_a_fixed_number(store, monkeypatch):
    monkeypatch.setattr(script, "TOP", 1)
    assert script.top(script.measure(store, date(2022, 1, 1), 1)) == {2021: [CATS], 2022: [APES]}


def test_the_measure_writes_the_analysis(store, monkeypatch, tmp_path):
    monkeypatch.setattr(script, "OUT", tmp_path / "out.jsonl")
    script.main(["measure", "--store", str(store), "--until", "2022-01-01"])
    lines = [json.loads(x) for x in (tmp_path / "out.jsonl").read_text().splitlines()]
    assert lines[1] == {"year": 2022, "venue": "blur", "sales": 1, "eth": 2.0,
                        "flagged": {"returned": [1, 9.0]}}  # fmt: skip
    assert lines[2] == {"year": 2022, "venue": "opensea", "sales": 0, "eth": 0.0,
                        "flagged": {"self": [1, 7.0]}}  # fmt: skip
    assert [(x["year"], x["rank"], x["collection"]) for x in lines[3:]] == [
        (2021, 1, CATS), (2021, 2, APES), (2022, 1, APES), (2022, 2, CATS)]  # fmt: skip


def _reply(words):
    return "0x" + f"{32:064x}" + f"{len(words):064x}" + words.hex().ljust(64, "0")


def test_a_contracts_text_is_printable_and_short():
    assert script.text(_reply("Bored\n Ape\x00  é!".encode())) == "Bored Ape !"
    assert script.text(_reply(b"x" * 99)) == "x" * 60
    assert script.text("0x" + "ab" * 63) == ""


def test_a_call_asks_the_public_node(monkeypatch):
    sent = []

    class Reply:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

    def opened(request, timeout):
        sent.append(json.loads(request.data))
        return Reply()

    replies = iter([json.dumps({"result": _reply(b"Apes")}).encode(), b'{"error": {}}'])
    monkeypatch.setattr(script.urllib.request, "urlopen", opened)
    monkeypatch.setattr(script.web, "read", lambda *_: next(replies))
    assert script.call(APES, script.NAME) == "Apes"
    assert sent[0]["params"] == [{"to": APES, "data": script.NAME}, "latest"]
    assert script.call(APES, script.NAME) == ""


def test_an_id_is_the_symbol_unless_two_have_it():
    other = "0x" + "e" * 40
    texts = {(APES, script.NAME): 'The "Apes"', (APES, script.SYMBOL): "a.p e",
             (CATS, script.SYMBOL): "C", (other, script.SYMBOL): "c"}  # fmt: skip
    found = script.files([APES, CATS, other, APES], lambda c, m: texts.get((c, m), ""))
    assert list(found) == ["NFT-APE", "NFT-C-0xcccccc", "NFT-C-0xeeeeee"]
    unit = yaml.safe_load(found["NFT-APE"])
    assert unit["name"] == 'The "Apes"' and unit["tradable"] is False
    assert unit["sources"] == [{"dataset": "ethereum-nft-sales", "symbol": APES}]
    assert yaml.safe_load(found["NFT-C-0xcccccc"])["name"] == "NFT collection 0xcccccc"
    assert list(script.files([CATS], lambda *_: "")) == ["NFT-0xcccccc"]


def test_two_contracts_with_one_symbol_and_the_same_first_digits_have_two_files():  # #4805
    one, two, other = ("0xabcdef" + d * 34 for d in "123")
    symbols = {one: "C", two: "c", other: ""}
    found = script.files([one, two, other],
                         lambda c, m: symbols[c] if m == script.SYMBOL else "")  # fmt: skip
    assert list(found) == [f"NFT-C-{one}", f"NFT-C-{two}", "NFT-0xabcdef"]
    assert [yaml.safe_load(t)["sources"][0]["symbol"] for t in found.values()] == [one, two, other]
    # The symbol "0XABCDEF" and an address without a symbol differ only by their case.
    symbols = {one: "0xabcdef", other: ""}
    found = script.files([one, other], lambda c, m: symbols[c] if m == script.SYMBOL else "")
    assert list(found) == ["NFT-0XABCDEF", f"NFT-{other}"]


def test_tickers_are_written_only_when_asked(monkeypatch, tmp_path, capsys):
    (tmp_path / "out.jsonl").write_text(
        '{"year": 2021, "venue": "blur"}\n' + json.dumps({"collection": APES}) + "\n")  # fmt: skip
    monkeypatch.setattr(script, "OUT", tmp_path / "out.jsonl")
    monkeypatch.setattr(script, "TICKERS", tmp_path)
    monkeypatch.setattr(script, "call", lambda *_: "Apes")
    script.main(["tickers", "--store", "x"])
    assert "1 ticker(s): NFT-APES" in capsys.readouterr().out
    assert not (tmp_path / "NFT-APES.yaml").exists()
    script.main(["tickers", "--store", "x", "--write"])
    assert (tmp_path / "NFT-APES.yaml").read_text() == script.ticker("Apes", APES)


def test_the_fates_compare_a_top_year_with_the_last_days(monkeypatch, tmp_path):
    store, now = Store(tmp_path), datetime(2022, 1, 2, tzinfo=UTC)
    days = [("2021-12-30", 9.0, 1), ("2021-12-31", 7.0, 1), ("2022-01-01", 2.0, 3)]
    bars = [Bar(f"{d}T00:00:00+00:00", {"median_eth": p, "sales": float(n)}) for d, p, n in days]
    store.record(Source("ethereum-nft-sales", APES), bars, now)
    quiet = [bars[0], *(Bar(b.time, {"sales": 0.0}) for b in bars[1:])]
    store.record(Source("ethereum-nft-sales", CATS), quiet, now)
    rows = [{"year": 2021, "venue": "blur"}, {"year": 2021, "rank": 1, "collection": APES},
            {"year": 2021, "rank": 2, "collection": CATS}]  # fmt: skip
    (tmp_path / "out.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(script, "OUT", tmp_path / "out.jsonl")
    monkeypatch.setattr(script, "FATES", tmp_path / "fates.jsonl")
    monkeypatch.setattr(script, "RECENT", timedelta(2))
    script.main(["fates", "--store", str(tmp_path)])
    found = [json.loads(x) for x in (tmp_path / "fates.jsonl").read_text().splitlines()]
    assert found == [
        {"year": 2021, "collection": APES, "then_eth": 8.0, "now_eth": 4.5, "now_sales": 4.0},
        {"year": 2021, "collection": CATS, "then_eth": 9.0, "now_eth": None, "now_sales": 0.0},
    ]
