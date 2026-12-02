"""Measure per-run token usage from Claude Code transcripts and headless loop logs (#1448).

This script reads two JSONL formats:

1. ``logs/<skill>.jsonl`` written by ``scripts/agent_loop.sh`` (one ``claude -p
   --output-format json`` result per line).
2. Claude Code session transcripts (``~/.claude/projects/<project>/<session>.jsonl``).

For forked skills (``context: fork``), Claude Code reports zero in the top-level ``usage``
field and records the forked subagent's tokens under ``modelUsage``. This script sums
``modelUsage`` when present and falls back to ``usage`` otherwise.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any


def result_tokens(record: Mapping[str, Any]) -> dict[str, int | float]:
    """Extract token counts and cost from one ``claude -p --output-format json`` object.

    Args:
        record: Parsed JSON result from ``claude -p --output-format json``.

    Returns:
        Token totals (``input_tokens``, ``cache_read``, ``cache_creation``,
        ``total_input``, ``output_tokens``), ``cost_usd``, and ``num_turns``.
    """
    model_usage = record.get("modelUsage")
    if isinstance(model_usage, Mapping) and model_usage:
        # Forked skills report zero in top-level usage; modelUsage holds the true totals.
        in_tok = sum(int(m.get("inputTokens", 0)) for m in model_usage.values())
        cache_read = sum(int(m.get("cacheReadInputTokens", 0)) for m in model_usage.values())
        cache_create = sum(int(m.get("cacheCreationInputTokens", 0)) for m in model_usage.values())
        out_tok = sum(int(m.get("outputTokens", 0)) for m in model_usage.values())
    else:
        usage = record.get("usage") or {}
        in_tok = int(usage.get("input_tokens", 0))
        cache_read = int(usage.get("cache_read_input_tokens", 0))
        cache_create = int(usage.get("cache_creation_input_tokens", 0))
        out_tok = int(usage.get("output_tokens", 0))
    return {
        "input_tokens": in_tok,
        "cache_read": cache_read,
        "cache_creation": cache_create,
        "total_input": in_tok + cache_read + cache_create,
        "output_tokens": out_tok,
        "cost_usd": float(record.get("total_cost_usd") or 0.0),
        "num_turns": int(record.get("num_turns") or 0),
    }


def extract_result_line(text: str) -> str:
    """Return the final ``RESULT:`` line from ``text``, or its last non-empty line.

    Args:
        text: Assistant output text from a skill run.

    Returns:
        One compact summary line, trimmed to 120 characters.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in reversed(lines):
        if line.startswith("RESULT:"):
            return line[:120]
    return lines[-1][:120] if lines else "(no output)"


def format_run_line(run_index: int, record: Mapping[str, Any], driver: str = "anthropic") -> str:
    """Format one headless loop run as a single status and token line.

    Args:
        run_index: 1-based run counter.
        record: Parsed JSON result from ``claude -p --output-format json``.
        driver: ``<provider>/<model>`` from ``scripts/provider.py``, or "anthropic".

    Returns:
        One-line summary with status, total input tokens, output tokens, cost, and result.
        For another provider, the line names the driver and gives no cost: Claude Code
        prices each model as an Anthropic model.
    """
    tokens = result_tokens(record)
    status = "error" if record.get("is_error") else "ok"
    summary = extract_result_line(str(record.get("result") or ""))
    anthropic = driver == "anthropic"
    cost = f"cost=${tokens['cost_usd']:.2f}" if anthropic else f"driver={driver} | cost=unpriced"
    return (
        f"run {run_index}: {status} | "
        f"in={tokens['total_input']:,} | out={tokens['output_tokens']:,} | "
        f"{cost} | {summary}"
    )


# Input keys that best name what a tool call does, in order of preference.
TOOL_KEYS = ("command", "file_path", "path", "pattern", "url", "skill", "description", "prompt")
WIDTH = 120  # the most characters of one progress line


