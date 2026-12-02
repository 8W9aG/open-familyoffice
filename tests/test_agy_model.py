"""Tests for scripts/agy_model.py: the Antigravity CLI's model, chosen by quota."""

from __future__ import annotations

import importlib.util
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("agy_model", ROOT / "scripts" / "agy_model.py")
agy_model = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(agy_model)

USAGE = (
    "Gemini Models\tWeekly Limit Remaining\t0%\t2026-12-08T06:03:53Z\n"
    "Gemini Models\tFive Hour Limit Remaining\t100%\t2026-12-03T03:03:53Z\n"
    "Claude and GPT models\tWeekly Limit Remaining\t100%\t1970-01-01T00:00:00Z\n"
    "Claude and GPT models\tFive Hour Limit Remaining\t40%\t2026-12-03T03:08:10Z\n"
    "a line\twith no\tpercent\n"
    "Broken\tWindow\tnot%\n"
)
MODELS = (
    "\x1b[K⠋ Fetching available models...\n"
    "gemini-4-neon-high\tGemini 4 Neon (High)\n"
    "claude-opus-5-5-low\tClaude Opus 5.5 (Low)\n"
    "claude-opus-5-5-high\tClaude Opus 5.5 (High)\n"
    "gpt-6\tGPT 6\n"
    "other-model\tOther\n"
)


def test_parse_usage_keeps_each_groups_smallest_window():
    found = agy_model.parse_usage(USAGE)
    assert found == {
        "Gemini Models": (0.0, "2026-12-08T06:03:53Z"),
        "Claude and GPT models": (40.0, "2026-12-03T03:08:10Z"),
    }
    assert agy_model.parse_usage("Solo\tWindow\t5%") == {"Solo": (5.0, "")}


def test_parse_models_reads_the_names_in_order():
    assert agy_model.parse_models(MODELS) == [
        "gemini-4-neon-high", "claude-opus-5-5-low", "claude-opus-5-5-high", "gpt-6", "other-model",
    ]  # fmt: skip


def test_group_of_matches_the_models_family():
    groups = ["Gemini Models", "Claude and GPT models"]
    assert agy_model.group_of("gemini-4-neon-high", groups) == "Gemini Models"
    assert agy_model.group_of("claude-opus-5-5-high", groups) == "Claude and GPT models"
    assert agy_model.group_of("gpt-6", groups) == "Claude and GPT models"
    assert agy_model.group_of("other-model", groups) is None


def test_choose_takes_the_first_preferred_model_with_quota():
    models = agy_model.parse_models(MODELS)
    usage = agy_model.parse_usage(USAGE)
    assert agy_model.choose(models, usage, agy_model.PREFERRED) == "claude-opus-5-5-high"
    assert agy_model.choose(models, usage, ["missing", "gpt-6"]) == "gpt-6"
    assert agy_model.choose(models, usage, []) == "claude-opus-5-5-low"  # agy's own order
    full = {"Gemini Models": (5.0, ""), "Claude and GPT models": (5.0, "")}
    assert agy_model.choose(models, full, agy_model.PREFERRED) == "gemini-4-neon-high"
    empty = {"Gemini Models": (0.0, ""), "Claude and GPT models": (0.0, "")}
    assert agy_model.choose(models, empty, []) == "other-model"  # no group: taken to have quota
    assert agy_model.choose(models[:4], empty, []) is None


def _fake(tmp_path: Path, usage: str, models: str = MODELS, code: int = 0) -> Path:
    fake = tmp_path / "agy"
    (tmp_path / "usage.txt").write_text(usage)
    (tmp_path / "models.txt").write_text(models)
    fake.write_text(f'#!/usr/bin/env bash\ncat "{tmp_path}/$1.txt"\nexit {code}\n')
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    return fake


def test_main_prints_the_model_or_says_why_not(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("AGY_MODELS", raising=False)
    assert agy_model.main(["choose", "--agy", str(_fake(tmp_path, USAGE))]) == 0
    assert capsys.readouterr().out.strip() == "claude-opus-5-5-high"
    monkeypatch.setenv("AGY_MODELS", "gpt-6 claude-opus-5-5-low")
    assert agy_model.main(["choose", "--agy", str(_fake(tmp_path, USAGE))]) == 0
    assert capsys.readouterr().out.strip() == "gpt-6"
    no_quota = USAGE.replace("\t40%", "\t0%").replace("\t100%", "\t0%")
    fake = _fake(tmp_path, no_quota, models="claude-opus-5-5-high\tx\n")
    assert agy_model.main(["choose", "--agy", str(fake)]) == 3
    err = capsys.readouterr().err
    assert "no model has quota left" in err and "Gemini Models at 2026-12-08T06:03:53Z" in err
    fake = _fake(tmp_path, "Solo\tWindow\t0%\n", models="solo-1\tx\n")
    assert agy_model.main(["choose", "--agy", str(fake)]) == 3
    assert "Solo at an unknown time" in capsys.readouterr().err


def test_main_reports_a_failing_agy(tmp_path, capsys):
    assert agy_model.main(["choose", "--agy", str(_fake(tmp_path, USAGE, code=4))]) == 2
    assert "agy usage exited 4" in capsys.readouterr().err
    assert agy_model.main(["choose", "--agy", str(tmp_path / "none")]) == 2
    assert "agy usage:" in capsys.readouterr().err


def test_a_slow_agy_times_out(tmp_path, monkeypatch):
    def slow(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="agy", timeout=1)

    monkeypatch.setattr(agy_model.subprocess, "run", slow)
    with pytest.raises(RuntimeError, match="agy usage"):
        agy_model._agy("agy", "usage")


def test_the_script_runs_from_the_command_line(tmp_path):
    done = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "agy_model.py"), "choose",
         "--agy", str(_fake(tmp_path, USAGE))],
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert done.returncode == 0 and done.stdout.strip() == "claude-opus-5-5-high"
