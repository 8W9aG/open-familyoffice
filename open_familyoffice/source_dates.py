"""A strategy's source: the paper or post it rests on, and that source's dates (#1342).

A strategy built from a paper is tested over a span that often holds the paper's own sample.
McLean and Pontiff find that a published predictor earns 26% less after its sample ends. It
earns 58% less after publication (``docs/literature/post-publication-decay.md``). So a
strategy can name its source in its YAML::

    source:
      cite: Lucca and Moench (2015)
      sample_end: 2011
      published: 2015

:func:`parse` reads the block. ``out_of_sample.split`` cuts a backtest at its date. This
module imports no evaluation code, because ``units`` reads the block.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, read_fields

SAMPLE_END, PUBLICATION = "sample end", "publication"  # the date that a split is at


@dataclass(frozen=True)
class Source:
    """The paper or post that a strategy rests on, with its dates.

    Attributes:
        cite: The source as the write-up cites it, such as "Lucca and Moench (2015)".
        sample_end: The last day of the source's data, or None when the write-up doesn't give
            it. A year in the YAML is the 31 December of that year.
        published: The day the source was published, or None. A year is its 31 December.
    """

    cite: str
    sample_end: date | None = None
    published: date | None = None

    @property
    def split(self) -> tuple[date, str]:
        """The date that the backtest is split at, and which date it is.

        The sample end when it is known: the authors' fit saw no day after it. Else the
        publication.

        Examples:
            >>> Source("A (2015)", date(2011, 12, 31), date(2015, 12, 31)).split
            (datetime.date(2011, 12, 31), 'sample end')
            >>> Source("A (2015)", published=date(2015, 12, 31)).split
            (datetime.date(2015, 12, 31), 'publication')
        """
        if self.sample_end is not None:
            return self.sample_end, SAMPLE_END
        return self.published, PUBLICATION  # type: ignore[return-value]  # parse sets one


def _day(path: Path, name: str, value: Any) -> date:
    """A date of the block: a year, which is its 31 December, or an ISO 8601 date.

    Args:
        path: The strategy's file, for the error.
        name: The field's name, for the error.
        value: The parsed value.

    Returns:
        The date.

    Raises:
        RegistryError: The value is neither a year nor a date.
    """
    try:
        if isinstance(value, int) and not isinstance(value, bool):
            return date(value, 12, 31)
        if isinstance(value, date) and not isinstance(value, datetime):  # YAML read a date
            return value
        return date.fromisoformat(value)  # a text; anything else is a TypeError
    except (TypeError, ValueError):
        raise RegistryError(f"{path}: source.{name} {value!r} is not a year or a date") from None


def parse(path: Path, data: Any) -> Source | None:
    """A strategy's ``source`` block, as its file gives it.

    Args:
        path: The strategy's file, for the error.
        data: The parsed block, or None when the file has none.

    Returns:
        The source, or None.

    Raises:
        RegistryError: The block has no ``cite`` text, or neither date, or its sample end is
            after its publication.

    Examples:
        >>> parse(Path("s.yaml"), {"cite": "A (2015)", "published": 2015})
        Source(cite='A (2015)', sample_end=None, published=datetime.date(2015, 12, 31))
    """
    if data is None:
        return None
    f = read_fields(path, data, {"cite"}, {"sample_end", "published"})
    if not isinstance(f["cite"], str) or not f["cite"].strip():
        raise RegistryError(f"{path}: source.cite must name the source")
    if "sample_end" not in f and "published" not in f:
        raise RegistryError(f"{path}: source needs a sample_end, a published date or both")
    end, out = (_day(path, k, f[k]) if k in f else None for k in ("sample_end", "published"))
    if end is not None and out is not None and end > out:
        raise RegistryError(f"{path}: source.sample_end {end} is after published {out}")
    return Source(f["cite"], end, out)


def schema(text: dict[str, Any]) -> dict[str, Any]:
    """The JSON Schema of a ``source`` block, as :func:`parse` reads it (#1342).

    Args:
        text: The schema of a non-empty string.

    Returns:
        The block's schema: a ``cite``, and a ``sample_end``, a ``published`` date or both.
        Each date is a year or an ISO 8601 date.

    Examples:
        >>> schema({"type": "string"})["required"]
        ['cite']
    """
    day = {"oneOf": [{"type": "integer"}, {"type": "string", "format": "date"}]}
    return {
        "type": "object", "additionalProperties": False, "required": ["cite"],
        "anyOf": [{"required": ["sample_end"]}, {"required": ["published"]}],
        "properties": {"cite": text, "sample_end": day, "published": day},
    }  # fmt: skip
