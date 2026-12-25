"""The strategy families that the project can test, and what it has tested (#2760).

The script sorts every registered strategy into families by the operators of its rule. Then it
counts each family's recorded verdicts in ``backtests/``. It also counts the portfolios'
verdicts by weighting. It relates each rule's count of parameters to its verdict, and to the
change in its Sharpe ratio across its source's date. It reads the recorded backtests
only, so it runs no trial. Each building block that :data:`FAMILIES` calls present must exist in
the grammar, and the script stops when one does not. The results go to the paper's folder:

    uv run python scripts/strategy_families.py
"""

from __future__ import annotations

import json
import re
import statistics
import sys
from collections import Counter
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import fisher_exact, rankdata, spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from open_familyoffice import units  # noqa: E402
from open_familyoffice.rules import spec  # noqa: E402
from open_familyoffice.sizing.passive import researched  # noqa: E402
from open_familyoffice.sizing.rules import SIZING, WEIGHTS  # noqa: E402
from open_familyoffice.weightings import WEIGHTINGS  # noqa: E402

PAPER = ROOT / "papers" / "strategy-families"
BACKTESTS = ROOT / "backtests"
VERDICTS = ("rejected", "candidate", "paper trade")
CHILDREN = ("of", "a", "b", "x", "y")  # the fields of a node that hold child nodes
MANY = 10  # a rule with `top` over at least this many tickers ranks a cross-section
LEAST = 36  # the periods each side of a source's date needs, as `out_of_sample.MINIMUM`
FEW = 4  # the most parameters of the "few" group in the test of parameters against verdicts
# The groups of parameter counts in the table of Experiment 3, each as (least, most).
BINS = ((0, 2), (3, 4), (5, 6), (7, 99))
TRIALS = re.compile(r"over (\d+) trial")  # the count of trials in the DSR check's reason

# Each family of the issue, with what the grammar has for it now and what it lacks. Each also
# has the data it can use and needs, the free parameters of a typical rule, and its rank. A
# present block is ("operator" | "sizing" | "weights" | "weighting", name), and the script
# checks that each one exists. The rank is the paper's judgement, and the paper gives the
# reasons for it.
FAMILIES: tuple[dict[str, Any], ...] = (
    {"family": "stat_arb", "name": "Statistical arbitrage", "rank": 1,
     "present": [("operator", "ticker"), ("operator", "ratio"), ("operator", "difference"),
                 ("operator", "zscore"), ("operator", "band"), ("operator", "forecast")],
     "missing": ["a hedge ratio fitted on the same bars over a window",
                 "a Kalman-filter hedge ratio", "a cointegration test as a gate",
                 "weights of a basket of more than two legs from one fit"],
     "data_have": "ETFs, S&P 100 stocks, futures, currency pairs and coins, daily",
     "data_need": "none for daily pairs of funds", "added": 3},
    {"family": "factor", "name": "Factor models", "rank": 2,
     "present": [("operator", "rank"), ("operator", "percentile"), ("operator", "member"),
                 ("operator", "filed"), ("operator", "panel_forecast"), ("sizing", "top")],
     "missing": ["statistical factors (principal components) of the universe's returns",
                 "a ticker's residual return after those factors, as a score"],
     "data_have": "S&P 100 prices and XBRL fundamentals, French's factor library",
     "data_need": "past index members and delisted prices, for no survivorship bias (#663)",
     "added": 3},
    {"family": "volatility", "name": "Volatility models", "rank": 3,
     "present": [("operator", "volatility"), ("operator", "log_range"),
                 ("operator", "log_hold"), ("operator", "forecast"),
                 ("sizing", "target_volatility"), ("sizing", "target_variance"),
                 ("weights", "inverse_volatility")],
     "missing": ["a GARCH-family forecast of variance",
                 "option tickers and an implied-volatility input, for the surface",
                 "VIX futures, for the term structure"],
     "data_have": "daily and hourly bars with high and low, FRED's VIXCLS",
     "data_need": "optionsDX chains as tickers (free, 2010 to 2023), or a paid source",
     "added": 1},
    {"family": "portfolio", "name": "Portfolio construction", "rank": 4,
     "present": [("weighting", "hrp"), ("weighting", "shrunk_min_variance"),
                 ("weighting", "inverse_volatility"), ("weighting", "shared_pool"),
                 ("weights", "inverse_volatility")],
     "missing": ["mean-variance weights with forecast returns",
                 "equal risk contributions (risk parity with correlations)",
                 "HRP or shrunk minimum variance across one strategy's own tickers"],
     "data_have": "every strategy's recorded returns", "data_need": "none", "added": 1},
    {"family": "ml", "name": "Machine-learning signals", "rank": 5,
     "present": [("operator", "forecast"), ("operator", "panel_forecast")],
     "missing": ["a non-linear model (such as trees) refitted walk-forward inside a rule",
                 "a fit inside the hourly tick, or stored predictions that it can read"],
     "data_have": "every input of the grammar, as features", "data_need": "none",
     "added": 8},
    {"family": "regime", "name": "State-space and regime models", "rank": 6,
     "present": [("operator", "regime"), ("operator", "calm")],
     "missing": ["a switching regression", "states fitted on the ticker's own returns",
                 "a chosen number of states or factors"],
     "data_have": "FRED's VIXCLS and T10Y2Y", "data_need": "none", "added": 3},
    {"family": "control", "name": "Stochastic control", "rank": 7,
     "present": [("sizing", "kelly"), ("weights", "forecast"), ("sizing", "buffer"),
                 ("sizing", "target_volatility")],
     "missing": ["a model of market impact, for optimal execution",
                 "orders split across the bars of a day"],
     "data_have": "daily and hourly bars, quoted spreads of liquid funds",
     "data_need": "intraday volume and quotes for a model of impact", "added": 2},
)  # fmt: skip


