"""An index's members over time, from its Wikipedia article's revisions (#865)."""

import io
import json
import urllib.error
import urllib.parse
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.data.macro import membership
from open_familyoffice.data.markets import fetchers, web
from open_familyoffice.store.store import KNOWN

T0 = datetime(2020, 1, 1, tzinfo=UTC)
NAMES = [f"S{chr(65 + i // 26)}{chr(65 + i % 26)}" for i in range(98)]  # 98 well-formed symbols


def _table(symbols, style="plain"):
    rows = []
    for s in symbols:
        cell = {"plain": s, "template": f"{{{{NyseSymbol|{s}}}}}", "link": f"[[{s} Inc|{s}]]",
                "pipes": f"{s} || Name"}[style]  # fmt: skip
        rows.append(f"|-\n| {cell}\n| A company")
    return '{| class="wikitable sortable"\n|-\n! Symbol\n! Name\n' + "\n".join(rows) + "\n|}"


@pytest.mark.parametrize("style", ["plain", "template", "link", "pipes"])
def test_a_members_table_is_read_in_each_of_its_forms(style):
    found = membership.members("intro\n" + _table([*NAMES, "AAPL", "BRK.B"], style))
    assert found == frozenset([*NAMES, "AAPL", "BRK.B"])


def test_a_table_that_is_missing_too_small_too_large_or_vandalised_counts_for_nothing():
    assert membership.members("no table here") is None
    assert membership.members(_table(NAMES[:94])) is None
    assert membership.members(_table(NAMES[:95])) is not None
    assert membership.members(_table([*NAMES, *[f"Q{c}" for c in "ABCDEFGHIJKL"]])) is not None
    assert membership.members(_table([*NAMES, *[f"Q{c}" for c in "ABCDEFGHIJKLM"]])) is None
    assert membership.members(_table([*NAMES[:-1], "Pizza"])) is None


def test_typos_and_renames_map_to_the_symbol_used_now():
    found = membership.members(_table([*NAMES, "FB", "APPL", "BRK-B"]))
    assert {"META", "AAPL", "BRK.B"} <= found and not {"FB", "APPL", "BRK-B"} & found


def _revision(day, symbols):
    return (T0 + timedelta(days=day), _table(symbols))


def test_history_keeps_the_sound_revisions_in_time_order():
    kept = membership.history([_revision(5, NAMES), (T0, "vandalised"), _revision(1, NAMES[1:])])
    assert [r.time for r in kept] == [T0 + timedelta(days=1), T0 + timedelta(days=5)]


def test_a_symbol_s_bars_mark_its_first_state_and_each_change_known_then():
    kept = membership.history([_revision(0, NAMES), _revision(10, NAMES[1:] + ["NEW"]),
                               _revision(20, NAMES[1:] + ["NEW"])])  # fmt: skip
    first, gone = membership.bars(kept, NAMES[0])
    assert (first.values[membership.FIELD], gone.values[membership.FIELD]) == (1.0, 0.0)
    assert gone.time == (T0 + timedelta(days=10)).isoformat()
    assert gone.values[KNOWN] == (T0 + timedelta(days=10)).timestamp()
    assert [b.values["member"] for b in membership.bars(kept, "NEW")] == [0.0, 1.0]


def test_a_change_undone_within_two_days_is_vandalism_but_a_later_one_is_not():
    hours = [_revision(0, NAMES), (T0 + timedelta(days=5), _table(NAMES[1:] + ["X"])),
             (T0 + timedelta(days=5, hours=1), _table(NAMES))]  # fmt: skip
    assert len(membership.bars(membership.history(hours), NAMES[0])) == 1
    days = [_revision(0, NAMES), _revision(5, NAMES[1:] + ["X"]), _revision(8, NAMES)]
    assert [b.values["member"] for b in membership.bars(membership.history(days), NAMES[0])] == [
        1.0, 0.0, 1.0]  # fmt: skip
    first = [_revision(0, NAMES[1:] + ["X"]), (T0 + timedelta(hours=1), _table(NAMES))]
    assert len(membership.bars(membership.history(first), NAMES[0])) == 2  # the first stays


def test_the_fetcher_reads_the_history_once_an_hour_for_every_symbol(monkeypatch):
    calls = []
    revisions = [_revision(0, NAMES), _revision(3, NAMES[1:] + ["NEW"])]
    monkeypatch.setattr(membership, "revisions",
                        lambda article: calls.append(article) or revisions)  # fmt: skip
    monkeypatch.setattr(membership, "_kept", {})
    assert fetchers.FETCHERS["index-history"].__wrapped__ is membership.fetch
    assert [b.values["member"] for b in membership.fetch("sp100.NEW", "daily", None)] == [0.0, 1.0]
    membership.fetch(f"sp100.{NAMES[0]}", "daily", None)
    assert calls == ["S&P 100"]
    membership._kept.clear()
    membership._history("sp100", T0)
    membership._history("sp100", T0 + membership.KEEP - timedelta(seconds=1))
    assert len(calls) == 2  # read again at T0, then kept for the hour
    membership._history("sp100", T0 + membership.KEEP)
    assert len(calls) == 3  # an hour on: read afresh
    with pytest.raises(ValueError, match="is not <index>.<symbol> with an index of sp100"):
        membership.fetch("dow.AAPL", "daily", None)
    with pytest.raises(ValueError, match="is not <index>.<symbol>"):
        membership.fetch("sp100", "daily", None)


