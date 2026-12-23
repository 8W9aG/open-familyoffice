"""tennis-data.co.uk's workbooks, read into the ATP match rows (#3930).

The site's terms keep its files private. So the workbooks here are made up, in the files' layout.
"""

from __future__ import annotations

import io
from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from open_familyoffice.cli import main
from open_familyoffice.data import atp
from open_familyoffice.data import tennis_data as td
from open_familyoffice.data.markets import football
from tests.test_aqr import workbook

PULLED = datetime(2026, 12, 24, 9, tzinfo=UTC)
HEADER = ["ATP", "Location", "Tournament", "Date", "Series", "Court", "Surface", "Round",
          "Best of", "Winner", "Loser", "WRank", "LRank", "WPts", "LPts", "Comment", "B365W",
          "B365L", "PSW", "PSL"]  # fmt: skip


def _line(winner="Popyrin A.", loser="O Connell C.", day=date(2024, 1, 2), **extra):
    """A sheet row, from each column's name."""
    cells = {"ATP": 1, "Location": "Brisbane", "Tournament": "Brisbane International",
             "Date": (day - td.EPOCH).days, "Series": "ATP250", "Court": "Outdoor",
             "Surface": "Hard", "Round": "1st Round", "Best of": 3, "Winner": winner,
             "Loser": loser, "WRank": 40, "LRank": 68, "WPts": 1084, "LPts": 780,
             "Comment": "Completed", "B365W": 1.62, "B365L": 2.3, "PSW": 1.72,
             "PSL": 2.23}  # fmt: skip
    return cells | {k.replace("_", " "): v for k, v in extra.items()}


def _book(*lines, sheet="2024"):
    rows = [[(f"{chr(65 + i)}1", name, True) for i, name in enumerate(HEADER)]]
    for n, cells in enumerate(lines, start=2):
        rows.append([(f"{chr(65 + i)}{n}", str(cells[name]), isinstance(cells[name], str))
                     for i, name in enumerate(HEADER) if cells.get(name) is not None])  # fmt: skip
    return workbook(rows, sheet=sheet)


def _row(home="Alexei Popyrin", away="Christopher O'Connell", day="2024-01-02", won=1,
         ended="completed", **extra):  # fmt: skip
    return {"division": "ATP", "season": "2024", "date": day, "home": home, "away": away,
            "home_goals": won, "away_goals": 1 - won, "ended": ended, "full_sets": 2,
            "odds": {}, **extra}  # fmt: skip


def _join(line, *kept):
    return td.join(td.matches(_book(line), 2024), kept)


def test_a_sheet_row_gives_its_match_with_prices_ranks_and_tournament():
    [match] = td.matches(_book(_line()), 2024)
    assert match == {
        "date": date(2024, 1, 2), "winner": "Popyrin A.", "loser": "O Connell C.",
        "prices": {"B365": (1.62, 2.3), "PS": (1.72, 2.23)}, "ranks": (40, 68),
        "points": (1084, 780), "best_of": 3, "ended": "completed", "series": "ATP250",
        "surface": "Hard", "court": "Outdoor",
    }  # fmt: skip


def test_a_gap_in_the_sheet_is_no_value():
    line = _line(WRank="N/A", LRank=None, WPts="nan", B365W=None, PSL=1, Surface=None,
                 Best_of=None, Comment="Sched")  # fmt: skip
    found = td.matches(_book({}, _line(winner=" "), line), 2024)  # a blank row is no match
    [match] = found
    assert match["prices"] == {}  # a price of 1 is a gap, and one price alone is no market
    assert match["ranks"] == (None, None) and match["points"] == (None, 780)
    assert match["surface"] is match["best_of"] is match["ended"] is None
    assert td.matches(_book(_line(Comment=None)), 2024)[0]["ended"] is None


def test_an_old_workbook_reads_as_a_new_one(monkeypatch):
    line = _line()
    grid = [HEADER, [float(line[c]) if isinstance(line[c], int) else line[c] for c in HEADER],
            [""] * len(HEADER)]  # fmt: skip
    asked = []

    def open_workbook(file_contents):
        sheet = SimpleNamespace(nrows=len(grid), row_values=grid.__getitem__)
        return SimpleNamespace(
            sheet_by_name=lambda name: asked.append((file_contents, name)) or sheet
        )

    monkeypatch.setattr(td.xlrd, "open_workbook", open_workbook)
    assert td.matches(b"\xd0\xcf old", 2024) == td.matches(_book(line), 2024)
    assert asked == [(b"\xd0\xcf old", "2024")]


