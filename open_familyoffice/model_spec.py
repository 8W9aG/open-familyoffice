"""A strategy's language model: provider, model id, release date and prompt version (#800).

Under ``docs/soundness.md`` O10, evidence before a language model's release date leaks
through its training data. A strategy that calls a language model declares it in its YAML::

    model:
      provider: anthropic
      id: claude-haiku-5-5
      released: 2026-10-07
      prompt_version: v1

:func:`parse` checks the block, ``backtests.fingerprint`` hashes it, and ``harness.evaluate``
passes ``uses_model=True`` to ``verdict.Case`` so the verdict carries the leakage warning.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, read_fields

PROMPT_VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


@dataclass(frozen=True)
class ModelSpec:
    """The pinned language model and prompt version that a strategy reads.

    Attributes:
        provider: Model provider key, such as ``"anthropic"``.
        id: Exact API model identifier, such as ``"claude-haiku-5-5"``.
        released: Public release date of the model, for O10 leakage tracking.
        prompt_version: Frozen prompt template version, such as ``"v1"``.
    """

    provider: str
    id: str
    released: date
    prompt_version: str

    def to_dict(self) -> dict[str, str]:
        """Serialize the model spec to plain strings for hashing and records.

        Returns:
            Dictionary with ``provider``, ``id``, ``released`` (ISO date) and ``prompt_version``.

        Examples:
            >>> spec = ModelSpec("anthropic", "claude-haiku-5-5", date(2026, 10, 7), "v1")
            >>> spec.to_dict()["released"]
            '2026-10-07'
        """
        return {
            "provider": self.provider,
            "id": self.id,
            "released": self.released.isoformat(),
            "prompt_version": self.prompt_version,
        }


def _text(path: Path, name: str, value: Any) -> str:
    """Validate a required non-empty string field inside a ``model`` block.

    Args:
        path: Strategy file path for error reporting.
        name: Field name inside ``model``.
        value: Raw parsed value.

    Returns:
        The validated string.

    Raises:
        RegistryError: ``value`` is not a non-empty string.
    """
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{path}: model.{name} must be a non-empty string")
    return value


def _release_date(path: Path, value: Any) -> date:
    """Parse ``model.released`` as an ISO 8601 date.

    Args:
        path: Strategy file path for error reporting.
        value: Raw parsed value from YAML.

    Returns:
        Parsed calendar date.

    Raises:
        RegistryError: ``value`` is not a valid ISO date.
    """
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise RegistryError(f"{path}: model.released {value!r} is not an ISO date")


def parse(path: Path, data: Any) -> ModelSpec | None:
    """Parse and validate a strategy's optional ``model`` block (#800).

    Args:
        path: Strategy file path for error reporting.
        data: Parsed YAML mapping, or None when absent.

    Returns:
        Validated :class:`ModelSpec`, or None.

    Raises:
        RegistryError: Any required field is missing, unknown or invalid.

    Examples:
        >>> m = parse(Path("s.yaml"), {"provider": "anthropic", "id": "m1",
        ...                            "released": "2026-09-02", "prompt_version": "v1"})
        >>> m.released.isoformat()
        '2026-09-02'
    """
    if data is None:
        return None
    f = read_fields(path, data, {"provider", "id", "released", "prompt_version"}, set())
    provider = _text(path, "provider", f["provider"])
    model_id = _text(path, "id", f["id"])
    prompt_version = _text(path, "prompt_version", f["prompt_version"])
    if not PROMPT_VERSION.fullmatch(prompt_version):
        raise RegistryError(
            f"{path}: model.prompt_version {prompt_version!r} must match {PROMPT_VERSION.pattern}"
        )
    return ModelSpec(provider, model_id, _release_date(path, f["released"]), prompt_version)


def schema(text: dict[str, Any]) -> dict[str, Any]:
    """Build the JSON Schema for a strategy's ``model`` block (#800).

    Args:
        text: Schema for a non-empty string.

    Returns:
        Draft 2020-12 schema object matching :func:`parse`.

    Examples:
        >>> schema({"type": "string"})["required"]
        ['provider', 'id', 'released', 'prompt_version']
    """
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["provider", "id", "released", "prompt_version"],
        "properties": {
            "provider": text,
            "id": text,
            "released": {"type": "string", "format": "date"},
            "prompt_version": {"type": "string", "pattern": f"^{PROMPT_VERSION.pattern}$"},
        },
    }
