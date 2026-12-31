"""The study of biotech insiders' purchases in offerings and private trades (#5101)."""

# Reads data: units

import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import insider_offering_filings as reader  # noqa: E402
import insider_offering_study as study  # noqa: E402

from open_familyoffice.data.filings import insiders  # noqa: E402
from open_familyoffice.storage.insider_trades import Filing, Trade  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

KOD = 1468748

XML = b"""<ownershipDocument><documentType>4</documentType><issuer>
      <issuerCik>7</issuerCik></issuer><nonDerivativeTable>
      <nonDerivativeTransaction><transactionDate><value>2026-12-18</value></transactionDate>
        <transactionCoding><transactionCode>P</transactionCode><footnoteId id="F2"/>
        </transactionCoding><transactionAmounts><transactionShares><value>5</value>
        </transactionShares><transactionPricePerShare><value>126</value>
        </transactionPricePerShare><transactionAcquiredDisposedCode><value>A</value>
        </transactionAcquiredDisposedCode></transactionAmounts></nonDerivativeTransaction>
      <nonDerivativeTransaction><transactionCoding><transactionCode>G</transactionCode>
        </transactionCoding></nonDerivativeTransaction></nonDerivativeTable>
      <footnotes><footnote id="F1">no</footnote><footnote id="F2">in the IPO</footnote>
      </footnotes></ownershipDocument>"""


def _trade(code="P", day="2020-01-02", shares=100.0, price=10.0):
    return Trade(code, day, shares, price, None, True, "Common Stock")


def _filing(accession="a", owners=(1,), trades=(), filed="2020-01-03"):
    return Filing(accession, filed, 0.0, "4", owners, False, {}, tuple(trades))


def _purchase(notes="", accession="a", ticker="KOD", shares=100.0, flags=()):
    trade = _trade(shares=shares)
    return study.Purchase(ticker, _filing(accession, trades=[trade]), trade, notes,
                          frozenset(flags), True)  # fmt: skip


def _zip():
    fn = "SECURITY_TITLE\tTRANS_DATE\tTRANS_CODE\tEQUITY_SWAP_INVOLVED\tTRANS_SHARES\t" \
         "TRANS_SHARES_FN\tTRANS_PRICEPERSHARE\tTRANS_PRICEPERSHARE_FN\tTRANS_ACQUIRED_DISP_CD\t" \
         "SHRS_OWND_FOLWNG_TRANS\tDIRECT_INDIRECT_OWNERSHIP"  # fmt: skip
    row = "Common\t02-JAN-2020\tP\tfalse\t100\tF2\t10\tF10, F1\tA\t100\tD"
    tables = {
        "SUBMISSION.tsv": "ACCESSION_NUMBER\tFILING_DATE\tDOCUMENT_TYPE\tISSUERCIK\n"
                          "a\t03-JAN-2020\t4\t7\nb\t03-JAN-2020\t4\t8\n",
        "REPORTINGOWNER.tsv": "ACCESSION_NUMBER\tRPTOWNERCIK\tRPTOWNER_RELATIONSHIP\n"
                              "a\t1\tTenPercentOwner\nb\t2\tOfficer\n",
        "NONDERIV_TRANS.tsv": f"ACCESSION_NUMBER\t{fn}\na\t{row}\nb\t{row}\n",
        "FOOTNOTES.tsv": "ACCESSION_NUMBER\tFOOTNOTE_ID\tFOOTNOTE_TXT\n"
                         "a\tF1\tone\na\tF2\ttwo\na\tF3\tunused\na\tF10\tten\nb\tF1\tother\n",
    }  # fmt: skip
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, text in tables.items():
            archive.writestr(name, text)
    return out.getvalue()


def test_a_quarter_keeps_the_wanted_issuers_and_each_trade_s_own_footnotes(tmp_path):
    path = tmp_path / "2020q1_form345.zip"
    path.write_bytes(_zip())
    filings, notes = reader._quarter(path, {7})
    assert list(filings) == [7]
    assert [(f.accession, f.owners, f.large, len(f.trades)) for f in filings[7]] == [
        ("a", (1,), True, 1)]  # fmt: skip
    assert notes == {("a", "2020-01-02", 100.0, 10.0): "one | two | ten"}


def test_the_footnotes_of_a_form_4_s_xml_go_with_their_trade():
    assert reader.xml_notes(XML, "x") == {("x", "2026-12-18", 5.0, 126.0): "in the IPO"}


