"""football-data.co.uk's match rows (#726): the parser, the download, the store and the CLI."""

import io
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
from click.testing import CliRunner

from open_familyoffice import cli
from open_familyoffice.data.markets import football
from open_familyoffice.storage.files import hold_file, write_atomic

# A 2012/13 file: two-digit years, no kickoff time, and Pinnacle's closing odds only.
# It also has an over/under column, which is not 1X2 odds, and ends with an empty row.
OLD = (
    "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,B365H,B365D,B365A,PSH,PSD,PSA,PSCH,PSCD,PSCA,"
    "BbAv>2.5\n"
    "E0,18/08/12,Arsenal,Sunderland,0,0,D,1.40,4.50,9.00,1.42,4.70,9.50,1.40,4.80,10.00,1.70\n"
    ",,,,,,,,,,,,,,,,\n"
)
# A 2023/24 file: four-digit years, and UK kickoff times in summer and in winter. It has
# closing odds for every bookmaker, market averages and an exchange (BFE). It also has a
# price of 1.0, a malformed price, and a match with no result yet.
NEW = (
    "﻿Div,Date,Time,HomeTeam,AwayTeam,FTHG,FTAG,FTR,B365H,B365D,B365A,B365CH,B365CD,"
    "B365CA,AvgH,AvgCH,BFEH\n"
    "E0,11/08/2023,20:00,Burnley,Man City,0,3,A,8.00,5.25,1.36,9.00,5.50,1.33,7.80,8.70,8.40\n"
    "E0,26/12/2023,15:00,Arsenal,West Ham,,,,1.30,1.0,x,,,,,,\n"
)


def test_an_old_file_gives_dates_goals_and_both_stages_of_pinnacle_s_odds():
    (row,) = football.rows(OLD, "E0", "1213")
    assert row == {
        "division": "E0", "season": "1213", "date": "2012-08-18", "kickoff": None,
        "home": "Arsenal", "away": "Sunderland", "home_goals": 0, "away_goals": 0,
        "odds": {"B365.pre.H": 1.40, "B365.pre.D": 4.50, "B365.pre.A": 9.00,
                 "PS.pre.H": 1.42, "PS.pre.D": 4.70, "PS.pre.A": 9.50,
                 "PS.closing.H": 1.40, "PS.closing.D": 4.80, "PS.closing.A": 10.00},
    }  # fmt: skip


def test_a_new_file_gives_utc_kickoffs_closing_odds_and_skips_gaps():
    summer, winter = football.rows(NEW, "E0", "2324")
    assert summer["kickoff"] == "2023-08-11T19:00:00+00:00"  # 20:00 BST
    assert winter["kickoff"] == "2023-12-26T15:00:00+00:00"  # 15:00 GMT
    assert summer["odds"] == {
        "B365.pre.H": 8.0, "B365.pre.D": 5.25, "B365.pre.A": 1.36,
        "B365.closing.H": 9.0, "B365.closing.D": 5.5, "B365.closing.A": 1.33,
        "Avg.pre.H": 7.8, "Avg.closing.H": 8.7, "BFE.pre.H": 8.4,
    }  # fmt: skip
    assert (summer["home_goals"], summer["away_goals"]) == (0, 3)
    assert winter["odds"] == {"B365.pre.H": 1.3}  # 1.0 and "x" are gaps, not prices
    assert (winter["home_goals"], winter["away_goals"]) == (None, None)


@pytest.mark.parametrize(
    ("column", "parts"),
    [("BFEH", ("BFE", "", "H")), ("BFH", ("BF", "", "H")), ("PSCA", ("PS", "C", "A")),
     ("1XBCD", ("1XB", "C", "D")), ("MaxA", ("Max", "", "A"))],
)  # fmt: skip
def test_an_odds_column_names_its_bookmaker_stage_and_outcome(column, parts):
    assert football.ODDS.match(column).groups() == parts


