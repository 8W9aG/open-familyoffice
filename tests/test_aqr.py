"""AQR's data library, read from workbooks built here (#602).

AQR's terms forbid publishing its data, so no test uses AQR's own file.
"""

import io
import tracemalloc
import zipfile
from datetime import timedelta

import pytest

from open_familyoffice.data.markets import aqr, fetchers, web
from open_familyoffice.store.store import Bar

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def workbook(rows, sheet="QMJ Factors", target="worksheets/sheet1.xml", shared=True):
    """A workbook of one sheet. Each row is a list of (reference, text, is_string)."""
    strings = []
    xml_rows = []
    for row in rows:
        cells = []
        for ref, text, is_string in row:
            if text is None:
                cells.append(f'<c r="{ref}"/>')
            elif is_string and shared:
                strings.append(text)
                cells.append(f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>')
            else:
                cells.append(f'<c r="{ref}"><v>{text}</v></c>')
        xml_rows.append(f"<row>{''.join(cells)}</row>")
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets>'
                   f'<sheet name="Notes" r:id="rId2"/><sheet name="{sheet}" r:id="rId1"/>'
                   "</sheets></workbook>")  # fmt: skip
        z.writestr("xl/_rels/workbook.xml.rels",
                   f'<Relationships><Relationship Id="rId1" Target="{target}"/>'
                   '<Relationship Id="rId2" Target="worksheets/sheet2.xml"/>'
                   "</Relationships>")  # fmt: skip
        z.writestr(target.lstrip("/") if target.startswith("/") else f"xl/{target}",
                   f'<worksheet xmlns="{MAIN}"><sheetData>{"".join(xml_rows)}</sheetData>'
                   "</worksheet>")  # fmt: skip
        empty = f'<worksheet xmlns="{MAIN}"><sheetData/></worksheet>'
        z.writestr("xl/worksheets/sheet2.xml", empty)
        if strings:
            items = "".join(f"<si><t>{s}</t></si>" for s in strings)
            z.writestr("xl/sharedStrings.xml", f'<sst xmlns="{MAIN}">{items}</sst>')
    return out.getvalue()


SHEET = [
    [("A1", "AQR Capital Management, LLC", True)],
    [("A2", None, False), ("B2", "Copyright notes", True), ("C2", "12/31/1956", True)],
    [("A3", "06/30/1957", True), ("D3", "9.0", False)],  # a dated note above the header
    [("A4", "DATE", True), ("B4", "USA", True), ("D4", "Global", True)],
    [("A5", "07/31/1957", True), ("B5", "", True), ("D5", "0.5", False)],
    [],  # a blank row between two months
    [("A6", "08/31/1957", True), ("B6", "0.0125", False), ("D6", "-0.25", False)],
    [("A7", "09/30/1957", True), ("D7", "0.125", False)],
    [],
    [("A9", "Please see the disclosures", True), ("B9", "1.0", False)],
]


def test_a_column_is_read_as_monthly_bars_below_the_notes():
    rows = aqr.cells(workbook(SHEET), "QMJ Factors")
    assert aqr.bars(rows, "Global") == [
        Bar("1957-07-31T00:00:00+00:00", {"value": 0.5}),
        Bar("1957-08-31T00:00:00+00:00", {"value": -0.25}),
        Bar("1957-09-30T00:00:00+00:00", {"value": 0.125}),
    ]
    # An empty cell, and a missing one, are left out; so is the note below the data.
    assert aqr.bars(rows, "USA") == [Bar("1957-08-31T00:00:00+00:00", {"value": 0.0125})]


def test_the_cells_keep_each_column_s_letters_and_skip_cells_with_no_value():
    rows = aqr.cells(workbook(SHEET), "QMJ Factors")
    assert rows[1] == {"B": "Copyright notes", "C": "12/31/1956"}  # A has no value
    assert rows[3] == {"A": "DATE", "B": "USA", "D": "Global"}
    assert rows[5] == {} and rows[8] == {}


def test_a_workbook_with_inline_values_and_no_shared_strings_is_read():
    rows = [[("A1", "1", False)], [("AX12", "2.5", False)]]
    assert aqr.cells(workbook(rows, shared=False), "QMJ Factors") == [{"A": "1"}, {"AX": "2.5"}]


def test_a_shared_string_in_several_runs_is_joined():
    rich = "<si>\n <r><t>Qual</t></r>\n <r><t>ity</t></r>\n</si>"
    data = workbook([[("A1", "x", True)]])
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as old, zipfile.ZipFile(out, "w") as new:
        for item in old.infolist():
            body = old.read(item)
            if item.filename == "xl/sharedStrings.xml":
                body = f'<sst xmlns="{MAIN}">{rich}</sst>'.encode()
            new.writestr(item, body)
    assert aqr.cells(out.getvalue(), "QMJ Factors") == [{"A": "Quality"}]


