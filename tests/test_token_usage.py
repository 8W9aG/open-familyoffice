"""Tests for scripts/token_usage.py and scripts/agent_loop.sh (#1448)."""

from __future__ import annotations

import importlib.util
import json
import os
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "token_usage.py"
LOOP_SCRIPT = ROOT / "scripts" / "agent_loop.sh"

_spec = importlib.util.spec_from_file_location("token_usage", SCRIPT)
token_usage = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(token_usage)


def test_result_tokens_reads_model_usage_for_forked_skills_and_falls_back_to_usage():
    forked = {
        "usage": {
            "input_tokens": 0,
            "cache_read_input_tokens": 0,
            "cache_creation_input_tokens": 0,
            "output_tokens": 0,
        },
        "modelUsage": {
            "claude-opus": {
                "inputTokens": 10,
                "cacheReadInputTokens": 24_000,
                "cacheCreationInputTokens": 9_500,
                "outputTokens": 120,
            }
        },
        "total_cost_usd": 0.15,
        "num_turns": 0,
    }
    got = token_usage.result_tokens(forked)
    assert got["total_input"] == 33_510
    assert got["output_tokens"] == 120
    assert got["cost_usd"] == 0.15

    direct = {
        "usage": {
            "input_tokens": 5,
            "cache_read_input_tokens": 1_000,
            "cache_creation_input_tokens": 200,
            "output_tokens": 50,
        },
        "total_cost_usd": 0.02,
        "num_turns": 3,
    }
    got_direct = token_usage.result_tokens(direct)
    assert got_direct["total_input"] == 1_205
    assert got_direct["num_turns"] == 3


def test_extract_result_line_and_format_run_line():
    text = "Finished checks.\nRESULT: #1448 #1450 merged cut token use\n"
    assert token_usage.extract_result_line(text) == "RESULT: #1448 #1450 merged cut token use"
    assert token_usage.extract_result_line("only plain text") == "only plain text"
    assert token_usage.extract_result_line("") == "(no output)"

    record = {
        "is_error": False,
        "result": text,
        "total_cost_usd": 1.25,
        "usage": {"input_tokens": 100, "cache_read_input_tokens": 900, "output_tokens": 40},
    }
    line = token_usage.format_run_line(2, record)
    assert line == (
        "run 2: ok | in=1,000 | out=40 | cost=$1.25 | RESULT: #1448 #1450 merged cut token use"
    )


def test_summarize_loop_log_and_report(tmp_path):
    log = tmp_path / "next-issue.jsonl"
    rows = [
        {
            "type": "result",
            "is_error": False,
            "num_turns": 25,
            "total_cost_usd": 0.5,
            "result": "RESULT: #10 #11 merged ok",
            "modelUsage": {
                "m": {"inputTokens": 100, "cacheReadInputTokens": 900_000, "outputTokens": 500}
            },
        },
        {
            "type": "result",
            "is_error": False,
            "num_turns": 30,
            "total_cost_usd": 0.7,
            "result": "RESULT: #12 #13 merged ok",
            "modelUsage": {
                "m": {"inputTokens": 200, "cacheReadInputTokens": 1_100_000, "outputTokens": 700}
            },
        },
    ]
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    assert token_usage.is_loop_log(log) is True
    runs = token_usage.summarize_loop_log(log)
    assert [r["total_input"] for r in runs] == [900_100, 1_100_200]
    rendered = token_usage.report(runs, last=5)
    assert "RESULT: #10 #11 merged ok" in rendered
    assert "mean=1,000,150" in rendered


def test_summarize_transcript_splits_loop_runs_and_counts_polls(tmp_path):
    transcript = tmp_path / "session.jsonl"
    entries = [
        {
            "type": "user",
            "timestamp": "2026-12-02T10:00:00Z",
            "message": {"content": "<command-name>/loop</command-name>"},
        },
        {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "usage": {
                    "input_tokens": 10,
                    "cache_read_input_tokens": 100_000,
                    "output_tokens": 50,
                },
                "content": [
                    {"type": "tool_use", "name": "Bash", "input": {"command": "gh pr checks 42"}}
                ],
            },
        },
        {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "usage": {
                    "input_tokens": 10,
                    "cache_read_input_tokens": 120_000,
                    "output_tokens": 50,
                },
                "content": [
                    {
                        "type": "tool_use",
                        "name": "Bash",
                        "input": {"command": "gh pr checks 42 --watch --fail-fast"},
                    },
                    {"type": "text", "text": "RESULT: draw-1 strat candidate #42 merged"},
                ],
            },
        },
    ]
    transcript.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
    assert token_usage.is_loop_log(transcript) is False
    runs = token_usage.summarize_transcript(transcript)
    assert len(runs) == 1
    assert runs[0]["calls"] == 2
    assert runs[0]["total_input"] == 220_020
    assert runs[0]["first_ctx"] == 100_010
    assert runs[0]["carry_input"] == 200_020
    assert runs[0]["poll_calls"] == 1
    assert runs[0]["result"] == "RESULT: draw-1 strat candidate #42 merged"


def test_agent_loop_dry_run_and_mocked_execution(tmp_path):
    dry = subprocess.run(
        [str(LOOP_SCRIPT), "land-experiment", "--runs", "3", "--max-budget-usd", "5", "--dry-run"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "claude -p /land-experiment --output-format json --no-session-persistence" in dry.stdout
    assert "--max-budget-usd 5" in dry.stdout
    assert "logs/land-experiment.jsonl" in dry.stdout

    bad = subprocess.run(
        [str(LOOP_SCRIPT), "unknown-skill"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad.returncode == 2

    # Mock `claude` on PATH to verify JSONL logging, one-line summary, and stop-on-error.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake_claude = bin_dir / "claude"
    count_file = tmp_path / "count.txt"
    run1 = json.dumps(
        {
            "type": "result",
            "is_error": False,
            "num_turns": 2,
            "total_cost_usd": 0.1,
            "result": "RESULT: #1 #2 merged ok",
            "modelUsage": {
                "m": {
                    "inputTokens": 5,
                    "cacheReadInputTokens": 50_000,
                    "cacheCreationInputTokens": 5_000,
                    "outputTokens": 100,
                }
            },
        }
    )
    run2 = json.dumps(
        {
            "type": "result",
            "is_error": True,
            "num_turns": 1,
            "total_cost_usd": 0.05,
            "result": "RESULT: #3 - stopped error",
            "modelUsage": {
                "m": {
                    "inputTokens": 5,
                    "cacheReadInputTokens": 20_000,
                    "cacheCreationInputTokens": 2_000,
                    "outputTokens": 20,
                }
            },
        }
    )
    fake_claude.write_text(
        f"""#!/usr/bin/env bash
n=$(($(cat "{count_file}" 2>/dev/null || echo 0) + 1))
echo "$n" > "{count_file}"
if [ "$n" -eq 1 ]; then
  printf '%s\\n' '{run1}'
else
  printf '%s\\n' '{run2}'
fi
""",
        encoding="utf-8",
    )
    fake_claude.chmod(fake_claude.stat().st_mode | stat.S_IEXEC)

    log_file = tmp_path / "next-issue.jsonl"
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
    res = subprocess.run(
        [str(LOOP_SCRIPT), "next-issue", "--runs", "5", "--log", str(log_file)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 1
    lines = res.stdout.strip().splitlines()
    assert len(lines) == 2
    assert "run 1: ok | in=55,005" in lines[0]
    assert "RESULT: #1 #2 merged ok" in lines[0]
    assert "run 2: error | in=22,005" in lines[1]
    assert len(log_file.read_text(encoding="utf-8").splitlines()) == 2
