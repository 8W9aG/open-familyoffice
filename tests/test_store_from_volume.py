"""The copy of the store from the Modal Volume, for the site build (#300). No test uses Modal."""

# Reads data: docs/tickers, units

import importlib.util
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import pytest
from modal.exception import ResourceExhaustedError
from modal.volume import FileEntryType

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "store_from_volume.py"
_SPEC = importlib.util.spec_from_file_location("store_from_volume", SCRIPT)
sfv = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(sfv)

NOW = datetime(2026, 11, 28, 14, 0, tzinfo=UTC)


@dataclass
class Entry:
    path: str
    type: FileEntryType


class FakeVolume:
    """A Volume of files by path. It records each read, and never writes."""

    def __init__(self, files, fail=None):
        self.files, self.fail, self.reads = files, fail, []

    def listdir(self, path, *, recursive=False):
        if self.fail:
            raise self.fail
        if path == "/":
            tops = sorted({p.lstrip("/").split("/")[0] for p in self.files})
            return [Entry(t, FileEntryType.DIRECTORY) for t in tops]
        assert recursive
        inside = [p for p in self.files if p.lstrip("/").startswith(path + "/")]
        folders = sorted({p.rsplit("/", 1)[0] for p in inside})
        return [*(Entry(f, FileEntryType.DIRECTORY) for f in folders),
                *(Entry(p, FileEntryType.FILE) for p in inside)]  # fmt: skip

    def read_file(self, path):
        self.reads.append(path)
        data = self.files[path]
        yield data[:3]
        yield data[3:]


def test_it_copies_each_folder_and_stamps_the_time(tmp_path):
    volume = FakeVolume({
        "evaluations/strategies/pair.jsonl": b'{"a": 1}\n',
        "/ledgers/strategies/pair.jsonl": b'{"b": 2}\n',
        "graphs/macro.jsonl": b'{"c": 3}\n',
        "failures/strategies/pair.jsonl": b'{"d": 4}\n',
        "pulls.jsonl": b"not copied\n",
    })  # fmt: skip
    notes = sfv.copy(volume, tmp_path / "copy", NOW)
    copy = tmp_path / "copy"
    assert (copy / "evaluations" / "strategies" / "pair.jsonl").read_bytes() == b'{"a": 1}\n'
    assert (copy / "ledgers" / "strategies" / "pair.jsonl").read_bytes() == b'{"b": 2}\n'
    assert (copy / "graphs" / "macro.jsonl").read_bytes() == b'{"c": 3}\n'
    assert not (copy / "pulls.jsonl").exists()
    assert (copy / "read_at.txt").read_text() == "2026-11-28T14:00:00+00:00\n"
    assert (copy / "failures" / "strategies" / "pair.jsonl").read_bytes() == b'{"d": 4}\n'
    assert notes == ["evaluations/: 1 file(s)", "ledgers/: 1 file(s)", "graphs/: 1 file(s)",
                     "failures/: 1 file(s)",
                     "kalshi_books/ isn't on the Volume yet, so the copy is empty"]  # fmt: skip
    assert sfv.FOLDERS == ("evaluations", "ledgers", "graphs", "failures", "kalshi_books")
    assert int(FileEntryType.FILE) == sfv.FILE


def test_a_folder_not_on_the_volume_yet_is_copied_empty(tmp_path):
    notes = sfv.copy(FakeVolume({"evaluations/strategies/x.jsonl": b"{}\n"}), tmp_path, NOW)
    assert notes[1] == "ledgers/ isn't on the Volume yet, so the copy is empty"
    assert (tmp_path / "ledgers").is_dir() and not any((tmp_path / "ledgers").iterdir())


def test_a_second_copy_drops_what_the_volume_no_longer_has(tmp_path):
    sfv.copy(FakeVolume({"evaluations/strategies/old.jsonl": b"{}\n"}), tmp_path, NOW)
    sfv.copy(FakeVolume({"evaluations/strategies/new.jsonl": b"{}\n"}), tmp_path, NOW)
    assert [p.name for p in (tmp_path / "evaluations" / "strategies").iterdir()] == ["new.jsonl"]


def test_one_kind_of_one_folder_can_be_copied_alone(tmp_path):
    files = {f"{f}/{k}/x.jsonl": b"{}\n" for f in ("evaluations", "ledgers")
             for k in ("strategies", "portfolios")}  # fmt: skip
    volume = FakeVolume(files)
    notes = sfv.copy(volume, tmp_path, NOW, ("evaluations",), "portfolios")
    assert notes == ["evaluations/: 1 file(s)"]
    assert volume.reads == ["evaluations/portfolios/x.jsonl"]
    assert not (tmp_path / "ledgers").exists()


@pytest.mark.parametrize("path", ["evaluations/../state.json", "ledgers/x.jsonl"])
def test_an_entry_outside_its_folder_is_refused(tmp_path, path):
    class Odd(FakeVolume):
        def listdir(self, where, *, recursive=False):
            if where == "/":
                return [Entry("evaluations", FileEntryType.DIRECTORY)]
            return [Entry(path, FileEntryType.FILE)]

    with pytest.raises(sfv.VolumeError, match="is not inside evaluations/$"):
        sfv.copy(Odd({}), tmp_path, NOW)


