"""Tests for the Antigravity CLI (agy) in scripts/agent_loop.sh and scripts/token_usage.py."""

# Reads data: .gemini, scripts

from __future__ import annotations

import importlib.util
import json
import os
import stat
import subprocess
from pathlib import Path

import pytest

from open_familyoffice import draw
from tests.conftest import LOOP_SECONDS, run_loop

ROOT = Path(__file__).resolve().parents[1]
LOOP = ROOT / "scripts" / "agent_loop.sh"
SCRIPT = ROOT / "scripts" / "token_usage.py"
_spec = importlib.util.spec_from_file_location("token_usage_agy", SCRIPT)
token_usage = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(token_usage)
# A test here runs the loop up to twice, each for up to LOOP_SECONDS under load (#2367).
pytestmark = pytest.mark.timeout(3 * LOOP_SECONDS)

ID = "c1"
# The shape of the events of a real `agy -p ... --output-format stream-json` run.
EVENTS = [
    {"event": "init", "conversation_id": ID, "init": {"cwd": "/x", "tools": ["run_command"]}},
    {"event": "step_update", "step_update": {"step_index": 0, "state": "DONE",
                                             "step_type": "user_input"}},
    {"event": "step_update", "step_update": {
        "step_index": 2, "state": "ACTIVE", "step_type": "tool", "tool_name": "run_command",
        "tool_info": {"name": "run_command", "parameters": {"CommandLine": "make test"}}}},
    {"event": "step_update", "step_update": {
        "step_index": 2, "state": "DONE", "step_type": "tool", "tool_name": "run_command",
        "tool_info": {"name": "run_command", "parameters": {"CommandLine": "make test"},
                      "output": "ok"}}},
    {"event": "step_update", "step_update": {"step_index": 4, "state": "ACTIVE",
                                             "step_type": "agent_response",
                                             "text_delta": "RESULT: dr"}},
    {"event": "step_update", "step_update": {"step_index": 4, "state": "DONE",
                                             "step_type": "agent_response",
                                             "text_delta": "aw ok\n"}},
    {"event": "result", "result": {
        "conversation_id": ID, "status": "SUCCESS", "response": "RESULT: draw ok\n",
        "num_turns": 3, "usage": {"input_tokens": 100, "output_tokens": 20, "thinking_tokens": 5,
                                  "cache_read_tokens": 900, "total_tokens": 125}}},
]  # fmt: skip


def test_agy_lines_show_each_tool_when_it_starts_and_each_text_when_it_ends():
    texts: dict[int, str] = {}
    shown = [line for e in EVENTS for line in token_usage.agy_lines(e, texts)]
    assert shown == ["run_command: make test", "text: RESULT: draw ok"]
    assert texts == {}  # each finished text step is dropped

    def tool(parameters):
        step = {"step_index": 1, "state": "ACTIVE", "step_type": "tool", "tool_name": "t",
                "tool_info": {"parameters": parameters}}  # fmt: skip
        return token_usage.agy_lines({"event": "step_update", "step_update": step}, {})

    assert tool({"Other": 3, "Name": "first string"}) == ["t: first string"]
    assert tool({"AbsolutePath": "/a", "CommandLine": "ls"}) == ["t: ls"]
    assert tool({"CommandLine": "gh issue view 1", "BypassSandbox": True}) == [
        "t: gh issue view 1 (unsandboxed)"
    ]
    assert tool({}) == ["t"]
    tool_err = {
        "step_index": 3,
        "state": "ERROR",
        "step_type": "tool",
        "tool_name": "run_command",
        "tool_info": {"error": {"message": "permission check failed\nsecond line"}},
    }
    assert token_usage.agy_lines({"event": "step_update", "step_update": tool_err}, {}) == [
        "error: run_command: permission check failed"
    ]
    cmd_fail = {
        "step_index": 4,
        "state": "DONE",
        "step_type": "tool",
        "tool_name": "run_command",
        "tool_info": {
            "output": (
                "Command exited with code 4.\n\nCommand output:\nTo get started: gh auth login\n"
            )
        },
    }
    assert token_usage.agy_lines({"event": "step_update", "step_update": cmd_fail}, {}) == [
        "failed: run_command: Command exited with code 4. | To get started: gh auth login"
    ]
    cmd_ok = {
        "step_index": 5,
        "state": "DONE",
        "step_type": "tool",
        "tool_name": "run_command",
        "tool_info": {"output": "Command exited with code 0.\n\nCommand output:\nok\n"},
    }
    assert token_usage.agy_lines({"event": "step_update", "step_update": cmd_ok}, {}) == []
    blank = {"step_index": 5, "state": "DONE", "step_type": "agent_response", "text_delta": " "}
    assert token_usage.agy_lines({"event": "step_update", "step_update": blank}, {}) == []
    error = {"step_index": 1, "state": "DONE", "step_type": "error_message"}
    assert token_usage.agy_lines({"event": "step_update", "step_update": error}, {}) == []
    assert token_usage.agy_lines({"event": "init"}, {}) == []
    assert token_usage.agy_lines({"event": "init", "init": {"permission_mode": "auto"}}, {}) == []
    assert token_usage.agy_lines(
        {"event": "init", "init": {"permission_mode": "request-review"}}, {}
    ) == ["warning: agy permission_mode is request-review; unattended runs stop on denied actions"]


