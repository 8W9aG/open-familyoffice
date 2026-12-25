"""A record's checks as its page shows them: the verdict's checks, then the warnings (#960)."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

from open_familyoffice.evaluation.evaluation import WARNING
from open_familyoffice.site.tearsheet_members import Shown


def checks(found: Iterable[Any]) -> tuple[list[Shown], list[Shown]]:
    """The verdict's checks, then the warnings that don't change it.

    Args:
        found: The checks: ``evaluation.Check`` objects, or a recorded backtest's mappings
            with the same keys.

    Returns:
        Both lists, each in the record's order.
    """
    verdict: list[Shown] = []
    warnings: list[Shown] = []
    for c in found:
        get = c.get if isinstance(c, dict) else lambda key, c=c: getattr(c, key)
        reason, issue = str(get("reason")), None
        warning = reason.startswith(WARNING)
        if warning:
            match = re.match(r"\s*\((#\d+)\):?\s*", reason[len(WARNING) :])
            issue = match.group(1) if match else None
            reason = reason[len(WARNING) + (match.end() if match else 0) :].lstrip(" :")
        shown = Shown(str(get("name")), bool(get("passed")), reason[:1].upper() + reason[1:], issue)
        (warnings if warning else verdict).append(shown)
    return verdict, warnings
