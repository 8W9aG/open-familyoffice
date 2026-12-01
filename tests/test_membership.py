"""An index's members over time, from its Wikipedia article's revisions (#865)."""

import io
import json
import urllib.error
import urllib.parse
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import fetchers, membership
from open_familyoffice.store import KNOWN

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
    assert fetchers.FETCHERS["index-history"] is membership.fetch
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
    monkeypatch.setattr(membership.time, "sleep", lambda _s: None)

    def busy(request, timeout):
        raise urllib.error.HTTPError("u", 429, "slow", None, None)

    monkeypatch.setattr(membership.urllib.request, "urlopen", busy)
    with pytest.raises(urllib.error.HTTPError):
        membership.revisions("S&P 100")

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
        seen.append(request.get_header("User-agent"))
        return io.BytesIO(b'{"query": {"pages": {"1": {}}}}')

    monkeypatch.setattr(membership.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(membership.time, "sleep", lambda _s: None)
    assert membership.revisions("S&P 100") == [] and seen == ["open-familyoffice"]


def test_an_empty_row_in_the_table_is_skipped():
    page = _table(NAMES).replace("! Name\n", "! Name\n|-\n", 1)  # a row with no cells
    assert membership.members(page) == frozenset(NAMES)


def test_renames_that_keep_their_cik_map_to_the_symbol_used_now():
    found = membership.members(_table([*NAMES, "KFT", "UTX", "SLE", "CTS"]))
    assert {"MDLZ", "RTX", "HSH", "CTSH"} <= found and not {"KFT", "UTX", "SLE", "CTS"} & found


def test_revisions_cap_pages_and_ignore_non_continuation_keys(monkeypatch):
    from open_familyoffice import web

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
