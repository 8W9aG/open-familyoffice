"""Match the names of companies, for the suppliers' customers (#3884).

``scripts/spillover_wide_links.py`` uses it twice. It compares a delisted stock's name with every
name that EDGAR has had (:func:`named`). It also finds the companies that a passage of a 10-K names
(:class:`Names`).
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Mapping

FORM = re.compile(r"\b(?:incorporated|inc|corporation|corp|company|companies|cos|co|limited|ltd|"
                  r"plc|l\.?p|llc|n\.?v|s\.?a|a\.?g|holdings?|group|trust|the|new|"
                  r"usa|adr|class [a-z])\b\.?", re.I)  # fmt: skip
STATE = re.compile(r"/[A-Za-z ]{2,4}/?\s*$| - .*$|\(.*?\)")  # "/DE/", and a share class
WORD = re.compile(r"[A-Za-z0-9]+")
SHORTEST = 3  # the letters of a name that can be looked for
COMMON = frozenset(
    {
        "advance",
        "bill",
        "box",
        "brands",
        "diagnostics",
        "fossil",
        "interactive",
        "key",
        "lemonade",
        "match",
        "mohawk",
        "networks",
        "northern",
        "people",
        "post",
        "rpm",
        "sea",
        "snap",
        "square",
        "strategy",
        "west",
    }
)  # names less their legal form that are common words, or another company's name


def core(name: str) -> list[str]:
    """The words of a company's name that tell it apart, less its legal form.

    Args:
        name: The name, such as "Best Buy Co., Inc.".

    Returns:
        The words, such as ["Best", "Buy"].
    """
    name = re.sub(r"['’`]", "", STATE.sub(" ", name))
    return WORD.findall(FORM.sub(" ", name))


def bare(name: str) -> str:
    """A name in one form, to compare names from two lists.

    Args:
        name: The name.

    Returns:
        Its :func:`core` in capitals with no spaces.
    """
    return "".join(w for w in core(name) if w.lower() != "and").upper()


def named(lines: Iterable[str]) -> dict[str, set[int]]:
    """The companies of each name on EDGAR.

    Args:
        lines: The lines of EDGAR's list, such as "CAVIUM, INC.:0001175609:".

    Returns:
        The CIKs, by the name's :func:`bare` form.
    """
    out: dict[str, set[int]] = defaultdict(set)
    for line in lines:
        name, _, rest = line.rstrip().rstrip(":").rpartition(":")
        if rest.isdecimal() and (key := bare(name)):
            out[key].add(int(rest))
    return out


class Names:
    """The names that a passage can use for each customer."""

    def __init__(self, given: Mapping[str, Iterable[str]], fixed: Mapping[str, str]) -> None:
        """Index the names by their first word, so that a passage is matched to few of them.

        Args:
            given: The names of each symbol, as EDGAR and the listing give them.
            fixed: A regular expression for each S&P 100 company (``spillover_names``).
        """
        self.fixed = {symbol: re.compile(pattern) for symbol, pattern in fixed.items()}
        self.first: dict[str, list[tuple[str, re.Pattern[str]]]] = defaultdict(list)
        for symbol, names in given.items():
            for words in sorted({tuple(w.lower() for w in core(name)) for name in names}):
                if len("".join(words)) >= SHORTEST and " ".join(words) not in COMMON:
                    joined = r"['’`]?\W{0,3}(?:and\W{1,2})?".join(map(re.escape, words))
                    pattern = re.compile(rf"\b{joined}\b", re.I)
                    self.first[words[0]].append((symbol, pattern))

    def find(self, passage: str) -> dict[str, int]:
        """The companies that a passage names.

        Args:
            passage: The passage.

        Returns:
            Where each one's name starts, by symbol. A word in small letters isn't a name.
        """
        out = {s: m.start() for s, p in self.fixed.items() if (m := p.search(passage))}
        words = re.sub(r"['’`]", "", passage).lower()
        for word in sorted(set(WORD.findall(words)) & self.first.keys()):
            for symbol, pattern in self.first[word]:
                for match in pattern.finditer(passage):
                    if all(not w[0].islower() for w in WORD.findall(match[0]) if w != "and"):
                        out.setdefault(symbol, match.start())
                        break
        return out
