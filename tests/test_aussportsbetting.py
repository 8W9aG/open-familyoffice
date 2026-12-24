"""aussportsbetting's AFL spreadsheet, read into the AFL match rows (#3507).

The site's terms forbid making its data available elsewhere. So the workbooks here are made
up, in the file's layout: a note row, the header row, then one row for each match.
"""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest
from click.testing import CliRunner

from open_familyoffice.betting import betting
from open_familyoffice.cli import main
from open_familyoffice.data import aussportsbetting
from open_familyoffice.data.markets import afl, football
from tests.test_aqr import workbook

PULLED = datetime(2026, 12, 18, 9, tzinfo=UTC)
IMPORTED = datetime(2026, 12, 19, 9, tzinfo=UTC)
HEADER = ["Date", "Kick Off (local)", "Home Team", "Away Team", "Venue", "Home Score",
          "Away Score", "Play Off Game?", "Home Goals", "Home Behinds", "Away Goals",
          "Away Behinds", "Home Odds", "Away Odds", "Bookmakers Surveyed"]  # fmt: skip
SIDES = ("Home Odds", "Away Odds", "Home Line", "Away Line", "Home Line Odds", "Away Line Odds",
         "Total Score", "Total Score Over", "Total Score Under")  # fmt: skip
for _side in SIDES:
    HEADER += [f"{_side} {stage}" for stage in ("Open", "Min", "Max", "Close")]
HEADER.append("Notes")


def _letters(i):
    """The column letters of the 0-based column i, such as 0 -> A and 26 -> AA."""
    return chr(65 + i) if i < 26 else "A" + chr(65 + i - 26)


def _serial(day):
    """The workbook's day number of a date."""
    return str((day - aussportsbetting.EPOCH).days)


def _row(number, cells):
    """One sheet row, from each column name's value."""
    out = []
    for i, name in enumerate(HEADER):
        if (value := cells.get(name)) is not None:
            out.append((f"{_letters(i)}{number}", str(value), isinstance(value, str)))
    return out


def _sheet(*matches):
    """A workbook in the file's layout, with a blank row after the first match."""
    rows = [[("M1", "Odds Portal", True)],
            [(f"{_letters(i)}2", name, True) for i, name in enumerate(HEADER)]]  # fmt: skip
    for n, cells in enumerate(matches, start=3):
        rows.append(_row(n, cells))
        if n == 3:
            rows.append([])
    return workbook(rows, sheet="Data")


def _full(day, home, away, **extra):
    """A match row with every price, as the sheet gives it from 2013."""
    cells = {"Date": float(_serial(day)), "Kick Off (local)": 0.8125, "Home Team": home,
             "Away Team": away, "Home Odds": 1.8, "Away Odds": 2.05,
             "Bookmakers Surveyed": 6}  # fmt: skip
    prices = {"Home Odds": (1.85, 1.7, 1.9, 1.75), "Away Odds": (1.95, 1.9, 2.15, 2.1),
              "Home Line": (-3.5, -6.5, -2.5, -5.5), "Away Line": (3.5, 2.5, 6.5, 5.5),
              "Home Line Odds": (1.9, 1.95, 1.85, 1.9), "Away Line Odds": (1.9, 1.85, 1.95, 1.9),
              "Total Score": (170.5, 165.5, 174.5, 168.5),
              "Total Score Over": (1.9, 1.8, 2.0, 1.85),
              "Total Score Under": (1.9, 2.0, 1.8, 1.95)}  # fmt: skip
    for side, values in prices.items():
        stages = zip(("Open", "Min", "Max", "Close"), values, strict=True)
        cells |= {f"{side} {s}": v for s, v in stages}
    return cells | extra


OLD = {"Date": _serial(date(2009, 6, 19)), "Home Team": "Essendon", "Away Team": "Melbourne",
       "Home Odds": 1.24, "Away Odds": 3.93, "Bookmakers Surveyed": 5}  # fmt: skip


def _afl_row(day, home, away, odds=None):
    """An AFL Tables match row, as afl.rows gives it."""
    return {"division": afl.DIVISION, "season": str(day.year), "date": day.isoformat(),
            "kickoff": None, "home": home, "away": away, "home_goals": 90, "away_goals": 80,
            "home_quarters": [], "away_quarters": [], "venue": "M.C.G.", "attendance": None,
            "final": False, "odds": odds or {}}  # fmt: skip


