"""optionsDX's option chains, read into the private store (#240)."""

# Reads data: tests/fixtures

import os
import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest
from click.testing import CliRunner

from open_familyoffice.cli import main
from open_familyoffice.data.markets import optionsdx
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

SAMPLE = Path(__file__).parent / "fixtures" / "optionsdx" / "spy_eod_202301.txt"
HEADER = "[QUOTE_UNIXTIME], [UNDERLYING_LAST], [EXPIRE_DATE], [STRIKE], [C_BID], [P_ASK]"


def test_a_file_gives_one_series_per_expiry_with_each_strike_and_side():
    series = optionsdx.read(SAMPLE)
    assert list(series) == ["SPY 2023-01-20", "SPY 2023-02-17"]
    first, second = series["SPY 2023-01-20"]
    assert first.time == "2023-01-03T21:00:00+00:00" and second.time == "2023-01-04T21:00:00+00:00"
    assert first.values["underlying"] == 380.82
    assert first.values["C 375 bid"] == 9.0 and first.values["P 385 ask"] == 8.6
    assert first.values["C 375 delta"] == 0.62 and first.values["P 375 iv"] == 0.23
    assert "P 375 volume" not in first.values  # a blank cell is left out
    assert "C 375 size" not in first.values  # "1 x 1" is not a number
    feb = series["SPY 2023-02-17"][0].values
    assert "C 380 volume" not in feb and feb["P 380 volume"] == 5.0


def test_every_field_of_a_side_is_read():
    assert optionsdx.FIELDS == {"BID": "bid", "ASK": "ask", "LAST": "last", "VOLUME": "volume",
                                "IV": "iv", "DELTA": "delta", "GAMMA": "gamma", "VEGA": "vega",
                                "THETA": "theta", "RHO": "rho"}  # fmt: skip
    path = SAMPLE.parent / "qqq_eod.csv"
    names = ", ".join(f"[C_{c}]" for c in optionsdx.FIELDS)
    values = ", ".join(str(i + 1) for i in range(len(optionsdx.FIELDS)))
    try:
        path.write_text(
            f"[QUOTE_UNIXTIME], [EXPIRE_DATE], [STRIKE], {names}\n0, 2023-01-20, 1.5, {values}\n"
        )
        (bar,) = optionsdx.read(path)["QQQ 2023-01-20"]
    finally:
        path.unlink()
    assert bar.values == {
        f"C 1.5 {f}": float(i + 1) for i, f in enumerate(optionsdx.FIELDS.values())
    }
    assert bar.time == "1970-01-01T00:00:00+00:00"


@pytest.mark.parametrize(
    "row",
    ["1672779600, 380.0, 2023-01-20, , 1.0, 1.0", ", 380.0, 2023-01-20, 375, 1.0, 1.0",
     "1672779600, 380.0, , 375, 1.0, 1.0", "nan, 380.0, 2023-01-20, 375, 1.0, 1.0"],
)  # fmt: skip
def test_a_row_without_its_time_expiry_or_strike_is_refused(tmp_path, row):
    path = tmp_path / "spy_eod.txt"
    path.write_text(f"{HEADER}\n{row}\n")
    with pytest.raises(ValueError, match="spy_eod.txt line 2: no quote time, expiry or strike"):
        optionsdx.read(path)


def test_an_empty_file_and_a_row_without_a_price_are_read(tmp_path):
    empty = tmp_path / "spy_eod.txt"
    empty.write_text("")
    assert optionsdx.read(empty) == {}
    path = tmp_path / "spy_x.txt"
    path.write_text(f"{HEADER}\n1672779600, , 2023-01-20, 375, inf, 2.0\n")
    (bar,) = optionsdx.read(path)["SPY 2023-01-20"]
    assert bar.values == {"P 375 ask": 2.0}


def _inbox(tmp_path, when):
    folder = tmp_path / "inbox"
    folder.mkdir()
    copy = folder / SAMPLE.name
    shutil.copy(SAMPLE, copy)
    os.utime(copy, (when.timestamp(), when.timestamp()))
    (folder / "notes.md").write_text("not a data file")
    return folder


def test_a_folder_is_recorded_as_seen_when_downloaded_and_only_once(tmp_path):
    when = datetime(2026, 11, 28, 9, 30, tzinfo=UTC)
    folder = _inbox(tmp_path, when)
    store = Store(tmp_path / "store")
    assert optionsdx.import_folder(store, folder) == (3, 0)
    records = store.records(Source("optionsdx", "SPY 2023-01-20"))
    assert {r["seen_at"] for r in records} == {when.isoformat()}
    pulls = store.pulls()
    assert [(p["symbol"], p["status"], p["new"]) for p in pulls] == [
        ("SPY 2023-01-20", "ok", 2), ("SPY 2023-02-17", "ok", 1)]  # fmt: skip
    assert pulls[0]["at"] == when.isoformat() and pulls[0]["dataset"] == "optionsdx"
    assert optionsdx.import_folder(store, folder) == (0, 0)


def test_a_later_file_that_changes_a_quote_adds_a_revision(tmp_path):
    folder = _inbox(tmp_path, datetime(2026, 11, 28, tzinfo=UTC))
    store = Store(tmp_path / "store")
    optionsdx.import_folder(store, folder)
    later = folder / "spy_eod_202301_v2.TXT"
    later.write_text(SAMPLE.read_text().replace("9.0, 9.2, 375.0", "9.05, 9.2, 375.0"))
    assert optionsdx.import_folder(store, folder) == (0, 1)
    last = store.pulls()[-2]  # the later file's pull of the changed series
    assert (last["symbol"], last["new"], last["revised"]) == ("SPY 2023-01-20", 0, 1)


def test_a_missing_folder_records_nothing(tmp_path):
    assert optionsdx.import_folder(Store(tmp_path), tmp_path / "absent") == (0, 0)


def test_the_command_imports_a_folder(tmp_path):
    folder = _inbox(tmp_path, datetime(2026, 11, 28, tzinfo=UTC))
    result = CliRunner().invoke(
        main, ["import-optionsdx", str(folder), "--store", str(tmp_path / "s")]
    )
    assert result.exit_code == 0 and result.output == "3 new and 0 revised values\n"


def test_the_inbox_is_on_the_volume_under_the_store():
    assert Path("inbox") / "optionsdx" == optionsdx.INBOX and optionsdx.DATASET == "optionsdx"
    assert optionsdx.SUFFIXES == (".txt", ".csv")


def test_a_short_row_reads_the_cells_it_has(tmp_path):
    path = tmp_path / "spy_eod.txt"
    path.write_text(f"{HEADER}\n1672779600, 380.0, 2023-01-20, 375, 1.5\n")
    (bar,) = optionsdx.read(path)["SPY 2023-01-20"]
    assert bar.values == {"underlying": 380.0, "C 375 bid": 1.5}


def test_a_header_loses_only_its_brackets_and_spaces():
    assert optionsdx._header(" [C_BID]") == "C_BID"
    assert optionsdx._header("STRIKE") == "STRIKE"
