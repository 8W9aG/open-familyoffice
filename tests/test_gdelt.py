"""News emotion counts per ticker, from GDELT's GKG batches, fetched forward (#963)."""

# Reads data: units, docs/analyses/gdelt-company-names-labels.jsonl

import io
import json
import urllib.error
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from click.testing import CliRunner

from open_familyoffice.data.macro import gdelt as g
from open_familyoffice.data.markets import web
from open_familyoffice.fields import RegistryError, aliases
from open_familyoffice.schedule import HOURLY
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Registry, Source, Ticker

AT = datetime(2026, 12, 1, 22, 0, tzinfo=UTC)
LABELS = (Path(__file__).resolve().parents[1] / "docs" / "analyses"
          / "gdelt-company-names-labels.jsonl")  # fmt: skip


def _ticker(i, name, market="equities", tradable=True, names=(), title_names=(), exact=()):
    return Ticker(i, name, market, "X", True, "USD", (Source("p", i),), tradable=tradable,
                  aliases=tuple(names), title_names=tuple(title_names),
                  exact_aliases=tuple(exact))  # fmt: skip


REGISTRY = Registry({}, {
    "NVDA": _ticker("NVDA", "NVIDIA Corporation"),
    "GOOG": _ticker("GOOG", "Alphabet Inc. (Class C)"),
    "GOOGL": _ticker("GOOGL", "Alphabet Inc. (Class A)", names=("alphabet", "google")),
    "KO": _ticker("KO", "The Coca-Cola Company"),
    "UBER": _ticker("UBER", "Uber", names=("uber technologies",), title_names=("uber",)),
    "SPY": _ticker("SPY", "Nvidia", market="funds", title_names=("spy",)),  # not an equity
    "OLD": _ticker("OLD", "Old Co", tradable=False, title_names=("old",)),
}, {}, {})  # fmt: skip


def _row(orgs, scores, page=None):
    row = [""] * 27
    row[g.ORGANISATIONS], row[g.GCAM] = orgs, scores
    if page is not None:
        row[g.EXTRAS] = f"<PAGE_LINKS>a;b</PAGE_LINKS><PAGE_TITLE>{page}</PAGE_TITLE>"
    return row


def _zip(rows):
    text = "\n".join("\t".join(r) for r in rows)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("batch.gkg.csv", text)
    return buffer.getvalue()


# Names


def test_a_name_is_cleaned_as_news_gives_it():
    assert g.clean("NVIDIA Corporation") == "nvidia"
    assert g.clean("Alphabet Inc. (Class A)") == "alphabet"
    assert g.clean("Eli Lilly and Company") == "eli lilly"
    assert g.clean("Mondelēz International") == "mondelez international"
    assert g.clean("The Coca-Cola Company") == g.clean("coca-cola") == "coca cola"
    assert g.clean("Merck & Co.") == "merck" and g.clean("S&P Global") == "s p global"


def test_a_name_loses_only_closed_parentheses():
    assert g.clean("Alpha (one) Beta (two) Gamma") == "alpha beta gamma"
    assert g.clean("Alpha (one) Beta (two") == "alpha beta two"
    assert g.clean("Alpha (one") == "alpha one" and g.clean("Alpha) one") == "alpha one"


def test_a_page_title_needs_both_of_its_tags():
    def of(extras):
        return g.title([""] * g.EXTRAS + [extras])

    assert of("<X>a</X><PAGE_TITLE> A &amp; B\nC </PAGE_TITLE><Y>") == "A & B\nC"
    assert of("<PAGE_TITLE>one</PAGE_TITLE><PAGE_TITLE>two</PAGE_TITLE>") == "one"
    assert of(f"<PAGE_TITLE>{'a' * g.MAX_TITLE}</PAGE_TITLE>") == "a" * 2000
    assert of(f"<PAGE_TITLE>{'a' * (g.MAX_TITLE + 1)}</PAGE_TITLE>") == ""  # too long (#3846)
    assert of(f"{'a' * 5000}<PAGE_TITLE>late</PAGE_TITLE>") == "late"  # only the title has a limit
    assert of("<PAGE_TITLE>open") == of("shut</PAGE_TITLE>") == of("") == ""


def test_a_long_name_or_title_is_read_in_one_pass():
    # A search that starts again at each opening takes many minutes here, past the tests' limit
    assert g.clean("(" * 1_000_000) == ""
    assert g.title([""] * g.EXTRAS + ["<PAGE_TITLE>" * 500_000]) == ""


