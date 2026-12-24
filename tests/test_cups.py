"""National teams' cup matches from the international results (#1912)."""

import io
from datetime import UTC, date, datetime, timedelta

from open_familyoffice.data.markets import cups
from open_familyoffice.rules import feed
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Source

HEAD = "date,home_team,away_team,home_score,away_score,tournament,city,country,neutral\n"
SHOOTOUTS = "date,home_team,away_team,winner,first_shooter\n2024-07-05,Spain,Germany,Germany,\n"


def _csv(*rows):
    """A results file with these rows, each as its comma-separated cells."""
    return HEAD + "".join(f"{r}\n" for r in rows)


def _at(when):
    """A POSIX time as an ISO time in UTC."""
    return datetime.fromtimestamp(when, UTC).isoformat()


def _match(day, home, away, hg=1, ag=0, host="Germany", cup="UEFA Euro", shootout=None):
    """One match of a cup."""
    return cups.Match(date.fromisoformat(day), home, away, cup, host, hg, ag, shootout)


def _edition():
    """Four teams in one group, each plays 3 matches, then a semi-final and a final."""
    return [
        _match("2024-06-10", "A", "B"), _match("2024-06-10", "C", "D"),
        _match("2024-06-14", "A", "C"), _match("2024-06-14", "B", "D"),
        _match("2024-06-18", "A", "D"), _match("2024-06-19", "B", "C"),
        _match("2024-06-24", "A", "B", 1, 1, shootout="B"), _match("2024-06-28", "B", "C"),
    ]  # fmt: skip


def test_parse_keeps_the_cups_from_1973_with_each_shootout_s_winner():
    text = _csv(
        "1972-06-10,Germany,Spain,1,0,UEFA Euro,Munich,Germany,FALSE",
        "1973-01-01,Germany,Spain,2,0,UEFA Euro,Munich,Germany,FALSE",
        "2024-06-01,Germany,Spain,1,0,Friendly,Munich,Germany,FALSE",
        "2024-07-05,Spain,Germany,1,1,UEFA Euro,Stuttgart,Germany,TRUE",
        "2024-06-14,Germany,Scotland,5,1,UEFA Euro,Munich,Germany,FALSE",
        "2026-06-14,Germany,Curaçao,NA,NA,FIFA World Cup,Houston,United States,TRUE",
        "2026-06-20,Germany,Ivory Coast,2,NA,FIFA World Cup,Toronto,Canada,TRUE",
    )
    found = cups.parse(text, SHOOTOUTS)
    assert [(m.day.isoformat(), m.home, m.away) for m in found] == [
        ("1973-01-01", "Germany", "Spain"), ("2024-06-14", "Germany", "Scotland"),
        ("2024-07-05", "Spain", "Germany"),
        ("2026-06-14", "Germany", "Curaçao"), ("2026-06-20", "Germany", "Ivory Coast")]  # fmt: skip
    found = found[1:]
    assert found[0] == cups.Match(date(2024, 6, 14), "Germany", "Scotland", "UEFA Euro",
                                  "Germany", 5, 1, None)  # fmt: skip
    assert found[1].shootout == "Germany"
    # A match not played yet, or with half a score, has no goals.
    assert (found[2].home_goals, found[2].away_goals) == (None, None)
    assert (found[3].home_goals, found[3].away_goals) == (None, None)
    assert found[2].cup == "FIFA World Cup" and found[2].host == "United States"
    assert date(1973, 1, 1) == cups.START


def test_editions_split_a_cup_at_a_gap_over_60_days_and_keep_cups_apart():
    a = _match("2024-06-14", "A", "B")
    b = _match("2024-08-13", "A", "B")  # 60 days later: the same edition
    c = _match("2024-10-13", "A", "B")  # 61 days later: a new one
    d = _match("2024-06-15", "E", "F", cup="Copa América")
    assert cups.editions([a, d, b, c]) == [[a, b], [c], [d]]
    assert timedelta(days=60) == cups.GAP