def test_a_sheet_target_from_the_root_is_found():
    data = workbook(SHEET, target="/xl/worksheets/sheet9.xml")
    assert aqr.cells(data, "QMJ Factors")[3]["D"] == "Global"


def test_an_unknown_sheet_is_refused_with_the_workbook_s_sheets():
    want = "^no sheet 'VME Factors': the workbook has Notes, QMJ Factors$"
    with pytest.raises(ValueError, match=want):
        aqr.cells(workbook(SHEET), "VME Factors")


def test_a_part_over_the_cap_is_refused(monkeypatch):
    monkeypatch.setattr(aqr, "MAX", 100)
    with pytest.raises(ValueError, match="^xl/workbook.xml: the part is over 100 bytes$"):
        aqr.cells(workbook(SHEET), "QMJ Factors")


def test_a_part_that_states_a_false_size_is_not_unpacked_whole():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("part", bytes(20_000_000))
    archive = zipfile.ZipFile(io.BytesIO(out.getvalue()))
    archive.getinfo("part").file_size = 1000
    tracemalloc.start()
    with pytest.raises(zipfile.BadZipFile):
        aqr._part(archive, "part")
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert peak < 2_000_000


def test_a_part_at_the_cap_is_read(monkeypatch):
    data = workbook(SHEET)
    biggest = max(i.file_size for i in zipfile.ZipFile(io.BytesIO(data)).infolist())
    monkeypatch.setattr(aqr, "MAX", biggest)
    assert aqr.cells(data, "QMJ Factors")


def test_a_sheet_with_no_date_row_or_no_such_column_is_refused():
    with pytest.raises(ValueError, match="^no header row: an AQR sheet's starts with DATE$"):
        aqr.bars([{"A": "notes"}], "USA")
    rows = aqr.cells(workbook(SHEET), "QMJ Factors")
    with pytest.raises(ValueError, match="^no column 'JPN': the file has USA, Global$"):
        aqr.bars(rows, "JPN")


# The fetcher


@pytest.fixture
def aqr_site(monkeypatch):
    requests = []

    def urlopen(request, timeout):
        requests.append((request, timeout))
        return io.BytesIO(workbook(SHEET, sheet="VME Factors"))

    monkeypatch.setattr(aqr.urllib.request, "urlopen", urlopen)
    return requests


def test_the_fetcher_reads_the_file_with_a_generic_client_name(aqr_site):
    assert fetchers.FETCHERS["aqr-data-library"] is aqr.fetch
    assert len(aqr.fetch("vme.Global", "monthly", "1957-08-31")) == 3  # every pull reads it all
    [(request, timeout)] = aqr_site
    assert request.full_url == aqr.URL + "Value-and-Momentum-Everywhere-Factors-Monthly.xlsx"
    assert request.get_header("User-agent") == web.AGENT and timeout == 60
    assert fetchers.BACKFILL["aqr-data-library"] == timedelta(days=70)


def test_a_symbol_outside_the_files_is_refused_before_any_request(aqr_site):
    with pytest.raises(ValueError, match="^tsm.USA: the file must be one of qmj, vme, bab$"):
        aqr.fetch("tsm.USA", "monthly", None)
    assert aqr_site == []
    with pytest.raises(ValueError, match="^no column 'Global.x'"):  # the file is before the dot
        aqr.fetch("vme.Global.x", "monthly", None)


def test_a_download_over_the_cap_is_refused(aqr_site, monkeypatch):
    data = workbook(SHEET, sheet="VME Factors")
    monkeypatch.setattr(aqr, "MAX", len(data) - 1)
    want = f"^vme.Global: the reply is over {len(data) - 1} bytes$"
    with pytest.raises(ValueError, match=want):
        aqr.fetch("vme.Global", "monthly", None)
    monkeypatch.setattr(aqr, "MAX", len(data))
    assert aqr.fetch("vme.Global", "monthly", None)


def test_bab_reads_betting_against_beta_s_own_sheet(monkeypatch):
    asked = []

    def urlopen(request, timeout):
        asked.append(request.full_url)
        return io.BytesIO(workbook(SHEET, sheet="BAB Factors"))

    monkeypatch.setattr(aqr.urllib.request, "urlopen", urlopen)
    assert aqr.fetch("bab.USA", "monthly", None) == [
        Bar("1957-08-31T00:00:00+00:00", {"value": 0.0125})]  # fmt: skip
    assert asked == [aqr.URL + "Betting-Against-Beta-Equity-Factors-Monthly.xlsx"]


def test_a_download_that_was_cut_short_is_refused(monkeypatch):
    reply = io.BytesIO(b"PK")
    reply.length = 7  # what http.client still expects
    monkeypatch.setattr(aqr.urllib.request, "urlopen", lambda request, timeout: reply)
    with pytest.raises(ValueError, match="^vme.Global: the reply was cut short, 7 bytes"):
        aqr.fetch("vme.Global", "monthly", None)
