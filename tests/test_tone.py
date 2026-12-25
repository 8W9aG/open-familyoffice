"""Loughran-McDonald filing tone with point-in-time tf.idf on sec-text (#927)."""

import io
import json
import math
from datetime import UTC, datetime

import pytest
from click.testing import CliRunner

from open_familyoffice import cli
from open_familyoffice.data.filings import filings, spinoffs, tone
from open_familyoffice.data.markets import fetchers
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source
from tests.test_filings import _edgar

FAKE_CSV = (
    "Word,Negative,Positive,Uncertainty,Litigious,Strong_Modal,Weak_Modal\n"
    "LOSS,2009,0,0,0,0,0\n"
    "FRAUD,2009,0,0,2009,0,0\n"
    "RETIRED,-2020,0,0,0,0,0\n"
    "GAIN,0,2009,0,0,0,0\n"
    "RISK,0,0,2009,0,0,0\n"
    "MUST,0,0,0,0,2009,0\n"
    ",2009,0,0,0,0,0\n"
    "MAY,0,0,0,0,0,2009\n"
    "NEUTRAL,0,,0,0,0,0\n"
)


def test_parse_dictionary_reads_positive_years_and_records_version():
    assert tone._words("Don’t") == {"don't": 1}
    d = tone.parse_dictionary(FAKE_CSV, version="LM-2025", source="https://example.org/lm.csv")
    assert d.version == "LM-2025"
    assert d.source == "https://example.org/lm.csv"
    assert d.lists["negative"] == frozenset({"loss", "fraud"})
    assert "retired" not in d.lists["negative"]  # negative year = removed from list
    assert d.lists["positive"] == frozenset({"gain"})
    assert d.lists["uncertainty"] == frozenset({"risk"})
    assert d.lists["litigious"] == frozenset({"fraud"})
    assert d.lists["strong_modal"] == frozenset({"must"})
    assert d.lists["weak_modal"] == frozenset({"may"})

    # Default version falls back to a deterministic SHA-256 prefix.
    auto = tone.parse_dictionary("Word,Negative\nLOSS,1\n")
    assert auto.version.startswith("sha256:") and len(auto.version) == len("sha256:") + 16
    assert auto.source == ""
    assert auto.lists == {"negative": frozenset({"loss"})}

    msg = r"^Master Dictionary CSV must include 'Word' and 'Negative' columns$"
    with pytest.raises(ValueError, match=msg):
        tone.parse_dictionary("Term,Positive\nGAIN,1\n")
    with pytest.raises(ValueError, match=msg):
        tone.parse_dictionary("Word,Positive\nGAIN,1\n")


def test_dictionary_caches_on_volume_and_validates_https_and_size(monkeypatch, tmp_path):
    assert tone.cached_dictionary(tmp_path) is None
    with pytest.raises(FileNotFoundError, match="no cached dictionary"):
        tone.load_dictionary(tmp_path)
    with pytest.raises(ValueError, match="https://"):
        tone.load_dictionary(tmp_path, url="http://example.org/lm.csv")

    # Test real _fetch path with mocked urlopen, including MAX_BYTES limit.
    class _Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

    monkeypatch.setattr(
        tone.urllib.request, "urlopen", lambda _u, timeout=60: _Resp(b"01234567890")
    )
    monkeypatch.setattr(tone, "MAX_BYTES", 10)
    with pytest.raises(ValueError, match="^dictionary CSV: the reply is over 10 bytes$"):
        tone.load_dictionary(tmp_path, url="https://example.org/big.csv")

    monkeypatch.setattr(tone, "MAX_BYTES", 1024 * 1024)
    short = _Resp(b"Word,Neg")
    short.length = 7  # what http.client still expects
    monkeypatch.setattr(tone.urllib.request, "urlopen", lambda _u, timeout=60: short)
    with pytest.raises(ValueError, match="^dictionary CSV: the reply was cut short, 7 bytes"):
        tone.load_dictionary(tmp_path, url="https://example.org/short.csv")

    seen_req: list[tuple[str, int]] = []

    def fake_open(url, timeout=None):
        seen_req.append((url, timeout))
        return _Resp(FAKE_CSV.encode("utf-8-sig"))

    monkeypatch.setattr(tone.urllib.request, "urlopen", fake_open)
    loaded = tone.load_dictionary(tmp_path, url="https://example.org/lm.csv", version="v2025")
    assert seen_req == [("https://example.org/lm.csv", 60)]
    assert loaded.version == "v2025"
    assert loaded.source == "https://example.org/lm.csv"
    assert tone.dictionary_path(tmp_path).is_file()
    # Saving again onto the existing dictionaries/ directory succeeds (exist_ok=True).
    tone.save_dictionary(tmp_path, loaded)

    # Subsequent load reads the Volume cache without touching the network.
    called = []
    cached = tone.load_dictionary(tmp_path, get=lambda u: called.append(u) or b"")
    assert cached == loaded and not called

    # Custom get callable downloads and caches on a fresh store without using _fetch.
    custom = tone.load_dictionary(
        tmp_path / "custom",
        url="https://example.org/custom.csv",
        get=lambda u: called.append(u) or b"Word,Negative\nBAD,2020\n",
    )
    assert called == ["https://example.org/custom.csv"]
    assert custom.lists["negative"] == frozenset({"bad"})


