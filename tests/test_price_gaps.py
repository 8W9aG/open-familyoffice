"""Check the local price audit against the Nuverra gap and strict limits."""

# Reads data: scripts/price_gaps.py

import importlib
import json
import runpy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
gaps = importlib.import_module("price_gaps")


def bar(day: int, close: float, volume: int = 0) -> str:
    """Encode a daily observation."""
    return (
        json.dumps({"time": f"2017-10-{day:02}", "values": {"Close": close, "Volume": volume}})
        + "\n"
    )


@pytest.mark.parametrize("close", [0.49, 0.5, 2, 2.01])
def test_limits(tmp_path, close):
    """Only strict moves after ten bars count, even with zero volume on the day."""
    path = tmp_path / "TEST.jsonl"
    path.write_text("".join(bar(i, 1) for i in range(1, 11)) + bar(11, close))
    expected = [] if close in (0.5, 2) else [f"TEST 2017-10-11 10 1 {close}"]
    assert gaps.scan(path) == expected


def test_revisions(tmp_path, monkeypatch, capsys):
    """Sort dates, take the last revision, and reset the count on a trade."""
    path = tmp_path / "NES.jsonl"
    path.touch()
    assert gaps.scan(path) == []
    path.write_text(bar(1, 1))
    assert gaps.scan(path) == []
    rows = "".join(bar(i, 0.2584) for i in range(1, 12)) + bar(12, 15.12, 1)
    path.write_text(rows + bar(2, 0.2584, 1))
    assert gaps.scan(path) == []
    path.write_text(rows + bar(1, 0.2584, 1))
    monkeypatch.setattr(sys, "argv", ["price_gaps.py", str(tmp_path)])
    runpy.run_path(gaps.__file__, run_name="__main__")
    assert capsys.readouterr().out == "NES 2017-10-12 10 0.2584 15.12\n"