def test_a_row_gives_pinnacle_prices_before_april_2018_and_bet365_prices_from_then():
    before = _full(
        date(2018, 4, 1),
        "Brisbane",
        "GWS Giants",
        Notes="Data supply issue.  Closing figures aren't reliable.",
    )
    found = aussportsbetting.read(_sheet(before, _full(date(2018, 4, 2), "Sydney", "Geelong"), OLD))
    assert [m["date"] for m in found] == ["2018-04-01", "2018-04-02", "2009-06-19"]
    first, second, old = found
    assert (first["home"], first["away"]) == ("Brisbane Lions", "Greater Western Sydney")
    assert first["odds"]["PS.pre.H"] == 1.85 and first["odds"]["PS.closing.A"] == 2.1
    assert first["odds"]["PS.min.H_line"] == -6.5 and first["odds"]["PS.max.A_line_odds"] == 1.95
    assert first["odds"]["PS.closing.total"] == 168.5 and first["odds"]["PS.pre.under"] == 1.9
    assert first["odds"]["Avg.closing.H"] == 1.8 and first["odds"]["Avg.closing.A"] == 2.05
    assert len(first["odds"]) == 2 + 9 * 4  # the average's two, and 9 columns at 4 stages
    assert first["odds_bookmakers"] == 6
    assert first["odds_note"] == "Data supply issue.  Closing figures aren't reliable."
    assert second["odds"]["B365.pre.H"] == 1.85 and "PS.pre.H" not in second["odds"]
    assert second["odds_note"] is None
    assert old["odds"] == {"Avg.closing.H": 1.24, "Avg.closing.A": 3.93}  # before 2013
    assert old["odds_bookmakers"] == 5


def test_a_row_with_no_bookmaker_count_keeps_none():
    found = aussportsbetting.read(_sheet({**OLD, "Bookmakers Surveyed": None}))
    assert found[0]["odds_bookmakers"] is None


def test_cloudflares_challenge_page_in_place_of_the_file_fails_with_a_clear_message():
    page = b"<!DOCTYPE html><html><head><title>Just a moment...</title></head></html>"
    message = "not a workbook.*Cloudflare.*gives an HTML page: download the file again in a browser"
    with pytest.raises(ValueError, match=message):
        aussportsbetting.read(page)


def test_a_sheet_with_only_the_needed_columns_gives_matches_with_no_prices():
    data = workbook([[("A1", "Date", True), ("B1", "Home Team", True), ("C1", "Away Team", True)],
                     [("A2", _serial(date(2010, 1, 1)), False), ("B2", "Sydney", True),
                      ("C2", "Carlton", True)]], sheet="Data")  # fmt: skip
    assert aussportsbetting.read(data) == [
        {"date": "2010-01-01", "home": "Sydney", "away": "Carlton", "odds": {},
         "odds_bookmakers": None, "odds_note": None}]  # fmt: skip


def test_a_sheet_with_no_header_row_fails():
    data = workbook([[("A1", "Date", True), ("B1", "Home Team", True)]], sheet="Data")
    with pytest.raises(ValueError, match="no header row"):
        aussportsbetting.read(data)


def test_every_afl_tables_club_has_a_name_in_the_sheet():
    assert set(aussportsbetting.TEAMS.values()) == set(afl.ODDS_API_TEAMS)
    assert aussportsbetting.team("GWS Giants") == "Greater Western Sydney"
    with pytest.raises(ValueError, match="Fitzroy"):
        aussportsbetting.team("Fitzroy")


def test_the_join_takes_the_same_date_then_one_day_either_side_and_lists_the_rest():
    sheet = [
        {"date": "2024-03-07", "home": "Sydney", "away": "Melbourne", "odds": {"PS.pre.H": 1.5},
         "odds_bookmakers": 6, "odds_note": None},
        {"date": "2026-08-29", "home": "Western Bulldogs", "away": "Collingwood",
         "odds": {"B365.pre.H": 1.95}, "odds_bookmakers": 6, "odds_note": None},
        {"date": "2024-05-02", "home": "Geelong", "away": "Carlton", "odds": {},
         "odds_bookmakers": None, "odds_note": None},  # AFL Tables has a row a day each side
        {"date": "2024-06-01", "home": "Richmond", "away": "Essendon", "odds": {},
         "odds_bookmakers": None, "odds_note": None},  # no AFL Tables row
    ]  # fmt: skip
    tables = [
        {**_afl_row(date(2024, 3, 7), "Sydney", "Melbourne", {"Other.pre.H": 1.6}), "pulled": "x"},
        _afl_row(date(2026, 8, 28), "Western Bulldogs", "Collingwood"),
        _afl_row(date(2024, 5, 1), "Geelong", "Carlton"),
        _afl_row(date(2024, 5, 3), "Geelong", "Carlton"),
        _afl_row(date(2024, 6, 1), "Essendon", "Richmond"),  # the teams the other way round
    ]
    joined, missing = aussportsbetting.join(sheet, tables)
    expected = [("2024-03-07", "Sydney"), ("2026-08-28", "Western Bulldogs")]
    assert [(r["date"], r["home"]) for r in joined] == expected
    assert "pulled" not in joined[0]
    assert joined[0]["odds"] == {"Other.pre.H": 1.6, "PS.pre.H": 1.5}
    assert joined[0]["odds_bookmakers"] == 6 and joined[0]["odds_note"] is None
    assert joined[0]["home_goals"] == 90  # AFL Tables' fields stay
    assert joined[1]["odds"] == {"B365.pre.H": 1.95}
    assert missing == ["2024-05-02 Geelong v Carlton", "2024-06-01 Richmond v Essendon"]