@pytest.mark.parametrize(
    "column",
    ["B365>2.5", "FTHG", "HTR", "PSX", "AHh", "B365H2", "BbAvCH", "BbMxCA", "BbAv>2.5", "Bb1X2"],
)
def test_other_columns_are_not_odds(column):
    assert football.ODDS.match(column) is None
    assert football.BETBRAIN.match(column) is None


def test_betbrain_average_and_maximum_columns_are_read_as_pre_closing_avg_and_max():
    # 2005/06–2018/19 header form: Betbrain BbAv/BbMx columns, plus non-1X2 and closing variants.
    old_betbrain = (
        "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,B365H,B365D,B365A,"
        "Bb1X2,BbMxH,BbAvH,BbMxD,BbAvD,BbMxA,BbAvA,BbAv>2.5,BbAvCH,BbMxCA\n"
        "E0,13/08/05,Aston Villa,Bolton,2,2,D,2.30,3.25,3.00,"
        "40,2.45,2.28,3.40,3.21,3.20,2.95,1.85,2.50,3.50\n"
        "E0,14/08/05,Arsenal,Newcastle,2,0,H,1.40,4.20,8.00,"
        "40,1.0,x,,3.90,9.50,8.10,1.70,1.50,9.00\n"
    )
    first, second = football.rows(old_betbrain, "E0", "0506")
    assert first["odds"] == {
        "B365.pre.H": 2.3, "B365.pre.D": 3.25, "B365.pre.A": 3.0,
        "Max.pre.H": 2.45, "Avg.pre.H": 2.28,
        "Max.pre.D": 3.4, "Avg.pre.D": 3.21,
        "Max.pre.A": 3.2, "Avg.pre.A": 2.95,
    }  # fmt: skip
    assert second["odds"] == {
        "B365.pre.H": 1.4, "B365.pre.D": 4.2, "B365.pre.A": 8.0,
        "Avg.pre.D": 3.9, "Max.pre.A": 9.5, "Avg.pre.A": 8.1,
    }  # fmt: skip


def test_a_file_without_a_needed_column_is_refused():
    with pytest.raises(ValueError, match="E0 2324: no column AwayTeam"):
        football.rows("Div,Date,HomeTeam\nE0,11/08/2023,Burnley\n", "E0", "2324")
    with pytest.raises(ValueError, match="no column Date, HomeTeam, AwayTeam"):
        football.rows("", "E0", "2324")


def test_a_row_without_a_team_or_a_date_is_skipped():
    text = "Date,HomeTeam,AwayTeam\n11/08/2023, ,Burnley\n ,A,B\n12/08/2023,A,B\n"
    assert [r["date"] for r in football.rows(text, "E0", "2324")] == ["2023-08-12"]


@pytest.mark.parametrize("cell", ["inf", "nan", "1000.01", "1e9", "1"])
def test_a_price_that_is_not_plausible_is_a_gap(cell):  # #4372
    head = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG,B365H,B365D,B365A\n"
    (row,) = football.rows(f"{head}E0,18/08/12,A,B,inf,nan,{cell},1000,1.01\n", "E0", "1213")
    assert row["odds"] == {"B365.pre.D": football.MAX_PRICE, "B365.pre.A": 1.01}
    assert (row["home_goals"], row["away_goals"]) == (None, None)  # no result, and no error


def test_a_malformed_date_is_refused():
    with pytest.raises(ValueError, match="date '2023-08-11': dd/mm/yy or dd/mm/yyyy"):
        football.rows("Date,HomeTeam,AwayTeam\n2023-08-11,A,B\n", "E0", "2324")