def test_revisions_read_every_page_and_wait_on_a_429(monkeypatch):
    waits, asked = [], []

    def page(day, text):
        revision = {"timestamp": f"2020-01-0{day}T00:00:00Z", "slots": {"main": {"*": text}}}
        return {"query": {"pages": {"1": {"revisions": [revision]}}}}

    pages = [page(1, "a") | {"continue": {"rvcontinue": "x"}}, page(2, "b")]
    answers = [urllib.error.HTTPError("u", 429, "slow", None, None), *pages]

    def urlopen(request, timeout):
        asked.append(request.full_url)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return io.BytesIO(json.dumps(answer).encode())

    monkeypatch.setattr(membership.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(membership.time, "sleep", waits.append)
    got = membership.revisions("S&P 100")
    assert [text for _, text in got] == ["a", "b"]
    assert got[0][0] == datetime(2020, 1, 1, tzinfo=UTC)
    assert waits == [0, 30, membership.PAUSE, 0]  # a wait after the 429, a pause between pages
    first = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(asked[0]).query))
    assert first == {"action": "query", "prop": "revisions", "titles": "S&P 100", "rvlimit": "20",
                     "rvprop": "timestamp|content", "rvslots": "main", "rvdir": "newer",
                     "format": "json"}  # fmt: skip
    assert "rvcontinue=x" in asked[-1]


def test_a_429_after_every_wait_or_another_error_is_raised(monkeypatch):
    waits = []
    monkeypatch.setattr(membership.time, "sleep", waits.append)

    def busy(request, timeout):
        raise urllib.error.HTTPError("u", 429, "slow", None, None)

    monkeypatch.setattr(membership.urllib.request, "urlopen", busy)
    with pytest.raises(urllib.error.HTTPError):
        membership.revisions("S&P 100")
    assert waits == list(membership.WAITS)  # it raises only after the last wait

    def broken(request, timeout):
        raise urllib.error.HTTPError("u", 500, "down", None, None)

    monkeypatch.setattr(membership.urllib.request, "urlopen", broken)
    with pytest.raises(urllib.error.HTTPError, match="down"):
        membership.revisions("S&P 100")


def test_a_revision_with_no_text_reads_as_empty(monkeypatch):
    hidden = {"query": {"pages": {"1": {"revisions": [{"timestamp": "2020-01-01T00:00:00Z"},
              {"timestamp": "2020-01-02T00:00:00Z", "slots": {}},
              {"timestamp": "2020-01-03T00:00:00Z", "slots": {"main": {}}}]}}}}  # fmt: skip
    monkeypatch.setattr(membership, "_page", lambda query: hidden)
    assert [text for _, text in membership.revisions("S&P 100")] == ["", "", ""]


def test_rows_after_the_members_table_are_not_members():
    page = _table(NAMES) + '\n{| class="wikitable"\n|-\n| ZZZ\n| other\n|}'
    assert "ZZZ" not in membership.members(page)


def test_a_quick_revert_is_measured_from_the_change_it_undoes():
    history = [_revision(0, NAMES), _revision(5, NAMES[1:] + ["X"]), _revision(30, NAMES),
               (T0 + timedelta(days=30, hours=1), _table(NAMES[1:] + ["X"]))]  # fmt: skip
    got = [(b.time[:10], b.values["member"])
           for b in membership.bars(membership.history(history), NAMES[0])]  # fmt: skip
    assert got == [("2020-01-01", 1.0), ("2020-01-06", 0.0)]  # the return on day 30 was undone


def test_a_change_undone_after_exactly_two_days_stands():
    history = [_revision(0, NAMES), _revision(5, NAMES[1:] + ["X"]),
               (T0 + timedelta(days=5) + membership.REVERT, _table(NAMES))]  # fmt: skip
    assert len(membership.bars(membership.history(history), NAMES[0])) == 3