def test_an_unreadable_volume_fails_with_its_reason(tmp_path, capsys):
    volume = FakeVolume({}, fail=RuntimeError("no token"))
    reason = "^can't read the Volume open-familyoffice-data: no token$"
    with pytest.raises(sfv.VolumeError, match=reason):
        sfv.copy(volume, tmp_path, NOW)
    assert sfv.main([str(tmp_path)], volume) == 1
    assert capsys.readouterr().out == (
        "::error::can't read the Volume open-familyoffice-data: no token. "
        "The deploy needs MODAL_TOKEN_ID and MODAL_TOKEN_SECRET.\n"
    )
    assert not (tmp_path / "read_at.txt").exists()


class Limited(FakeVolume):
    """A Volume whose rate limit refuses the first reads of some paths."""

    def __init__(self, files, refusals):
        super().__init__(files)
        self.refusals = refusals

    def refuse(self, path):
        if self.refusals.get(path, 0):
            self.refusals[path] -= 1
            raise ResourceExhaustedError("Rate limit exceeded.")

    def listdir(self, path, *, recursive=False):
        self.refuse(path)
        return super().listdir(path, recursive=recursive)

    def read_file(self, path):
        chunks = super().read_file(path)
        yield next(chunks)
        self.refuse(path)  # halfway through the file
        yield from chunks


@pytest.fixture
def slept(monkeypatch):
    pauses = []
    monkeypatch.setattr(sfv.patient.time, "sleep", pauses.append)
    return pauses


def test_a_read_that_the_rate_limit_refuses_is_asked_again(tmp_path, slept, capsys):
    bars = "observations/fred/DTB3.jsonl"
    files = {"graphs/macro.jsonl": b'{"c": 3}\n', bars: b'{"a": 1}\n'}
    refusals = {"/": 1, "graphs": 2, "graphs/macro.jsonl": 1, "observations": 1, bars: 1}
    volume = Limited(files, refusals)
    assert "graphs/: 1 file(s)" in sfv.copy(volume, tmp_path, NOW)
    assert slept == [15, 15, 30, 15]  # each read starts from the shortest wait
    assert sfv.copy_series(volume, tmp_path, [bars]) == "observations/: 1 of 1 series"
    assert slept == [15, 15, 30, 15, 15, 15]
    assert {p: (tmp_path / p).read_bytes() for p in files} == files  # no chunk is there twice
    said = capsys.readouterr().err.splitlines()
    assert said[2] == "Rate limit exceeded. Asking again in 30 seconds."
    assert len(said) == len(slept)


def test_a_rate_limit_that_outlasts_the_waits_fails_with_its_reason(tmp_path, slept):
    volume = Limited({"graphs/macro.jsonl": b"{}\n"}, {"graphs": 5})
    reason = r"^can't read the Volume open-familyoffice-data: Rate limit exceeded\.$"
    with pytest.raises(sfv.VolumeError, match=reason):
        sfv.copy(volume, tmp_path, NOW)
    assert slept == [15, 30, 60, 120]
    assert volume.refusals == {"graphs": 0}  # asked five times
    assert not (tmp_path / "read_at.txt").exists()


def test_another_error_is_not_asked_again(tmp_path, slept):
    class Broken(FakeVolume):
        def read_file(self, path):
            raise RuntimeError("lost")

    reason = "^can't read the Volume open-familyoffice-data: lost$"
    with pytest.raises(sfv.VolumeError, match=reason):
        sfv.copy(Broken({"graphs/macro.jsonl": b"{}\n"}), tmp_path, NOW)
    assert slept == []


def test_main_prints_each_note(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(sfv, "series", list)  # no series: tests/test_ticker_history_chart.py
    volume = FakeVolume({"ledgers/portfolios/mix.jsonl": b"{}\n"})
    assert sfv.main([str(tmp_path / "out")], volume) == 0
    assert capsys.readouterr().out == (
        "evaluations/ isn't on the Volume yet, so the copy is empty\nledgers/: 1 file(s)\n"
        "graphs/ isn't on the Volume yet, so the copy is empty\n"
        "failures/ isn't on the Volume yet, so the copy is empty\n"
        "kalshi_books/ isn't on the Volume yet, so the copy is empty\n"
        "observations/: 0 of 0 series\n"
    )
    assert volume.reads == ["ledgers/portfolios/mix.jsonl"]


@pytest.mark.parametrize("argv", [[], ["a", "b"]])
def test_main_needs_one_folder(argv, capsys):
    assert sfv.main(argv, FakeVolume({})) == 2
    assert capsys.readouterr().err == "usage: store_from_volume.py <folder>\n"


def test_main_looks_the_volume_up_by_its_name(monkeypatch, tmp_path):
    import modal

    seen = []
    monkeypatch.setattr(modal.Volume, "from_name", lambda name: seen.append(name) or FakeVolume({}))
    assert sfv.main([str(tmp_path)]) == 0
    assert seen == ["open-familyoffice-data"]
