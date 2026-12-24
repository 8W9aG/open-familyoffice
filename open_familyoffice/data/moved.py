"""The modules that left the package's root, and how to read what was saved before (#1518).

Data saved before a move can name a module's old place. A cached simulation
(``open_familyoffice.phases.simulated``) names source files and classes. The fingerprint of a
strategy with no rule (``open_familyoffice.backtests``) hashes its import lines.
:data:`MOVED` says where each module is now, so both can still be read.
"""

import pickle
import re
from typing import Any

#: The folder of the package that each moved module is in now, by the module's name.
MOVED = {
    **dict.fromkeys((
        "fetchers", "web", "actions", "align", "paydates", "yahoo_rows", "yahoo_fx",
        "alpha_vantage_prices", "alpha_vantage_intraday", "coinbase", "optionsdx", "aqr",
        "french_library", "football", "cups", "kalshi", "polymarket", "polymarket_prices",
    ), "data/markets"),  # #2151
    **dict.fromkeys((
        "fred", "releases", "fomc", "auctions", "central_banks", "central_bank_pages",
        "bank_pages", "boj_pages", "eia", "cot", "cot_calendar", "market_calendar",
        "nyse_calendar", "market_events", "market_rules", "russell_calendar", "gdelt",
        "emotions", "wikipedia", "membership",
    ), "data/macro"),  # #2152
    **dict.fromkeys((
        "xbrl", "filings", "tone", "earnings", "insiders", "holdings", "congress", "spinoffs",
        "spinoff_sections", "spinoff_terms", "spincos", "narrative", "narrative_prompt",
    ), "data/filings"),  # #2153
    **dict.fromkeys((
        "spec", "expr", "interpreter", "interpreter_context", "feed", "tracks", "bartime",
        "change_moments", "ready", "cup_reads", "emotion_reads", "pair_reads", "dcf", "dcf_reads",
        "greenwald", "piotroski", "piotroski_reads", "piotroski_report",
    ), "rules"),  # #2154
    **dict.fromkeys((
        "harness", "harness_checks", "market_setup", "runs", "evaluation", "verdict", "oracle",
        "survivorship", "out_of_sample", "source_dates", "benchmarks", "one_over_n",
        "exposure_benchmark", "betas", "factors", "conditions", "pool_score", "crash", "search",
        "searched", "trials",
    ), "evaluation"),  # #2155
    **dict.fromkeys((
        "metrics", "growth", "bootstrap", "sharpe_test", "haircut", "independence", "selection",
        "overfitting", "placebo", "splits", "scoring", "stress", "fragility", "tails",
        "premium_forecasts",
    ), "evaluation/stats"),  # #2156
    **dict.fromkeys((
        "costs", "fills", "spreads", "quotes", "tax", "dividend_tax", "nz_fif", "matching",
        "cash", "capital", "futures", "contracts", "fxcarry", "pairs",
    ), "costs"),  # #2157
    **dict.fromkeys((
        "betting", "betting_checks", "betting_portfolios", "dixon_coles", "odds",
        "event_contracts", "event_replay", "contract_fills", "contract_paper",
        "prediction_series",
    ), "betting"),  # #2158
    **dict.fromkeys((
        "graph", "graphs", "graph_versions", "panel", "granger_pool", "pcmci_parallel", "edges",
        "reliance", "econometrics",
    ), "graph"),  # #2159
    **dict.fromkeys((
        "store", "records", "vintages", "pointintime", "quality", "pullcache", "volume_seed",
        "migrations",
    ), "store"),  # #2161
    **dict.fromkeys((
        "site", "home", "tearsheet", "tearsheet_members", "tearsheet_view", "heat_table",
        "labels", "writeup", "unit_index", "ticker_index", "paper_index", "unit_papers",
        "literature", "wanted",
    ), "site"),  # #2160
}  # fmt: skip
_PLACES = "|".join(rf"{f.replace('/', '[.]')}[.](?={name}\b)" for name, f in MOVED.items())
_DOTTED = re.compile(rf"\bopen_familyoffice\.(?:{_PLACES})")
_FOLDERS = "|".join(sorted({f.replace("/", "[.]") for f in MOVED.values()}))
_FROM_FOLDER = re.compile(rf"^from open_familyoffice\.(?:{_FOLDERS}) import ([\w, ]+)\n", re.M)
# #2151 left these lines in their new places, and records were hashed with them there.
_IN_PLACE = "open_familyoffice.data.markets."
_FROM_PACKAGE = re.compile(r"^from open_familyoffice import ([\w, ]+)$", re.M)
# The folders that modules moved to before #2158. A module of theirs with no package line to join
# is dropped, as when its records were hashed. Any later one gets its old package line back.
_DROPPED = frozenset({"data/markets", "data/macro", "data/filings", "rules", "evaluation",
                      "evaluation/stats", "costs"})  # fmt: skip