def check_present(families: Iterable[Mapping[str, Any]]) -> None:
    """Check that each building block that a family calls present exists in the grammar.

    Args:
        families: The families, as :data:`FAMILIES`.

    Raises:
        ValueError: A block names an operator, sizing field or weighting that does not exist.
    """
    sizing = {key.rstrip("?") for key in SIZING}
    known = {"operator": set(spec.GRAMMAR), "sizing": sizing, "weights": set(WEIGHTS),
             "weighting": set(WEIGHTINGS)}  # fmt: skip
    for family in families:
        for kind, name in family["present"]:
            if name not in known[kind]:
                raise ValueError(f"{family['family']}: no {kind} {name!r}")


def operators(node: Any, found: set[str]) -> set[str]:
    """Add every operator of a rule's node, and of its children, to ``found``.

    Args:
        node: A node, a list of nodes, or None.
        found: The operators found so far.

    Returns:
        ``found``, with the node's operators.
    """
    if isinstance(node, list):
        for child in node:
            operators(child, found)
    elif isinstance(node, dict) and len(node) == 1:
        [(op, args)] = node.items()
        found.add(op)
        for key in CHILDREN:
            if isinstance(args, dict) and key in args:
                operators(args[key], found)
    return found


def families(rule: Mapping[str, Any] | None, tickers: int) -> set[str]:
    """The families whose building blocks a strategy's rule uses.

    Args:
        rule: The strategy's rule, or None for a strategy in code.
        tickers: The count of the strategy's tickers.

    Returns:
        The family keys, empty for a rule that uses none of them or for code.
    """
    if rule is None:
        return set()
    ops: set[str] = set()
    for part in ("score", "when", "scale"):
        operators(rule.get(part), ops)
    sizing = rule["sizing"]
    found = set()
    if ("ticker" in ops and ops & {"ratio", "difference"}) or "band" in ops:
        found.add("stat_arb")
    if ops & {"rank", "percentile", "member"} or ("top" in sizing and tickers >= MANY):
        found.add("factor")
    if (ops & {"volatility", "log_range", "log_hold"}
            or set(sizing) & {"target_volatility", "target_variance"}
            or sizing["weights"] == "inverse_volatility"):  # fmt: skip
        found.add("volatility")
    if ops & {"forecast", "panel_forecast"}:
        found.add("ml")
    if ops & {"regime", "calm"}:
        found.add("regime")
    if set(sizing) & {"kelly", "buffer"} or sizing["weights"] == "forecast":
        found.add("control")
    return found


