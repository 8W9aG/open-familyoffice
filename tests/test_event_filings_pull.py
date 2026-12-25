"""The pull of the filings that mark an event (#3729)."""

# Reads data: units

import json
import sys
import urllib.error
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import event_filings_pull as pull  # noqa: E402

from open_familyoffice import units  # noqa: E402

HEADER = "SUBJECT COMPANY:\n COMPANY DATA:\n  CENTRAL INDEX KEY:   0000000007\nFILED BY:\n"
COVER = "<p>10,000,000 Shares</p><p>Acme Corp Common Stock</p>"


def _page(*rows):
    names = ("form", "acceptanceDateTime", "items", "accessionNumber", "primaryDocument")
    return {n: [r[k] for r in rows] for k, n in enumerate(names)}


PAGE = _page(
    ("8-K", "2020-02-03T21:30:00.000Z", "2.02,9.01", "a1", "a.htm"),
    ("8-K", "2007-02-03T21:30:00.000Z", "2.02", "a0", "a.htm"),
    ("10-K", "2020-02-04T21:30:00.000Z", "", "a2", "a.htm"),
    ("NT 10-Q", "2020-02-02T21:30:00.000Z", "", "a3", "a.htm"),
    ("SC 13D", "2020-02-05T21:30:00.000Z", "", "a4", "a.htm"),
    ("424B5", "2020-02-06T21:30:00.000Z", "", "a5", "a.htm"),
    ("424B5", "2020-02-07T21:30:00.000Z", "", "a6", ""),
)


def _get(sic="3711", header=HEADER, cover=COVER, calls=None):
    def get(url):
        if calls is not None:
            calls.append(url)
        if "submissions" in url:
            return json.dumps({"sic": sic, "filings": {"recent": PAGE, "files": []}}).encode()
        return (header if url.endswith(".txt") else cover).encode()

    return get


def test_only_the_wanted_forms_since_the_start_are_listed_in_utc():
    rows = list(pull.listed([PAGE], "3711"))
    assert [r["accession"] for r in rows] == ["a1", "a3", "a4", "a5", "a6"]
    assert rows[0]["accepted"] == "2020-02-03T21:30:00+00:00"
    assert (rows[0]["form"], rows[0]["items"]) == ("8-K", ["2.02", "9.01"])


@pytest.mark.parametrize(("sic", "is_finance"), [("6021", True), ("6770", True), ("6510", False),
                                                 ("3711", False), ("", False)])  # fmt: skip
def test_a_finance_company_s_prospectuses_are_left_out(sic, is_finance):
    assert pull.finance(sic) is is_finance
    assert pull.wanted("424B2", sic) is not is_finance
    assert pull.wanted("8-K", sic)


def test_a_cover_sells_shares_only_when_it_names_no_other_security():
    assert pull.sells_shares("10,000,000 Shares Acme Corp Common Stock")
    assert pull.sells_shares("5,000,000 shares of Class A stock")
    assert not pull.sells_shares("$500,000,000 3.2% Notes due 2030. Our common stock trades")
    assert not pull.sells_shares("Depositary Shares, each 1/40th of a share of Preferred Stock")
    assert not pull.sells_shares("x" * pull.COVER + " shares of common stock")


def test_a_stake_counts_only_when_the_company_is_its_subject():
    calls: list[str] = []
    stakes = [
        r["accession"]
        for r in pull.company(7, _get(calls=calls), {})[1]
        if r["form"] in pull.STAKES
    ]
    assert stakes == ["a4"]
    assert "https://www.sec.gov/Archives/edgar/data/7/a4/a4.txt" in calls
    assert all(r["form"] not in pull.STAKES for r in pull.company(8, _get(), {})[1])


def test_a_company_s_rows_are_in_time_order_and_use_the_answers_kept():
    answers: dict[str, bool] = {}
    sic, rows = pull.company(7, _get(), answers)
    assert sic == "3711"
    assert [r["accession"] for r in rows] == ["a3", "a1", "a4", "a5"]
    assert answers == {"7/a4": True, "7/a5": True, "7/a6": False}
    calls: list[str] = []
    again = pull.company(7, _get(calls=calls), {**answers, "7/a5": False})[1]
    assert [r["accession"] for r in again] == ["a3", "a1", "a4"]
    assert len(calls) == 2  # the submissions only


def test_a_document_that_is_gone_is_no_event_and_another_error_is_raised():
    def broken(code):
        def get(url):
            raise urllib.error.HTTPError(url, code, "x", None, None)

        return get

    row = {"form": "424B5", "accession": "a-5", "document": "a.htm"}
    assert pull.counts(row, 7, broken(404)) is False
    with pytest.raises(urllib.error.HTTPError) as caught:
        pull.counts(row, 7, broken(500))
    assert caught.value.__notes__ == [
        "424B5 of CIK 7: https://www.sec.gov/Archives/edgar/data/7/a5/a.htm"]  # fmt: skip


def test_the_pull_writes_a_file_a_company_and_keeps_its_answers(tmp_path):
    said: list[str] = []
    assert pull.pull(tmp_path, [7, 8], _get(), said.append) == 7
    rows = [json.loads(x) for x in (tmp_path / pull.FOLDER / "7.jsonl").read_text().splitlines()]
    assert [r["sic"] for r in rows] == ["3711"] * 4
    assert said == [f"7 filings of 2 companies under {tmp_path / pull.FOLDER}"]
    calls: list[str] = []
    pull.pull(tmp_path, [7, 8], _get(calls=calls), said.append)
    assert all("submissions" in c for c in calls)


def test_the_pull_can_start_later_with_more_readers(tmp_path):
    pull.pull(tmp_path / "all", [7, 8], _get(), lambda _: None)
    pull.pull(tmp_path / "late", [7, 8], _get(), lambda _: None, start="2020-02-04", workers=2)
    for cik in (7, 8):
        every, late = ((tmp_path / d / pull.FOLDER / f"{cik}.jsonl").read_text().splitlines()
                       for d in ("all", "late"))  # fmt: skip
        assert late == [x for x in every if json.loads(x)["accepted"] >= "2020-02-04"]
        assert 0 < len(late) < len(every)


def test_the_limit_keeps_a_gap_between_requests(monkeypatch):
    slept: list[float] = []
    monkeypatch.setattr(pull.time, "sleep", slept.append)
    monkeypatch.setattr(pull.time, "monotonic", lambda: 100.0)
    read = pull.limited(lambda url: url.encode(), 0.5)
    assert read("a") == b"a"
    read("b")
    assert slept == [0.0, 0.5]


def test_the_companies_come_from_the_registry_and_main_pulls_them(tmp_path, monkeypatch):
    numbers = pull.ciks(units.load())
    assert 320193 in numbers
    assert numbers == sorted(set(numbers))
    monkeypatch.setattr(pull, "ciks", lambda registry: [7])
    monkeypatch.setattr(pull.fetchers, "_sec", _get())
    monkeypatch.setattr(pull, "GAP", 0.0)
    pull.main(["--root", str(tmp_path)])
    assert (tmp_path / pull.FOLDER / "7.jsonl").is_file()
