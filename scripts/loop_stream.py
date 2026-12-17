"""Read the event stream of one loop run, and its result (#1448).

``scripts/agent_loop.sh`` pipes each run's events here, through ``token_usage.py --stream``.
:func:`stream` prints one progress line for each step and keeps the run's result. It reads
the events of ``claude -p --output-format stream-json --verbose`` and of
``agy -p --output-format stream-json``, the Antigravity CLI. ``token_usage.py`` reads the
results back for its report.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from loop_clock import Clock, duration_text, stamp, stamp_ms, utc_now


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
        The ``RESULT:`` line in full, or the last line trimmed to :data:`LAST_WIDTH`.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in reversed(lines):
        if line.startswith("RESULT:"):
            return line
    return lines[-1][:LAST_WIDTH] if lines else "(no output)"


def format_run_line(
    run_index: int,
    record: Mapping[str, Any],
    driver: str = "anthropic",
    seconds: float | None = None,
) -> str:
    """Format one headless loop run as a single status and token line.

    Args:
        run_index: 1-based run counter.
        record: Parsed JSON result from ``claude -p --output-format json``.
        driver: ``<provider>/<model>`` from ``scripts/provider.py``, or "anthropic".
        seconds: The length of the run, or None to show no length.

    Returns:
        One-line summary with the run's length (when given), status, total input tokens,
        output tokens, cost, and result. For another provider, the line names the driver
        and gives no cost: Claude Code prices each model as an Anthropic model.
    """
    tokens = result_tokens(record)
    status = "error" if record.get("is_error") else "ok"
    summary = extract_result_line(str(record.get("result") or ""))
    anthropic = driver == "anthropic"
    cost = f"cost=${tokens['cost_usd']:.2f}" if anthropic else f"driver={driver} | cost=unpriced"
    length = "" if seconds is None else f"{duration_text(seconds)} | "
    return (
        f"run {run_index}: {length}{status} | "
        f"in={tokens['total_input']:,} | out={tokens['output_tokens']:,} | "
        f"{cost} | {summary}"
    )


# Input keys that best name what a tool call does, in order of preference.
TOOL_KEYS = ("command", "file_path", "path", "pattern", "url", "skill", "description", "prompt")
WIDTH = 120  # the most characters of a tool call's line
TEXT_LINES = 40  # the most lines of one text block that a progress line shows
LAST_WIDTH = 300  # the most characters of a summary line's last line, with no RESULT: line


def _short(text: str) -> str:
    """Return the first line of ``text``, trimmed to :data:`WIDTH` characters.

    Args:
        text: Any text.

    Returns:
        The first non-empty line, trimmed, or an empty string.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[0][:WIDTH] if lines else ""