def test_a_result_is_public_at_3_in_the_morning_after_in_the_host_s_westmost_zone():
    euro = _match("2024-06-14", "A", "B", host="Germany")
    assert _at(cups.public(euro)) == "2024-06-15T01:00:00+00:00"
    us = _match("2024-06-20", "A", "B", host="United States")
    assert _at(cups.public(us)) == "2024-06-21T10:00:00+00:00"  # Los Angeles, in summer
    nowhere = _match("2024-06-20", "A", "B", host="Atlantis")
    assert _at(cups.public(nowhere)) == "2024-06-21T15:00:00+00:00"  # UTC−12
    assert cups.ZONES["Brazil"] == "America/Rio_Branco"


def test_sides_find_the_stage_and_when_each_fixture_and_result_was_public():
    edition = _edition()
    found = cups.sides(edition)
    assert [(s.match, s.team) for s in found[:2]] == [(edition[0], "A"), (edition[0], "B")]
    by = {(s.match.day.isoformat(), s.team): s for s in found}
    draw = datetime(2024, 5, 11, tzinfo=UTC).timestamp()  # 30 days before the first match
    public = {m.day.isoformat(): cups.public(m) for m in edition}
    # The first match of each team: from the draw. A later group match: from the one before.
    assert by["2024-06-10", "C"].announced == draw
    assert by["2024-06-14", "A"].announced == public["2024-06-10"]
    assert by["2024-06-19", "C"].announced == public["2024-06-14"]
    # Each team has played 3 matches before the semi-final: an elimination game. Its fixture
    # is public when the last group match is, 20 June, after A's own match on 18 June.
    semi = by["2024-06-24", "A"]
    assert semi.elimination and not by["2024-06-19", "B"].elimination
    assert semi.announced == public["2024-06-19"] > public["2024-06-18"]
    assert semi.public == public["2024-06-24"]
    # A later elimination game: from the team's match before it.
    assert by["2024-06-28", "B"].announced == public["2024-06-24"]
    assert by["2024-06-28", "C"].elimination  # C played 3 group matches, as B did


def test_the_first_elimination_game_is_public_with_the_team_s_own_match_when_it_is_later():
    # Two groups: X and Y end on 18 June, the other group on 12 June. So X's quarter-final,
    # its first elimination game, waits for its own last match, not the group stage's end.
    edition = [
        _match("2024-06-10", "P", "Q"), _match("2024-06-11", "P", "Q"),
        _match("2024-06-12", "P", "Q"), _match("2024-06-16", "X", "Y"),
        _match("2024-06-17", "X", "Y"), _match("2024-06-18", "X", "Y"),
        _match("2024-06-17", "P", "Q"), _match("2024-06-20", "X", "P"),
    ]  # fmt: skip
    edition.sort(key=lambda m: m.day)
    by = {(s.match.day.isoformat(), s.team): s for s in cups.sides(edition)}
    assert by["2024-06-17", "P"].elimination  # P and Q have played 3 each
    assert by["2024-06-17", "X"].elimination is False
    # The bracket is set by 18 June's result, which is later than P's own match before.
    assert by["2024-06-17", "P"].announced == cups.public(edition[-2])  # 18 June's
    assert by["2024-06-20", "X"].announced == cups.public(edition[-2])
    assert by["2024-06-20", "P"].announced == cups.public(edition[-3])  # P's 17 June match


def test_result_reads_each_side_and_lets_a_shootout_decide_a_draw():
    edition = _edition()
    by = {(s.match.day.isoformat(), s.team): s for s in cups.sides(edition)}
    assert cups.result(by["2024-06-10", "A"]) == (cups.WIN, 1, 0)
    assert cups.result(by["2024-06-10", "B"]) == (cups.LOSS, 0, 1)
    assert cups.result(by["2024-06-24", "B"]) == (cups.WIN, 1, 1)  # won the shoot-out
    assert cups.result(by["2024-06-24", "A"]) == (cups.LOSS, 1, 1)
    level = cups.Side(_match("2024-06-10", "A", "B", 2, 2), "B", False, 0.0, 0.0)
    assert cups.result(level) == (cups.DRAWN, 2, 2)
    unplayed = cups.Side(_match("2024-06-10", "A", "B", None, None), "A", False, 0.0, 0.0)
    assert cups.result(unplayed) is None
    half = cups.Side(_match("2024-06-10", "A", "B", 1, None), "A", False, 0.0, 0.0)
    assert cups.result(half) is None
    assert (cups.WIN, cups.DRAWN, cups.LOSS) == (1.0, 0.0, -1.0)


