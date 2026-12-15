"""Measure per-run token usage from Claude Code transcripts and headless loop logs (#1448).

This script reads two JSONL formats:

1. ``logs/<skill>.jsonl`` written by ``scripts/agent_loop.sh`` (one ``claude -p
   --output-format json`` result per line).
2. Claude Code session transcripts (``~/.claude/projects/<project>/<session>.jsonl``).

Older runs started skills in a forked subagent (``context: fork``). For those runs, Claude
Code reports zero in the top-level ``usage`` field. It records the subagent's tokens under
``modelUsage``. This script sums ``modelUsage`` when present and falls back to ``usage``
otherwise.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loop_stream import (  # noqa: E402
    AGY_KEYS,
    LAST_WIDTH,
    TEXT_LINES,
    TOOL_KEYS,
    WIDTH,
    agy_lines,
    agy_result,
    extract_result_line,
    format_run_line,
    progress_lines,
    result_tokens,
    stream,
    task_line,
    text_lines,
)

# The names of loop_stream are this module's too: the tests and older callers read them here.
__all__ = [
    "summarize_loop_log",
    "summarize_transcript",
    "is_loop_log",
    "report",
    "main",
    "result_tokens",
    "extract_result_line",
    "format_run_line",
    "TOOL_KEYS",
    "WIDTH",
    "task_line",
    "text_lines",
    "progress_lines",
    "AGY_KEYS",
    "LAST_WIDTH",
    "TEXT_LINES",
    "agy_lines",
    "agy_result",
    "stream",
]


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