def text_lines(text: str) -> list[str]:
    """Return a text block's lines for the terminal: all of them, up to :data:`TEXT_LINES`.

    Args:
        text: The text of one block.

    Returns:
        ``text: <first line>``, then each other non-empty line indented, then how many lines
        are left out, if any. Empty for a blank text.
    """
    lines = [line.rstrip() for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return []
    shown = [f"text: {lines[0].strip()}", *(f"      {line}" for line in lines[1:TEXT_LINES])]
    if len(lines) > TEXT_LINES:
        shown.append(f"      … ({len(lines) - TEXT_LINES} more lines)")
    return shown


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
        if block.get("type") == "text":
            found.extend(text_lines(str(block.get("text") or "")))
        elif block.get("type") == "tool_use":
            given = block.get("input") or {}
            key = next((k for k in TOOL_KEYS if given.get(k)), None)
            detail = _short(str(given[key])) if key else ""
            found.append(f"{block.get('name')}: {detail}".rstrip(": ").rstrip())
    return found


# The parameters of an agy tool call that best name what it does, in order of preference.
AGY_KEYS = ("CommandLine", "AbsolutePath", "Path", "TargetFile", "Url", "Query", "SearchPath")
_EXIT_CODE = re.compile(r"^Command exited with code (\d+)\.", re.MULTILINE)


def _agy_failed_output(output: str) -> str | None:
    """Return a short summary when ``run_command`` output reports a non-zero exit code.

    Args:
        output: Raw ``tool_info.output`` text from an agy tool step.

    Returns:
        Summary such as ``Command exited with code 4. | gh auth login``, or None.
    """
    match = _EXIT_CODE.search(output)
    if not match or match.group(1) == "0":
        return None
    header = match.group(0)
    # Show the first non-empty line after "Command output:" when present (#3090).
    marker = "Command output:"
    pos = output.find(marker)
    tail = _short(output[pos + len(marker) :]) if pos != -1 else ""
    return f"{header} | {tail}" if tail else header


def _agy_tool_lines(step: Mapping[str, Any]) -> list[str]:
    """Format start, error, or failed-exit lines for one agy tool step (#3090).

    Args:
        step: One ``step_update`` mapping with ``step_type == "tool"``.

    Returns:
        Zero or one progress line describing the tool call or its failure.
    """
    state = step.get("state")
    info = step.get("tool_info") or {}
    name = str(step.get("tool_name") or "tool")
    if state == "ERROR":
        err = info.get("error")
        msg = err.get("message") if isinstance(err, Mapping) else err
        return [f"error: {name}: {_short(str(msg or 'tool error'))}"]
    if state == "DONE":
        failed = _agy_failed_output(str(info.get("output") or ""))
        return [f"failed: {name}: {failed}"] if failed else []
    # Show the tool name, its main parameter, and whether it bypassed the sandbox.
    given = info.get("parameters") or {}
    key = next((k for k in AGY_KEYS if given.get(k)), None)
    if key is None:
        key = next((k for k, v in given.items() if isinstance(v, str) and v), None)
    detail = _short(str(given[key])) if key else ""
    tag = " (unsandboxed)" if given.get("BypassSandbox") else ""
    return [f"{name}: {detail}{tag}".rstrip(": ")]


def agy_lines(event: Mapping[str, Any], texts: dict[int, str]) -> list[str]:
    """Return the progress lines of one event of ``agy -p --output-format stream-json``.

    agy sends ``{"event": "step_update", ...}`` for each step. A tool step prints when
    it starts, fails, or errors. A text step joins parts in ``texts`` and prints at end.

    Args:
        event: One agy event.
        texts: Each text step's parts so far, by step index. This function changes it.

    Returns:
        Lines such as ``run_command: make test`` or ``text: Claimed draw-1``.
    """
    if event.get("event") == "init":
        # Accounts without auto mode fall back to request-review; warn the operator upfront (#3084).
        mode = (event.get("init") or {}).get("permission_mode")
        if mode == "request-review":
            return [
                "warning: agy permission_mode is request-review; "
                "unattended runs stop on denied actions"
            ]
        return []
    step = event.get("step_update") if event.get("event") == "step_update" else None
    if not step:
        return []
    kind, done, index = step.get("step_type"), step.get("state") == "DONE", step.get("step_index")
    if kind == "tool":
        return _agy_tool_lines(step)
    if kind == "agent_response":
        texts[index] = texts.get(index, "") + str(step.get("text_delta") or "")
        if done:
            return text_lines(texts.pop(index))
    return []


def _denied_actions_text(denied: Iterable[Any]) -> str:
    """Format agy's ``denied_actions`` entries as a one-line error reason.

    Args:
        denied: Non-empty iterable from ``result.denied_actions``.

    Returns:
        A short message such as ``denied actions: Bash (command)``.
    """
    names: list[str] = []
    for item in denied:
        if isinstance(item, Mapping):
            display = str(item.get("display_name") or "").strip()
            action = str(item.get("action") or "").strip()
            if display and action and display != action:
                names.append(f"{display} ({action})")
            else:
                names.append(display or action or "unknown")
        else:
            names.append(str(item))
    return "denied actions: " + ", ".join(names)


def agy_result(event: Mapping[str, Any]) -> dict[str, Any]:
    """Turn agy's result event into the form of ``claude -p``'s result event.

    Then the log, the summary line and :func:`summarize_loop_log` read both alike.
    Non-empty ``denied_actions`` count as an error even when agy reports
    ``status: SUCCESS``, so an unattended loop stops (#3084).

    Args:
        event: agy's ``{"event": "result", "result": {...}}``.

    Returns:
        A ``type: result`` record. Its output tokens include agy's thinking tokens. It has no
        cost, and it keeps agy's own result under ``agy``.
    """
    found = event.get("result") or {}
    usage = found.get("usage") or {}
    # agy still reports status=SUCCESS when it aborts on a denied action; treat that as an error.
    denied = found.get("denied_actions") or []
    status_ok = found.get("status") == "SUCCESS"
    ok = status_ok and not denied
    if ok:
        text = str(found.get("response") or "")
    elif status_ok:
        text = _denied_actions_text(denied)
    else:
        text = str(found.get("error") or "") or (_denied_actions_text(denied) if denied else "")
    return {
        "type": "result",
        "is_error": not ok,
        "num_turns": int(found.get("num_turns") or 0),
        "result": text,
        "usage": {
            "input_tokens": int(usage.get("input_tokens") or 0),
            "cache_read_input_tokens": int(usage.get("cache_read_tokens") or 0),
            "output_tokens": int(usage.get("output_tokens") or 0)
            + int(usage.get("thinking_tokens") or 0),
        },
        "agy": dict(found),
    }


def _finish(
    last: Mapping[str, Any] | None,
    run_index: int,
    log: Path,
    driver: str,
    started: datetime,
    clock: Clock,
) -> int:
    """Keep a run's last result in the log, and print the run's summary line.

    Args:
        last: The run's last result, or None when it gave none.
        run_index: The 1-based run counter.
        log: The JSONL file of result lines.
        driver: ``<provider>/<model>``, or "anthropic", for the summary line.
        started: When the run started.
        clock: Gives the time now.

    Returns:
        0 when the last result has no error, else 1. A run with no result fails.
    """
    ended = clock()
    seconds = (ended - started).total_seconds()
    if last is None:
        line = f"run {run_index}: {duration_text(seconds)} | error | no result event from the CLI"
        print(f"{stamp(ended)} {line}", flush=True)
        return 1
    record = {**last, "started": stamp_ms(started), "ended": stamp_ms(ended)}
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")
    print(f"{stamp(ended)} {format_run_line(run_index, last, driver, seconds)}", flush=True)
    return 1 if last.get("is_error") else 0


def _keep_event(raw: str, events: Path | None, clock: Clock) -> dict[str, Any] | None:
    """Parse one line of the stream, and keep it in ``events`` with the time it came.

    Args:
        raw: One non-empty line of the CLI's output.
        events: The JSONL file of every event, or None to keep no events.
        clock: Gives the time now.

    Returns:
        The event, or None when the line isn't a JSON object. Such a line goes to ``events``
        as ``{"unparsed": <line>, "received": ...}`` (#1811).
    """
    received = stamp_ms(clock())
    try:
        event = json.loads(raw)
    except json.JSONDecodeError:
        event = None
    if not isinstance(event, dict):
        event = None
    if events is not None:
        kept = {"unparsed": raw} if event is None else event
        with events.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({**kept, "received": received}) + "\n")
    return event