def _short(text: str) -> str:
    """Return the first line of ``text``, trimmed to :data:`WIDTH` characters.

    Args:
        text: Any text.

    Returns:
        The first non-empty line, trimmed, or an empty string.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[0][:WIDTH] if lines else ""


def task_line(event: Mapping[str, Any]) -> str | None:
    """Return one short line for a task event that a subagent or a command sends.

    claude -p streams few messages of a subagent. It sends a ``task_started`` event when a
    subagent or a command starts, and a ``task_notification`` event when it ends.

    Args:
        event: A ``system`` event from ``claude -p --output-format stream-json --verbose``.

    Returns:
        A line such as ``agent: Fetch the paper`` or ``done: Run the tests (completed, 24s)``,
        or None for any other event.
    """
    subtype = event.get("subtype")
    if subtype == "task_started":
        kind = {"local_agent": "agent", "local_bash": "command"}.get(
            str(event.get("task_type")), "task"
        )
        return f"{kind}: {_short(str(event.get('description') or ''))}".rstrip(": ")
    if subtype == "task_notification":
        seconds = int(event.get("duration_ms") or 0) // 1000
        summary = _short(str(event.get("summary") or ""))
        return f"done: {summary} ({event.get('status') or 'ended'}, {seconds}s)"
    return None


def progress_lines(event: Mapping[str, Any]) -> list[str]:
    """Return one short line for each tool call and text block in a stream-json event.

    Args:
        event: One event from ``claude -p --output-format stream-json --verbose``.

    Returns:
        Lines such as ``Bash: make test`` or ``text: Claimed draw-1``. A task event gives
        the line of :func:`task_line`. Any other event gives no lines.
    """
    if event.get("type") == "system":
        line = task_line(event)
        return [line] if line else []
    if event.get("type") != "assistant":
        return []
    content = (event.get("message") or {}).get("content") or []
    found: list[str] = []
    for block in content:
        if block.get("type") == "text" and (shown := _short(str(block.get("text") or ""))):
            found.append(f"text: {shown}")
        elif block.get("type") == "tool_use":
            given = block.get("input") or {}
            key = next((k for k in TOOL_KEYS if given.get(k)), None)
            detail = _short(str(given[key])) if key else ""
            found.append(f"{block.get('name')}: {detail}".rstrip(": ").rstrip())
    return found


def stream(
    source: Iterable[str],
    run_index: int,
    log: Path,
    events: Path | None,
    quiet: bool,
    driver: str = "anthropic",
) -> int:
    """Show a stream-json run as it happens, and keep its result line (#1448).

    Each event goes to ``events`` unchanged. Each tool call and text block prints one
    progress line, unless ``quiet``. The ``result`` event goes to ``log``, so the log keeps
    one result line per run, and prints the run's summary line.

    Args:
        source: The lines of ``claude -p --output-format stream-json --verbose``.
        run_index: The 1-based run counter.
        log: The JSONL file of result lines (``logs/<skill>.jsonl``).
        events: The JSONL file of every event, or None to keep no events.
        quiet: True to print only the summary line.
        driver: ``<provider>/<model>``, or "anthropic", for the summary line.

    Returns:
        0 when the run gave a result with no error, else 1.
    """
    status = 1  # no result event is a failure
    seen = False
    for raw in source:
        raw = raw.strip()
        if not raw:
            continue
        if events is not None:
            with events.open("a", encoding="utf-8") as handle:
                handle.write(raw + "\n")
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            if not quiet:
                print(f"[run {run_index}] {_short(raw)}", flush=True)
            continue
        if not quiet:
            for line in progress_lines(event):
                print(f"[run {run_index}] {line}", flush=True)
        if event.get("type") == "result":
            seen = True
            with log.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(event) + "\n")
            print(format_run_line(run_index, event, driver), flush=True)
            status = 1 if event.get("is_error") else 0
    if not seen:
        print(f"run {run_index}: error | no result event from claude", flush=True)
    return status


def summarize_loop_log(path: Path) -> list[dict[str, Any]]:
    """Read per-run token stats from a ``scripts/agent_loop.sh`` JSONL log.

    Args:
        path: Path to ``logs/<skill>.jsonl``.

    Returns:
        One dictionary per run with token counts, cost, error status, and result line.
    """
    runs: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            tokens = result_tokens(record)
            # Keep the same keys that report() expects for both log formats.
            runs.append(
                {
                    "calls": tokens["num_turns"],
                    "total_input": tokens["total_input"],
                    "output_tokens": tokens["output_tokens"],
                    "cost_usd": tokens["cost_usd"],
                    "is_error": bool(record.get("is_error")),
                    "result": extract_result_line(str(record.get("result") or "")),
                }
            )
    return runs


def _new_transcript_run(timestamp: str) -> dict[str, Any]:
    """Create an empty accumulator for one ``/loop`` firing in a transcript.

    Args:
        timestamp: ISO-8601 start timestamp of the firing.

    Returns:
        Mutable dictionary for accumulating call and token totals.
    """
    return {
        "calls": 0,
        "total_input": 0,
        "output_tokens": 0,
        "first_ctx": 0,
        "last_ctx": 0,
        "poll_calls": 0,
        "timestamp": timestamp,
        "result": "",
    }


def _record_assistant_turn(run: dict[str, Any], message: Mapping[str, Any]) -> None:
    """Add one assistant message's usage, CI polls, and ``RESULT:`` line to ``run``.

    Args:
        run: Mutable run accumulator from :func:`_new_transcript_run`.
        message: The transcript entry's ``message`` mapping.
    """
    usage = message.get("usage")
    if not isinstance(usage, Mapping):
        return
    in_tok = (
        int(usage.get("input_tokens", 0))
        + int(usage.get("cache_read_input_tokens", 0))
        + int(usage.get("cache_creation_input_tokens", 0))
    )
    # Record the first call's context size to separate carried-over history from new work.
    if run["calls"] == 0:
        run["first_ctx"] = in_tok
    run["calls"] += 1
    run["total_input"] += in_tok
    run["output_tokens"] += int(usage.get("output_tokens", 0))
    run["last_ctx"] = in_tok
    for block in message.get("content") or []:
        if not isinstance(block, Mapping):
            continue
        if block.get("type") == "text":
            for line in str(block.get("text") or "").splitlines():
                if line.strip().startswith("RESULT:"):
                    run["result"] = line.strip()[:120]
        elif block.get("type") == "tool_use" and block.get("name") == "Bash":
            cmd = str((block.get("input") or {}).get("command", ""))
            if "gh pr checks" in cmd and "--watch" not in cmd:
                run["poll_calls"] += 1


def summarize_transcript(path: Path, min_calls: int = 1) -> list[dict[str, Any]]:
    """Split a Claude Code session transcript into ``/loop`` runs and sum tokens per run.

    Args:
        path: Path to a session ``.jsonl`` transcript.
        min_calls: Keep only runs with at least this many assistant calls.

    Returns:
        Per-run dictionaries with call count, input tokens, carried context, and CI polls.
    """
    runs: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    with path.open(encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            entry = json.loads(raw)
            message = entry.get("message") or {}
            content = message.get("content")
            # Each /loop firing starts a new run; sessions without /loop stay one run.
            if (
                entry.get("type") == "user"
                and isinstance(content, str)
                and "<command-name>/loop</command-name>" in content
            ):
                if current is not None and current["calls"] > 0:
                    runs.append(current)
                current = _new_transcript_run(str(entry.get("timestamp") or ""))
                continue
            if message.get("role") == "assistant":
                if current is None:
                    current = _new_transcript_run(str(entry.get("timestamp") or ""))
                _record_assistant_turn(current, message)
    if current is not None and current["calls"] > 0:
        runs.append(current)
    for run in runs:
        run["carry_input"] = run["first_ctx"] * run["calls"]
    return [run for run in runs if run["calls"] >= min_calls]


def is_loop_log(path: Path) -> bool:
    """Return True when ``path`` holds ``claude -p --output-format json`` result lines.

    Args:
        path: Path to a JSONL file.

    Returns:
        True when the first non-empty JSON line has ``type == "result"``.
    """
    with path.open(encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            return json.loads(raw).get("type") == "result"
    return False


def report(runs: Sequence[Mapping[str, Any]], last: int = 5) -> str:
    """Format a compact per-run token summary for the most recent runs.

    Args:
        runs: Sequence of per-run dicts from :func:`summarize_loop_log` or
            :func:`summarize_transcript`.
        last: Number of recent runs to list individually (0 lists all).

    Returns:
        Multi-line summary with recent runs plus mean and median input tokens.
    """
    if not runs:
        return "no runs found"
    shown = list(runs[-last:]) if last > 0 else list(runs)
    start = len(runs) - len(shown) + 1
    lines = []
    for idx, run in enumerate(shown, start):
        extra = ""
        if "first_ctx" in run:
            extra = f" | first_ctx={run['first_ctx']:,} | polls={run['poll_calls']}"
        result = f" | {run['result']}" if run.get("result") else ""
        lines.append(
            f"run {idx:3d}: calls={run['calls']:3d} | in={run['total_input']:11,}{extra}{result}"
        )
    # Report both the shown window and the full set so long sessions remain comparable.
    shown_in = [int(r["total_input"]) for r in shown]
    all_in = [int(r["total_input"]) for r in runs]
    lines.append(
        f"last {len(shown)} mean={sum(shown_in) / len(shown_in):,.0f} "
        f"median={statistics.median(shown_in):,.0f} | "
        f"all {len(runs)} mean={sum(all_in) / len(all_in):,.0f} "
        f"median={statistics.median(all_in):,.0f}"
    )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments and print either one run summary line or a JSONL report.

    Args:
        argv: Optional argument list; defaults to ``sys.argv[1:]``.

    Returns:
        Exit status code (0 on success).
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", nargs="?", type=Path, help="JSONL loop log or session transcript")
    parser.add_argument("--summary-line", action="store_true", help="format one JSON line on stdin")
    parser.add_argument("--run", type=int, default=1, help="run counter for --summary-line")
    parser.add_argument("--last", type=int, default=5, help="recent runs to print (0 for all)")
    parser.add_argument("--min-calls", type=int, default=1, help="skip runs with fewer calls")
    parser.add_argument("--stream", type=Path, help="read stream-json on stdin; keep results here")
    parser.add_argument("--events", type=Path, help="with --stream: keep every event here")
    parser.add_argument("--quiet", action="store_true", help="with --stream: summary line only")
    parser.add_argument("--driver", default="anthropic", help="with --stream: <provider>/<model>")
    args = parser.parse_args(argv)
    # agent_loop.sh pipes each run's stream-json events here, to show the run as it happens.
    if args.stream is not None:
        return stream(sys.stdin, args.run, args.stream, args.events, args.quiet, args.driver)
    # Streaming mode for agent_loop.sh formats one JSON result per iteration from stdin.
    if args.summary_line:
        record = json.loads(sys.stdin.read())
        print(format_run_line(args.run, record))
        return 0
    if args.path is None:
        parser.error("provide a JSONL path or --summary-line")
    runs = (
        summarize_loop_log(args.path)
        if is_loop_log(args.path)
        else summarize_transcript(args.path, min_calls=args.min_calls)
    )
    print(report(runs, last=args.last))
    return 0


if __name__ == "__main__":
    sys.exit(main())