def test_saved_filings_load_as_they_were(tmp_path):
    filing = _filing(trades=[_trade()])
    path = tmp_path / "f.json"
    key = ("a", "2020-01-02", 100.0, 10.0)
    path.write_text(json.dumps({"filings": {7: [filing]}, "notes": [[*key, "text"]]}))
    assert reader.load(path) == ({7: [filing]}, {key: "text"})


def test_merck_reads_two_issuers_by_filing_date():
    found = reader.windows(["KOD", "MRK"])
    assert [cik for cik, _, _ in found["KOD"]] == [KOD]
    assert [(c, last) for c, _, last in found["MRK"]][0] == (64978, "2009-11-02")
    assert found["MRK"][1][:2] == (310158, "2009-11-03")


@pytest.mark.parametrize(("sale", "seller", "matched"), [
    (_trade("S"), 2, True), (_trade("S"), 1, False), (_trade("S", shares=99.0), 2, False),
    (_trade("S", price=9.0), 2, False), (_trade("S", day="2020-01-03"), 2, False)])  # fmt: skip
def test_a_sale_matches_when_another_owner_made_the_same_trade(sale, seller, matched):
    sales = [(_filing("s", (seller,)), sale)]
    found = study.flags(_trade(), 10.0, (1,), sales, None)
    assert found == (frozenset({study.MATCH}) if matched else frozenset())


@pytest.mark.parametrize(("price", "shares", "expected"), [
    (10.0, 100.0, set()), (8.99, 100.0, {study.PRICE}), (11.01, 100.0, {study.PRICE}),
    (11.004, 100.0, set()), (0.0, 100.0, set()), (10.0, 501.0, {study.VOLUME}),
    (12.0, 501.0, {study.PRICE, study.VOLUME})])  # fmt: skip
def test_a_purchase_is_flagged_against_the_day_s_bar(price, shares, expected):
    trade = _trade(shares=shares, price=price)
    assert study.flags(trade, price, (1,), [], (9.0, 11.0, 500.0)) == expected


@pytest.mark.parametrize(("notes", "expected"), [
    ("purchased in an underwritten public offering", study.OFFERING),
    ("for $10.00 per share in the IPO that closed", study.OFFERING),
    ("through a private placement, not an offering", study.OFFERING),
    ("pursuant to a stock purchase agreement", study.PRIVATE),
    ("The purchase price is the price of one Unit", study.PRIVATE),
    ("purchased in multiple transactions at prices ranging from", study.NEITHER),
    ("the Issuer's employee stock purchase plan", study.NEITHER), ("", study.NEITHER)])  # fmt: skip
def test_the_footnotes_say_where_the_shares_came_from(notes, expected):
    assert study.kind(notes) == expected


def test_a_hand_reading_adds_to_what_a_filing_states_and_corrects_it():
    silent = _purchase(accession="0001181431-10-050881")
    misread = _purchase("a private Australian company", accession="0000904454-12-000536")
    said = _purchase("a private placement")
    assert [study.stated(p) for p in (silent, misread, said)] == [
        study.NEITHER, study.NEITHER, study.PRIVATE]  # fmt: skip
    assert [study.source(p) for p in (silent, misread, said)] == [
        study.OFFERING, study.NEITHER, study.PRIVATE]  # fmt: skip


def test_the_removed_shares_are_summed_by_filing_date_and_leave_the_rest():
    found = [_purchase("an offering", shares=60.0), _purchase("an offering", shares=30.0),
             _purchase(shares=5.0), _purchase("an offering", ticker="OCUL")]  # fmt: skip
    drop = study.removed(found, ["KOD"], study.stated)
    assert drop == {(str(KOD), "2020-01-03"): 90.0}
    lines = [{"time": f"2020-01-0{d}T00:00:00+00:00", "values": {"buys": 95.0, "sells": 1.0}}
             for d in (3, 4)]  # fmt: skip
    less = study.without(lines, str(KOD), drop)
    assert [line["values"] for line in less] == [{"buys": 5.0, "sells": 1.0},
                                                 {"buys": 95.0, "sells": 1.0}]  # fmt: skip
    assert lines[0]["values"]["buys"] == 95.0
    assert study.without(lines, str(KOD), {(str(KOD), "2020-01-03"): 96.0})[0]["values"][
        "buys"] == 0.0  # fmt: skip