def stream(
    source: Iterable[str],
    run_index: int,
    log: Path,
    events: Path | None,
    quiet: bool,
    driver: str = "anthropic",
    clock: Clock = utc_now,
) -> int:
    """Show a stream-json run as it happens, and keep its result line (#1448).

    Each event goes to ``events``, with the UTC time it came as ``received`` (#1811). A line
    that isn't JSON goes there as ``{"unparsed": <line>, "received": ...}``. Each tool call
    and text block prints one progress line, unless ``quiet``. Each printed line starts with
    the UTC time. The last ``result`` event goes to ``log`` with the run's ``started`` and
    ``ended`` times. So the log keeps one result line per run. Then the run's summary line
    prints, with the run's length. The events of agy, the Antigravity CLI, are read too:
    :func:`agy_lines` and :func:`agy_result`.

    Args:
        source: The lines of ``claude -p --output-format stream-json --verbose``, or of
            ``agy -p --output-format stream-json``.
        run_index: The 1-based run counter.
        log: The JSONL file of result lines (``logs/<skill>.jsonl``).
        events: The JSONL file of every event, or None to keep no events.
        quiet: True to print only the summary line.
        driver: ``<provider>/<model>``, or "anthropic", for the summary line.
        clock: Gives the time now. The tests give a fixed clock.

    Returns:
        0 when the run gave a result with no error, else 1.
    """
    started = clock()  # the CLI pipes into this, so this starts with the run

    def show(line: str) -> None:
        """Print one progress line of the run, after the UTC time.

        Args:
            line: The progress line.
        """
        print(f"{stamp(clock())} [run {run_index}] {line}", flush=True)

    last: dict[str, Any] | None = None  # the newest result; the run's own is the last one
    ended = False  # a result came, and nothing since: the run may have ended
    texts: dict[int, str] = {}  # agy's text steps, in parts
    for raw in source:
        raw = raw.strip()
        if not raw:
            continue
        event = _keep_event(raw, events, clock)
        if event is None:
            if not quiet:
                show(_short(raw))
            continue
        agy = "event" in event
        # A turn can end while background work goes on. The CLI then waits, and wakes the
        # model again for another turn and another result. So an event after a result shows
        # that the run goes on. Each result counts the run's tokens so far, so only the last
        # one is the run's.
        if ended and last is not None and not quiet:
            said = extract_result_line(str(last.get("result") or ""))
            show(f"turn ended, the run goes on: {said}")
        ended = False
        if not quiet:
            for line in agy_lines(event, texts) if agy else progress_lines(event):
                show(line)
        record = agy_result(event) if agy and event.get("event") == "result" else event
        if record.get("type") == "result":
            last = dict(record)
            ended = True
    return _finish(last, run_index, log, driver, started, clock)