@pytest.mark.parametrize(("name", "player", "fit"), [
    ("Popyrin A.", "Alexei Popyrin", True),
    ("Popyrin B.", "Alexei Popyrin", False),
    ("Popyrin A.", "Alexei Popov", False),
    ("O Connell C.", "Christopher O'Connell", True),
    ("Kuznetsov An.", "Andrey Kuznetsov", True),
    ("Kuznetsov An.", "Alex Kuznetsov", False),
    ("Bautista R.", "Roberto Bautista Agut", True),
    ("Tsonga J.W.", "Jo-Wilfried Tsonga", True),
    ("Zhang Zh.", "Zhang Zhizhen", True),
    ("Zhang Zh.", "Zhang Ze", False),
    ("Zhang Ze", "Zhang Ze", True),
    ("Sousa J.", "João Sousa", True),
    ("Dolgopolov O.", "Alexandr Dolgopolov", True),  # from the map
    ("Dolgopolov O.", "Oleg Dolgopolov", False),
    ("Lu Y.H.", "Yen-Hsun Lu", True),
    ("Silva Silva J.", "Joao Silva", False),  # each word of the surname needs its own word
    ("Zhang Ze", "Zhang Zeta", False),  # with no initial, each word is whole
    ("Ze.", "Zeke Smith", False),
    ("Ze.", "Zhang Ze", True),  # one word is a surname, not an initial
])  # fmt: skip
def test_a_sheet_name_fits_a_player_by_surname_and_first_initial(name, player, fit):
    assert td.fits(name, player) is fit


def test_every_mapped_name_needs_the_map():
    for name, player in td.NAMES.items():
        surname, _, _ = name.partition(".")
        *parts, initial = atp.words(surname)
        left = [w for w in atp.words(player) if w not in parts]
        plain = set(parts) <= set(atp.words(player)) and any(w.startswith(initial) for w in left)
        assert not plain, name


@pytest.mark.parametrize("home_won", [True, False])
def test_a_joined_row_has_the_sheet_s_values_by_side(home_won):
    names = ("Popyrin A.", "O Connell C.") if home_won else ("O Connell C.", "Popyrin A.")
    found = _join(_line(*names), _row(won=int(home_won), pulled="x"))
    first, second = (0, 1) if home_won else (1, 0)
    ranks, points, bet365, pinnacle = (40, 68), (1084, 780), (1.62, 2.3), (1.72, 2.23)
    assert found.rows == [{
        **_row(won=int(home_won)), "home_rank": ranks[first], "away_rank": ranks[second],
        "home_points": points[first], "away_points": points[second], "best_of": 3,
        "series": "ATP250", "surface": "Hard", "court": "Outdoor",
        "odds": {"B365.closing.H": bet365[first], "B365.closing.A": bet365[second],
                 "PS.closing.H": pinnacle[first], "PS.closing.A": pinnacle[second]},
    }]  # fmt: skip
    assert found.missing == found.disputed == []


@pytest.mark.parametrize(("day", "joins"), [
    ("2023-12-30", False), ("2023-12-31", True), ("2024-01-01", True), ("2024-01-03", True),
    ("2024-01-04", True), ("2024-01-05", False),
])  # fmt: skip
def test_a_date_up_to_two_days_off_joins(day, joins):
    found = _join(_line(), _row(day=day))
    assert len(found.rows) == joins
    assert found.missing == ([] if joins else ["2024-01-02 Popyrin A. beat O Connell C."])


def test_the_nearest_day_joins_when_two_could():
    found = _join(_line(), _row(day="2023-12-31"), _row(day="2024-01-03"))
    assert [r["date"] for r in found.rows] == ["2024-01-03"]


def test_the_day_before_joins_first_when_two_are_as_near():
    found = _join(_line(), _row(day="2024-01-03"), _row(day="2024-01-01"))
    assert [r["date"] for r in found.rows] == ["2024-01-01"]


def test_a_sheet_row_with_only_the_players_and_the_date_is_a_match():
    cells = {"Winner": "A B.", "Loser": "C D.", "Date": 45293}
    [match] = td.matches(_book(cells), 2024)
    assert match["date"] == date(2024, 1, 2) and match["prices"] == {}


def test_a_row_needs_both_players():
    assert _join(_line(), _row(away="Christopher Eubanks")).missing
    assert _join(_line(), _row(home="Andy Murray")).missing
    assert _join(_line("O Connell C.", "Murray A."), _row(won=0)).missing


