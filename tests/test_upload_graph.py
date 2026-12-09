"""Tests for safe appending upload of dependency graph builds (scripts/upload_graph.py, #1512)."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "upload_graph.py"


def _module():
    spec = importlib.util.spec_from_file_location("upload_graph", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class FakeVolume:
    """In-memory stand-in for modal.Volume supporting listdir, read_file, and batch_upload."""

    def __init__(self, files: dict[str, bytes] | None = None):
        self.files: dict[str, bytes] = dict(files or {})

    def listdir(self, path: str, *, recursive: bool = False):
        prefix = path.strip("/")
        seen: set[str] = set()
        entries = []
        for key in sorted(self.files):
            clean = key.lstrip("/")
            if not prefix:
                top = clean.split("/", 1)[0]
                if top not in seen:
                    seen.add(top)
                    entries.append(SimpleNamespace(path=top))
            elif clean.startswith(f"{prefix}/"):
                rest = clean[len(prefix) + 1 :]
                name = rest if recursive else rest.split("/", 1)[0]
                full = f"{prefix}/{name}"
                if full not in seen:
                    seen.add(full)
                    entries.append(SimpleNamespace(path=full))
        return entries

    def read_file(self, path: str):
        yield self.files[path.lstrip("/")]

    def batch_upload(self, *, force: bool = False):
        volume = self

        class Batch:
            def __enter__(self):
                return self

            def put_file(self, local_file, remote_path):
                volume.files[remote_path.lstrip("/")] = Path(local_file).read_bytes()

            def __exit__(self, *exc):
                return False

        return Batch()


def _write_local(root: Path, edges: list[dict], trials: list[dict]) -> None:
    (root / "graphs").mkdir(parents=True, exist_ok=True)
    (root / "trials").mkdir(parents=True, exist_ok=True)
    (root / "graphs" / "all.jsonl").write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in edges), encoding="utf-8"
    )
    (root / "trials" / "graph-all.jsonl").write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in trials), encoding="utf-8"
    )


def test_first_upload_and_second_append_preserve_existing_rows_and_other_trials(tmp_path):
    mod = _module()
    volume = FakeVolume({"trials/spy-mom.jsonl": b'{"number":1}\n'})

    first = tmp_path / "first"
    _write_local(
        first,
        [{"as_of": "2026-11-01T00:00:00+00:00", "method": "granger", "source": "a"}],
        [{"number": 1, "family": "graph-all"}, {"number": 2, "family": "graph-all"}],
    )
    assert mod.upload(volume, first) == (1, 2)
    assert volume.files["trials/spy-mom.jsonl"] == b'{"number":1}\n'

    second = tmp_path / "second"
    _write_local(
        second,
        [
            {"as_of": "2026-12-01T00:00:00+00:00", "method": "granger", "source": "a"},
            {"as_of": "2026-12-01T00:00:00+00:00", "method": "pcmci", "source": "a"},
        ],
        [{"number": 1, "family": "graph-all"}, {"number": 2, "family": "graph-all"}],
    )
    assert mod.upload(volume, second) == (2, 2)

    graph_rows = [
        json.loads(line) for line in volume.files["graphs/all.jsonl"].decode().splitlines()
    ]
    assert [(r["as_of"], r["method"]) for r in graph_rows] == [
        ("2026-11-01T00:00:00+00:00", "granger"),
        ("2026-12-01T00:00:00+00:00", "granger"),
        ("2026-12-01T00:00:00+00:00", "pcmci"),
    ]
    trial_rows = [
        json.loads(line) for line in volume.files["trials/graph-all.jsonl"].decode().splitlines()
    ]
    assert [r["number"] for r in trial_rows] == [1, 2, 3, 4]
    assert volume.files["trials/spy-mom.jsonl"] == b'{"number":1}\n'


def test_upload_refuses_missing_empty_or_stale_local_builds_and_cli_exit_codes(tmp_path, capsys):
    mod = _module()
    volume = FakeVolume(
        {
            "graphs/all.jsonl": b'{"as_of":"2026-12-01T00:00:00+00:00","method":"granger"}\n',
            "trials/graph-all.jsonl": b'{"number":1}\n',
        }
    )

    with pytest.raises(mod.UploadError, match="missing local graph file"):
        mod.upload(volume, tmp_path / "missing")

    no_trials = tmp_path / "no-trials"
    (no_trials / "graphs").mkdir(parents=True)
    (no_trials / "graphs" / "all.jsonl").write_text("", encoding="utf-8")
    with pytest.raises(mod.UploadError, match="missing local trial ledger"):
        mod.upload(volume, no_trials)

    empty_graph = tmp_path / "empty-graph"
    _write_local(empty_graph, [], [{"number": 1}])
    with pytest.raises(mod.UploadError, match="has no edges to upload"):
        mod.upload(volume, empty_graph)

    empty_trials = tmp_path / "empty-trials"
    _write_local(empty_trials, [{"as_of": "2026-12-02T00:00:00+00:00", "method": "granger"}], [])
    with pytest.raises(mod.UploadError, match="has no trial rows to upload"):
        mod.upload(volume, empty_trials)

    stale = tmp_path / "stale"
    _write_local(
        stale,
        [{"as_of": "2026-12-01T00:00:00+00:00", "method": "granger"}],
        [{"number": 1}],
    )
    with pytest.raises(mod.UploadError, match="already has granger as of 2026-12-01"):
        mod.upload(volume, stale)

    assert mod.main([], volume=volume) == 2
    assert "usage: upload_graph.py" in capsys.readouterr().err
    assert mod.main([str(stale)], volume=volume) == 1
    assert "already has granger" in capsys.readouterr().err

    fresh = tmp_path / "fresh"
    _write_local(
        fresh,
        [{"as_of": "2026-12-05T00:00:00+00:00", "method": "granger"}],
        [{"number": 1}],
    )
    assert mod.main([str(fresh)], volume=volume) == 0
    assert "appended 1 edges to graphs/all.jsonl and 1 trials to trials/graph-all.jsonl" in (
        capsys.readouterr().out
    )
