"""Tests for scripts/token_usage.py and scripts/agent_loop.sh (#1448)."""

# Reads data: scripts/agent_loop.sh, scripts/agent_loop_worktree.sh

from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import stat
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

from load_clock import communicate, wait_until

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "token_usage.py"
LOOP_SCRIPT = ROOT / "scripts" / "agent_loop.sh"
STEP_EVENT = {
    "type": "assistant",
    "message": {
        "content": [{"type": "tool_use", "name": "Bash", "input": {"command": "make test"}}]
    },
}
RESULT_EVENT = {
    "type": "result",
    "is_error": False,
    "num_turns": 1,
    "total_cost_usd": 0.01,
    "result": "RESULT: done",
    "usage": {"input_tokens": 7, "output_tokens": 3},
}

_spec = importlib.util.spec_from_file_location("token_usage", SCRIPT)
token_usage = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(token_usage)
loop_clock = token_usage.sys.modules["loop_clock"]
START = datetime(2026, 12, 3, 17, 50, 40, 123_000, tzinfo=UTC)
# The seconds that a fake run sleeps when a test must see it stopped. It is far longer than each
# limit on a LoadClock, so a run that only ends by itself fails the test (#3892).
LONG = 3600
# A UTC time at the start of a line, as agent_loop.sh and loop_stream.py print it (#1811).
STAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z ")


def ticking(step: float = 1.0):
    """Return a fixed clock: START, then ``step`` seconds later at each call."""
    calls = iter(range(10_000))
    return lambda: START + timedelta(seconds=step * next(calls))