def test_the_gate_reads_a_filing_from_the_day_it_is_known_for_one_window():
    source = Source("sec-insiders", "7")
    # Known from Tuesday 2020-01-07, so the bar of that day is the first to read it.
    line = {"time": "2020-01-06T00:00:00+00:00",
            "values": {"buys": 5.0, "sells": 5.0, "ten_percent": 1.0,
                       "known": 1578355200.0}}  # fmt: skip
    days = [f"2020-01-{d:02d}" for d in (2, 3, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17)]
    one = study.gates({source: [line]}, days, [source], study.STRATEGY, 4)
    assert one == {"2020-01-03": False, "2020-01-10": True, "2020-01-17": False}
    net = study.gates({source: [line]}, days, [source], "biotech-insider-net-buyers", 4)
    assert not any(net.values())


def test_the_report_counts_each_ticker_and_lists_the_purchases_to_read():
    found = [_purchase("an offering"), _purchase(flags=[study.PRICE]), _purchase()]
    assert len(study.report(found, False)) == 1
    lines = study.report(found, True)
    assert lines[0].startswith("KOD: 3 purchases, 3 with a bar, 1 flagged")
    assert "stated {'offering': 1, 'neither': 2}" in lines[0]
    assert len(lines) == 3


def _zips(folder, *names):
    for name in names:
        (folder / f"{name}_form345.zip").write_bytes(_zip())
    return folder


def test_the_zips_are_read_from_the_first_quarter_with_no_gap(tmp_path):
    found, notes, last = reader.from_zips(_zips(tmp_path, "2006q1", "2006q2"), {7})
    assert ([f.accession for f in found[7]], last) == (["a", "a"], (2006, 2))
    assert list(notes.values()) == ["one | two | ten"]
    (tmp_path / "2006q1_form345.zip").unlink()
    with pytest.raises(FileNotFoundError, match="no 2006q1_form345.zip in "):
        reader.from_zips(tmp_path, {7})


def test_a_folder_with_no_zip_is_refused(tmp_path):
    with pytest.raises(FileNotFoundError, match="no 2006q1_form345.zip in "):
        reader.from_zips(tmp_path, {7})


def _edgar(monkeypatch):
    """EDGAR with one Form 4 of issuer 7, on 2026-12-22."""

    def from_filings(cik, missing, get, since):
        assert (list(missing), since) == ([(2026, 4)], "2026-10-01")
        if cik != 7:
            return []
        get("https://www.sec.gov/index/7")  # a page that isn't the filing
        data = get("https://www.sec.gov/Archives/edgar/data/7/000000000126000001/f.xml")
        return [insiders.parse_filing(data, "0000000001-26-000001", "2026-12-22")[1]]

    monkeypatch.setattr(insiders, "from_filings", from_filings)


def test_a_filing_from_edgar_brings_its_own_footnotes(monkeypatch):
    _edgar(monkeypatch)
    found, notes = reader.from_edgar({7, 8}, [(2026, 4)], lambda url: XML)
    assert ([f.accession for f in found[7]], found[8]) == (["0000000001-26-000001"], [])
    assert notes == {("0000000001-26-000001", "2026-12-18", 5.0, 126.0): "in the IPO"}
    assert reader.from_edgar({7}, [], lambda url: XML) == ({}, {})


def test_a_pull_joins_the_zips_and_edgar_in_one_file(tmp_path, monkeypatch):
    _edgar(monkeypatch)
    zipped = {7: [_filing(trades=[_trade()])]}
    monkeypatch.setattr(reader, "windows", lambda tickers: {"T": [(7, "", "9999-12-31")]})
    monkeypatch.setattr(reader, "from_zips", lambda zips, ciks: (
        zipped, {("a", "2020-01-02", 100.0, 10.0): "", ("b", "", 1.0, 1.0): "x"},
        (2026, 3)))  # fmt: skip
    monkeypatch.setattr(reader, "quarter_of", lambda day: (2026, 4))
    out = tmp_path / "new" / "filings.json"
    reader.pull(["T"], tmp_path, out, lambda url: XML)
    filings, notes = reader.load(out)
    assert [f.accession for f in filings[7]] == ["a", "0000000001-26-000001"]
    assert sorted(notes.values()) == ["in the IPO", "x"]  # a trade with no footnote is left out


def _bars(monkeypatch, lines):
    monkeypatch.setattr("open_familyoffice.store.store.Store.raw_records", lambda self, s: lines)