def test_a_name_drops_and_and_a_possessive_as_gdelt_does():  # #2007
    assert g.clean("Johnson & Johnson") == g.clean("johnson johnson") == "johnson johnson"
    assert g.clean("Procter & Gamble") == "procter gamble"
    curly = "McDonald\N{RIGHT SINGLE QUOTATION MARK}s"
    assert g.clean("McDonald's") == g.clean(curly) == "mcdonald"
    assert g.clean("The Campbell's Company") == g.clean("campbell company") == "campbell"
    assert g.clean("lowe's companies") == "lowe companies" and g.clean("LOWE'S") == "lowe"
    assert g.clean("Lowe's") == "lowe" and g.clean("AT&T") == "at t"
    assert g.clean("m company") == g.clean("m co") == "m"  # 3M, with GDELT's digit dropped
    assert g.clean("Moody's Corporation") == "moody" and g.clean("its") == "its"
    assert g.clean("Victoria's Secret & Co. (VSCO, spin-off 2021-08-02)") == "victoria secret"


def test_gdelt_s_spellings_of_the_companies_with_an_and_or_a_possessive():  # #2007
    from open_familyoffice import units

    found = [_row("johnson johnson;procter gamble", "wc:10"), _row("mcdonald", "wc:10"),
             _row("mcdonalds;lowe companies", "wc:10"), _row("campbell company", "wc:10"),
             _row("campbell soup", "wc:10"), _row("m co", "wc:10"),
             _row("m india ltd", "wc:10")]  # fmt: skip
    tickers, _ = g.bars(found, g.names(units.load()), AT)
    mentions = {t: bar.values["mentions"] for t, bar in tickers.items()}
    assert mentions == {"JNJ": 1, "PG": 1, "MCD": 2, "LOW": 1, "CPB": 2, "MMM": 1}


def test_gdelt_s_spellings_of_the_companies_whose_name_keeps_a_word():  # #3425
    from open_familyoffice import units

    found = [_row("uber technologies inc", "wc:10"), _row("verizon communications", "wc:10"),
             _row("verizon;honeywell international inc", "wc:10"),
             _row("honeywell international", "wc:10")]  # fmt: skip
    tickers, _ = g.bars(found, g.names(units.load()), AT)
    mentions = {t: bar.values["mentions"] for t, bar in tickers.items()}
    assert mentions == {"UBER": 1, "VZ": 2, "HON": 2}


def test_gdelt_s_spellings_of_five_companies_that_it_cuts_or_renames():  # #4316
    from open_familyoffice import units

    found = [_row("america corp;AMERICA CORPORATION", "wc:10"), _row("america co", "wc:10"),
             _row("america inc;america;america holdings", "wc:10"),  # Subaru of America, Inc.
             _row("tmobile", "wc:10"), _row("t-mobile", "wc:10"), _row("us inc", "wc:10"),
             _row("cognizant technology solutions corp", "wc:10"),
             _row("cognizant technology", "wc:10"), _row("priceline group inc", "wc:10"),
             _row("schlumberger limited", "wc:10"),
             _row("", "wc:10", "BofA lifts its target"), _row("", "wc:10", "T-Mobile US gains"),
             _row("", "wc:10", "Bank of America opens a branch"),
             _row("", "wc:10", "Booking.com and Ryanair agree"), _row("", "wc:10", "SLB wins"),
             _row("", "wc:10", "The Cognizant Classic"),
             _row("", "wc:10", "AES conventions")]  # fmt: skip
    registry = units.load()
    tickers, _ = g.bars(found, g.names(registry), AT, g.title_names(registry))
    mentions = {t: bar.values["mentions"] for t, bar in tickers.items()}
    assert mentions == {"BAC": 4, "TMUS": 3, "CTSH": 2, "BKNG": 2, "SLB": 2}


def test_each_name_of_4316_has_a_labelled_precision_of_0_9():
    from open_familyoffice import units

    labels = [json.loads(x) for x in LABELS.read_text().splitlines()]
    about: dict[tuple[str, str, str], list[bool]] = {}
    for x in labels:
        for name in x["name"].split(", "):
            about.setdefault((x["ticker"], x["field"], name), []).append(x["about"])
        assert x["about"] or x["note"], x["url"]
    precise = {key for key, found in about.items() if sum(found) >= 0.9 * len(found)}
    registry = units.load()
    used = {(t, field, name) for t in ("BAC", "TMUS", "CTSH", "BKNG", "SLB", "AES")
            for field in ("aliases", "title_names", "exact_aliases")
            for name in getattr(registry.tickers[t], field)}  # fmt: skip
    assert used == precise


