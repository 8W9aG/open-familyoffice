"""Keep the figures of a write-up's Result line equal to its record's (#4252).

The Result line of a write-up (:mod:`open_familyoffice.site.writeup`) quotes figures from the
unit's record. One is "Sharpe +0.5" in "Sharpe +0.5 against SPY's +0.4". A rerun of the
record changes them. :func:`refresh` writes the record's figures into the line again. It
changes no word and no verdict label, and it keeps the decimals that the line prints.

A figure's place in the line says which number of the record it is. The module reads the
Sharpe ratio, the return a year and the maximum drawdown of the unit. It reads the same three
of the benchmark after "against", "vs." or "versus". It also reads the unit's deflated Sharpe
ratio (DSR), and the days and years of the run. Another figure stays as it is, such as another
unit's ratio or a return on each bet.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterator, Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.backtests import BENCHMARK, BILLS, NET, ONE_OVER_N
from open_familyoffice.evaluation.one_over_n import YEAR
from open_familyoffice.evaluation.out_of_sample import SECTION
from open_familyoffice.site import writeup
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.units import REGISTRY

MINUS = "−"  # U+2212, which some write-ups use for a minus sign

_NUMBER = rf"[+\-{MINUS}]?\d[\d,]*(?:\.\d+)?"
_RATIO = rf"[+\-{MINUS}]?\d[\d,]*\.\d+(?![\d%])"
_PERCENT = rf"{_NUMBER}%"
_AGAINST = r",? (?:against|vs\.|versus) "
_OWNER = r"(?:[^;()%]{0,60}? )??"  # whose figure it is, such as "buy and hold's "
_YEARLY = r"(?:/yr| a year)"

# Each pattern's groups name a figure: whose it is, then which. "own" is the unit, "first"
# the benchmark that the line names first, and "second" the one that it names next.
_SHARPE = re.compile(
    rf"(?<!Post-build )Sharpe(?: ratio)?(?: of)? \(?(?P<own>{_RATIO})(?: and {_PERCENT}{_YEARLY})?"
    rf"(?:{_AGAINST}(?P<first_owner>{_OWNER})(?P<first>{_RATIO})(?P<first_after> for [^;(,]*)?"
    rf"(?: and (?P<second_owner>{_OWNER})(?P<second>{_RATIO}))?)?"
)
_RETURN = re.compile(
    rf"(?P<own>{_PERCENT}){_YEARLY}(?:{_AGAINST}(?P<first_owner>{_OWNER})(?P<first>{_PERCENT}))?"
)
_DRAWDOWN = re.compile(
    rf"(?:drawdown|DD)(?: of| to)? (?P<own>{_PERCENT})"
    rf"(?:{_AGAINST}(?P<first>{_PERCENT})(?: and (?P<second>{_PERCENT}))?)?"
    rf"|(?P<before>{_PERCENT}) drawdown(?:{_AGAINST}(?P<before_first>{_PERCENT}))?"
)
_DSR = re.compile(rf"DSR(?: of)? (?P<own>{_NUMBER})")
_YEARS = re.compile(r"(?<!\d)(?P<start>(?:19|20)\d\d)(?: to |–)(?P<end>(?:19|20)\d\d)(?!\d)")
_DAYS = re.compile(r"(?:over |\()(?P<own>\d[\d,]*)(?: days|d\))")
# After the date that the unit's source or graph was built, the record's split at that date.
_POST_BUILD = re.compile(rf"Post-build Sharpe ratio of (?P<own>{_RATIO})")
_POST_PERIODS = re.compile(r"over (?P<own>\d[\d,]*) periods after")
_SIGNED = re.compile(rf"(?<![\w.,])[+\-{MINUS}]\d[\d,]*\.\d+(?![\d%])")  # only ratios have no "%"

_ONE_OVER_N = re.compile(r"1/N|equal.weight")  # an owner that is the record's 1/N run
_OTHER_UNIT = re.compile(r"parent|baseline|alone|mix")  # an owner that the record doesn't hold


def refresh(line: str, record: Mapping[str, Any]) -> str:
    """The Result line with each figure that it quotes from the record brought up to date.

    A figure that already rounds to the record's stays as it is written. So does a figure
    that the record holds as NaN or doesn't hold.

    Args:
        line: The Result line's text, without its label.
        record: The unit's record (``backtests/<id>.json``).

    Returns:
        The line, with the words, the signs' style and the decimals that it had.

    Examples:
        >>> net = {"a year": 0.05, "sharpe": -0.114, "max drawdown": -0.31}
        >>> hold = {"a year": 0.07, "sharpe": 0.4, "max drawdown": -0.5}
        >>> refresh("Sharpe +0.73 against SPY's +0.40, with a drawdown of 9% against 50%; x.",
        ...         {"strategy, net": net, "buy and hold": hold})
        "Sharpe -0.11 against SPY's +0.40, with a drawdown of 31% against 50%; x."
    """
    changes = []
    for start, end, value in _figures(line, record):
        written = line[start:end]
        if value is not None and math.isfinite(value) and not _rounds_to(written, value):
            changes.append((start, end, _written_as(written, value, MINUS in line)))
    for start, end, text in sorted(changes, reverse=True):
        line = line[:start] + text + line[end:]
    return line


def unread_ratios(line: str, record: Mapping[str, Any]) -> list[str]:
    """The signed ratios in a Result line that the record doesn't hold (#4252).

    :func:`refresh` can't keep such a ratio up to date. Examples are another unit's ratio, a
    ratio over some of the years, and a ratio in words that no pattern reads.

    Args:
        line: The Result line's text.
        record: The unit's record.

    Returns:
        Each such ratio, as the line has it.
    """
    read = {start for start, _, value in _figures(line, record)
            if value is not None and math.isfinite(value)}  # fmt: skip
    return [found[0] for found in _SIGNED.finditer(line) if found.start() not in read]


def refresh_unit(kind: str, unit_id: str, record: Mapping[str, Any], records: Path) -> bool:
    """Refresh the Result line of a unit's write-up from its record.

    Each script that writes a record calls this, so a rerun leaves no old figure.

    Args:
        kind: "strategies" or "portfolios".
        unit_id: The unit's id.
        record: The unit's record.
        records: The folder of every record, ``backtests/``. The write-up is in the registry
            beside it, so a run that records into another folder changes no real write-up.

    Returns:
        True when the file changed. False when it was up to date, does not exist yet, or has
        no summary, as a write-up has none before its result is known. Also False when the
        summary is malformed: a long run must still write its other records, and
        ``tests/test_writeups.py`` reports the summary.
    """
    path = records.parent / REGISTRY.name / kind / f"{unit_id}.md"
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    try:
        brief, _ = writeup.split(text)
    except ValueError:
        return False
    if brief is None or (fresh := refresh(brief.result, record)) == brief.result:
        return False
    label = f"- **{writeup.LABELS[-1]}:** "
    write_atomic(path, text.replace(label + brief.result, label + fresh, 1))
    return True


def _figures(line: str, record: Mapping[str, Any]) -> Iterator[tuple[int, int, float | None]]:
    """Each figure of the line that names a number of the record.

    Args:
        line: The Result line's text.
        record: The unit's record.

    Yields:
        The figure's start and end in the line, and the record's value in the figure's unit,
        or None when the record lacks it.
    """
    owners: dict[str, str] = {}  # a figure with no owner of its own takes an earlier one's
    for pattern, name, scale in ((_SHARPE, "sharpe", 1), (_RETURN, "a year", 100),
                                 (_DRAWDOWN, "max drawdown", 100)):  # fmt: skip
        named = _named(pattern, line)
        for side, start, end in _places(pattern, line):
            value = _numbers(side, owners | named, record).get(name)
            if value is not None and (name == "max drawdown" or line[:start].endswith("lost ")):
                value = value if line[start] in f"-{MINUS}" else abs(value)  # "a drawdown of 9%"
            yield start, end, None if value is None else value * scale
        owners = named | owners
    after = (record.get(SECTION) or {}).get("after") or {}
    for pattern, value in (
        (_DSR, record.get("metrics", {}).get("dsr")),
        (_DAYS, record.get("periods")),
        (_POST_BUILD, after.get("sharpe")),
        (_POST_PERIODS, after.get("periods")),
    ):
        if found := pattern.search(line):
            yield *found.span("own"), value
    if found := _YEARS.search(line):
        for name in ("start", "end"):
            if name in record:
                yield *found.span(name), int(record[name][:4])


def _named(pattern: re.Pattern[str], line: str) -> dict[str, str]:
    """The words that say whose the benchmark's figures are, at a pattern's first match.

    Args:
        pattern: The pattern of one number, such as the Sharpe ratio.
        line: The Result line's text.

    Returns:
        The words of "first" and "second", where the match has words for that figure.
    """
    found = pattern.search(line)
    if found is None:
        return {}
    groups = found.groupdict()
    words = {side: (groups.get(f"{side}_owner") or "") + (groups.get(f"{side}_after") or "")
             for side in ("first", "second")}  # fmt: skip
    return {side: owner for side, owner in words.items() if owner}


def _numbers(side: str, owners: Mapping[str, str], record: Mapping[str, Any]) -> Mapping[str, Any]:
    """The record's numbers of one side of the comparison.

    Args:
        side: "own", "first" or "second".
        owners: The words that name each benchmark (:func:`_named`).
        record: The unit's record.

    Returns:
        The numbers by their names in a summary. Empty when the record doesn't hold them.
    """
    own: Mapping[str, Any] = record.get(NET, {})
    if side == "own":
        return own
    owner = owners.get(side, "")
    if _OTHER_UNIT.search(owner):
        return {}
    if "bills" in owner:
        return {"a year": _bills(record)}
    hold: Mapping[str, Any] = record.get(BENCHMARK, {})
    if _ONE_OVER_N.search(owner):
        even: Mapping[str, Any] = record.get(ONE_OVER_N) or hold  # the benchmark, with no 1/N run
        return even
    # The second name is the benchmark's only when the first is the 1/N run's.
    is_hold = side == "first" or _ONE_OVER_N.search(owners.get("first", ""))
    return hold if is_hold else {}


def _bills(record: Mapping[str, Any]) -> float | None:
    """The bills' compounded return a year over the run.

    Args:
        record: The unit's record.

    Returns:
        The return, or None when the record has no bills.
    """
    if not record.get(BILLS):
        return None
    span = datetime.fromisoformat(record["end"]) - datetime.fromisoformat(record["start"])
    # Only the return: ``labels.summary`` also takes slow, exact deviations.
    growth = math.prod(1 + float(bill) for bill in record[BILLS])
    return float(growth ** (YEAR / span.days) - 1)


def _places(pattern: re.Pattern[str], line: str) -> Iterator[tuple[str, int, int]]:
    """Where a pattern's figures are in the line, and whose each is.

    A line can give all of the unit's figures and then all of the benchmark's, as in "Sharpe
    +0.5, DD 9% vs. Sharpe +0.4, DD 20%". So the pattern's second match after an "against" is
    the benchmark's.

    Args:
        pattern: The pattern of one number, such as the Sharpe ratio.
        line: The Result line's text.

    Yields:
        "own", "first" or "second", and the figure's start and end.
    """
    matches = list(pattern.finditer(line))
    for found in matches[:1]:
        for name, group in (("own", "own"), ("first", "first"), ("second", "second"),
                            ("own", "before"), ("first", "before_first")):  # fmt: skip
            if group in pattern.groupindex and found[group] is not None:
                yield name, *found.span(group)
    if len(matches) > 1 and not re.search(_AGAINST, matches[0][0]):
        between = line[matches[0].end() : matches[1].start()]
        group = "own" if matches[1]["own"] is not None else "before"
        if re.search(_AGAINST, between):
            yield "first", *matches[1].span(group)


def _value(written: str) -> float:
    """The number that a figure states.

    Args:
        written: The figure, such as "−1,200.5%".

    Returns:
        The number, such as -1200.5.
    """
    return float(written.replace(MINUS, "-").replace(",", "").replace("%", ""))


def _decimals(written: str) -> int:
    """How many decimals a figure prints.

    Args:
        written: The figure, such as "+0.50".

    Returns:
        The count, such as 2.
    """
    return len(written.rstrip("%").partition(".")[2])


def _rounds_to(written: str, value: float) -> bool:
    """Whether a figure is the record's value at the decimals that it prints.

    Args:
        written: The figure as the line has it.
        value: The record's value.

    Returns:
        True when they differ by at most half of the last decimal.
    """
    half = 0.5 * 10.0 ** -_decimals(written)
    bound = half * (1 + 1e-6)  # 1e-6: a tie's float error
    return abs(_value(written) - value) <= bound  # pragma: no mutate, equivalent: ties are below


def _written_as(written: str, value: float, long_minus: bool) -> str:
    """The record's value in the style of the figure that it replaces.

    Args:
        written: The figure as the line has it, such as "+0.73" or "38%".
        value: The record's value.
        long_minus: Whether the line writes a minus sign as :data:`MINUS`.

    Returns:
        The new figure, with the old one's decimals, plus sign, thousands commas and "%".
    """
    plus = "+" if written[0] in f"+-{MINUS}" else ""
    comma = "," if "," in written else ""
    text = f"{value:{plus}{comma}.{_decimals(written)}f}"
    return (text.replace("-", MINUS) if long_minus else text) + "%" * written.endswith("%")