def unstamped(lines: list[str]) -> list[str]:
    """Check that each line starts with a UTC time, and return the lines without it."""
    assert all(STAMP.match(line) for line in lines), lines
    return [STAMP.sub("", line) for line in lines]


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
        [
            str(LOOP_SCRIPT),
            "land-experiment",
            "--here",
            "--runs",
            "3",
            "--max-budget-usd",
            "5",
            "--dry-run",
        ],  # fmt: skip
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    # The prompt names the skill's file, not "/land-experiment", so no forked subagent hides
    # the run's work from the stream.
    assert dry.stdout.startswith("claude -p Run\\ the\\ land-experiment\\ skill.")
    assert ".claude/skills/land-experiment/SKILL.md" in dry.stdout
    assert "claude -p /" not in dry.stdout
    assert "--output-format stream-json --verbose --no-session-persistence" in dry.stdout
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
    step = json.dumps(STEP_EVENT)
    fake_claude.write_text(
        f"""#!/usr/bin/env bash
n=$(($(cat "{count_file}" 2>/dev/null || echo 0) + 1))
echo "$n" > "{count_file}"
printf '%s\\n' '{step}'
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
        [str(LOOP_SCRIPT), "next-issue", "--here", "--runs", "5", "--log", str(log_file)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 1
    lines = unstamped(res.stdout.strip().splitlines())
    assert lines == [
        "[run 1] Bash: make test",
        lines[1],
        "[run 2] Bash: make test",
        lines[3],
    ]
    assert re.match(r"run 1: \d+ s \| ok \| in=55,005", lines[1])
    assert "RESULT: #1 #2 merged ok" in lines[1]
    assert re.match(r"run 2: \d+ s \| error \| in=22,005", lines[3])
    assert all(STAMP.match(line) for line in res.stderr.splitlines()), res.stderr
    # The log keeps only the result lines, so token_usage.py still reads it as a loop log.
    assert len(log_file.read_text(encoding="utf-8").splitlines()) == 2
    assert token_usage.is_loop_log(log_file)
    events = tmp_path / "next-issue.events.jsonl"
    kept = [json.loads(line) for line in events.read_text(encoding="utf-8").splitlines()]
    assert len(kept) == 4 and all("received" in event for event in kept)
    for record in map(json.loads, log_file.read_text(encoding="utf-8").splitlines()):
        assert record["started"] <= record["ended"]


def test_progress_lines_name_each_tool_call_and_text_block():
    event = {
        "type": "assistant",
        "message": {
            "content": [
                {"type": "text", "text": "\n  Claimed draw-1\nthen more"},
                {"type": "text", "text": "   "},
                {"type": "tool_use", "name": "Edit", "input": {"file_path": "a.py", "command": ""}},
                {"type": "tool_use", "name": "Read", "input": {"file_path": "x" * 200}},
                {"type": "tool_use", "name": "TodoWrite", "input": {"todos": []}},
                {"type": "thinking", "thinking": "hidden"},
            ]
        },
    }
    assert token_usage.progress_lines(event) == [
        "text: Claimed draw-1",
        "      then more",  # each line of a text block, not only the first
        "Edit: a.py",
        "Read: " + "x" * token_usage.WIDTH,
        "TodoWrite",
    ]
    assert token_usage.progress_lines({"type": "user", "message": {"content": []}}) == []
    assert token_usage.progress_lines({"type": "assistant"}) == []


def test_stream_keeps_events_and_the_result_and_reports_status(tmp_path, capsys):
    log, events = tmp_path / "l.jsonl", tmp_path / "e.jsonl"
    source = ["", "not json", json.dumps(STEP_EVENT), json.dumps(RESULT_EVENT)]
    assert token_usage.stream(source, 4, log, events, quiet=False, clock=ticking()) == 0
    shown = capsys.readouterr().out.splitlines()
    # Each line starts with the UTC time it is printed at; the clock ticks once a call.
    assert shown[:2] == [
        "2026-12-03T17:50:42Z [run 4] not json",
        "2026-12-03T17:50:44Z [run 4] Bash: make test",
    ]
    assert shown[2].startswith("2026-12-03T17:50:46Z run 4: 6 s | ok | in=7 | out=3")
    # Each event gets the time it came, to the millisecond. The CLI's fields stay as they are.
    kept = [json.loads(line) for line in events.read_text(encoding="utf-8").splitlines()]
    assert kept == [
        {"unparsed": "not json", "received": "2026-12-03T17:50:41.123Z"},
        {**STEP_EVENT, "received": "2026-12-03T17:50:43.123Z"},
        {**RESULT_EVENT, "received": "2026-12-03T17:50:45.123Z"},
    ]
    # The result keeps the run's start and end.
    assert json.loads(log.read_text(encoding="utf-8")) == {
        **RESULT_EVENT,
        "started": "2026-12-03T17:50:40.123Z",
        "ended": "2026-12-03T17:50:46.123Z",
    }

    # Quiet shows only the summary line. An error result fails, and no events file is kept.
    failed = {**RESULT_EVENT, "is_error": True}
    assert token_usage.stream(["junk", json.dumps(STEP_EVENT), json.dumps(failed)],
                              5, log, None, quiet=True, clock=ticking(60)) == 1  # fmt: skip
    assert capsys.readouterr().out.splitlines() == [
        f"2026-12-03T17:54:40Z {token_usage.format_run_line(5, failed, seconds=240)}"
    ]

    # A run that ends with no result event fails.
    assert token_usage.stream([json.dumps(STEP_EVENT)], 6, log, None, True, clock=ticking()) == 1
    assert capsys.readouterr().out.strip() == (
        "2026-12-03T17:50:42Z run 6: 2 s | error | no result event from the CLI"
    )


def test_a_json_line_that_is_not_an_object_is_kept_as_unparsed(tmp_path, capsys):
    events = tmp_path / "e.jsonl"
    assert (
        token_usage.stream(["[1, 2]"], 1, tmp_path / "l.jsonl", events, False, clock=ticking()) == 1
    )
    assert json.loads(events.read_text(encoding="utf-8")) == {
        "unparsed": "[1, 2]",
        "received": "2026-12-03T17:50:41.123Z",
    }
    assert capsys.readouterr().out.splitlines()[0] == "2026-12-03T17:50:42Z [run 1] [1, 2]"


def test_the_summary_line_gives_the_run_length_in_seconds_or_minutes():
    assert token_usage.format_run_line(3, RESULT_EVENT).startswith("run 3: ok |")
    line = token_usage.format_run_line(3, RESULT_EVENT, seconds=41 * 60 + 59)
    assert line.startswith("run 3: 41 min | ok |")
    assert loop_clock.duration_text(59.9) == "59 s"
    assert loop_clock.duration_text(60) == "1 min"


def test_the_loop_and_the_stream_write_the_time_in_one_form():
    """The loop's say() and loop_clock.STAMP_FORMAT give the same time (#1811)."""
    helper = ROOT / "scripts" / "agent_loop_worktree.sh"
    assert f"date -u +{loop_clock.STAMP_FORMAT}" in helper.read_text(encoding="utf-8")
    assert loop_clock.stamp(START) == "2026-12-03T17:50:40Z"
    assert loop_clock.stamp_ms(START) == "2026-12-03T17:50:40.123Z"
    # Another time zone is written in UTC.
    later = START.astimezone(datetime.now().astimezone().tzinfo)
    assert loop_clock.stamp(later) == "2026-12-03T17:50:40Z"


def test_the_token_report_reads_results_with_and_without_their_times(tmp_path):
    log = tmp_path / "next-issue.jsonl"
    times = {"started": "2026-12-03T17:50:40.123Z", "ended": "2026-12-03T18:31:40.123Z"}
    timed = {**RESULT_EVENT, **times}
    log.write_text(json.dumps(RESULT_EVENT) + "\n" + json.dumps(timed) + "\n", encoding="utf-8")
    assert token_usage.is_loop_log(log)
    runs = token_usage.summarize_loop_log(log)
    assert [run["total_input"] for run in runs] == [7, 7]


def test_stream_mode_of_main_reads_stdin(tmp_path, monkeypatch, capsys):
    log = tmp_path / "l.jsonl"
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(RESULT_EVENT) + "\n"))
    assert token_usage.main(["--stream", str(log), "--run", "2", "--quiet"]) == 0
    assert unstamped(capsys.readouterr().out.splitlines())[0].startswith("run 2: ")