def test_an_exact_alias_keeps_its_suffix_and_the_first_id_keeps_a_shared_one():  # #4316
    extra = Registry({}, {
        "B": _ticker("B", "Beta", exact=("shared corp", "beta co")),
        "A": _ticker("A", "Alpha", exact=("shared corp",)),
        "U": _ticker("U", "Untradable", tradable=False, exact=("untradable corp",)),
    }, {}, {})  # fmt: skip
    named = g.names(extra)
    assert named == {"alpha": "A", "beta": "B", "shared corp": "A", "beta co": "B"}
    tickers, _ = g.bars([_row("Shared Corp", "wc:10"), _row("shared inc", "wc:10")], named, AT)
    assert {t: bar.values["mentions"] for t, bar in tickers.items()} == {"A": 1}


def test_names_cover_tradable_equities_and_an_alias_wins():
    named = g.names(REGISTRY)
    assert named == {"alphabet": "GOOGL", "google": "GOOGL", "nvidia": "NVDA",
                     "coca cola": "KO", "uber": "UBER", "uber technologies": "UBER"}  # fmt: skip
    assert "old co" not in named  # untradable


def test_a_property_fund_is_named_as_an_equity_is():  # #1714
    fund = _ticker("R", "Homes Trust", market="real estate", title_names=("homestrust",))
    found = Registry({}, {"R": fund}, {}, {})
    assert g.names(found)["homes trust"] == "R"
    assert g.title_names(found) == {"homestrust": "R"}


def test_title_names_cover_tradable_equities_and_first_id_wins():  # #3447
    extra = Registry({}, {
        "B": _ticker("B", "Beta", title_names=("shared", "beta's")),
        "A": _ticker("A", "Alpha", title_names=("shared",)),
        "F": _ticker("F", "Fund", market="funds", title_names=("fund",)),
        "U": _ticker("U", "Untradable", tradable=False, title_names=("untradable",)),
    }, {}, {})  # fmt: skip
    assert g.title_names(extra) == {"shared": "A", "beta": "B"}
    assert g.title_names(REGISTRY) == {"uber": "UBER"}


def test_title_extracts_decoded_page_title_or_empty():  # #3447
    assert g.title(_row("", "wc:10", " Uber &amp; Lyft&#39;s\nplan ")) == "Uber & Lyft's\nplan"
    assert g.title(_row("", "wc:10")) == ""
    assert g.title([""] * 26) == ""  # len(row) == EXTRAS has no V2ExtrasXML field


def test_bars_matches_allowlisted_title_names_once_as_whole_words():  # #3447
    from open_familyoffice import units

    found = [
        _row("", "wc:10,c15.15:2", "Uber's new fares"),  # title only
        _row("uber technologies", "wc:20,c15.15:1", "Uber cuts fares"),  # both: counts once
        _row("", "wc:10", "Ubers and applesauce"),  # substrings: no match
        _row("", "wc:15", "Amazon &amp; Apple join Tesla, Nike, Cisco"),  # five brands in title
    ]
    titled = g.title_names(units.load()) | {"": "BAD"}
    tickers, total = g.bars(found, g.names(units.load()), AT, titled)
    assert tickers["UBER"].values["mentions"] == 2
    assert tickers["UBER"].values["words"] == 30
    assert tickers["UBER"].values["wna anger"] == 3
    for sym in ("AMZN", "AAPL", "TSLA", "NKE", "CSCO"):
        assert tickers[sym].values["mentions"] == 1
    assert "BAD" not in tickers
    assert total.values["articles"] == 4
    # Without titled, title-only rows are not matched
    org_only, _ = g.bars(found, g.names(units.load()), AT)
    assert set(org_only) == {"UBER"} and org_only["UBER"].values["mentions"] == 1


def test_aliases_are_a_list_of_names_in_lower_case():
    path = Path("registry/tickers/X.yaml")
    assert aliases(path, ["google", "alphabet"]) == ("google", "alphabet")
    assert aliases(path, []) == ()
    for bad in ("google", ["Google"], [""], [3]):
        with pytest.raises(RegistryError, match="^registry/tickers/X.yaml: aliases is not"):
            aliases(path, bad)
        with pytest.raises(RegistryError, match="^registry/tickers/X.yaml: title_names is not"):
            aliases(path, bad, "title_names")