def _bar(day, split=0.0):
    return {"time": f"{day}T00:00:00+00:00", "seen_at": "2021-01-01T00:00:00+00:00",
            "values": {"Low": 9.0, "High": 11.0, "Close": 10.0, "Volume": 500.0,
                       "Stock Splits": split}}  # fmt: skip


def test_a_day_before_a_split_has_its_prices_and_volume_as_traded(tmp_path, monkeypatch):
    _bars(monkeypatch, [_bar("2020-01-02"), _bar("2020-01-03", split=2.0)])
    assert study.daily(tmp_path, "KOD") == {"2020-01-02": (18.0, 22.0, 250.0),
                                            "2020-01-03": (9.0, 11.0, 500.0)}  # fmt: skip


def test_each_purchase_is_read_once_from_the_issuer_of_its_date(tmp_path, monkeypatch):
    _bars(monkeypatch, [_bar("2020-01-02")])
    buy, sale = _trade(price=12.0), _trade("S", price=12.0)
    filings = {310158: [
        _filing("0", trades=[_trade(day="2009-10-01")], filed="2009-10-02"),  # Schering-Plough's
        _filing("a", trades=[buy, _trade(shares=0.0), _trade(day="2020-01-03", shares=7.0)]),
        _filing("b", trades=[buy], filed="2020-01-04"),  # the same trade again
        _filing("c", (2,), [sale])]}  # fmt: skip
    notes = {("a", "2020-01-02", 100.0, 12.0): "text"}
    found = study.purchases(filings, notes, tmp_path, ["MRK"])
    assert [(p.trade.shares, p.notes, p.barred, p.flags) for p in found] == [
        (100.0, "text", True, {study.MATCH, study.PRICE}), (7.0, "", False, set())]  # fmt: skip


def test_the_changed_weeks_are_counted_from_the_record_s_start(tmp_path, monkeypatch):
    unit = study.units.load().tickers["KOD"]
    prices = [{"time": f"{d}T00:00:00+00:00"} for d in ("2020-01-02", "2020-01-03", "2020-01-10")]
    line = {"time": "2020-01-03T00:00:00+00:00",
            "values": {"buys": 100.0, "sells": 0.0, "ten_percent": 1.0,
                       "known": 1578355200.0}}  # fmt: skip
    data = {unit.price("daily"): prices, Source("sec-insiders", str(KOD)): [line]}
    monkeypatch.setattr("open_familyoffice.strategies.records", lambda *a: data)
    real = study.units.load()
    held = real.strategies[study.STRATEGY]
    one = type("Unit", (), {"tickers": ["KOD"], "parameters": held.parameters})()
    monkeypatch.setattr(study.units, "load", lambda: type("Registry", (), {
        "tickers": real.tickers, "strategies": {study.STRATEGY: one}})())  # fmt: skip
    monkeypatch.setattr(study, "ROOT", tmp_path)
    (tmp_path / "backtests").mkdir()
    path = tmp_path / "backtests" / f"{study.STRATEGY}.json"
    path.write_text(json.dumps({"start": "2020-01-03T05:00:00+00:00"}))
    silent = _purchase(accession="0001181431-10-050881")
    assert study.changed(study.STRATEGY, tmp_path, [silent]) == [
        f"{study.STRATEGY} KOD: gate open in 1 of 2 weeks; without the stated: 0 changed []; "
        "without the all known: 1 changed ['2020-01-10', '2020-01-10']"]  # fmt: skip


def test_a_pull_with_no_folder_is_refused(capsys):
    with pytest.raises(SystemExit):
        study.main(["pull"])
    assert "pull needs --zips" in capsys.readouterr().err


@pytest.mark.parametrize(("stage", "expected"), [
    ("count", "KOD: 1 purchases"), ("gates", "gates of rule"),
    ("trial", "trial of rule all")])  # fmt: skip
def test_each_stage_prints_its_own_lines(stage, expected, monkeypatch, capsys):
    monkeypatch.setattr(study, "load", lambda path: ({}, {}))
    monkeypatch.setattr(study, "purchases", lambda *a: [_purchase()])
    monkeypatch.setattr(study, "changed", lambda strategy, *a: [f"gates of {strategy}"])
    monkeypatch.setattr(study, "trial", lambda strategy, root, found, run: [
        f"trial of {strategy} {run}"])  # fmt: skip
    study.main([stage, "--strategy", "rule", "--run", "all"])
    assert expected in capsys.readouterr().out