def test_agy_result_takes_the_form_of_claudes():
    record = token_usage.agy_result(EVENTS[-1])
    assert record["type"] == "result" and not record["is_error"]
    assert record["result"] == "RESULT: draw ok\n" and record["num_turns"] == 3
    tokens = token_usage.result_tokens(record)
    assert (tokens["total_input"], tokens["output_tokens"], tokens["cost_usd"]) == (1000, 25, 0.0)
    assert record["agy"]["status"] == "SUCCESS"
    failed = token_usage.agy_result(
        {"event": "result", "result": {"status": "ERROR", "error": "quota reached"}}
    )
    assert failed["is_error"] and failed["result"] == "quota reached"
    assert token_usage.result_tokens(failed)["total_input"] == 0
    assert token_usage.agy_result({"event": "result"})["is_error"]
    denied = token_usage.agy_result(
        {
            "event": "result",
            "result": {
                "status": "SUCCESS",
                "response": "Waiting for next_issue.py.\n",
                "denied_actions": [
                    {"action": "command", "display_name": "Bash"},
                    {"action": "edit", "display_name": "edit"},
                    {"action": "", "display_name": ""},
                    "other",
                ],
            },
        }
    )
    assert denied["is_error"]
    assert denied["result"] == "denied actions: Bash (command), edit, unknown, other"
    denied_err = token_usage.agy_result(
        {
            "event": "result",
            "result": {"status": "ERROR", "denied_actions": [{"action": "command"}]},
        }
    )
    assert denied_err["is_error"] and denied_err["result"] == "denied actions: command"


def test_stream_reads_an_agy_run(tmp_path, capsys):
    log = tmp_path / "l.jsonl"
    lines = [json.dumps(e) for e in EVENTS]
    assert token_usage.stream(lines, 1, log, None, False, "agy/claude-sonnet-5-5-low") == 0
    # Each line starts with the UTC time (#1811), the same with agy as with claude.
    out = [line.split(" ", 1)[1] for line in capsys.readouterr().out.splitlines()]
    assert out[:2] == ["[run 1] run_command: make test", "[run 1] text: RESULT: draw ok"]
    assert out[2].startswith("run 1: 0 s | ok | in=1,000 | out=25 | driver=agy/claude-sonnet-5-5")
    assert token_usage.is_loop_log(log)  # the token report reads it as a loop log
    (run,) = token_usage.summarize_loop_log(log)
    assert run["total_input"] == 1000 and run["result"] == "RESULT: draw ok"
    error = {"event": "result", "result": {"status": "ERROR", "error": "quota"}}
    assert token_usage.stream([json.dumps(error)], 2, log, None, True, "agy/x") == 1


def _dry(*args: str, skill: str = "land-experiment", cli: str = "agy"):
    return subprocess.run(
        [str(LOOP), skill, "--here", "--cli", cli, "--dry-run", *args],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )  # fmt: skip