# A batch


def test_gcam_scores_are_read_and_bad_ones_skipped():
    assert g.gcam("wc:30,c5.32:2,v10.1:0.5,c15.15:1") == {"wc": 30.0, "c5.32": 2.0,
                                                         "v10.1": 0.5, "c15.15": 1.0}  # fmt: skip
    assert g.gcam("") == {} and g.gcam("wc:x,c6.4:3") == {"c6.4": 3.0}


def test_a_batch_s_rows_come_from_its_zip():
    assert g.rows(_zip([_row("nvidia", "wc:3"), _row("", "")])) == [
        _row("nvidia", "wc:3"), _row("", "")]  # fmt: skip
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("b.csv", b"caf\xe9\tx")
    assert g.rows(buffer.getvalue()) == [["caf\ufffd", "x"]]  # a byte that isn't UTF-8


def test_each_mentioned_ticker_gets_a_bar_and_every_article_counts_in_all():
    found = [_row("nvidia;google", "wc:100,c15.15:2,c5.33:1,c6.6:4"),
             _row("NVIDIA Corp.;the coca-cola company", "wc:50,c15.15:1"),
             _row("white house", "wc:20"), _row("white house", ""), ["too", "short"]]  # fmt: skip
    tickers, total = g.bars(found, g.names(REGISTRY), AT)
    assert set(tickers) == {"NVDA", "GOOGL", "KO"}
    nvda = tickers["NVDA"].values
    assert (nvda["mentions"], nvda["words"], nvda["wna anger"]) == (2, 150, 3)
    assert (nvda["liwc anxiety"], nvda["lm uncertainty"], nvda["wna joy"]) == (1, 4, 0)
    assert set(nvda) == {"mentions", "words", KNOWN, *g.DIMENSIONS}
    assert tickers["KO"].values["mentions"] == 1
    assert total.values == {"articles": 4, "words": 170, KNOWN: AT.timestamp()}
    assert tickers["NVDA"].time == total.time == AT.isoformat()


# The batches due


def test_the_batches_due_are_those_of_the_last_day_that_the_store_lacks():  # #3935
    assert g.due(set(), AT) == [AT]
    assert g.due({AT - 3 * g.STEP}, AT) == [AT - 2 * g.STEP, AT - g.STEP, AT]
    assert g.due({AT}, AT) == []
    gap = {AT - 4 * g.STEP, AT - 2 * g.STEP, AT}  # none before the first one recorded
    assert g.due(gap, AT) == [AT - 3 * g.STEP, AT - g.STEP]
    far = g.due({AT - timedelta(days=9)}, AT)
    assert far == g.stamps(AT - timedelta(days=1), AT + g.STEP) and len(far) == 97


def test_a_batch_comes_from_the_storage_bucket_which_keeps_no_404():  # #3935
    fake = FakeGdelt(AT)
    g.batch(fake, {}, AT)
    assert fake.asked == ["https://storage.googleapis.com/data.gdeltproject.org/gdeltv2/"
                          "20261201220000.gkg.csv.zip"]  # fmt: skip


def test_the_latest_batch_s_time_comes_from_gdelt_s_list():
    text = (b"1 a http://data.gdeltproject.org/gdeltv2/20261201220000.export.CSV.zip\n"
            b"2 b http://data.gdeltproject.org/gdeltv2/20261201220000.gkg.csv.zip\n")  # fmt: skip
    assert g.latest(lambda url: text) == AT
    assert g.latest(lambda url: b"\xff " + text) == AT  # a byte that isn't ASCII is skipped
    with pytest.raises(ValueError, match="names no GKG batch"):
        g.latest(lambda url: b"nothing here")


def test_fetch_reads_a_url_with_the_project_s_agent(monkeypatch):
    asked = []

    def urlopen(request, timeout):
        asked.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO(b"body")

    monkeypatch.setattr(g.urllib.request, "urlopen", urlopen)
    assert g.fetch("http://example.test/x", gap=0) == b"body"
    assert asked == [("http://example.test/x", web.AGENT, 120)]
    monkeypatch.setattr(g, "MAX_ZIP", 3)
    with pytest.raises(ValueError, match=r"^http://example\.test/x: the reply is over 3 bytes$"):
        g.fetch("http://example.test/x", gap=0)


# The pull


