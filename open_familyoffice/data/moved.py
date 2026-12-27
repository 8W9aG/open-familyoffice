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
#: The folder of the package that each strategy module that left ``strategies/`` is in now.
STRATEGIES = {
    **dict.fromkeys((
        "dixon_coles_football", "football_away_favourites", "football_close_match_draws",
        "football_elo_disagreement", "football_elo_in_season", "football_favourites_best_price",
        "football_favourites_pinnacle_value", "football_favourites_shin_consensus",
        "football_favourites_southern_europe", "football_line_move_momentum",
        "football_low_scoring_draws", "football_odds_dispersion",
    ), "strategies/football/pricing"),  # #2162
    **dict.fromkeys((
        "football_flb_calibration", "football_flb_calibration_by_division",
        "football_flb_calibration_margin_free", "football_flb_calibration_rolling",
        "football_flb_calibration_southern_europe",
    ), "strategies/football/calibration"),  # #2162
    **dict.fromkeys((
        "football_cod_overreaction", "football_cod_overreaction_contrast",
        "football_cod_overreaction_deciles", "football_cod_overreaction_europe",
        "football_cod_overreaction_favourites", "football_cod_overreaction_season",
        "football_ghost_games_away", "football_goal_difference_table",
        "football_heavy_defeat_rebound", "football_match_significance", "football_midweek_away",
        "football_midweek_away_top_flights", "football_promoted_away_start",
        "football_relegated_clubs", "football_relegation_desired_result",
        "football_relegation_sensitive_games",
        "football_relegation_sensitive_games_second_divisions", "football_rest_advantage",
        "football_reverse_fixture_revenge", "football_season_start_reversion",
        "football_winter_break_form",
    ), "strategies/football/situational"),  # #2162
    **dict.fromkeys((
        "kalshi_cpi_gasoline_momentum", "kalshi_fed_bill_lead",
        "kalshi_fed_blackout_deep_favourites", "kalshi_fed_blackout_favourites",
        "kalshi_fed_far_favourites", "kalshi_fed_favourites_maker",
        "kalshi_fed_final_week_favourites", "kalshi_fed_final_week_maker",
        "kalshi_fed_long_dated_favourites", "kalshi_gdp_credit_spread", "kalshi_gdp_far_favourites",
        "kalshi_gdp_favourites", "kalshi_gdp_favourites_maker", "kalshi_gdp_nowcast",
        "kalshi_macro_favourites", "kalshi_macro_yes_optimism_fade",
    ), "strategies/kalshi/macro"),  # #2163
    **dict.fromkeys((
        "kalshi_daily_reversal", "kalshi_daily_vwap_reversal", "kalshi_dip_bounce",
        "kalshi_far_momentum", "kalshi_hourly_dip_buy", "kalshi_hourly_jump_fade",
        "kalshi_ladder_arbitrage", "kalshi_large_taker_follow", "kalshi_momentum",
        "kalshi_quiet_dip_buy", "kalshi_strike_ladder_arbitrage", "kalshi_taker_flow_fade",
        "kalshi_weekly_vwap_momentum",
    ), "strategies/kalshi/trading"),  # #2163
    **dict.fromkeys((
        "polymarket_btc_monday_up", "polymarket_btc_monthly_favourites",
        "polymarket_btc_monthly_no_maker", "polymarket_btc_monthly_taker_flow_fade",
        "polymarket_btc_monthly_yes_optimism_fade", "polymarket_btc_weekly_momentum",
    ), "strategies/polymarket/trading"),  # #2163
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
# The hashed sentences that a longer name put over the word limit, by their text now.
_REWORDED = {
    "for one day. It fills only when a taker who\n": "for one day, only when a taker who\n",
    "or more. ``fresh`` and ``base`` are in hours. The\n": (
        "or more, with ``fresh`` and ``base`` in hours. The\n"
    ),
}
_WRAPPED = re.compile(r"\(  # a moved module's name, #2158\n((?: {4}\w+,\n)+)\)$", re.M)
_IMPORTS = re.compile(r"(?:^from open_familyoffice\.[\w.]+ import [\w, ]+\n)+", re.M)
# A moved strategy's name after its folder, or after the ``import`` of its folder.
_STRATEGY = re.compile("|".join(
    rf"\b{f.replace('/', '[.]')}(?:[.](?={n}\b)|(?= import (?:\(\s*)?{n}\b))"
    for n, f in STRATEGIES.items()
))  # fmt: skip
_STATEMENT = re.compile(r"^from (open_familyoffice[\w.]*) import (?:\([^)]*\)|[^\n(]+)\n", re.M)
_STATEMENTS = re.compile(rf"(?:{_STATEMENT.pattern})+", re.M)
# Marks an import that was on several lines before the move too, although it fits on one.
_SPLIT = "  # on several lines before #2162"
_WIDTH = 100  # ruff's line length: an import that fits in it is on one line


def moved_module(name: str) -> str:
    """The module's dotted name now, for a name that may be from before its move.

    Args:
        name: A dotted module name, such as ``open_familyoffice.actions``.

    Returns:
        Such as ``open_familyoffice.data.markets.actions`` for a moved module, or ``name``.
    """
    head, _, rest = name.partition(".")
    strategy = rest.removeprefix("strategies.")
    if head == "open_familyoffice" and strategy != rest and strategy.split(".")[0] in STRATEGIES:
        return f"{head}.{STRATEGIES[strategy.split('.')[0]].replace('/', '.')}.{strategy}"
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
    stem = name.removesuffix(".py")
    if stem == name:
        return name
    strategy = stem.removeprefix("strategies/")
    if strategy != stem and strategy in STRATEGIES:
        return f"{STRATEGIES[strategy]}/{strategy}.py"
    return f"{MOVED[stem]}/{name}" if stem in MOVED else name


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


def _old_names(text: str) -> str:
    """A text with each moved strategy's old dotted name.

    Args:
        text: The text now, such as an import.

    Returns:
        The text with no folder between ``strategies`` and a moved strategy's name.
    """
    return _STRATEGY.sub(lambda m: "strategies." if m[0].endswith(".") else "strategies", text)


def _old_strategies(block: re.Match[str]) -> str:
    """A run of imports with each moved strategy's old name, in their old order.

    Args:
        block: The match of :data:`_STATEMENTS`.

    Returns:
        The imports, sorted by module as ruff sorts them. One that the longer name put on
        several lines is on one line again. A run with no moved strategy is as it was.
    """
    if _STRATEGY.search(block.group()) is None:
        return block.group()
    found = []
    for statement in _STATEMENT.finditer(block.group()):
        old = _old_names(statement.group())
        if old != statement.group() and _SPLIT not in old:
            line = re.sub(r"\(\s*(.*?),?\s*\)", lambda m: " ".join(m[1].split()), old, flags=re.S)
            old = line if len(line) <= _WIDTH + 1 else old  # the line's end is a character too
        found.append(old.replace(_SPLIT, ""))
    return "".join(sorted(found))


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
        and its import line is in its old place. The strategies of :data:`STRATEGIES` go back
        first, so the rest reads the text as it was before they moved.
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

    text = text.replace(_WIDER, "")
    for now, before in _REWORDED.items():
        text = text.replace(now, before)
    text = _old_names(_STATEMENTS.sub(_old_strategies, text))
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


#: The standard library's names that a cached simulation needs.
_TIMES = frozenset(("datetime", n) for n in ("date", "datetime", "timedelta", "timezone"))
#: The package's classes that it needs: each one that a field of ``simulated.Cached`` can hold.
#: ``tests/test_data_moved.py`` reads those fields, and fails when a class is missing here.
_CLASSES = frozenset({
    ("open_familyoffice.costs.costs", "CostModel"),
    ("open_familyoffice.costs.costs", "Rate"),
    ("open_familyoffice.costs.dividend_tax", "Dividend"),
    ("open_familyoffice.costs.matching", "Trade"),
    ("open_familyoffice.evaluation.evaluation", "Check"),
    ("open_familyoffice.evaluation.evaluation", "Estimate"),
    ("open_familyoffice.evaluation.harness", "Settings"),
    ("open_familyoffice.evaluation.one_over_n", "BenchmarkRuns"),
    ("open_familyoffice.evaluation.runs", "Run"),
    ("open_familyoffice.fees.duty", "Duty"),
    ("open_familyoffice.phases.simulated", "Cached"),
    ("open_familyoffice.phases.simulated", "Rerun"),
    ("open_familyoffice.phases.simulated", "Simulated"),
    ("open_familyoffice.phases.simulated", "Suspect"),
    ("open_familyoffice.store.pointintime", "Feature"),
    ("open_familyoffice.units", "Source"),
})  # fmt: skip
#: The package's functions that it needs: how it reads bars, and the venues' fee rules.
_FEED = ("open_familyoffice.data.markets.actions", "basis")
_FEES = "open_familyoffice.fees.rules"


class Unpickler(pickle.Unpickler):  # noqa: S301  (find_class allows only the names it needs)
    """An unpickler of cached simulations, which finds a moved module's names by their names now.

    The files come from this machine and from the private Modal Volume (#3216). A pickle can
    call anything that it names. So this one refuses each name that a simulation doesn't need
    (#3846).
    """

    def find_class(self, module: str, name: str) -> Any:
        """Find a class or a function in a file pickled before its module's move.

        Args:
            module: The dotted module name in the file, such as ``open_familyoffice.actions``.
            name: The class's or function's name in that module.

        Returns:
            The class or the function.

        Raises:
            pickle.UnpicklingError: The name is not one of :data:`_CLASSES`, a fee rule,
                ``actions.basis`` or a type of ``datetime``.
        """
        now = moved_module(module)
        if (now, name) in _TIMES:
            return super().find_class(now, name)
        # A dotted name can reach through a module to what it imports, such as "subprocess.run".
        if now.startswith("open_familyoffice.") and "." not in name:
            if (now, name) in _CLASSES or (now, name) == _FEED:
                return super().find_class(now, name)
            if now == _FEES:
                found = super().find_class(now, name)
                if getattr(found, "__module__", None) == now:  # not what the module imports
                    return found
        raise pickle.UnpicklingError(f"a cached simulation can't name {module}.{name}")