def test_point_in_time_tfidf_across_three_filings_never_uses_future_filings():
    d = tone.parse_dictionary("Word,Negative,Positive\nLOSS,2009,0\nFRAUD,2009,0\nGAIN,0,2009\n")
    f1 = tone.Document(
        "1/a", "2023-02-01T20:00:00+00:00", {"full": "loss sales revenue", "risk": "loss"}
    )
    # Filing 2 introduces "fraud" twice: tf=2, total=3, unique=2, a_j=1.5, N=2, df("fraud")=1.
    f2 = tone.Document(
        "1/b", "2024-02-01T20:00:00+00:00", {"full": "Fraud fraud sales", "risk": ""}
    )
    # Filing 3 repeats "fraud" a year later, changing df("fraud") from 1 to 2 for N=3.
    f3 = tone.Document("1/c", "2025-02-01T20:00:00+00:00", {"full": "fraud fraud sales"})

    first_two = tone.score_filings([f2, f1], d)  # out-of-order input still sorts by accepted
    all_three = tone.score_filings([f3, f1, f2], d)

    # Adding f3 later MUST NOT change f1's or f2's point-in-time weights.
    assert all_three["1/a"] == first_two["1/a"]
    assert all_three["1/b"] == first_two["1/b"]

    # Check exact Loughran-McDonald (2011) Eq. (1) values on all three filings.
    assert all_three["1/a"]["tone_negative_share_full"] == pytest.approx(1 / 3)
    assert all_three["1/a"]["tone_negative_tfidf_full"] == 0.0  # N=1, df=1 -> log(1)=0
    assert all_three["1/a"]["tone_positive_share_full"] == 0.0

    expected_f2 = ((1.0 + math.log(2)) / (1.0 + math.log(1.5))) * math.log(2 / 1)
    expected_f3 = ((1.0 + math.log(2)) / (1.0 + math.log(1.5))) * math.log(3 / 2)
    assert all_three["1/b"]["tone_negative_share_full"] == pytest.approx(2 / 3)
    assert all_three["1/b"]["tone_negative_tfidf_full"] == pytest.approx(expected_f2)
    assert all_three["1/b"]["tone_negative_share_risk"] == 0.0  # empty section
    assert all_three["1/b"]["tone_negative_tfidf_risk"] == 0.0
    assert all_three["1/c"]["tone_negative_tfidf_full"] == pytest.approx(expected_f3)
    assert (
        all_three["1/c"]["tone_negative_tfidf_full"] < all_three["1/b"]["tone_negative_tfidf_full"]
    )

    # Filings sharing the exact same acceptance timestamp share the same known corpus.
    tie_a = tone.Document("1/x", "2024-06-01T12:00:00+00:00", {"full": "loss gain"})
    tie_b = tone.Document("2/y", "2024-06-01T12:00:00+00:00", {"full": "fraud gain"})
    assert tone.score_filings([tie_a, tie_b], d) == tone.score_filings([tie_b, tie_a], d)


def test_filings_pull_and_cli_record_tone_fields_and_skip_non_measured_forms(monkeypatch, tmp_path):
    assert tone.corpus_documents(tmp_path) == []
    d = tone.parse_dictionary(FAKE_CSV, version="LM-test")
    tone.save_dictionary(tmp_path, d)

    get, _ = _edgar()
    store = Store(tmp_path)
    # _edgar has 10-K (2025), 10-K (2026), 10-K/A (skipped), 10-Q (2026), S-1 (skipped) -> 3 bars.
    new, revised = filings.pull(store, 1, get, datetime(2026, 6, 1, tzinfo=UTC))
    assert (new, revised) == (3, 0)
    bars = store.bars(Source("sec-text", "1"))
    assert [b.time for b in bars] == [
        "2025-02-03T20:00:00+00:00",
        "2026-02-01T20:00:00+00:00",
        "2026-05-01T20:00:00+00:00",
    ]
    # First 10-K has tone fields; second 10-K has both similarity and tone fields.
    assert "tone_uncertainty_share_risk" in bars[0].values
    assert "cosine_risk" not in bars[0].values
    assert "cosine_risk" in bars[1].values and "tone_uncertainty_share_risk" in bars[1].values
    assert bars[1].values["tone_uncertainty_share_risk"] > 0.0
    # 10-Q has tone on its full text.
    assert "tone_negative_share_full" in bars[2].values

    # Non-directory stray file under filings/ is ignored by corpus_documents.
    (tmp_path / "filings" / "README.txt").write_text("ignore")
    corpus = tone.corpus_documents(tmp_path)
    assert len(corpus) == 3
    assert sorted(doc.accepted for doc in corpus) == [
        "2025-02-03T20:00:00+00:00",
        "2026-02-01T20:00:00+00:00",
        "2026-05-01T20:00:00+00:00",
    ]

    # CLI sec-text with --dictionary-url caches dictionary on a fresh store and echoes version.
    fresh = tmp_path / "cli_store"
    monkeypatch.setattr(fetchers, "_sec", get)
    monkeypatch.setattr(spinoffs.time, "sleep", lambda _s: None)
    monkeypatch.setattr(tone, "_fetch", lambda _u: FAKE_CSV.encode())
    result = CliRunner().invoke(
        cli.main,
        [
            "sec-text",
            "1",
            "--store",
            str(fresh),
            "--dictionary-url",
            "https://example.org/lm.csv",
            "--dictionary-version",
            "LM-cli",
        ],
    )
    assert result.exit_code == 0, result.output
    assert result.output == "dictionary: LM-cli\n1: 3 new and 0 revised measures\n"
    cached = json.loads(tone.dictionary_path(fresh).read_text())
    assert cached["version"] == "LM-cli"