def test_bars_give_a_fixture_line_then_a_result_line_at_noon_of_each_match_s_date():
    edition = [*_edition(), _match("2024-07-02", "B", "C", None, None)]
    lines = cups.bars(edition, "B")
    assert [b.time for b in lines[:2]] == ["2024-06-10T12:00:00+00:00"] * 2
    sides = {(s.match.day, s.team): s for s in cups.sides(edition[:-1])}
    first = sides[date(2024, 6, 10), "B"]
    assert lines[0].values == {KNOWN: first.announced, cups.ANNOUNCED: first.announced,
                               cups.ELIMINATION: 0.0}  # fmt: skip
    assert lines[1].values == {KNOWN: first.public, cups.ANNOUNCED: first.announced,
                               cups.ELIMINATION: 0.0, cups.RESULT: cups.LOSS, cups.SCORED: 0.0,
                               cups.CONCEDED: 1.0}  # fmt: skip
    assert len(lines) == 2 * 5 + 1  # five matches played, and one fixture with no result
    assert lines[-1].time == "2024-07-02T12:00:00+00:00" and cups.RESULT not in lines[-1].values
    assert lines[-2].values[cups.ELIMINATION] == 1.0
    assert cups.bars(edition, "Z") == []


def test_matches_download_once_an_hour_for_every_team():
    reads = []

    def read(url):
        reads.append(url)
        return (
            SHOOTOUTS
            if url == cups.SHOOTOUTS
            else _csv("2024-07-05,Spain,Germany,1,1,UEFA Euro,Stuttgart,Germany,TRUE")
        )

    cups._cache.clear()
    first = cups.matches(read, now=1000.0)
    assert reads == [cups.RESULTS, cups.SHOOTOUTS] and first[0].shootout == "Germany"
    assert cups.matches(read, now=1000.0 + 3599) is first
    assert len(reads) == 2
    again = cups.matches(read, now=1000.0 + 3600)
    assert len(reads) == 4 and again == first and again is not first
    lines = cups.fetch("Germany", "daily", None, read=read)
    assert [b.values.get(cups.RESULT) for b in lines] == [None, cups.WIN]
    assert cups.fetch("South_Korea", "daily", None, read=read) == []
    cups._cache.clear()
    assert cups.matches(read)[0].home == "Spain"  # the clock's time
    cups._cache.clear()


def test_get_reads_the_file_as_text(monkeypatch):
    opened = []

    def urlopen(url, timeout):
        opened.append((url, timeout))
        return io.BytesIO("date,home_team\n2024-06-14,Curaçao\n".encode())

    monkeypatch.setattr(cups.urllib.request, "urlopen", urlopen)
    assert cups.get(cups.RESULTS) == "date,home_team\n2024-06-14,Curaçao\n"
    assert opened == [(cups.RESULTS, 60)]
    assert cups.RESULTS.endswith("/results.csv") and cups.SHOOTOUTS.endswith("/shootouts.csv")


def test_a_store_keeps_both_lines_and_the_feed_shows_the_fixture_before_the_match(tmp_path):
    lines = cups.bars(_edition(), "A")
    store = Store(tmp_path)
    source = Source(cups.DATASET, "A")
    now = datetime(2024, 7, 1, tzinfo=UTC)
    assert store.record(source, lines, now) == (4, 4)
    assert store.record(source, lines, now) == (0, 0)  # a second pull adds nothing
    assert cups.DATASET in feed.SCHEDULED
    records = store.records(source)
    semi = datetime(2024, 6, 24, 12, tzinfo=UTC)
    before = feed.scheduled(records, semi - timedelta(hours=11))  # after the bracket is set
    assert before[-1].time == semi.isoformat() and cups.RESULT not in before[-1].values
    after = feed.scheduled(records, semi + timedelta(days=1))
    assert after[-1].values[cups.RESULT] == cups.LOSS
