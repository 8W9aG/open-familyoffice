"""The backtest that each strategy records in the repo, and how a reader gets it back (#874).

``scripts/backtest.py`` writes ``backtests/<strategy>.json`` with the names of this module.
The site reads each record with :func:`load` and shows it on the strategy's page. So a page
has a verdict when the store has no evaluation for it. A record holds only derived results:
the verdict, the checks and the metrics.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice.benchmarks import benchmark_tickers
from open_familyoffice.units import REGISTRY
from open_familyoffice.verdict import PROTOCOL_VERSION

BACKTESTS = REGISTRY.parent / "backtests"  # each strategy's recorded backtest, <id>.json
PORTFOLIO_BACKTESTS = BACKTESTS / "portfolios"  # each portfolio's recorded backtest, <id>.json
STRATEGIES = Path(__file__).parent / "strategies"  # code of a strategy with no rule
NET = "strategy, net"  # the record's key for the strategy's own results, after costs
BENCHMARK = "buy and hold"  # the record's key for the harness's benchmark
SERIES = "series"  # the record's key for each period's end, net return and benchmark return
DIGITS = 7  # a recorded return's decimal places: a tenth of a basis point, to keep files small
# Each summary metric of a side, with the label of its row and its format.
SUMMARY = {"total": ("Total", "{:+.1%}"), "a year": ("A year", "{:+.1%}"),
           "volatility": ("Volatility", "{:+.1%}"), "sharpe": ("Sharpe ratio", "{:+.2f}"),
           "max drawdown": ("Max drawdown", "{:+.1%}")}  # fmt: skip
# The metrics of the harness that a record keeps, beside the table's.
KEPT = (
    "costs",
    "turnover",
    "mean gross exposure",
    "dsr",
    "sharpe",
    "sharpe, excess",
    "excess over competitor",
)


def fingerprint(unit: Any, code: Path = STRATEGIES) -> str:
    """The SHA-256 of what decides a strategy's result, so a change needs a new backtest.

    Args:
        unit: The strategy (``units.Strategy``).
        code: The folder of the strategies' modules, for a strategy with no rule.

    Returns:
        The hash of its tickers, datasets, horizon, parameters and rule. A strategy with no
        rule hashes its module's source instead of a rule.
    """
    what: dict[str, Any] = {
        "tickers": list(unit.tickers),
        "datasets": [f"{s.dataset}/{s.symbol}" for s in unit.datasets],
        "horizon": unit.horizon,
        "parameters": dict(unit.parameters),
        "rule": unit.rule,
    }
    if unit.benchmark is not None:
        what["benchmark"] = unit.benchmark
    if unit.leverage != 1.0:
        what["leverage"] = unit.leverage
    if unit.rule is None:
        module = code / f"{unit.id.replace('-', '_')}.py"
        what["code"] = module.read_text() if module.exists() else None
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def context_fingerprint(registry: Any, unit: Any) -> str:
    """The SHA-256 of the evaluation context: protocol and tickers' cost metadata (#988).

    Kept apart from :func:`fingerprint`. Changing a spread, contract or
    :data:`verdict.PROTOCOL_VERSION` flags stale ``backtests/*.json`` files without making
    ``autoeval.py`` log duplicate trials.

    Args:
        registry: The registry (``units.Registry``).
        unit: The strategy (``units.Strategy``).

    Returns:
        The hash of :data:`verdict.PROTOCOL_VERSION` and each ticker's spread and contract.
    """
    tickers: dict[str, dict[str, Any]] = {}
    # Only cost and roll metadata affect a backtest; display fields like name do not.
    for name in [*unit.tickers, *benchmark_tickers(registry, unit)]:
        ticker = registry.tickers[name]
        spread, contract = ticker.spread, ticker.contract
        tickers[name] = {
            "spread": None
            if spread is None
            else {"bps": spread.bps, "since": spread.since.isoformat()},
            "contract": None
            if contract is None
            else {
                "multiplier": contract.multiplier,
                "months": list(contract.months),
                "trigger": contract.trigger,
                "adjustment": contract.adjustment,
            },
        }
    what = {"protocol": PROTOCOL_VERSION, "tickers": tickers}
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def rows(net: Mapping[str, float], benchmark: Mapping[str, float]) -> list[tuple[str, str, str]]:
    """The table of the strategy against its benchmark, one row for each summary metric.

    Args:
        net: The strategy's summary, by the names of :data:`SUMMARY`.
        benchmark: The benchmark's summary, by the same names.

    Returns:
        Each row's label, then the strategy's value and the benchmark's, formatted.
    """
    return [(label, form.format(net[name]), form.format(benchmark[name]))
            for name, (label, form) in SUMMARY.items()]  # fmt: skip


@dataclass(frozen=True)
class Recorded:
    """A strategy's recorded backtest, as its page shows it.

    Attributes:
        record: The record, as ``backtests/<strategy>.json`` holds it.
        current: True when its fingerprint is the strategy's as it is now.
    """

    record: Mapping[str, Any]
    current: bool

    @property
    def run(self) -> str:
        """When the backtest ran, ISO 8601."""
        return str(self.record["run"])

    @property
    def table(self) -> list[tuple[str, str, str]]:
        """The rows of the strategy, net, against buy and hold (:func:`rows`)."""
        return rows(self.record[NET], self.record[BENCHMARK])

    @property
    def series(self) -> list[tuple[str, float, float]]:
        """Each period's end, net return and benchmark return, or none in an older record (#878)."""
        return [(str(t), float(r), float(b)) for t, r, b in self.record.get(SERIES, [])]

    @property
    def metrics(self) -> list[tuple[str, str]]:
        """Each kept metric with its value, to four significant figures, in :data:`KEPT` order."""
        kept = self.record["metrics"]
        return [(name, f"{kept[name]:.4g}") for name in KEPT if name in kept]


def load(unit: Any, folder: Path = BACKTESTS, registry: Any = None) -> Recorded | None:
    """A strategy's recorded backtest, or None when it has none.

    Args:
        unit: The strategy (``units.Strategy``).
        folder: The folder of the records.
        registry: Optional registry to also check :func:`context_fingerprint` (#988).

    Returns:
        The record, with whether it is current, or None when the folder has no file for it.
    """
    path = folder / f"{unit.id}.json"
    if not path.is_file():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    same = record.get("fingerprint") == fingerprint(unit)
    if registry is not None:
        same = same and record.get("context") == context_fingerprint(registry, unit)
    return Recorded(record, same)


def portfolio_fingerprint(registry: Any, portfolio: Any, code: Path = STRATEGIES) -> str:
    """The SHA-256 of what decides a portfolio's backtest result (#614).

    Args:
        registry: Loaded registry holding the portfolio's strategies.
        portfolio: The portfolio (``units.Portfolio``).
        code: Folder of coded strategy modules.

    Returns:
        Hex SHA-256 digest covering holdings, weights, weighting, window and strategy hashes.
    """
    what: dict[str, Any] = {
        "holdings": [
            {
                "strategy": h.strategy,
                "weight": h.weight,
                "fingerprint": fingerprint(registry.strategies[h.strategy], code),
            }
            for h in portfolio.holdings
        ],
        "weighting": portfolio.weighting,
        "window": portfolio.window,
    }
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def load_portfolio(unit: Any, registry: Any, folder: Path = PORTFOLIO_BACKTESTS) -> Recorded | None:
    """A portfolio's recorded backtest in ``backtests/portfolios/<id>.json``, or None.

    Args:
        unit: The portfolio (``units.Portfolio``).
        registry: Loaded registry used to verify :func:`portfolio_fingerprint`.
        folder: Folder holding portfolio backtest JSON records.

    Returns:
        Recorded backtest with staleness flag, or None when absent.
    """
    path = folder / f"{unit.id}.json"
    if not path.is_file():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    same = record.get("fingerprint") == portfolio_fingerprint(registry, unit)
    return Recorded(record, same)


def compact(series: Sequence[Sequence[Any]]) -> list[list[Any]]:
    """A run's series as a record keeps it, each return rounded to :data:`DIGITS` places (#878).

    Args:
        series: Each period's end time, net return and benchmark return.

    Returns:
        The rows, as lists, for JSON.
    """
    return [[str(t), round(float(r), DIGITS), round(float(b), DIGITS)] for t, r, b in series]


def dumps(record: Mapping[str, Any]) -> str:
    """A record as its file holds it: indented, with each series row on one line.

    Args:
        record: The record.

    Returns:
        The JSON text, ending in a new line.
    """
    head = json.dumps({k: v for k, v in record.items() if k != SERIES}, indent=2)
    if SERIES not in record:
        return head + "\n"
    rows = ",\n    ".join(json.dumps(row) for row in record[SERIES])
    return f'{head[:-2]},\n  "{SERIES}": [\n    {rows}\n  ]\n}}\n'
