"""Put a text into an SQL statement, for the scripts that read files with DuckDB (#4800)."""

from __future__ import annotations


def literal(text: str) -> str:
    """A text as an SQL string literal, whatever characters it has.

    Args:
        text: The text.

    Returns:
        The literal, in quotes, with each quote in the text doubled.
    """
    return "'" + text.replace("'", "''") + "'"