class FakeGdelt:
    """GDELT's latest list and its batches, with some batches missing or broken."""

    def __init__(self, newest, missing=(), broken=(), found=None):
        self.newest, self.missing, self.broken, self.asked = newest, missing, broken, []
        self.found = found or [_row("nvidia", "wc:10,c15.15:1"), _row("white house", "wc:5")]

    def __call__(self, url):
        self.asked.append(url)
        if url == g.LATEST:
            return f"1 a http://x/{self.newest:%Y%m%d%H%M%S}.gkg.csv.zip\n".encode()
        stamp = url.rsplit("/", 1)[1][:14]
        if stamp in self.missing or stamp in self.broken:
            code = 404 if stamp in self.missing else 500
            raise urllib.error.HTTPError(url, code, "x", {}, None)
        return _zip(self.found)


def test_the_pull_records_each_batch_and_catches_up_on_missed_ones(tmp_path):
    store = Store(tmp_path)
    first = g.pull(store, REGISTRY, FakeGdelt(AT), AT)
    assert first == {"batches": 1, "missing": 0, "bars": 1}
    nvda = store.bars(Source(g.DATASET, "NVDA"), HOURLY)
    assert [b.values["mentions"] for b in nvda] == [1]
    later = AT + 3 * g.STEP
    gap = (AT + g.STEP).strftime("%Y%m%d%H%M%S")
    again = g.pull(store, REGISTRY, FakeGdelt(later, missing=(gap,)), later)
    assert again == {"batches": 2, "missing": 1, "bars": 2}
    every = store.bars(Source(g.DATASET, g.ALL), HOURLY)
    assert [b.time for b in every] == [AT.isoformat(), (AT + 2 * g.STEP).isoformat(),
                                       later.isoformat()]  # fmt: skip
    assert g.pull(store, REGISTRY, FakeGdelt(later, missing=(gap,)), later)["batches"] == 0
    two = [gap, (later + g.STEP).strftime("%Y%m%d%H%M%S")]
    third = g.pull(store, REGISTRY, FakeGdelt(later + 2 * g.STEP, missing=two), later)
    assert third == {"batches": 1, "missing": 2, "bars": 1}  # each missing batch counts


def test_a_batch_missing_on_one_tick_is_recorded_on_the_next_when_it_was_seen(tmp_path):  # #3935
    store, gap = Store(tmp_path), AT + g.STEP
    g.pull(store, REGISTRY, FakeGdelt(AT), AT)
    later = AT + 2 * g.STEP
    g.pull(store, REGISTRY, FakeGdelt(later, missing=(_stamp(gap),)), later)
    now = AT + timedelta(hours=1)
    newest = FakeGdelt(AT + 3 * g.STEP)
    assert g.pull(store, REGISTRY, newest, now) == {"batches": 2, "missing": 0, "bars": 2}
    for symbol in ("NVDA", g.ALL):
        source = Source(g.DATASET, symbol)
        bars = store.bars(source, HOURLY)
        assert [b.time for b in bars] == [(AT + k * g.STEP).isoformat() for k in range(4)]
        # The late batch is known when the tick saw it. The others are known at their own times.
        assert [b.values[KNOWN] for b in bars] == [
            t.timestamp() for t in (AT, now, later, AT + 3 * g.STEP)]  # fmt: skip
        assert store.records(source, HOURLY)[-1]["seen_at"] == now.isoformat()
    late = store.bars(Source(g.DATASET, "NVDA"), HOURLY)[1].values
    assert (late["mentions"], late["wna anger"]) == (1, 1)  # its counts are untouched


def test_a_pause_of_more_than_two_hours_loses_no_batch(tmp_path):  # #3935
    store, later = Store(tmp_path), AT + 11 * g.STEP
    g.pull(store, REGISTRY, FakeGdelt(AT), AT)
    stop = FakeGdelt(later, broken=(_stamp(AT + 10 * g.STEP),))
    with pytest.raises(urllib.error.HTTPError):
        g.pull(store, REGISTRY, stop, later)
    every = Source(g.DATASET, g.ALL)
    assert len(store.bars(every, HOURLY)) == 1 + g.PULLED  # the first chunk is kept
    assert g.pull(store, REGISTRY, FakeGdelt(later), later)["batches"] == 3
    bars = store.bars(every, HOURLY)
    assert [b.time for b in bars] == [(AT + k * g.STEP).isoformat() for k in range(12)]
    assert all(b.values[KNOWN] == datetime.fromisoformat(b.time).timestamp() for b in bars)