def record(strategy: units.Strategy, path: Path) -> dict[str, Any] | None:
    """One strategy's row: its families, parameters, verdict and Sharpe ratios.

    Args:
        strategy: The strategy.
        path: Its recorded backtest.

    Returns:
        The row, or None when the strategy has no recorded backtest.
    """
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    split = data.get("out of sample") or {}
    sides = {side: split.get(side) or {} for side in ("before", "after")}
    reasons = [c["reason"] for c in data["checks"] if c["name"] == "deflated Sharpe ratio"]
    trials = [int(m.group(1)) for r in reasons if (m := TRIALS.search(r))]
    return {
        "id": strategy.id,
        "code": strategy.rule is None,
        "families": sorted(families(strategy.rule, len(strategy.tickers))),
        "parameters": len(strategy.parameters),
        "verdict": data["verdict"],
        "dsr": data["metrics"].get("dsr"),
        "trials": trials[0] if trials else None,
        "periods": data["periods"],
        **{f"sharpe_{side}": sides[side].get("sharpe") for side in sides},
        **{f"periods_{side}": sides[side].get("periods", 0) for side in sides},
    }


def verdicts(rows: Iterable[Mapping[str, Any]]) -> dict[str, int]:
    """The count of each verdict among ``rows``.

    Args:
        rows: Strategy or portfolio rows, each with a ``verdict``.

    Returns:
        Each verdict's count, with every verdict as a key.
    """
    counts = Counter(row["verdict"] for row in rows)
    return {verdict: counts[verdict] for verdict in VERDICTS}


def middle(values: list[float]) -> float | None:
    """The median of ``values``, or None when there are none.

    Args:
        values: The values.

    Returns:
        The median, or None.
    """
    return statistics.median(values) if values else None