class Response(io.BytesIO):
    """A response that ``urlopen`` returns, as a context manager."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_fetch_reads_the_season_s_file_and_strips_its_byte_order_mark(monkeypatch):
    seen = {}

    def opened(url, timeout):
        seen.update(url=url, timeout=timeout)
        return Response(NEW.encode("utf-8"))

    monkeypatch.setattr(football.urllib.request, "urlopen", opened)
    text = football.fetch("E0", "2324")
    assert text.startswith("Div,Date") and seen == {
        "url": "https://football-data.co.uk/mmz4281/2324/E0.csv",
        "timeout": 60,
    }


def test_fetch_keeps_a_file_at_the_limit_and_refuses_one_over_it(monkeypatch):
    monkeypatch.setattr(football, "MAX_BYTES", 4)
    monkeypatch.setattr(football.urllib.request, "urlopen", lambda url, timeout: Response(b"abcd"))
    assert football.fetch("E0", "2324") == "abcd"
    monkeypatch.setattr(football.urllib.request, "urlopen", lambda url, timeout: Response(b"abcde"))
    with pytest.raises(ValueError, match="^E0 2324: the reply is over 4 bytes$"):
        football.fetch("E0", "2324")


@pytest.mark.parametrize(("division", "season"), [("E0", "23/24"), ("E0", "23245"),
                                                  ("../x", "2324"), ("e0", "2324"),
                                                  ("ABCD1", "2324"), ("E01", "2324")])  # fmt: skip
def test_fetch_refuses_a_malformed_division_or_season(division, season):
    with pytest.raises(ValueError, match="season|division"):
        football.fetch(division, season)


def test_fetch_accepts_the_site_s_codes(monkeypatch):
    monkeypatch.setattr(football.urllib.request, "urlopen", lambda url, timeout: Response(b""))
    for division in ("E0", "SP1", "B1", "EC", "SC0"):
        assert football.fetch(division, "2324") == ""


T0 = datetime(2023, 8, 12, tzinfo=UTC)


def test_the_store_keeps_new_and_changed_rows_and_reads_them_as_of_a_time(tmp_path):
    first, second = football.rows(NEW, "E0", "2324")
    assert football.save(tmp_path, "E0", [first, second], T0) == 2
    assert football.save(tmp_path, "E0", [first, second], T0 + timedelta(days=1)) == 0
    settled = {**second, "home_goals": 2, "away_goals": 0}
    assert football.save(tmp_path, "E0", [first, settled], T0 + timedelta(days=2)) == 1
    early = football.read(tmp_path, "E0", T0 + timedelta(days=1))
    late = football.read(tmp_path, "E0", T0 + timedelta(days=2))
    assert [r["home_goals"] for r in early] == [0, None]
    assert [r["home_goals"] for r in late] == [0, 2]
    assert late[1]["pulled"] == (T0 + timedelta(days=2)).isoformat()
    assert football.read(tmp_path, "E0", T0 - timedelta(seconds=1)) == []
    assert football.read(tmp_path, "SP1", T0) == []


def test_has_says_whether_a_division_has_a_file_even_with_no_rows_in_it(tmp_path):
    assert football.has(tmp_path, "E0") is False
    football.save(tmp_path, "E0", football.rows(NEW, "E0", "2324"), T0)
    (tmp_path / football.MATCHES / "D1.jsonl").write_text("", encoding="utf-8")
    assert football.has(tmp_path, "E0") is True and football.has(tmp_path, "D1") is True
    assert football.has(tmp_path, "SP1") is False
    football.require(tmp_path, ["E0", "D1"])
    with pytest.raises(FileNotFoundError, match="^no match file in .* for SP1, I1$"):
        football.require(tmp_path, ["SP1", "E0", "I1"])


def test_the_store_refuses_a_pull_with_no_time_zone(tmp_path):
    with pytest.raises(ValueError, match="^pulled needs a time zone$"):
        football.save(tmp_path, "E0", [], datetime(2023, 8, 12))


def test_the_command_line_pulls_each_season_into_the_store(monkeypatch, tmp_path):
    pulled = []

    def fake(division, season):
        pulled.append((division, season))
        return NEW

    monkeypatch.setattr(football, "fetch", fake)
    result = CliRunner().invoke(cli.main, ["football-data", "E0", "2324", "2324",
                                           "--store", str(tmp_path)])  # fmt: skip
    assert result.exit_code == 0, result.output
    assert pulled == [("E0", "2324"), ("E0", "2324")]
    assert result.output == ("E0 2324: 2 matches, 2 new or changed\n"
                             "E0 2324: 2 matches, 0 new or changed\n")  # fmt: skip
    assert len(football.read(tmp_path, "E0", datetime.now(UTC))) == 2


def test_a_short_row_missing_its_home_team_or_its_date_is_skipped():
    teams_last = "Date,AwayTeam,HomeTeam\n11/08/2023,B\n12/08/2023,B,A\n"
    assert [r["home"] for r in football.rows(teams_last, "E0", "2324")] == ["A"]
    away_last = "Date,HomeTeam,AwayTeam\n11/08/2023,A\n12/08/2023,A,B\n"
    assert [r["away"] for r in football.rows(away_last, "E0", "2324")] == ["B"]
    date_last = "HomeTeam,AwayTeam,Date\nA,B\nC,D,12/08/2023\n"
    assert [r["home"] for r in football.rows(date_last, "E0", "2324")] == ["C"]


def test_a_row_with_only_one_goal_column_keeps_the_other_as_none():
    text = "Date,HomeTeam,AwayTeam,FTHG,FTAG\n11/08/2023,A,B,2,\n12/08/2023,C,D,,1\n"
    first, second = football.rows(text, "E0", "2324")
    assert (first["home_goals"], first["away_goals"]) == (2, None)
    assert (second["home_goals"], second["away_goals"]) == (None, 1)


def test_save_makes_the_store_s_folders_and_writes_sorted_json(tmp_path):
    root = tmp_path / "new" / "store"
    (row,) = football.rows(OLD, "E0", "1213")
    assert football.save(root, "E0", [row], T0) == 1
    (line,) = (root / "matches" / "E0.jsonl").read_text().splitlines()
    assert line.startswith('{"away": "Sunderland", "away_goals": 0, "date": "2012-08-18"')


def test_save_writes_atomically_and_keeps_earlier_rows(tmp_path, monkeypatch):
    calls = []
    real = football.write_atomic
    monkeypatch.setattr(
        football, "write_atomic", lambda path, data: calls.append(path) or real(path, data)
    )
    first = {"division": "E0", "season": "2324", "date": "2024-01-01", "home": "A", "away": "B",
             "kickoff": None, "home_goals": 1, "away_goals": 0, "odds": {}}  # fmt: skip
    second = {**first, "date": "2024-01-02"}
    pulled = datetime(2024, 1, 3, tzinfo=UTC)
    assert football.save(tmp_path, "E0", [first], pulled) == 1
    assert football.save(tmp_path, "E0", [second], pulled) == 1
    assert len(calls) == 2
    dates = [r["date"] for r in football.read(tmp_path, "E0", pulled)]
    assert dates == ["2024-01-01", "2024-01-02"]
    assert not list((tmp_path / "matches").glob("*.part"))


def test_a_save_waits_for_another_writer_of_the_same_division(tmp_path):
    first, second = football.rows(NEW, "E0", "2324")[:2]
    football.save(tmp_path, "E0", [first], T0)
    path = football._file(tmp_path, "E0")
    kept = path.read_text()
    path.unlink()
    with ThreadPoolExecutor(1) as pool:
        with hold_file(path):
            waiting = pool.submit(football.save, tmp_path, "E0", [first, second], T0)
            with pytest.raises(TimeoutError):
                waiting.result(timeout=0.3)
            write_atomic(path, kept)  # the other writer's row
        assert waiting.result(timeout=10) == 1  # it read the first row, and adds only the second
    assert len(football.read(tmp_path, "E0", T0)) == 2