def test_an_error_other_than_404_stops_the_pull(tmp_path):
    broken = FakeGdelt(AT, broken=(AT.strftime("%Y%m%d%H%M%S"),))
    with pytest.raises(urllib.error.HTTPError):
        g.pull(Store(tmp_path), REGISTRY, broken, AT)


def test_the_command_and_the_modal_task(tmp_path, monkeypatch):
    from open_familyoffice import cli, units
    from tests.test_modal_app import _app

    monkeypatch.setattr(g, "fetch", FakeGdelt(AT))
    monkeypatch.setattr(units, "load", lambda: REGISTRY)
    result = CliRunner().invoke(cli.main, ["gdelt", "--store", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == ["bars: 1", "batches: 1", "missing: 0"]
    modal_app, calls = _app(), []
    monkeypatch.setattr(cli.gdelt_command, "callback", lambda *a: calls.append(("run", a)))
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append(("commit",)))
    modal_app.tick.local("pull-gdelt")
    assert calls == [("run", (Path("/data"),)), ("commit",)]


# The back-fill (#966)


def test_the_batches_between_two_times_start_on_a_batch():
    start = datetime(2024, 1, 1, tzinfo=UTC)
    assert g.stamps(start, start + 2 * g.STEP) == [start, start + g.STEP]
    assert g.stamps(start + timedelta(minutes=1), start + 2 * g.STEP) == [start + g.STEP]
    assert g.stamps(start, start + g.STEP + timedelta(minutes=1)) == [start, start + g.STEP]
    assert g.stamps(start, start) == g.stamps(start, start - g.STEP) == []


def _stamp(at):
    return at.strftime("%Y%m%d%H%M%S")


def test_the_back_fill_reads_each_batch_once_and_resumes_after_a_stop(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "CHUNK", 2)
    store, start = Store(tmp_path), AT - 5 * g.STEP
    times = g.stamps(start, AT)
    stop = FakeGdelt(AT, missing=(_stamp(times[1]),), broken=(_stamp(times[2]),))
    with pytest.raises(urllib.error.HTTPError):  # a 500 in the second chunk stops the run
        g.backfill(store, REGISTRY, stop, start, AT, AT, workers=1)
    every = Source(g.DATASET, g.ALL)
    assert [b.time for b in store.bars(every, HOURLY)] == [times[0].isoformat()]  # chunk one
    again = FakeGdelt(AT, missing=(_stamp(times[1]),))
    found = g.backfill(store, REGISTRY, again, start, AT, AT + g.STEP)
    assert found == {"batches": 3, "missing": 1, "bars": 3}
    assert sorted(again.asked) == sorted(g.BATCH.format(stamp=_stamp(t)) for t in times[1:])
    kept = [t.isoformat() for t in (times[0], *times[2:])]
    assert [b.time for b in store.bars(every, HOURLY)] == kept
    nvda = store.bars(Source(g.DATASET, "NVDA"), HOURLY)
    assert [b.time for b in nvda] == kept
    assert [b.values[KNOWN] for b in nvda] == [datetime.fromisoformat(t).timestamp() for t in kept]
    last = FakeGdelt(AT, missing=(_stamp(times[1]),))
    assert g.backfill(store, REGISTRY, last, start, AT, AT) == {"batches": 0, "missing": 1,
                                                                 "bars": 0}  # fmt: skip
    assert last.asked == [g.BATCH.format(stamp=_stamp(times[1]))]  # only the missing one again
    two_missing = FakeGdelt(AT, missing=(_stamp(times[0]), _stamp(times[1])))
    assert g.backfill(Store(tmp_path / "m"), REGISTRY, two_missing, start, AT, AT)["missing"] == 2


def test_a_back_fill_of_some_tickers_reads_every_batch_and_leaves_all(tmp_path):  # #2007
    store, start = Store(tmp_path), AT - 2 * g.STEP
    g.backfill(store, REGISTRY, FakeGdelt(AT), start, AT, AT)
    every = Source(g.DATASET, g.ALL)
    before = store.records(every, HOURLY)
    both = FakeGdelt(AT, found=[_row("nvidia;google", "wc:10", "Uber cuts fares"),
                                _row("google", "wc:4")])  # fmt: skip
    found = g.backfill(store, REGISTRY, both, start, AT, AT + g.STEP, only={"GOOGL"})
    assert found == {"batches": 2, "missing": 0, "bars": 2}
    assert len(both.asked) == 2  # batches that _all holds are read again
    assert store.records(every, HOURLY) == before  # _all is untouched
    googl = store.bars(Source(g.DATASET, "GOOGL"), HOURLY)
    assert [b.values["mentions"] for b in googl] == [2, 2]
    nvda = store.bars(Source(g.DATASET, "NVDA"), HOURLY)
    assert [b.values["mentions"] for b in nvda] == [1, 1]  # the first run's bars only
    assert store.bars(Source(g.DATASET, "UBER"), HOURLY) == []  # filtered out of titled
    uber_run = g.backfill(store, REGISTRY, both, start, AT, AT + g.STEP, only={"UBER"})
    assert uber_run == {"batches": 2, "missing": 0, "bars": 2}
    uber = store.bars(Source(g.DATASET, "UBER"), HOURLY)
    assert [b.values["mentions"] for b in uber] == [1, 1]


def test_pull_matches_allowlisted_title_names(tmp_path):  # #3447
    store = Store(tmp_path)
    fake = FakeGdelt(AT, found=[_row("", "wc:10,c15.15:1", "Uber launches robots")])
    assert g.pull(store, REGISTRY, fake, AT) == {"batches": 1, "missing": 0, "bars": 1}
    assert [b.values["mentions"] for b in store.bars(Source(g.DATASET, "UBER"), HOURLY)] == [1]


def test_the_back_fill_downloads_with_the_workers_given(tmp_path, monkeypatch):
    made = []

    class Pool(g.ThreadPoolExecutor):
        def __init__(self, workers):
            made.append(workers)
            super().__init__(workers)

    monkeypatch.setattr(g, "ThreadPoolExecutor", Pool)
    g.backfill(Store(tmp_path), REGISTRY, FakeGdelt(AT), AT - g.STEP, AT, AT, workers=3)
    assert made == [3]
    g.pull(Store(tmp_path / "pull"), REGISTRY, FakeGdelt(AT), AT)
    assert made == [3, 1]  # the tick reads one batch at a time


def test_the_back_fill_says_how_far_it_is(tmp_path, monkeypatch):
    made = []

    class Seen(g.Progress):
        def __init__(self, what, total):
            made.append((what, total))
            super().__init__(what, total)

    monkeypatch.setattr(g, "Progress", Seen)
    g.backfill(Store(tmp_path), REGISTRY, FakeGdelt(AT), AT - 3 * g.STEP, AT, AT)
    assert made == [("GDELT batches read", 3)]


def test_the_back_fill_command(tmp_path, monkeypatch):
    from open_familyoffice import cli, units

    monkeypatch.setattr(g, "fetch", FakeGdelt(AT))
    monkeypatch.setattr(units, "load", lambda: REGISTRY)
    args = ["gdelt-backfill", "--store", str(tmp_path), "--start", "2026-12-01T21:30",
            "--end", "2026-12-01T22:00", "--workers", "3"]  # fmt: skip
    result = CliRunner().invoke(cli.main, args)
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == ["bars: 2", "batches: 2", "missing: 0"]
    every = Store(tmp_path).bars(Source(g.DATASET, g.ALL), HOURLY)
    assert [b.time for b in every] == [(AT - 2 * g.STEP).isoformat(), (AT - g.STEP).isoformat()]
    bad = CliRunner().invoke(cli.main, [*args[:-1], "5"])
    assert bad.exit_code != 0  # at most four downloads at once
    some = CliRunner().invoke(cli.main, [*args, "--ticker", "NVDA", "--ticker", "KO"])
    assert some.exit_code == 0, some.output
    assert some.output.splitlines() == ["bars: 2", "batches: 2", "missing: 0"]
    unknown = CliRunner().invoke(cli.main, [*args, "--ticker", "NVDA", "--ticker", "SPY"])
    assert unknown.exit_code == 2 and "no GDELT names for SPY" in unknown.output


def test_a_ticker_file_s_aliases_load():
    from open_familyoffice import units

    data = {"name": "Alphabet Inc. (Class A)", "market": "equities", "venue": "NASDAQ",
            "regulated": True, "currency": "USD",
            "sources": [{"dataset": "yahoo-finance", "symbol": "GOOGL"}]}  # fmt: skip
    path = Path("registry/tickers/GOOGL.yaml")
    assert units._ticker(path, data).aliases == ()
    assert units._ticker(path, data).title_names == ()
    assert units._ticker(path, data | {"aliases": ["google"]}).aliases == ("google",)
    assert units._ticker(path, data | {"title_names": ["google"]}).title_names == ("google",)
    assert units._ticker(path, data).exact_aliases == ()
    exact = units._ticker(path, data | {"exact_aliases": ["google inc"]})
    assert exact.exact_aliases == ("google inc",)
    reg = units.load()
    assert reg.tickers["GOOGL"].aliases == ("alphabet", "google")
    brands = ("AMZN", "AAPL", "TSLA", "UBER", "NKE", "CSCO")
    assert {t: reg.tickers[t].title_names for t in brands} == {
        "AMZN": ("amazon",),
        "AAPL": ("apple",),
        "TSLA": ("tesla",),
        "UBER": ("uber",),
        "NKE": ("nike",),
        "CSCO": ("cisco",),
    }
    with pytest.raises(RegistryError, match=r"^registry/tickers/GOOGL\.yaml: title_names is not"):
        units._ticker(path, data | {"title_names": ["Google"]})
    with pytest.raises(RegistryError, match=r"^registry/tickers/GOOGL\.yaml: exact_aliases is not"):
        units._ticker(path, data | {"exact_aliases": ["Google Inc"]})
    for bad in ({"aliases": ["Google"]}, {"tradable": "yes"}, {"spread": "wide"}):
        with pytest.raises(RegistryError, match="^registry/tickers/GOOGL.yaml: "):  # the file
            units._ticker(path, data | bad)


def test_no_two_series_share_a_file_on_a_disk_that_ignores_case() -> None:
    """The totals series and each ticker's series have distinct names with case ignored (#1985).

    On macOS, ``ALL@hourly.jsonl`` (Allstate) and ``all@hourly.jsonl`` were one file.
    """
    from open_familyoffice import units

    found = [*units.load().tickers, g.ALL]  # the ticker ids, and the totals series
    assert len({name.casefold() for name in found}) == len(found)


def test_latest_uses_https_and_corrupt_batch_is_skipped_and_logged(tmp_path, caplog, monkeypatch):
    import logging

    assert g.LATEST == "https://storage.googleapis.com/data.gdeltproject.org/gdeltv2/lastupdate.txt"
    caplog.set_level(logging.WARNING, logger=g.log.name)
    # Bad zip
    assert g.batch(lambda _: b"not a zip", {}, AT) is None
    assert "skipping corrupt batch" in caplog.text and AT.isoformat() in caplog.text
    # Empty zip (IndexError)
    empty = io.BytesIO()
    with zipfile.ZipFile(empty, "w"):
        pass
    assert g.batch(lambda _: empty.getvalue(), {}, AT) is None
    # Oversized CSV (ValueError)
    monkeypatch.setattr(g, "MAX_CSV", 5)
    assert g.batch(lambda _: _zip([_row("nvidia", "wc:10")]), {}, AT) is None
    monkeypatch.undo()

    # One corrupt batch in a pull does not hold back the newer batch after it.
    store = Store(tmp_path)
    prev = AT - 2 * g.STEP
    corrupt_at = AT - g.STEP
    store.record(Source(g.DATASET, g.ALL), [g.bars([], {}, prev)[1]], prev, HOURLY)

    def get(url):
        if url == g.LATEST:
            return f"1 a http://x/{AT:%Y%m%d%H%M%S}.gkg.csv.zip\n".encode()
        if corrupt_at.strftime("%Y%m%d%H%M%S") in url:
            return b"corrupt"
        return _zip([_row("nvidia", "wc:10")])

    counts = g.pull(store, REGISTRY, get, AT)
    assert counts == {"batches": 1, "missing": 1, "bars": 1}
    assert [b.time for b in store.bars(Source(g.DATASET, g.ALL), HOURLY)] == [
        prev.isoformat(), AT.isoformat()]  # fmt: skip


def test_a_batch_with_an_encrypted_member_is_skipped(caplog):
    raw = bytearray(_zip([_row("nvidia", "wc:10")]))
    raw[6] |= 1  # the encryption flag of the member's own header
    raw[raw.index(b"PK\x01\x02") + 8] |= 1  # and of the archive's directory
    with pytest.raises(RuntimeError, match="encrypted"):
        g.rows(bytes(raw))
    assert g.batch(lambda _: bytes(raw), {}, AT) is None
    [message] = caplog.messages
    assert message.startswith(f"GDELT: skipping corrupt batch {AT.isoformat()}: File ")