_FIRST = re.compile(r"^(?=from open_familyoffice[. ])", re.M)
_NO_NAMES = "from open_familyoffice import\n"  # holds the place of a package line
# Marks a hashed docstring's end, or a wrapped import, that a moved module's longer name made wide.
_WIDER = "  # noqa: E501  (a moved module's name, #2158)"
# A hashed sentence that the longer name put over the word limit (now, before).
_REWORDED = (
    "for one day. It fills only when a taker who\n",
    "for one day, only when a taker who\n",
)
_WRAPPED = re.compile(r"\(  # a moved module's name, #2158\n((?: {4}\w+,\n)+)\)$", re.M)
_IMPORTS = re.compile(r"(?:^from open_familyoffice\.[\w.]+ import [\w, ]+\n)+", re.M)


def moved_module(name: str) -> str:
    """The module's dotted name now, for a name that may be from before its move.

    Args:
        name: A dotted module name, such as ``open_familyoffice.actions``.

    Returns:
        Such as ``open_familyoffice.data.markets.actions`` for a moved module, or ``name``.
    """
    head, _, rest = name.partition(".")
    folder = MOVED.get(rest.split(".")[0], "").replace("/", ".")
    # ``evaluation``, ``costs``, ``betting``, ``graph``, ``store`` and ``site`` are each a moved
    # module and its folder, so a new name can start with one.
    if head != "open_familyoffice" or not folder or rest.startswith(f"{folder}."):
        return name
    return f"{head}.{folder}.{rest}"


def moved_path(name: str) -> str:
    """The file's path in the package now, for a path that may be from before its move.

    Args:
        name: A file's path in the package, such as ``actions.py``.

    Returns:
        Such as ``data/markets/actions.py`` for a moved module, or ``name``.
    """
    stem, _, suffix = name.partition(".")
    return f"{MOVED[stem]}/{name}" if suffix == "py" and stem in MOVED else name


def _old_lines(block: re.Match[str]) -> str:
    """A run of one-line imports with the old module names, in their old order.

    Args:
        block: The match of :data:`_IMPORTS`.

    Returns:
        The lines with each moved module's old name. They are sorted by module, as ruff sorts
        them, when one names a module that moved after #2151 (:data:`_IN_PLACE`).
    """
    text = block.group()
    lines = _DOTTED.sub("open_familyoffice.", text).splitlines(keepends=True)
    if any(found.group() != _IN_PLACE for found in _DOTTED.finditer(text)):
        lines.sort()
    return "".join(lines)


def legacy_source(text: str) -> str:
    """A module's source with its imports of moved modules written as before the moves.

    A strategy with no rule hashes its module's source (``backtests.fingerprint``). A move
    changes only the imports of those modules. This gives the text that was hashed before, so
    each such strategy keeps its fingerprint, its record and its evaluations.

    Args:
        text: The module's source now.

    Returns:
        The source with each ``from open_familyoffice.data.markets import ...`` (or another
        folder of :data:`MOVED`) joined to the first one-line ``from open_familyoffice import
        ...``, in name order. With no such line, a module that moved in #2158 or later gets a
        new one. A line that got too wide is as it was (:data:`_WIDER`). Each dotted
        ``open_familyoffice.data.markets.<module>`` is written ``open_familyoffice.<module>``,
        and its import line is in its old place.
    """
    moved: list[str] = []

    def without_moved(line: re.Match[str]) -> str:
        """Take the moved modules out of one import line, and add them to ``moved``.

        Args:
            line: The match of :data:`_FROM_FOLDER`.

        Returns:
            The line with only the modules that were made in the folder, or nothing.
        """
        names = [n.strip() for n in line.group(1).split(",")]
        made = [n for n in names if n.split()[0] not in MOVED]
        moved.extend(n for n in names if n not in made)
        return line.group().replace(line.group(1), ", ".join(made)) if made else ""

    text = text.replace(_WIDER, "").replace(*_REWORDED)
    text = _WRAPPED.sub(lambda m: " ".join(m.group(1).split())[:-1], text)
    # The first package import marks where a lost ``from open_familyoffice import`` line was.
    if _FROM_PACKAGE.search(text) is None:
        text = _FIRST.sub(_NO_NAMES, text, count=1)
    # The whole-module imports go first: the dotted lines that stay are then one block to sort.
    text = _IMPORTS.sub(_old_lines, _FROM_FOLDER.sub(without_moved, text))
    text = _DOTTED.sub("open_familyoffice.", text)
    if (line := _FROM_PACKAGE.search(text)) is None:
        late = any(MOVED[n.split()[0]] not in _DROPPED for n in moved)
        lost = f"from open_familyoffice import {', '.join(sorted(moved))}\n" if late else ""
        return text.replace(_NO_NAMES, lost)
    names = sorted([n.strip() for n in line.group(1).split(",")] + moved)
    return text[: line.start(1)] + ", ".join(names) + text[line.end(1) :] if moved else text


class Unpickler(pickle.Unpickler):  # noqa: S301  (only this machine's own cache files)
    """An unpickler that finds a moved module's class or function by its name now."""

    def find_class(self, module: str, name: str) -> Any:
        """Find a class or a function in a file pickled before its module's move.

        Args:
            module: The dotted module name in the file, such as ``open_familyoffice.actions``.
            name: The class's or function's name in that module.

        Returns:
            The class or the function.
        """
        return super().find_class(moved_module(module), name)
