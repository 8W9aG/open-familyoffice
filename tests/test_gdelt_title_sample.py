"""The sample of GDELT batches that counts what a match on the page title adds (#3447)."""

# Reads data: docs/analyses/gdelt-title-match-labels.jsonl, docs/analyses/gdelt-title-match.jsonl
# Reads data: units

import io
import json
import sys
import urllib.error
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gdelt_title_sample as s  # noqa: E402

from open_familyoffice.data.macro import gdelt  # noqa: E402

NAMED = {"uber": "UBER", "uber technologies": "UBER", "apple": "AAPL", "target": "TGT",
         "google": "GOOGL"}  # fmt: skip


def _row(orgs: str, page: str | None, url: str = "https://x/1") -> list[str]:
    row = [""] * 27
    row[gdelt.ORGANISATIONS], row[gdelt.GCAM], row[s.URL] = orgs, "wc:10", url
    if page is not None:
        row[s.EXTRAS] = f"<PAGE_LINKS>a;b</PAGE_LINKS><PAGE_TITLE>{page}</PAGE_TITLE>"
    return row


def _zip(rows: list[list[str]]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        archive.writestr("b.gkg.csv", "\n".join("\t".join(r) for r in rows))
    return out.getvalue()


def test_sample_is_spread_and_on_batches() -> None:
    times = s.sample()
    assert len(times) == s.COUNT
    assert times[0] == s.FIRST and times[1] - times[0] == s.EVERY
    assert all((t - s.FIRST) % gdelt.STEP == timedelta(0) for t in times)
    assert len({t.hour for t in times}) > 6  # the hour of day turns round
    assert times[-1] < datetime(2026, 12, 20, tzinfo=UTC)


def test_title_decodes_entities_and_handles_none() -> None:
    assert s.title(_row("", "Uber &amp; Lyft&#39;s plan ")) == "Uber & Lyft's plan"
    assert s.title(_row("", None)) == ""
    assert s.title([""] * 20) == ""  # a short row has no extras


def test_in_title_matches_whole_words_and_keeps_the_longer_name() -> None:
    assert s.in_title(gdelt.clean("Uber's new deal"), NAMED) == {"UBER": "uber"}
    assert s.in_title("uber technologies sues", NAMED) == {"UBER": "uber technologies"}
    assert s.in_title("ubers and apples", NAMED) == {}  # not whole words
    assert s.in_title("apple and google", NAMED) == {"AAPL": "apple", "GOOGL": "google"}
    assert s.in_title("anything", {"": "X"}) == {}  # an empty name never matches


def test_tally_splits_org_title_and_both() -> None:
    counts: dict[str, dict[str, int]] = {}
    rows = [
        _row("uber", "Uber cuts prices", "https://x/1"),  # both
        _row("", "Uber cuts prices", "https://x/2"),  # title only
        _row("google", "A day in the park", "https://x/3"),  # organisation only
        _row("", "Target practice", "https://x/4"),  # title only, a false match
        ["short"],  # skipped, and not an article
    ]
    articles, only = s.tally(rows, NAMED, counts)
    assert articles == 4
    assert counts == {"UBER": {"org": 0, "title": 1, "both": 1},
                      "GOOGL": {"org": 1, "title": 0, "both": 0},
                      "TGT": {"org": 0, "title": 1, "both": 0}}  # fmt: skip
    assert only == [
        {"ticker": "UBER", "name": "uber", "title": "Uber cuts prices", "url": "https://x/2"},
        {"ticker": "TGT", "name": "target", "title": "Target practice", "url": "https://x/4"},
    ]


def test_to_label_orders_by_hash_drops_repeats_and_caps() -> None:
    only = [{"ticker": "UBER", "url": f"https://x/{i}", "title": str(i)} for i in range(40)]
    only += [{"ticker": "UBER", "url": "https://x/3", "title": "again"},
             {"ticker": "TGT", "url": "https://x/99", "title": "t"}]  # fmt: skip
    chosen = s.to_label(only, "UBER", per=10)
    assert len(chosen) == 10
    assert [a["url"] for a in chosen] == sorted((a["url"] for a in chosen), key=s.label_order)
    assert all(a["ticker"] == "UBER" for a in chosen)
    assert len(s.to_label(only, "UBER", per=100)) == 40  # the repeat counts once
    assert s.label_order("a") != s.label_order("b") and len(s.label_order("a")) == 64


def test_run_counts_batches_and_skips_missing_ones() -> None:
    first, second = datetime(2026, 1, 3, tzinfo=UTC), datetime(2026, 1, 6, 13, tzinfo=UTC)

    def get(url: str) -> bytes:
        if "20260106130000" in url:
            raise urllib.error.HTTPError(url, 404, "gone", {}, None)  # type: ignore[arg-type]
        return _zip([_row("", "Uber cuts prices")])

    result = s.run(get, [first, second], NAMED)
    assert result["batches"] == [{"at": first.isoformat(), "articles": 1}]
    assert result["missing"] == [second.isoformat()]
    assert result["counts"] == {"UBER": {"org": 0, "title": 1, "both": 0}}
    assert result["only"][0]["at"] == first.isoformat()


def test_run_stops_on_another_http_error() -> None:
    def get(url: str) -> bytes:
        raise urllib.error.HTTPError(url, 500, "down", {}, None)  # type: ignore[arg-type]

    with pytest.raises(urllib.error.HTTPError):
        s.run(get, [s.FIRST], NAMED)


def test_lines_hold_batches_and_tickers_and_labels_hold_the_kept() -> None:
    result = {"batches": [{"at": "t1", "articles": 3}], "missing": ["t2"],
              "counts": {"UBER": {"org": 0, "title": 2, "both": 1}},
              "only": [{"ticker": "UBER", "url": "u", "title": "Uber"},
                       {"ticker": "TGT", "url": "v", "title": "Target"}]}  # fmt: skip
    assert s.lines(result) == [
        {"kind": "batch", "at": "t1", "articles": 3},
        {"kind": "missing", "at": "t2"},
        {"kind": "ticker", "ticker": "UBER", "org": 0, "title": 2, "both": 1},
    ]
    assert s.labels(result, kept=("UBER",)) == [{"ticker": "UBER", "url": "u", "title": "Uber"}]


def test_committed_labels_are_the_sample_s_articles() -> None:
    labelled = [json.loads(x) for x in (s.OUT.parent / "gdelt-title-match-labels.jsonl").open()]
    counts = {x["ticker"]: x for x in map(json.loads, s.OUT.open()) if x["kind"] == "ticker"}
    assert {x["ticker"] for x in labelled} == set(s.KEPT)
    for ticker in s.KEPT:
        mine = [x for x in labelled if x["ticker"] == ticker]
        assert len(mine) == min(s.PER, len({x["url"] for x in mine}))
        assert [x["url"] for x in mine] == sorted((x["url"] for x in mine), key=s.label_order)
        assert len(mine) <= counts[ticker]["title"]
        assert all(isinstance(x["about"], bool) and x["note"] for x in mine if not x["about"])


def test_main_writes_the_three_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(s, "sample", lambda: [s.FIRST])
    monkeypatch.setattr(gdelt, "fetch", lambda url: _zip([_row("", "Uber cuts prices")]))
    monkeypatch.setattr(gdelt, "names", lambda registry: NAMED)
    out, every = tmp_path / "out.jsonl", tmp_path / "logs" / "all.jsonl"
    label = tmp_path / "logs" / "label.jsonl"
    argv = ["x", "--out", str(out), "--all", str(every), "--label", str(label)]
    monkeypatch.setattr(sys, "argv", argv)
    s.main()
    assert [json.loads(x)["kind"] for x in out.read_text().splitlines()] == ["batch", "ticker"]
    assert json.loads(every.read_text())["ticker"] == "UBER"
    assert json.loads(label.read_text())["title"] == "Uber cuts prices"