def _store(tmp_path):
    """A store with two AFL Tables rows, and the sheet in its inbox."""
    football.save(tmp_path, afl.DIVISION, [_afl_row(date(2018, 4, 1), "Brisbane Lions",
                                                    "Greater Western Sydney"),
                                           _afl_row(date(2009, 6, 19), "Essendon", "Melbourne")],
                  PULLED)  # fmt: skip
    inbox = tmp_path / aussportsbetting.INBOX
    inbox.mkdir(parents=True)
    sheet = _sheet(_full(date(2018, 4, 1), "Brisbane", "GWS Giants"), OLD,
                   {**OLD, "Date": _serial(date(2010, 1, 1))})  # fmt: skip
    (inbox / aussportsbetting.FILE).write_bytes(sheet)
    return inbox / aussportsbetting.FILE


def test_an_import_keeps_the_prices_in_the_afl_rows_from_its_time_on(tmp_path):
    path = _store(tmp_path)
    found, kept, missing = aussportsbetting.import_file(tmp_path, path, IMPORTED)
    assert (found, kept, missing) == (3, 2, ["2010-01-01 Essendon v Melbourne"])
    assert all(r["odds"] == {} for r in football.read(tmp_path, afl.DIVISION, PULLED))
    rows = football.read(tmp_path, afl.DIVISION, IMPORTED)
    assert rows[0]["odds"]["PS.pre.H"] == 1.85 and rows[0]["pulled"] == IMPORTED.isoformat()
    assert rows[1]["odds"] == {"Avg.closing.H": 1.24, "Avg.closing.A": 3.93}
    assert aussportsbetting.import_file(tmp_path, path, IMPORTED)[1] == 0  # nothing new


def test_the_blind_view_keeps_only_the_open_prices(tmp_path):
    aussportsbetting.import_file(tmp_path, _store(tmp_path), IMPORTED)
    match = betting.from_row(football.read(tmp_path, afl.DIVISION, IMPORTED)[0]).blind()
    assert match.odds and all(".pre." in k for k in match.odds)
    assert match.odds["PS.pre.H"] == 1.85 and "PS.min.H" not in match.odds


def test_an_import_needs_the_afl_tables_rows(tmp_path):
    with pytest.raises(FileNotFoundError, match="AFL"):
        aussportsbetting.import_file(tmp_path, tmp_path / "afl.xlsx", IMPORTED)


def test_a_later_afl_tables_pull_keeps_the_imported_prices(tmp_path, monkeypatch):
    aussportsbetting.import_file(tmp_path, _store(tmp_path), IMPORTED)
    later = datetime(2026, 12, 20, tzinfo=UTC)
    changed = {
        **_afl_row(date(2018, 4, 1), "Brisbane Lions", "Greater Western Sydney"),
        "home_goals": 91,
    }  # a corrected result, so the pull keeps a new row
    same = _afl_row(date(2018, 4, 1), "Brisbane Lions", "Greater Western Sydney")
    monkeypatch.setattr(afl, "rows", lambda text, season: [same])
    unchanged = afl.pull(tmp_path, [2018], get=lambda year: "", clock=lambda: later)
    assert unchanged == ["AFL 2018: 1 matches, 0 new or changed"]  # the kept prices are no change
    monkeypatch.setattr(afl, "rows", lambda text, season: [changed])
    lines = afl.pull(tmp_path, [2018], get=lambda year: "", clock=lambda: later)
    assert lines == ["AFL 2018: 1 matches, 1 new or changed"]
    row = football.read(tmp_path, afl.DIVISION, later)[0]
    assert row["home_goals"] == 91 and row["pulled"] == later.isoformat()
    assert row["odds"]["PS.pre.H"] == 1.85 and row["odds_bookmakers"] == 6
    assert "odds_note" in row and row["odds_note"] is None


def test_the_command_reads_the_file_into_the_store(tmp_path):
    path = _store(tmp_path)
    result = CliRunner().invoke(main, ["aussportsbetting", str(path), "--store", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == [
        "3 matches in the sheet, 2 rows new or changed",
        "no AFL Tables row: 2010-01-01 Essendon v Melbourne",
    ]


def test_the_inbox_is_under_the_datasets_id():
    assert str(aussportsbetting.INBOX) == "inbox/aussportsbetting"
