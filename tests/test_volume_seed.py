"""Seed the local backtest cache from the Modal Volume, read only, given credentials (#1108)."""

import json
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice import volume_seed
from open_familyoffice.store import Bar, Store
from open_familyoffice.tick import pull
from open_familyoffice.units import Source

SPY = Source("yahoo-finance", "SPY")
VIX = Source("fred", "VIXCLS")
GONE = Source("fred", "NOPE")
SEEN = datetime(2026, 12, 1, 9, 7, tzinfo=UTC)


class FakeVolume:
    """A Volume that holds a store's files, and records each read."""

    def __init__(self, root: Path):
        self.root, self.reads = root, []

    def read_file(self, path):
        self.reads.append(path)
        data = (self.root / path).read_bytes()  # FileNotFoundError when missing, as Modal raises
        return [data[:5], data[5:]]  # in chunks


def _volume(tmp_path):
    """A Volume with SPY's daily and hourly bars and VIX, and their last pulls."""
    store = Store(tmp_path / "volume")
    store.record(SPY, [Bar("2026-11-27T05:00:00+00:00", {"Close": 600.0})], SEEN)
    store.record(SPY, [Bar("2026-11-27T05:00:00+00:00", {"Close": 601.0})],  # a revision
                 datetime(2026, 12, 1, 10, 7, tzinfo=UTC))  # fmt: skip
    store.record(SPY, [Bar("2026-11-28T14:30:00+00:00", {"Close": 602.0})], SEEN, "hourly")
    store.record(VIX, [Bar("2026-11-27T00:00:00+00:00", {"value": 16.0})], SEEN)
    store.pulled(SPY, SEEN)
    store.pulled(SPY, SEEN, "hourly")
    return FakeVolume(store.root), store


def test_only_the_wanted_series_are_copied_byte_for_byte_with_their_last_pull(tmp_path):
    volume, held = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    # The missing series comes first, so the ones after it are still seeded.
    found = volume_seed.seed(volume, shared, [(GONE, "daily"), (SPY, "daily"), (SPY, "hourly")])
    assert found == {"yahoo-finance/SPY": "seeded", "yahoo-finance/SPY@hourly": "seeded",
                     "fred/NOPE": "not on the Volume"}  # fmt: skip
    for horizon in ("daily", "hourly"):
        assert (shared.root / shared.file(SPY, horizon)).read_bytes() == (
            held.root / held.file(SPY, horizon)
        ).read_bytes()  # each as-of time kept
        assert shared.last_pull(SPY, horizon) == SEEN
    assert [r["values"]["Close"] for r in shared.records(SPY)] == [600.0, 601.0]  # the revision
    assert not (shared.root / shared.file(VIX)).exists()  # not wanted: not copied
    assert volume.reads[0] == "state.json" and "observations/fred/VIXCLS.jsonl" not in volume.reads


