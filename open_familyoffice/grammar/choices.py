"""The rule fields whose allowed values a module lists, read at check time (#1255, #1532).

:mod:`open_familyoffice.rules.spec` checks a field's text against these lists. The modules read the
store, so this module imports them only when a rule is checked.
"""

from __future__ import annotations

import importlib

# Fields whose values a module lists that reads the store, so read at check time (#1255, #1532).
CHOICES_FROM = (
    ("text", "field", "data.filings.filings", "FIELDS"),
    ("emotion", "name", "data.macro.emotions", "EMOTIONS"),
    ("insider", "field", "data.filings.insiders", "FIELDS"),
    ("earnings", "field", "data.filings.earnings", "FIELDS"),
    ("member", "index", "data.macro.membership", "ARTICLES"),
    ("regime", "model", "evaluation.conditions", "MODELS"),
    ("calm", "model", "evaluation.conditions", "MODELS"),
    ("nav", "field", "grammar.fund_reads", "FIELDS"),
    ("volume", "units", "rules.interpreter_context", "VOLUMES"),  # optional: its default is first
)  # fmt: skip


def choices_from() -> dict[tuple[str, str], list[str]]:
    """The allowed values of each field in :data:`CHOICES_FROM`, read from its module.

    Returns:
        The values, by ``(operator, field)``.
    """
    return {(op, key): list(getattr(importlib.import_module(f"open_familyoffice.{module}"), name))
            for op, key, module, name in CHOICES_FROM}  # fmt: skip