def census(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Experiment 2: the tested strategies of each family, with their verdicts.

    Args:
        rows: Every strategy's row.

    Returns:
        One line for each family of rules, then one for the rules in no family, for code and
        for all. Portfolio construction has its own lines, from :func:`portfolios`.
    """
    groups = [
        (f["family"], [r for r in rows if f["family"] in r["families"]])
        for f in FAMILIES
        if f["family"] != "portfolio"
    ]  # portfolios have no rule
    groups += [
        ("basic", [r for r in rows if not r["code"] and not r["families"]]),
        ("code", [r for r in rows if r["code"]]),
        ("all", rows),
    ]
    return [{"experiment": "census", "family": name, "units": len(mine), **verdicts(mine),
             "median_parameters": middle([r["parameters"] for r in mine])}
            for name, mine in groups]  # fmt: skip


def portfolios(registry: units.Registry, folder: Path) -> list[dict[str, Any]]:
    """Experiment 2: the recorded portfolios' verdicts, by weighting.

    Args:
        registry: The registry.
        folder: The portfolios' recorded backtests.

    Returns:
        One line for each weighting that a recorded portfolio has.
    """
    rows = []
    for path in sorted(folder.glob("*.json")):
        unit = registry.portfolios.get(path.stem)
        if unit is not None:
            rows.append(
                {
                    "weighting": unit.weighting or "fixed",
                    "verdict": json.loads(path.read_text())["verdict"],
                }
            )
    return [{"experiment": "portfolios", "weighting": weighting,
             "units": sum(r["weighting"] == weighting for r in rows),
             **verdicts(r for r in rows if r["weighting"] == weighting)}
            for weighting in sorted({r["weighting"] for r in rows})]  # fmt: skip


def split_rules(rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The rules with enough periods, and a Sharpe ratio, on each side of the source's date.

    Args:
        rules: The rules' rows.

    Returns:
        The rules whose change in Sharpe ratio can be measured.
    """
    return [r for r in rules
            if r["periods_before"] >= LEAST and r["periods_after"] >= LEAST
            and r["sharpe_before"] is not None and r["sharpe_after"] is not None]  # fmt: skip


def change(row: Mapping[str, Any]) -> float:
    """A rule's change in Sharpe ratio from before its source's date to after it.

    Args:
        row: The rule's row, with both Sharpe ratios.

    Returns:
        The Sharpe ratio after, less the one before.
    """
    return float(row["sharpe_after"] - row["sharpe_before"])


def groups(rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Experiment 3: the verdicts, DSR and change in Sharpe ratio of each group of counts.

    Args:
        rules: The rules' rows.

    Returns:
        One line for each group of :data:`BINS`.
    """
    split = split_rules(rules)
    lines = []
    for least, most in BINS:
        mine = [r for r in rules if least <= r["parameters"] <= most]
        changes = [change(r) for r in split if least <= r["parameters"] <= most]
        lines.append(
            {
                "experiment": "parameters",
                "least": least,
                "most": most,
                "units": len(mine),
                **verdicts(mine),
                "median_dsr": middle([r["dsr"] for r in mine if r["dsr"] is not None]),
                "split_units": len(changes),
                "median_change": middle(changes),
            }
        )
    return lines


def tests(rules: list[dict[str, Any]]) -> dict[str, Any]:
    """Experiment 3: the tests of the count of parameters against the verdict and the DSR.

    Args:
        rules: The rules' rows.

    Returns:
        The line of the tests: Fisher's exact test of the "paper trade" verdicts of few and many
        parameters, and the count's rank correlation with the change in Sharpe ratio, with the
        DSR and with the trials. The partial correlation with the DSR holds the trials and the
        periods fixed.
    """
    split = split_rules(rules)
    few = [r for r in rules if r["parameters"] <= FEW]
    many = [r for r in rules if r["parameters"] > FEW]
    table = [
        [
            sum(r["verdict"] == "paper trade" for r in group),
            sum(r["verdict"] != "paper trade" for r in group),
        ]
        for group in (few, many)
    ]
    rho, p_rho = spearmanr([r["parameters"] for r in split], [change(r) for r in split])
    scored = [r for r in rules if r["dsr"] is not None and r["trials"] is not None]
    counts = [r["parameters"] for r in scored]
    dsr = [r["dsr"] for r in scored]
    rho_dsr, p_dsr = spearmanr(counts, dsr)
    rho_trials, p_trials = spearmanr(counts, [r["trials"] for r in scored])
    held = partial_rank(counts, dsr, [[r["trials"] for r in scored],
                                      [r["periods"] for r in scored]])  # fmt: skip
    return {"experiment": "parameters test", "few": FEW, "paper_trade_few": table[0][0],
            "units_few": len(few), "paper_trade_many": table[1][0], "units_many": len(many),
            "fisher_p": float(fisher_exact(table)[1]), "split_units": len(split),
            "spearman": float(rho), "spearman_p": float(p_rho), "dsr_units": len(scored),
            "spearman_dsr": float(rho_dsr), "spearman_dsr_p": float(p_dsr),
            "spearman_trials": float(rho_trials), "spearman_trials_p": float(p_trials),
            "partial_dsr": held}  # fmt: skip


def parameters(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Experiment 3: the rules by count of parameters, then the tests.

    Args:
        rows: Every strategy's row.

    Returns:
        The lines of :func:`groups`, then the line of :func:`tests`. Code has no rule, so it is
        left out.
    """
    rules = [r for r in rows if not r["code"]]
    return [*groups(rules), tests(rules)]


def partial_rank(x: list[float], y: list[float], controls: list[list[float]]) -> float:
    """The rank correlation of ``x`` and ``y`` after each is regressed on the controls' ranks.

    Args:
        x: The first variable.
        y: The second variable.
        controls: The variables to hold fixed, each as long as ``x``.

    Returns:
        The correlation of the two residuals of the ranks.
    """
    design = np.column_stack([np.ones(len(x)), *(rankdata(c) for c in controls)])

    def residual(values: list[float]) -> np.ndarray:
        """The ranks of ``values`` less their linear fit on the controls' ranks.

        Args:
            values: One variable.

        Returns:
            The residuals.
        """
        ranks = rankdata(values)
        return ranks - design @ np.linalg.lstsq(design, ranks, rcond=None)[0]

    return float(np.corrcoef(residual(x), residual(y))[0, 1])


def audit() -> list[dict[str, Any]]:
    """Experiment 1: each family's building blocks, gaps, data and rank.

    Returns:
        One line for each family, in the order of its rank.
    """
    check_present(FAMILIES)
    return [{"experiment": "audit", **{k: v for k, v in f.items() if k != "present"},
             "present": [f"{kind} {name}" for kind, name in f["present"]]}
            for f in sorted(FAMILIES, key=lambda f: f["rank"])]  # fmt: skip


def run(registry: units.Registry, backtests: Path) -> list[dict[str, Any]]:
    """Every line of the paper's results.

    Args:
        registry: The registry.
        backtests: The folder of recorded backtests.

    Returns:
        The audit, census, portfolio and parameter lines, in that order.
    """
    rows = [row for s in researched(registry)  # a passive strategy is no trial (#3933)
            if (row := record(s, backtests / f"{s.id}.json")) is not None]  # fmt: skip
    return [*audit(), *census(rows), *portfolios(registry, backtests / "portfolios"),
            *parameters(rows)]  # fmt: skip


def main() -> None:
    """Write the paper's results and print each line."""
    lines = run(units.load(), BACKTESTS)
    PAPER.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(line, sort_keys=True) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
