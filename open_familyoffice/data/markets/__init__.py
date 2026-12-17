"""Market data sources: the fetchers, and the modules that read and line up their bars (#2151).

These modules were at the package's root before #2151. :data:`MOVED` names them, so a
file saved before the move, such as a cached simulation
(``open_familyoffice.phases.simulated``), can still be read.
"""

import pickle
import re
from typing import Any

#: Each module that #2151 moved here from the package's root, by its name.
MOVED = frozenset({
    "fetchers", "web", "actions", "align", "paydates", "yahoo_rows", "yahoo_fx",
    "alpha_vantage_prices", "alpha_vantage_intraday", "coinbase", "optionsdx", "aqr",
    "french_library", "football", "cups", "kalshi", "polymarket", "polymarket_prices",
})  # fmt: skip
_FROM_MARKETS = re.compile(r"^from open_familyoffice\.data\.markets import ([\w, ]+)\n", re.M)
_FROM_PACKAGE = re.compile(r"^from open_familyoffice import ([\w, ]+)$", re.M)


def moved_module(name: str) -> str:
    """The module's dotted name now, for a name that may be from before #2151.

    Args:
        name: A dotted module name, such as ``open_familyoffice.actions``.

    Returns:
        ``open_familyoffice.data.markets.<module>`` for a moved module, or ``name``.
    """
    head, _, rest = name.partition(".")
    if head == "open_familyoffice" and rest.split(".")[0] in MOVED:
        return f"{head}.data.markets.{rest}"
    return name


def moved_path(name: str) -> str:
    """The file's path in the package now, for a path that may be from before #2151.

    Args:
        name: A file's path in the package, such as ``actions.py``.

    Returns:
        ``data/markets/<module>.py`` for a moved module, or ``name``.
    """
    stem, _, suffix = name.partition(".")
    if suffix == "py" and stem in MOVED:
        return f"data/markets/{name}"
    return name


def legacy_source(text: str) -> str:
    """A module's source with its market data imports written as before #2151.

    A strategy with no rule hashes its module's source (``backtests.fingerprint``). #2151
    changed only the imports of those modules. This gives the text that was hashed before, so
    each such strategy keeps its fingerprint, its record and its evaluations.

    Args:
        text: The module's source now.

    Returns:
        The source with each ``from open_familyoffice.data.markets import ...`` joined to the
        first one-line ``from open_familyoffice import ...``, in name order, and each dotted
        ``open_familyoffice.data.markets.<module>`` written ``open_familyoffice.<module>``.
    """
    moved = [n.strip() for found in _FROM_MARKETS.finditer(text) for n in found.group(1).split(",")]
    text = _FROM_MARKETS.sub("", text).replace(
        "open_familyoffice.data.markets.", "open_familyoffice."
    )
    if not moved or (line := _FROM_PACKAGE.search(text)) is None:
        return text
    names = sorted([n.strip() for n in line.group(1).split(",")] + moved)
    return text[: line.start(1)] + ", ".join(names) + text[line.end(1) :]


class Unpickler(pickle.Unpickler):  # noqa: S301  (only this machine's own cache files)
    """An unpickler that finds a moved module's class or function by its name now."""

    def find_class(self, module: str, name: str) -> Any:
        """Find a class or a function in a file pickled before #2151.

        Args:
            module: The dotted module name in the file, such as ``open_familyoffice.actions``.
            name: The class's or function's name in that module.

        Returns:
            The class or the function.
        """
        return super().find_class(moved_module(module), name)