@pytest.mark.parametrize(("comment", "ended", "agree"), [
    ("Completed", "completed", True), ("Retired", "retired", True), ("Rrtired", "retired", True),
    ("Walkover", "walkover", True), ("Disqualified", "defaulted", True),
    ("Awarded", "defaulted", True), ("Retired", "completed", False),
    ("Walkover", "retired", False), ("Sched", "completed", False),
])  # fmt: skip
def test_another_end_on_espn_leaves_the_prices_out(comment, ended, agree):
    found = _join(_line(Comment=comment), _row(ended=ended))
    assert len(found.rows) == agree and found.missing == []
    assert found.disputed == ([] if agree else ["2024-01-02 Popyrin A. beat O Connell C."])


def test_another_winner_on_espn_leaves_the_prices_out():
    found = _join(_line(), _row(won=0))
    assert found.rows == [] and len(found.disputed) == 1


LINKS = ('<A HREF="ab-1_c/2024/2024.xlsx">2024</A> <a href="ab-1_c/2012/2012.xls">2012</a>'
         '<A HREF="ab-1_c/2024w/2024.xlsx">WTA</A> <A HREF="notes.txt">notes</A>')  # fmt: skip


def test_links_gives_the_mens_files_only():
    assert td.links(LINKS) == {2024: "https://tennis-data.co.uk/ab-1_c/2024/2024.xlsx",
                               2012: "https://tennis-data.co.uk/ab-1_c/2012/2012.xls"}  # fmt: skip


def test_fetch_sends_a_generic_agent_and_caps_the_reply(monkeypatch):
    opened, caps = [], []

    def urlopen(request, timeout):
        opened.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO(b"page")

    real = td.web.read
    monkeypatch.setattr(td.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(
        td.web, "read", lambda r, what, cap: caps.append((what, cap)) or real(r, what, cap)
    )
    assert td.fetch(td.PAGE) == b"page"
    assert opened == [(td.PAGE, atp.AGENT, 60)] and caps == [(td.PAGE, td.MAX_BYTES)]


def test_pull_joins_each_season_and_says_what_did_not_join(tmp_path, monkeypatch):
    waits, bars, asked = [], [], []

    class Bar:
        def __init__(self, what, total):
            bars.append((what, total))

        def step(self):
            bars.append("step")

    monkeypatch.setattr(td, "Progress", Bar)
    football.save(tmp_path, "ATP", [_row(), _row(home="Andy Murray", won=0)], PULLED)
    files = {td.PAGE: LINKS.encode(),
             td.SITE + "ab-1_c/2024/2024.xlsx": _book(
                 _line("Murray A."), _line("Nadal R."), _line()),
             td.SITE + "ab-1_c/2012/2012.xls": _book(sheet="2012")}  # fmt: skip

    def pull(*years):
        return td.pull(tmp_path, years, get=lambda url: asked.append(url) or files[url], pause=2.5,
                       sleep=waits.append, clock=lambda: PULLED)  # fmt: skip

    assert pull(2024, 2012) == [
        "ATP 2024: 1 of 3 matches joined (33.3%), 1 new or changed",
        "ATP 2012: 0 of 0 matches joined (0.0%), 0 new or changed",
        "no ESPN row: 2024-01-02 Nadal R. beat O Connell C.",
        "another result on ESPN: 2024-01-02 Murray A. beat O Connell C.",
    ]
    assert asked == list(files) and waits == [2.5, 2.5]
    assert bars == [("tennis-data ATP seasons", 2), "step", "step"]
    assert td.PAUSE >= 1  # fetch slowly, as the issue asks
    kept = {r["home"]: r for r in football.read(tmp_path, "ATP", PULLED)}
    assert kept["Alexei Popyrin"]["odds"]["PS.closing.H"] == 1.72
    assert kept["Alexei Popyrin"]["pulled"] == PULLED.isoformat()
    assert kept["Andy Murray"]["odds"] == {}
    assert pull(2024)[0].endswith("0 new or changed")
    files[td.SITE + "ab-1_c/2012/2012.xls"] = _book(_line(), sheet="2012")
    assert pull(2012)[0].startswith("ATP 2012: 1 of 1 matches joined (100.0%)")
    with pytest.raises(ValueError, match=r"^https://tennis-data.co.uk/data.php has no ATP file for "
                                         r"1999, 2025$"):  # fmt: skip
        pull(1999, 2024, 2025)


def test_a_pull_needs_the_espn_rows(tmp_path):
    with pytest.raises(FileNotFoundError, match="for ATP$"):
        td.pull(tmp_path, [2024], get=lambda url: pytest.fail("no request before the check"))


def test_the_command_pulls_into_the_store(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(td, "pull", lambda root, years: seen.append((root, list(years))) or ["x"])
    result = CliRunner().invoke(main, ["tennis-data", "2023-2024", "--store", str(tmp_path)])
    assert result.exit_code == 0 and result.output == "x\n"
    assert seen == [(tmp_path, [2023, 2024])]
