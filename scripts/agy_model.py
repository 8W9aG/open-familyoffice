"""Choose the Antigravity CLI's model by the quota that is left (#1448).

``scripts/agent_loop.sh --cli agy`` with no ``--model`` runs this before each run:

    python3 scripts/agy_model.py choose --agy ~/.gemini/bin/agy

``agy usage`` gives what is left of each group of models, for a weekly and a five-hour
window. ``agy models`` lists the account's models. The choice is the first model in the
order of preference whose group has quota left in each window. The order is ``AGY_MODELS``
(names separated by spaces), else :data:`PREFERRED`, then the rest of ``agy models``.
A model of no group that ``agy usage`` names is taken to have quota.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Mapping, Sequence

# The models to try first, when AGY_MODELS doesn't name others: the strongest of each group.
PREFERRED = ("gemini-4-neon-high", "claude-opus-5-5-high")
TIMEOUT = 120  # seconds for one agy command
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")  # a terminal escape, such as agy's "[K"


def parse_usage(text: str) -> dict[str, tuple[float, str]]:
    """What is left of each group's quota: its smallest window, and when that one resets.

    Args:
        text: The output of ``agy usage``. Each line is "<group>\\t<window>\\t<n>%\\t<reset>".

    Returns:
        ``(percent left, reset time)`` by group name, for the window with the least left.
    """
    found: dict[str, tuple[float, str]] = {}
    for line in text.splitlines():
        parts = [p.strip() for p in ANSI.sub("", line).split("\t")]
        if len(parts) < 3 or not parts[2].endswith("%"):
            continue
        try:
            left = float(parts[2].rstrip("%"))
        except ValueError:
            continue
        reset = parts[3] if len(parts) > 3 else ""
        if parts[0] not in found or left < found[parts[0]][0]:
            found[parts[0]] = (left, reset)
    return found


def parse_models(text: str) -> list[str]:
    """The model names of ``agy models``, in its order.

    Args:
        text: The output of ``agy models``. Each model's line is "<name>\\t<label>".

    Returns:
        The names.
    """
    lines = (ANSI.sub("", line) for line in text.splitlines())
    return [line.split("\t", 1)[0].strip() for line in lines if "\t" in line]


def group_of(model: str, groups: Sequence[str]) -> str | None:
    """The quota group of a model: the group whose name holds the model's family.

    Args:
        model: A model name, such as "claude-opus-5-5-high".
        groups: The group names of ``agy usage``, such as "Claude and GPT models".

    Returns:
        The group, or None when no group names the family (the name's first part).
    """
    family = model.split("-", 1)[0].lower()
    return next((g for g in groups if family in g.lower().split()), None)


def choose(
    models: Sequence[str], usage: Mapping[str, tuple[float, str]], preferred: Sequence[str]
) -> str | None:
    """The first model, in order of preference, whose group has quota left.

    Args:
        models: The account's models, in ``agy models`` order.
        usage: :func:`parse_usage`'s result.
        preferred: The models to try first. A name that ``models`` lacks is skipped.

    Returns:
        The model, or None when no model has quota.
    """
    order = [m for m in preferred if m in models] + [m for m in models if m not in preferred]
    for model in order:
        group = group_of(model, list(usage))
        if group is None or usage[group][0] > 0:
            return model
    return None


def _agy(agy: str, *args: str) -> str:
    """The standard output of one agy command.

    Args:
        agy: The path of agy.
        *args: Its arguments.

    Returns:
        What it printed.

    Raises:
        RuntimeError: agy failed or took longer than :data:`TIMEOUT`.
    """
    try:
        done = subprocess.run(
            [agy, *args], capture_output=True, text=True, timeout=TIMEOUT, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        raise RuntimeError(f"agy {' '.join(args)}: {err}") from err
    if done.returncode != 0:
        raise RuntimeError(f"agy {' '.join(args)} exited {done.returncode}: {done.stderr[-200:]}")
    return done.stdout


def main(argv: Sequence[str] | None = None) -> int:
    """Print the model to use, or say why none can be used.

    Args:
        argv: The arguments. None for ``sys.argv[1:]``.

    Returns:
        0 with the model printed, 3 when no model has quota, or 2 when agy fails.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["choose"])
    parser.add_argument("--agy", default="agy", help="the path of agy")
    args = parser.parse_args(argv)
    try:
        usage = parse_usage(_agy(args.agy, "usage"))
        models = parse_models(_agy(args.agy, "models"))
    except RuntimeError as err:
        print(f"agy_model: {err}", file=sys.stderr)
        return 2
    preferred = os.environ.get("AGY_MODELS", "").split() or list(PREFERRED)
    found = choose(models, usage, preferred)
    if found is None:
        resets = ", ".join(f"{g} at {r or 'an unknown time'}" for g, (_, r) in usage.items())
        print(f"agy_model: no model has quota left. It resets: {resets}", file=sys.stderr)
        return 3
    print(found)
    return 0


if __name__ == "__main__":
    sys.exit(main())
