"""One way to read YAML text, with libyaml when PyYAML has it (#4190).

PyYAML's own parser is Python code, and it took most of the time of ``units.load``. libyaml
is a C parser, and reads the registry several times faster. Both build the same plain data.
"""

from __future__ import annotations

from typing import Any

import yaml


def parse(text: str) -> Any:
    """The data of one YAML document, read safely: a tag never builds a Python object.

    PyYAML raises ``yaml.YAMLError`` for text that is not valid YAML, and for an unsafe tag.
    Both loaders raise it.

    Args:
        text: The document's text.

    Returns:
        The data, or None for an empty document.
    """
    # A PyYAML built without libyaml has no CSafeLoader.
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    return yaml.load(text, Loader=loader)  # noqa: S506 (both loaders are safe)