def test_a_local_series_is_left_alone_and_never_read_from_the_volume(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    shared.record(SPY, [Bar("2026-11-30T05:00:00+00:00", {"Close": 610.0})], SEEN)
    before = (shared.root / shared.file(SPY)).read_bytes()
    found = volume_seed.seed(volume, shared, [(SPY, "daily"), (VIX, "daily")])
    assert found == {"yahoo-finance/SPY": "local", "fred/VIXCLS": "seeded"}  # the next one too
    assert (shared.root / shared.file(SPY)).read_bytes() == before
    assert volume.reads == ["state.json", "observations/fred/VIXCLS.jsonl"]


def test_a_state_with_no_pulls_seeds_with_no_last_pull(tmp_path):
    volume, held = _volume(tmp_path)
    (held.root / "state.json").write_text(json.dumps({"actions": {}}))
    shared = Store(tmp_path / "shared")
    assert volume_seed.seed(volume, shared, [(SPY, "daily")]) == {"yahoo-finance/SPY": "seeded"}
    assert shared.last_pull(SPY) is None


def test_a_volume_with_no_state_seeds_with_no_last_pull(tmp_path):
    volume, held = _volume(tmp_path)
    (held.root / "state.json").unlink()
    shared = Store(tmp_path / "shared")
    assert volume_seed.seed(volume, shared, [(VIX, "daily")]) == {"fred/VIXCLS": "seeded"}
    assert shared.last_pull(VIX) is None and shared.bars(VIX)[0].values["value"] == 16.0
    assert json.loads((held.root / held.file(VIX)).read_text().splitlines()[0])["time"]


def test_the_top_up_fetches_only_what_the_volume_lacks(tmp_path):
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    volume_seed.seed(volume, shared, [(SPY, "daily")])
    asked = []

    def fetch(symbol, horizon, last):
        asked.append(last)
        return [Bar("2026-11-30T05:00:00+00:00", {"Close": 612.0})]

    later = datetime(2026, 12, 3, tzinfo=UTC)  # the seeded pull is a day old: due again
    assert pull(shared, {"yahoo-finance": fetch}, {(SPY, "daily"): "daily"}, later) == {
        "yahoo-finance/SPY": "ok"}  # fmt: skip
    assert asked == ["2026-11-27T05:00:00+00:00"]  # from the Volume's last bar, not from scratch
    same_day = datetime(2026, 12, 1, 12, tzinfo=UTC)  # within a day of the Volume's last pull
    fresh = Store(tmp_path / "fresh")
    volume_seed.seed(volume, fresh, [(SPY, "daily")])
    assert pull(fresh, {"yahoo-finance": fetch}, {(SPY, "daily"): "daily"}, same_day) == {
        "yahoo-finance/SPY": "not due"}  # fmt: skip


def test_a_volume_needs_credentials(tmp_path, monkeypatch):
    monkeypatch.undo()  # conftest stops every other test from reading the Volume
    assert volume_seed.from_env({}, tmp_path) is None
    assert volume_seed.from_env({"MODAL_TOKEN_ID": "a"}, tmp_path) is None  # half a token
    looked = []

    class Modal:
        class Volume:
            @staticmethod
            def from_name(name):
                looked.append(name)
                return "volume"

    monkeypatch.setitem(__import__("sys").modules, "modal", Modal)
    tokens = {"MODAL_TOKEN_ID": "a", "MODAL_TOKEN_SECRET": "b"}
    assert volume_seed.from_env(tokens, tmp_path) == "volume"
    (tmp_path / ".modal.toml").write_text("[default]\n")
    assert volume_seed.from_env({}, tmp_path) == "volume"
    assert looked == ["open-familyoffice-data"] * 2
    # With no arguments it reads this process's environment and this user's home folder.
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setattr(Path, "home", lambda: empty)
    monkeypatch.delenv("MODAL_TOKEN_ID", raising=False)
    monkeypatch.delenv("MODAL_TOKEN_SECRET", raising=False)
    assert volume_seed.from_env() is None
    monkeypatch.setenv("MODAL_TOKEN_ID", "a")
    monkeypatch.setenv("MODAL_TOKEN_SECRET", "b")
    assert volume_seed.from_env() == "volume"
    monkeypatch.delenv("MODAL_TOKEN_ID")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)  # its .modal.toml
    assert volume_seed.from_env() == "volume"


def test_the_report_counts_each_status():
    statuses = {"a": "seeded", "b": "seeded", "c": "local", "d": "not on the Volume"}
    assert volume_seed.report(statuses) == (
        "seeded 2 series from the Volume, 1 already local, 1 not on the Volume"
    )


def test_a_backtest_seeds_its_cache_or_says_it_pulls_from_the_providers(tmp_path, capsys):
    import importlib
    import sys

    sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
    backtest = importlib.import_module("backtest")
    volume, _ = _volume(tmp_path)
    shared = Store(tmp_path / "shared")
    backtest.seed_cache(shared, {(SPY, "daily"): "daily"}, volume)
    assert "seeded 1 series from the Volume" in capsys.readouterr().err
    assert shared.bars(SPY)[0].values["Close"] == 601.0
    backtest.seed_cache(Store(tmp_path / "other"), {(SPY, "daily"): "daily"})  # no Volume
    assert "no Modal credentials" in capsys.readouterr().err
    assert not (tmp_path / "other").exists()
