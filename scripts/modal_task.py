"""Run one named task on the deployed Modal app (#1156).

Running ``modal run scripts/modal_app.py::tick`` creates a temporary app with the hourly cron.
That duplicate app runs the schedule alongside production.
This runner looks up the deployed ``tick`` function with :meth:`modal.Function.from_name`.
It calls ``.remote(...)`` or ``.spawn(...)`` with ``--detach``.
It defines no Modal app or schedule and keeps deployment at one function (#994).

Usage::

    uv run --frozen --only-group modal python scripts/modal_task.py evaluate --arg pre-fomc-drift
    uv run --frozen --only-group modal python scripts/modal_task.py evaluate-new --detach
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

import modal

APP = "open-familyoffice"  # matches modal_app.app.name (tested in tests/test_modal_app.py)
FUNCTION = "tick"  # the single deployed Modal function (#994)
TASKS = (
    "scheduled",
    "tick-only",
    "evaluate-new",
    "import-optionsdx",
    "import-aussportsbetting",
    "pull-spinco-prices",
    "pull-gdelt",
    "evaluate",
    "split-hourly",
    "restamp-fx",
    "evaluation-starts",
    "append-revisions",
    "pull-matches",
    "pull-afl",
    "pull-atp",
    "pull-tennis-data",
    "pull-filings",
    "pull-congress",
    "pull-polymarket-wallets",
    "pull-polymarket-wallet-makers",
    "pull-property",
)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for invoking one task on the deployed Modal function.

    Args:
        argv: Optional argument list; defaults to ``sys.argv[1:]``.

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    # One option for each of tick's parameters, which modal_app.tick documents.
    parser.add_argument("task", choices=TASKS, help="Named task to run on the deployed app.")
    parser.add_argument("--arg", default="", help="Task argument, as modal_app.tick says.")
    parser.add_argument("--venue", default="ibkr-us-stocks", help="Cost model venue for evaluate.")
    parser.add_argument("--regime", default="uk", help="Tax regime code for evaluate.")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply flag for split-hourly, restamp-fx, evaluation-starts and append-revisions.",
    )
    parser.add_argument("--dictionary-url", default=None, help="Dictionary URL for pull-filings.")
    parser.add_argument(
        "--dictionary-version", default=None, help="Dictionary version label for pull-filings."
    )
    parser.add_argument(
        "--detach",
        action="store_true",
        help="Spawn on the deployed app and print the call id without waiting.",
    )
    return parser.parse_args(argv)


def dispatch(args: argparse.Namespace) -> str | None:
    """Call ``tick`` on the deployed Modal app using ``modal.Function.from_name`` (#1156).

    Args:
        args: Parsed arguments from :func:`parse_args`.

    Returns:
        The spawned Modal call id when ``args.detach`` is True, else None.
    """
    fn = modal.Function.from_name(APP, FUNCTION)
    kwargs = {
        "task": args.task,
        "arg": args.arg,
        "venue": args.venue,
        "regime": args.regime,
        "apply": args.apply,
        "dictionary_url": args.dictionary_url,
        "dictionary_version": args.dictionary_version,
    }
    if args.detach:
        call = fn.spawn(**kwargs)
        return str(call.object_id)
    fn.remote(**kwargs)
    return None


def main(argv: Sequence[str] | None = None) -> None:
    """Parse arguments and run the requested task on the deployed Modal app.

    Args:
        argv: Optional argument list; defaults to ``sys.argv[1:]``.
    """
    args = parse_args(argv)
    call_id = dispatch(args)
    if call_id is not None:
        print(f"spawned {APP}/{FUNCTION} task={args.task}: {call_id}")


if __name__ == "__main__":  # pragma: no cover
    main()