def test_agent_loop_builds_the_agy_command():
    done = _dry("--model", "claude-sonnet-5-5-low")
    assert done.returncode == 0, done.stderr
    assert done.stdout.startswith(f"env {draw.DRIVER}=agy/claude-sonnet-5-5-low ")
    assert "driver_bin" not in done.stdout  # PRs land as usual
    assert ".claude/skills/land-experiment/SKILL.md" in done.stdout
    # Both skills default agy to --mode auto so unattended runs keep permission checks on (#1528).
    default = "--output-format stream-json --mode auto --model claude-sonnet"
    assert default in done.stdout
    assert "--dangerously-skip-permissions" not in done.stdout
    assert "--mode auto" in _dry("--permission-mode", "auto").stdout
    assert "--settings " in done.stdout
    assert ".gemini/antigravity-cli/settings.json" in done.stdout
    settings = json.loads((ROOT / ".gemini/antigravity-cli/settings.json").read_text("utf-8"))
    assert settings["permissions"]["allow"]
    assert "$schema" not in settings  # agy --settings rejects unknown keys like $schema
    assert "--mode auto" in _dry("--permission-mode=auto").stdout
    assert "--mode plan" in _dry("--permission-mode", "plan").stdout
    plain = _dry("--permission-mode", "default").stdout
    assert " --mode " not in plain and "--dangerously" not in plain
    # No --model: the dry run shows that each run chooses the model by quota.
    assert "--model \\<chosen\\ by\\ quota\\ before\\ each\\ run\\>" in plain
    # Worktree mode adds the shared .git dir so git works inside agy's sandbox.
    wt = subprocess.run(
        [str(LOOP), "land-experiment", "--cli", "agy", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert wt.returncode == 0, wt.stderr
    common_git = subprocess.check_output(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=ROOT, text=True,
    ).strip()  # fmt: skip
    assert f"--add-dir {common_git}" in wt.stdout


def test_agent_loop_refuses_bypass_for_every_skill_and_cli():
    """Both skills refuse every bypass form under both CLIs and default to auto (#1528)."""
    forms = (
        ("--permission-mode", "bypass"),
        ("--permission-mode", "bypassPermissions"),
        ("--permission-mode=bypass",),
        ("--permission-mode=bypassPermissions",),
        ("--", "--dangerously-skip-permissions"),
        ("--", "--dangerously-skip-permissions=true"),
        ("--", "--allow-dangerously-skip-permissions"),
        ("--", "--permission-mode=bypass"),
        ("--", "--permission-mode=bypassPermissions"),
        ("--", "--mode=bypass"),
        ("--", "--mode=bypassPermissions"),
        ("--", "--mode", "bypass"),
        ("--", "--permission-mode", "bypassPermissions"),
    )
    for skill in ("next-issue", "land-experiment"):
        for cli in ("claude", "agy"):
            for args in forms:
                run = _dry(*args, skill=skill, cli=cli)
                assert run.returncode == 2, (skill, cli, args, run.stdout, run.stderr)
                assert f"{skill} refuses" in run.stderr
                assert run.stdout == ""
        assert "--permission-mode auto" in _dry(skill=skill, cli="claude").stdout
        agy_out = _dry(skill=skill, cli="agy").stdout
        assert "--mode auto" in agy_out and "--dangerously-skip-permissions" not in agy_out


def test_unattended_land_experiment_disables_web_search():
    """Unattended land-experiment runs skip web search and use local sources only (#1528)."""
    for cli in ("claude", "agy"):
        exp = _dry(skill="land-experiment", cli=cli).stdout
        assert "do\\ not\\ search\\ the\\ web" in exp
        assert "docs/literature/" in exp
        issue = _dry(skill="next-issue", cli=cli).stdout
        assert "do\\ not\\ search\\ the\\ web" not in issue
    claude_exp = _dry(skill="land-experiment", cli="claude").stdout
    assert "--disallowedTools WebSearch\\,WebFetch" in claude_exp
    assert "--disallowedTools" not in _dry(skill="next-issue", cli="claude").stdout


def test_agent_loop_refuses_what_agy_cant_do():
    assert _dry("--provider", "zai").returncode == 2
    assert "--provider works only with --cli claude" in _dry("--provider", "zai").stderr
    assert _dry("--provider", "anthropic").returncode == 0
    budget = _dry("--max-budget-usd", "5")
    assert budget.returncode == 2 and "agy has no spending cap" in budget.stderr
    bad = subprocess.run(
        [str(LOOP), "next-issue", "--here", "--cli", "codex", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert bad.returncode == 2 and "Unknown CLI: codex" in bad.stderr
    claude = subprocess.run(
        [str(LOOP), "next-issue", "--here", "--model", "claude-sonnet-5-5", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )  # fmt: skip
    assert claude.stdout.startswith("claude -p ") and "--model claude-sonnet-5-5" in claude.stdout


USAGE = (
    "Gemini Models\tWeekly Limit Remaining\t{gemini}%\t2026-12-08T06:03:53Z\n"
    "Gemini Models\tFive Hour Limit Remaining\t100%\t2026-12-03T03:03:53Z\n"
    "Claude and GPT models\tWeekly Limit Remaining\t{claude}%\t2026-12-09T22:08:10Z\n"
    "Claude and GPT models\tFive Hour Limit Remaining\t100%\t2026-12-03T03:08:10Z\n"
)
MODELS = "gemini-4-neon-high\tGemini 4 Neon (High)\nclaude-opus-5-5-high\tClaude Opus 5.5 (High)\n"


def _fake_agy(tmp_path: Path, gemini: int = 0, claude: int = 100) -> Path:
    """A fake agy: ``usage`` and ``models`` print the lists, a run prints :data:`EVENTS`."""
    fake = tmp_path / "agy"
    events = "\n".join(json.dumps(e) for e in EVENTS)
    usage = USAGE.format(gemini=gemini, claude=claude)
    fake.write_text(
        f"#!/usr/bin/env bash\n"
        f'case "$1" in\n'
        f"  usage) printf '%s' '{usage}' ;;\n"
        f"  models) printf '%s' '{MODELS}' ;;\n"
        f'  *) echo "${draw.DRIVER} $OFO_UNATTENDED $(command -v gh) $*" > "{tmp_path / "seen"}"\n'
        f"     cat <<'END'\n{events}\nEND\n"
        f"     ;;\n"
        f"esac\n",
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    return fake


def _run_agy(tmp_path: Path, fake: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return run_loop(
        [str(LOOP), "next-issue", "--here", "--cli", "agy", "--runs", "1",
         "--log", str(tmp_path / "n.jsonl"), "--stop-file", str(tmp_path / "stop"), *args],
        cwd=ROOT, env={**os.environ, "AGY": str(fake)},
    )  # fmt: skip


def test_agent_loop_runs_agy_with_the_model_that_has_quota(tmp_path):
    done = _run_agy(tmp_path, _fake_agy(tmp_path, gemini=0, claude=100))
    assert done.returncode == 0, done.stderr
    assert "run 1: agy model claude-opus-5-5-high, chosen by quota" in done.stderr
    assert "[run 1] run_command: make test" in done.stdout
    assert "driver=agy/claude-opus-5-5-high | cost=unpriced | RESULT: draw ok" in done.stdout
    driver, unattended, gh, args = (tmp_path / "seen").read_text().split(" ", 3)
    assert driver == "agy/claude-opus-5-5-high"
    assert unattended == "1"
    assert "driver_bin" not in gh  # the real gh: the PR lands as usual
    wanted = "stream-json --mode auto --model claude-opus-5-5-high"
    assert wanted in args
    assert "--settings " in args and ".gemini/antigravity-cli/settings.json" in args

    # A model given with --model is used as it is, with no look at the quota.
    given = _run_agy(tmp_path, _fake_agy(tmp_path), "--model", "gemini-4-neon-high")
    assert given.returncode == 0 and "chosen by quota" not in given.stderr
    assert "driver=agy/gemini-4-neon-high" in given.stdout


def test_agent_loop_stops_when_no_agy_model_has_quota(tmp_path):
    done = _run_agy(tmp_path, _fake_agy(tmp_path, gemini=0, claude=0))
    assert done.returncode == 3
    assert "no model has quota left" in done.stderr
    assert "stopped before run 1: no agy model to use" in done.stderr
    assert not (tmp_path / "seen").exists()  # no run started


def test_agent_loop_says_so_when_agy_is_missing(tmp_path):
    missing = subprocess.run(
        [str(LOOP), "next-issue", "--here", "--cli", "agy"],
        cwd=ROOT, env={**os.environ, "AGY": str(tmp_path / "none")},
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert missing.returncode == 2 and "agy not found at" in missing.stderr


def test_agent_loop_stops_when_agy_returns_denied_actions(tmp_path):
    """A headless agy run that ends with denied_actions fails and stops the loop (#3084)."""
    denied_events = [
        {"event": "init", "conversation_id": ID, "init": {"permission_mode": "request-review"}},
        {
            "event": "result",
            "result": {
                "conversation_id": ID,
                "status": "SUCCESS",
                "response": "Waiting for preflight.\n",
                "num_turns": 1,
                "usage": {"input_tokens": 10, "output_tokens": 5},
                "denied_actions": [{"action": "command", "display_name": "Bash"}],
            },
        },
    ]
    fake = tmp_path / "agy"
    events = "\n".join(json.dumps(e) for e in denied_events)
    usage = USAGE.format(gemini=100, claude=100)
    fake.write_text(
        f"#!/usr/bin/env bash\n"
        f'case "$1" in\n'
        f"  usage) printf '%s' '{usage}' ;;\n"
        f"  models) printf '%s' '{MODELS}' ;;\n"
        f'  *) echo run >> "{tmp_path / "runs"}"\n'
        f"     cat <<'END'\n{events}\nEND\n"
        f"     ;;\n"
        f"esac\n",
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    done = run_loop(
        [str(LOOP), "next-issue", "--here", "--cli", "agy", "--runs", "3",
         "--log", str(tmp_path / "n.jsonl"), "--stop-file", str(tmp_path / "stop")],
        cwd=ROOT, env={**os.environ, "AGY": str(fake)},
    )  # fmt: skip
    assert done.returncode == 1
    assert "warning: agy permission_mode is request-review" in done.stdout
    assert "s | error |" in done.stdout and "denied actions: Bash (command)" in done.stdout
    assert len((tmp_path / "runs").read_text().splitlines()) == 1  # stopped before run 2


def test_agy_settings_omits_environment_helpers():
    """The checked-in agy settings file omits unused environment helpers (#3144)."""
    settings = json.loads((ROOT / ".gemini" / "antigravity-cli" / "settings.json").read_text())
    allow = set(settings["permissions"]["allow"])
    assert "command(env)" not in allow
    assert "command(printenv)" not in allow