def _fake_claude(tmp_path: Path, delay: float) -> dict[str, str]:
    """Put a fake ``claude`` on PATH that waits ``delay`` seconds, then prints one run."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "claude"
    fake.write_text(
        f"""#!/usr/bin/env bash
echo started >> "{tmp_path}/starts"
sleep {delay}
printf '%s\\n' '{json.dumps(STEP_EVENT)}'
printf '%s\\n' '{json.dumps(RESULT_EVENT)}'
""",
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    return {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}


def _loop(tmp_path: Path, env: dict[str, str], *extra: str) -> subprocess.Popen[str]:
    """Start agent_loop.sh for next-issue with its log and stop file in ``tmp_path``."""
    return subprocess.Popen(
        [str(LOOP_SCRIPT), "next-issue", "--here", "--runs", "5",
         "--log", str(tmp_path / "n.jsonl"), "--stop-file", str(tmp_path / "stop"), *extra],
        cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )  # fmt: skip


def _wait_for_start(tmp_path: Path, runs: int = 1) -> None:
    """Wait until the fake claude has started ``runs`` times."""
    starts = tmp_path / "starts"
    assert wait_until(
        lambda: starts.exists() and len(starts.read_text().splitlines()) >= runs, 60
    ), "the fake claude never started"


def test_agent_loop_stops_after_the_run_when_the_stop_file_exists(tmp_path):
    env = _fake_claude(tmp_path, 0.5)
    (tmp_path / "stop").write_text("")  # an old stop file is removed at the start
    proc = _loop(tmp_path, env, "--quiet")
    _wait_for_start(tmp_path)
    (tmp_path / "stop").write_text("")
    out, err = proc.communicate()
    assert proc.returncode == 0
    assert "removed an old stop file" in err
    assert "stopped after run 1: found" in err
    (summary,) = unstamped(out.splitlines())
    assert re.sub(r"^run 1: \d+ s \| ", "run 1: ", summary) == token_usage.format_run_line(
        1, RESULT_EVENT
    )
    assert not (tmp_path / "stop").exists()


def test_agent_loop_one_ctrl_c_finishes_the_run_and_two_stop_at_once(
    tmp_path, ctrl_c_once, ctrl_c_twice
):
    env = _fake_claude(tmp_path, 1.0)
    proc = _loop(tmp_path, env)
    _wait_for_start(tmp_path)
    first = ctrl_c_once(proc)
    out, err = proc.communicate()
    err = first + err
    assert proc.returncode == 0
    # A lost press is pressed again (#2333), maybe after run 1 ended: the loop names the run.
    found = re.search(r"stopping after run (\d+) finishes", err)
    assert found, err
    run = int(found.group(1))
    assert f"stopped after run {run}\n" in err
    assert f"[run {run}] Bash: make test" in out  # the run finished, so its progress was shown
    assert re.search(rf"run {run}: \d+ s \| ok", out)
    assert f"[run {run + 1}]" not in out  # and no run started after it

    # A second Ctrl-C ends a long run at once.
    slow = tmp_path / "slow"
    slow.mkdir()
    proc = _loop(slow, _fake_claude(slow, LONG))
    _wait_for_start(slow)
    first = ctrl_c_twice(proc)
    out, err = communicate(proc, 60)  # far less than the fake run's LONG seconds
    err = first + err
    assert proc.returncode == 130
    assert "stopping now" in err
    assert "run 1: ok" not in out


def _fake_run(tmp_path: Path, setup: str, body: str) -> dict[str, str]:
    """Put a fake ``claude`` on PATH that runs ``setup``, records its start, then runs ``body``.

    The test presses Ctrl-C only after the start, so the setup is done by then.
    """
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "claude"
    fake.write_text(
        f'#!/usr/bin/env bash\n{setup}\necho started >> "{tmp_path}/starts"\n{body}\n',
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    return {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}


def _gone(pid: int, seconds: float = 60) -> bool:
    """Whether process ``pid`` has ended within ``seconds``."""

    def ended() -> bool:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        return False

    return wait_until(ended, seconds)


def test_two_ctrl_cs_also_stop_a_process_that_the_run_starts_as_it_is_killed(
    tmp_path, ctrl_c_twice
):
    # A process forked while the kill goes out can miss it (#2333). This run starts a new one
    # in its group when TERM comes, which the first kill can't reach.
    late = tmp_path / "late"
    setup = f"trap 'sleep {LONG} & echo $! > \"{late}\"; exit 0' TERM\nsleep {LONG} &"
    proc = _loop(tmp_path, _fake_run(tmp_path, setup, "wait $!"))
    _wait_for_start(tmp_path)
    first = ctrl_c_twice(proc)
    _, err = communicate(proc, 60)  # no process is left to hold the pipes open
    assert proc.returncode == 130
    assert "stopping now" in first + err
    assert _gone(int(late.read_text()))


def test_two_ctrl_cs_kill_a_run_that_ignores_term(tmp_path, ctrl_c_twice):
    pid_file = tmp_path / "pid"
    setup = f'trap "" TERM\nsleep {LONG} &\necho $! > "{pid_file}"'
    proc = _loop(tmp_path, _fake_run(tmp_path, setup, "wait $!"))
    _wait_for_start(tmp_path)
    ctrl_c_twice(proc)  # TERM for about 5 s, then KILL
    communicate(proc, 60)
    assert proc.returncode == 130
    assert _gone(int(pid_file.read_text()))


def test_the_summary_line_names_another_provider_and_gives_no_cost(tmp_path, capsys):
    line = token_usage.format_run_line(1, RESULT_EVENT, "deepseek/deepseek-flash")
    assert "| driver=deepseek/deepseek-flash | cost=unpriced |" in line
    assert "cost=$" not in line
    assert "cost=$0.01" in token_usage.format_run_line(1, RESULT_EVENT)
    log = tmp_path / "l.jsonl"
    assert token_usage.stream([json.dumps(RESULT_EVENT)], 2, log, None, True, "muse/m") == 0
    assert "driver=muse/m" in capsys.readouterr().out


def test_task_events_show_what_a_subagent_or_a_command_does():
    started = {"type": "system", "subtype": "task_started", "task_type": "local_bash",
               "description": "Draw the next experiment\nmore"}  # fmt: skip
    assert token_usage.progress_lines(started) == ["command: Draw the next experiment"]
    agent = {**started, "task_type": "local_agent", "description": "Fetch the paper"}
    assert token_usage.progress_lines(agent) == ["agent: Fetch the paper"]
    other = {**started, "task_type": "remote", "description": ""}
    assert token_usage.progress_lines(other) == ["task"]
    done = {"type": "system", "subtype": "task_notification", "status": "completed",
            "summary": "Draw the next experiment", "duration_ms": 24326}  # fmt: skip
    assert token_usage.progress_lines(done) == ["done: Draw the next experiment (completed, 24s)"]
    bare = {"type": "system", "subtype": "task_notification"}
    assert token_usage.progress_lines(bare) == ["done:  (ended, 0s)"]
    assert token_usage.progress_lines({"type": "system", "subtype": "init"}) == []


def test_a_long_text_block_shows_its_first_lines_and_counts_the_rest():
    words = "a sentence of well over one hundred and twenty characters, " * 4
    lines = token_usage.text_lines(words + "\n" + "\n".join(f"line {n}" for n in range(60)))
    assert lines[0] == f"text: {words.strip()}"  # no cut at 120 characters
    assert len(lines) == token_usage.TEXT_LINES + 1
    assert lines[-2] == f"      line {token_usage.TEXT_LINES - 2}"
    assert lines[-1] == f"      … ({61 - token_usage.TEXT_LINES} more lines)"
    assert token_usage.text_lines(" \n ") == []


def test_the_summary_keeps_a_long_result_line_whole():
    long = "RESULT: " + "x" * 300
    assert token_usage.extract_result_line(f"done\n{long}\nbye") == long
    assert token_usage.extract_result_line("y" * 400) == "y" * token_usage.LAST_WIDTH


def test_a_run_with_several_turns_logs_only_its_last_result(tmp_path, capsys):
    log = tmp_path / "l.jsonl"
    first = {**RESULT_EVENT, "result": "The backtest is at company 3. I'll wait.",
             "usage": {"input_tokens": 100, "output_tokens": 1}}  # fmt: skip
    second = {**RESULT_EVENT, "result": "RESULT: draw-1 s1 rejected #9 merged",
              "usage": {"input_tokens": 180, "output_tokens": 2}}  # fmt: skip
    lines = [json.dumps(first), json.dumps(STEP_EVENT), json.dumps(second)]
    assert token_usage.stream(lines, 1, log, None, quiet=False) == 0
    shown = unstamped(capsys.readouterr().out.splitlines())
    assert shown == [
        "[run 1] turn ended, the run goes on: The backtest is at company 3. I'll wait.",
        "[run 1] Bash: make test",
        shown[2],
    ]
    assert re.match(r"run 1: \d+ s \| ok \| in=180 \| out=2", shown[2])
    assert shown[2].endswith("RESULT: draw-1 s1 rejected #9 merged")
    (kept,) = log.read_text(encoding="utf-8").splitlines()  # one line for the run
    assert json.loads(kept)["usage"]["input_tokens"] == 180
    # The run's status is its last result's: an error at the end fails the run.
    failed = {**second, "is_error": True}
    assert token_usage.stream([json.dumps(first), json.dumps(failed)], 2, log, None, True) == 1
    (summary,) = unstamped(capsys.readouterr().out.splitlines())
    assert re.match(r"run 2: \d+ s \| error \| ", summary)