def test_the_api_is_asked_with_a_generic_client_name(monkeypatch):
    seen = []

    def urlopen(request, timeout):
        seen.append((request.get_header("User-agent"), timeout))
        return io.BytesIO(b'{"query": {"pages": {"1": {}}}}')

    monkeypatch.setattr(membership.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(membership.time, "sleep", lambda _s: None)
    assert membership.revisions("S&P 100") == [] and seen == [(web.AGENT, 60)]
    monkeypatch.setattr(web, "MAX_BYTES", 3)
    with pytest.raises(
        ValueError, match=r"^https://en\.wikipedia\.org/\S+: the reply is over 3 bytes$"
    ):
        membership.revisions("S&P 100")


def test_an_empty_row_in_the_table_is_skipped():
    page = _table(NAMES).replace("! Name\n", "! Name\n|-\n", 1)  # a row with no cells
    assert membership.members(page) == frozenset(NAMES)


def test_renames_that_keep_their_cik_map_to_the_symbol_used_now():
    found = membership.members(_table([*NAMES, "KFT", "UTX", "SLE", "CTS"]))
    assert {"MDLZ", "RTX", "HSH", "CTSH"} <= found and not {"KFT", "UTX", "SLE", "CTS"} & found


def test_revisions_cap_pages_and_ignore_non_continuation_keys(monkeypatch):
    from open_familyoffice.data.markets import web

    seen = []

    def page(query):
        seen.append(query)
        return {
            "query": {"pages": {"1": {"revisions": []}}},
            "continue": {"rvcontinue": "next", "continue": "||", "titles": "Other", "extra": "1"},
        }

    monkeypatch.setattr(membership, "_page", page)
    monkeypatch.setattr(membership.time, "sleep", lambda _s: None)
    monkeypatch.setattr(web, "MAX_PAGES", 2)
    with pytest.raises(ValueError, match="S&P 100: no short page in 2 pages"):
        membership.revisions("S&P 100")
    assert len(seen) == 2
    assert seen[1]["titles"] == "S&P 100"
    assert seen[1]["rvcontinue"] == "next" and seen[1]["continue"] == "||"
    assert "extra" not in seen[1]


def _changes(*rows):
    """Membership bars at noon UTC on each day, each known at its own time."""
    out = []
    for day, member in rows:
        at = datetime.fromisoformat(f"{day}T12:00:00+00:00")
        out.append(_bar(at, member))
    return out


def _bar(at, member, known=None):
    """A membership bar at ``at``, known then unless ``known`` says otherwise."""
    return membership.Bar(at.isoformat(), {"member": member, KNOWN: known or at.timestamp()})


DD = _changes(("2008-12-02", 1.0), ("2017-09-05", 0.0), ("2019-06-05", 1.0), ("2022-09-19", 0.0))


def _day(text):
    return datetime.fromisoformat(f"{text}T00:00:00+00:00")


def test_a_symbol_without_a_window_keeps_its_whole_membership():
    assert membership.within(DD, "DD") == DD


def test_a_window_that_ends_on_the_leave_keeps_the_old_company_s_membership_only():
    assert membership.within(DD, "DD@..2017-09-05") == DD[:2]


def test_a_window_that_starts_later_says_the_state_on_its_first_day():
    found = membership.within(DD, "DD@2019-06-03..")
    assert found == [_bar(_day("2019-06-03"), 0.0), *DD[2:]]


def test_the_carried_state_is_known_no_earlier_than_when_it_was_known():
    late = [membership.Bar("2019-01-01T12:00:00+00:00", {"member": 1.0, KNOWN: 2e9})]
    found = membership.within(late, "DD@2019-01-01..")
    assert found == late  # a bar on the first day is the state itself
    found = membership.within(late, "DD@2018-12-31..2019-06-30")
    assert found == [*late, _bar(_day("2019-07-01"), 0.0)]
    found = membership.within(late, "DD@2019-01-02..")
    assert found == [_bar(_day("2019-01-02"), 1.0, known=2e9)]


def test_a_window_that_starts_on_a_change_keeps_that_change_as_its_first_bar():
    assert membership.within(DD, "DD@2019-06-05..") == DD[2:]
    assert membership.within(DD, "DD@2017-09-05..2017-09-05") == [DD[1]]


def test_a_window_that_ends_while_a_member_adds_a_leave_on_the_next_day():
    found = membership.within(DD, "DD@..2017-09-04")
    assert found == [DD[0], _bar(_day("2017-09-05"), 0.0)]


def test_a_window_with_no_bars_in_it_or_before_it_is_empty():
    assert membership.within(DD, "DD@..2008-12-01") == []
    assert membership.within([], "DD@2019-06-03..") == []


def test_the_windowed_fetcher_reads_the_bare_symbol_and_keeps_the_window():
    asked = []

    def fetch(symbol, horizon, last):
        asked.append((symbol, horizon, last))
        return DD

    run = membership.windowed(fetch)
    assert run.__wrapped__ is fetch
    assert run("sp100.DD", "daily", None) is DD
    assert run("sp100.DD@..2017-09-05", "daily", "x") == DD[:2]
    assert asked == [("sp100.DD", "daily", None), ("sp100.DD", "daily", "x")]
    with pytest.raises(ValueError, match="is not a date"):
        run("sp100.DD@2019-6-3..", "daily", None)
    assert len(asked) == 2  # a bad window is refused before any request
