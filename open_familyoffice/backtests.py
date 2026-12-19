"""The backtest that each strategy records in the repo, and how a reader gets it back (#874).

``scripts/backtest.py`` writes ``backtests/<strategy>.json`` with the names of this module.
The site reads each record with :func:`load` and shows it on the strategy's page. So a page
has a verdict when the store has no evaluation for it. A record holds only derived results:
the verdict, the checks and the metrics.
"""

from __future__ import annotations

import hashlib
import json
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice import evaluation, labels
from open_familyoffice.benchmarks import benchmark_tickers
from open_familyoffice.capital import SCALED_DOWN
from open_familyoffice.contracts import hashed, reads_future
from open_familyoffice.data.markets import legacy_source
from open_familyoffice.families import aligned, members, spanned
from open_familyoffice.labels import SUMMARY, periods_a_year, rho_of, yearly
from open_familyoffice.metrics import sharpe_ratio
from open_familyoffice.out_of_sample import NAME, SECTION, check, heading, split, table
from open_familyoffice.overnight.opens import AT_CLOSE
from open_familyoffice.units import HOURLY, REGISTRY
from open_familyoffice.verdict import PROTOCOL_VERSION, applies, over_bills

BACKTESTS = REGISTRY.parent / "backtests"  # each strategy's recorded backtest, <id>.json
PORTFOLIO_BACKTESTS = BACKTESTS / "portfolios"  # each portfolio's recorded backtest, <id>.json
STRATEGIES = Path(__file__).parent / "strategies"  # code of a strategy with no rule
NET = "strategy, net"  # the record's key for the strategy's own results, after costs
BENCHMARK = "buy and hold"  # the record's key for the harness's benchmark
ONE_OVER_N = "1/N"  # the record's key for the 1/N run's numbers, when it has one (#1184)
SERIES = "series"  # the record's key for each period's end, net return and benchmark return
BILLS = "bills"  # the record's key for each period's bill return, on the series' rows (#1348)
MEMBERS = "members"  # a portfolio record's key for each strategy's returns alone (#1351)
WEIGHTS = "weights"  # its key for each strategy's mean weight over the run (#1519)
CONTRIBUTIONS = "contributions"  # and for each one's share of the mean return a period (#1519)
TRADES = "trades"  # its key for each spell in the market, as [first row, last row] (#2757)
LINES = (BILLS, TRADES, evaluation.EXPOSURES)  # the keys that a record's file keeps on one line
DIGITS = 7  # a recorded return's decimal places: a tenth of a basis point, to keep files small
KEPT = (  # the metrics of the harness that a record keeps, beside the table's
    "costs",
    "turnover",
    "mean gross exposure",
    "time in market",
    "capital efficiency",
    SCALED_DOWN,  # a shared pool's (#1427)
    "dsr",
    "sharpe",
    "sharpe, excess",
    labels.AUTOCORRELATION,
    labels.LJUNG_BOX,
    "beta, benchmark",
    "beta, market",
    "beta, market down",
    "beta, market up",
    "excess over competitor",
    "excess over exposure-matched buy and hold",
    "exposure null percentile",
    "exposure null p-value",
    "in-market periods",
    "in-market return",
    "in-market excess over benchmark",
    "in-market sharpe",
    "in-market psr",
    "bets",
    "roi",
    "log score",
    "closing log score",
    "brier score",
    "closing brier score",
    "clv",
    "clv beat rate",
    "random null roi",
    "mean margin",
    "favourite roi",
)


def fingerprint(unit: Any, code: Path = STRATEGIES) -> str:
    """The SHA-256 of what decides a strategy's result, so a change needs a new backtest.

    Args:
        unit: The strategy (``units.Strategy``).
        code: The folder of the strategies' modules, for a strategy with no rule.

    Returns:
        The hash of its tickers, datasets, horizon, parameters and rule. A strategy with no
        rule hashes its module's source instead of a rule, with its imports as before #2151
        (``data.markets.legacy_source``).
    """
    what: dict[str, Any] = {
        "tickers": list(unit.tickers),
        "datasets": [f"{s.dataset}/{s.symbol}" for s in unit.datasets],
        "horizon": unit.horizon,
        "parameters": dict(unit.parameters),
        "rule": unit.rule,
    }
    if unit.reads:
        what["reads"] = list(unit.reads)
    if unit.benchmark is not None:
        what["benchmark"] = unit.benchmark
    if unit.leverage != 1.0:
        what["leverage"] = unit.leverage
    if unit.fill != AT_CLOSE:  # the default isn't hashed, so the other records keep their hash
        what["fill"] = unit.fill
    if unit.model is not None:
        # Include pinned model and prompt version so changes start a new trial (#800).
        what["model"] = unit.model.to_dict()
    if unit.rule is None:
        module = next(code.rglob(f"{unit.id.replace('-', '_')}.py"), None)
        what["code"] = legacy_source(module.read_text()) if module is not None else None
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def context_fingerprint(registry: Any, unit: Any, protocol: int | None = None) -> str:
    """The SHA-256 of the evaluation context: protocol and tickers' cost metadata (#988).

    Kept apart from :func:`fingerprint`. Changing a spread, contract or
    :data:`verdict.PROTOCOL_VERSION` flags stale ``backtests/*.json`` files without making
    ``autoeval.py`` log duplicate trials.

    Args:
        registry: The registry (``units.Registry``).
        unit: The strategy (``units.Strategy``).
        protocol: The decision rule's version, :data:`verdict.PROTOCOL_VERSION` when None. An
            older one gives the hash of a record made under it.

    Returns:
        The hash of the protocol's version and each ticker's spread, contract and
        ``events``, and, for an hourly strategy, each ticker's hourly source. The version
        hashed is the newest one up to ``protocol`` that changed the rule for this strategy
        (:func:`verdict.applies`).
    """
    tickers: dict[str, dict[str, Any]] = {}
    # Only cost and roll metadata affect a backtest; display fields like name do not.
    for name in [*unit.tickers, *benchmark_tickers(registry, unit)]:
        ticker = registry.tickers[name]
        spread, contract = ticker.spread, ticker.contract
        tickers[name] = {"spread": None, "contract": hashed(contract) if contract else None}
        if spread is not None:
            tickers[name]["spread"] = {"bps": spread.bps, "since": spread.since.isoformat()}
        # The events that cancel a taker's contract order change the fills. Only a ticker that
        # names them hashes them, so the other records keep their hash (#2852).
        if ticker.events is not None:
            tickers[name]["events"] = ticker.events
        # An hourly strategy's bars come from a ticker's hourly source, when it has one. Only
        # then is it hashed, so the other records keep their hash (#1360).
        if unit.horizon == HOURLY and ticker.hourly is not None:
            tickers[name]["hourly"] = f"{ticker.hourly.dataset}/{ticker.hourly.symbol}"
    # Protocol 10 changed the rule only for a unit that trades or reads a future (#2836).
    futured = reads_future(registry, unit)
    what: dict[str, Any] = {
        "protocol": applies(
            bool(unit.edges), PROTOCOL_VERSION if protocol is None else protocol, futures=futured
        ),
        "tickers": tickers,
    }
    # Read-only tickers are never costed, so only an hourly source affects the run (#1411).
    if unit.horizon == HOURLY and unit.reads:
        read_hourly = {
            name: f"{tk.hourly.dataset}/{tk.hourly.symbol}"
            for name in unit.reads
            if (tk := registry.tickers[name]).hourly is not None
        }
        if read_hourly:
            what["reads"] = read_hourly
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def rows(net: Mapping[str, float], benchmark: Mapping[str, float]) -> list[tuple[str, str, str]]:
    """The table of the strategy against its benchmark, one row for each summary metric.

    Args:
        net: The strategy's summary, by the names of :data:`SUMMARY`.
        benchmark: The benchmark's summary, by the same names.

    Returns:
        Each row's label, then the strategy's value and the benchmark's, formatted. A metric
        that either summary lacks has no row, as an older record lacks the Sortino ratio.
    """
    return [(shown, form.format(net[name]), form.format(benchmark[name]))
            for name, (shown, form) in SUMMARY.items()
            if name in net and name in benchmark]  # fmt: skip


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
    def bills(self) -> list[float]:
        """Each period's bill return, on the series' rows, or none in an older record (#1348)."""
        return [float(b) for b in self.record.get(BILLS, [])]

    @property
    def members(self) -> dict[str, list[float]]:
        """Each held strategy's returns alone, on the series' rows, by its id (#1351).

        None of them in a strategy's record or in a portfolio record before #1351.
        """
        return {sid: [float(r) for r in rs] for sid, rs in self.record.get(MEMBERS, {}).items()}

    @property
    def trades(self) -> list[tuple[int, int]]:
        """Each spell in the market, as its first and last row of the series (#2757).

        None of them in a portfolio's record or in a record before #2757.
        """
        return [(int(first), int(last)) for first, last in self.record.get(TRADES, [])]

    @property
    def weights(self) -> dict[str, float]:
        """Each held strategy's mean weight over the run, by its id (#1519).

        None of them in a strategy's record or in a portfolio record before #1519.
        """
        return {sid: float(w) for sid, w in self.record.get(WEIGHTS, {}).items()}

    @property
    def contributions(self) -> dict[str, float]:
        """Each held strategy's contribution to the mean return a period, by its id (#1519).

        None of them in a strategy's record or in a portfolio record before #1519.
        """
        return {sid: float(c) for sid, c in self.record.get(CONTRIBUTIONS, {}).items()}

    @property
    def out_of_sample(self) -> dict[str, Any] | None:
        """The split at the source's date (#1342): its ``heading`` and its ``rows``, or None.

        None for a record of a strategy that names no source.
        """
        found = self.record.get(SECTION)
        return None if found is None else {"heading": heading(found), "rows": table(found)}

    @property
    def metrics(self) -> list[tuple[str, str]]:
        """Each kept metric's label and value (:mod:`labels`), in :data:`KEPT` order.

        A per-period Sharpe ratio is shown a year, by its periods and ρ̂₁ (#1348, #2745).
        """
        kept, r = self.record["metrics"], self.record
        per_year = periods_a_year(r["periods"], r["start"], r["end"])
        rho = rho_of(kept)
        return [yearly(name, kept[name], None, per_year, rho) for name in KEPT if name in kept]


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


def returns_current(kept: Recorded, registry: Any, unit: Any) -> bool:
    """Whether a record's return series is current, though its verdict may be stale (#1562).

    The decision rule judges the returns but does not change them. So a record's returns are
    current when its rule is current and its tickers' costs are. Its protocol can be any
    version up to :data:`verdict.PROTOCOL_VERSION`. Without this, after a bump, the first
    member of a family to run again finds every other member stale.

    Args:
        kept: The record.
        registry: The registry (``units.Registry``).
        unit: The strategy (``units.Strategy``).

    Returns:
        True when the record's fingerprint is current and its context is current at one
        protocol version.
    """
    if kept.record.get("fingerprint") != fingerprint(unit):
        return False
    context = kept.record.get("context")
    return any(context == context_fingerprint(registry, unit, v)
               for v in range(1, PROTOCOL_VERSION + 1))  # fmt: skip


def recorded_family(
    registry: Any, unit: Any, folder: Path = BACKTESTS
) -> (
    Callable[[Sequence[str], Sequence[float], Sequence[float]], tuple[list[list[float]], float]]
    | None
):
    """The other trials of ``unit``'s family, from their recorded backtests (#1217).

    A backtest runs on a scratch store, which has no trial ledger. Each member of the family
    has a current record with its net returns, so the backtest reads them and does not run
    them again. ``harness.evaluate`` takes the result as its ``family``.

    Args:
        registry: The registry (``units.Registry``).
        unit: The strategy (``units.Strategy``).
        folder: The folder of the records.

    Returns:
        A function of a run's times, returns and bills. It gives each member's returns on
        those times (:func:`aligned`), and the variance of the Sharpe ratios of those rows
        and of the run, over the bills. None when the family has no other member.

    Raises:
        ValueError: A member has no record, a record of an older spec, or no return series.
            A record of an older protocol only is current for its returns
            (:func:`returns_current`).
    """
    others = members(registry.strategies, unit)
    if not others:
        return None
    series = []
    for other in others:
        kept = load(other, folder)
        if kept is None or not returns_current(kept, registry, other) or not kept.series:
            raise ValueError(f"{unit.id}: {other.id} is in its family and has no current "
                             f"backtest: run `uv run python scripts/backtest.py {other.id}` "
                             "first")  # fmt: skip
        series.append([(t, r) for t, r, _ in kept.series])

    def family_on(
        times: Sequence[str], returns: Sequence[float], bills: Sequence[float] = ()
    ) -> tuple[list[list[float]], float]:
        """The members' returns on a run's times, and the variance of the trials' ratios.

        Args:
            times: The run's period ends.
            returns: The run's returns.
            bills: The run's bill return each period, or empty for none.

        Returns:
            One row for each member, in id order, and the variance. The ratios are taken on
            the run's periods, so a daily and a monthly member are on one scale. They are
            over the excess over the run's bills, as the verdict's DSR is (#1562). A
            member's ratio uses only the periods that its record spans (:func:`spanned`,
            #1891).
        """
        rows = [aligned(times, s) for s in series]
        spans = [*(spanned(times, s) for s in series), slice(None)]
        excess = [over_bills(row, bills) for row in [*rows, list(returns)]]
        # The rows and the spans are made from one list, so a mutant of strict is equivalent.
        pairs = zip(excess, spans, strict=True)  # pragma: no mutate
        ratios = [r for r in (sharpe_ratio(e[s]) for e, s in pairs) if r is not None]
        return rows, statistics.variance(ratios) if len(ratios) > 1 else 0.0

    return family_on


def portfolio_fingerprint(registry: Any, portfolio: Any, code: Path = STRATEGIES) -> str:
    """The SHA-256 of what decides a portfolio's backtest result (#614).

    Args:
        registry: Loaded registry holding the portfolio's strategies.
        portfolio: The portfolio (``units.Portfolio``).
        code: Folder of coded strategy modules.

    Returns:
        SHA-256 hex of holdings, weights, weighting, window, cap, buffer, regime, pool and members.
    """
    what: dict[str, Any] = {
        "holdings": [{"strategy": h.strategy, "weight": h.weight,
                      "fingerprint": fingerprint(registry.strategies[h.strategy], code)}
                     for h in portfolio.holdings],
        "weighting": portfolio.weighting,
        "window": portfolio.window,
        # A field goes in only when it is set, so the other portfolios keep their fingerprints.
        **({"cap": portfolio.cap} if portfolio.cap is not None else {}),
        **({"buffer": b} if (b := getattr(portfolio, "buffer", None)) is not None else {}),
        **({"regime": {**r.hashed(), "signal": fingerprint(r.signal, code)}}
           if (r := getattr(portfolio, "regime", None)) is not None else {}),
        **({"pool": p.hashed()} if (p := getattr(portfolio, "pool", None)) is not None else {}),
    }  # fmt: skip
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

    The keys of :data:`LINES` are each on one line before the series (#1348, #2757, #3483).
    Each member's returns in a portfolio's record are on one line too (#1351).
    Each other float is rounded to ``labels.SIGNIFICANT`` digits (#3211).

    Args:
        record: The record.

    Returns:
        The JSON text, ending in a new line.
    """
    kept = {k: v for k, v in record.items() if k not in (SERIES, *LINES, MEMBERS)}
    head = json.dumps(labels.rounded(kept), indent=2)  # no machine's last digits (#3211)
    for key in LINES:  # each on one line (#1348, #2757, #3483)
        if key in record:
            head = f'{head[:-2]},\n  "{key}": {json.dumps(record[key])}\n}}'
    if MEMBERS in record:  # each member's returns on one line, as the bills (#1351)
        lines = ",\n    ".join(
            f"{json.dumps(k)}: {json.dumps(v)}" for k, v in record[MEMBERS].items()
        )
        head = f'{head[:-2]},\n  "{MEMBERS}": {{\n    {lines}\n  }}\n}}'
    if SERIES not in record:
        return head + "\n"
    rows = ",\n    ".join(json.dumps(row) for row in record[SERIES])
    return f'{head[:-2]},\n  "{SERIES}": [\n    {rows}\n  ]\n}}\n'


def with_split(record: Mapping[str, Any], unit: Any) -> dict[str, Any]:
    """A record with the split at its strategy's source's date, from its own series (#1342).

    The split reads only the record's series and the strategy's ``source``, so a record gets
    it with no new run. The harness's check of the same name is replaced, so a full run and
    this give the same record. A strategy with no source gets neither the split nor the check.

    Args:
        record: The record, as ``backtests/<strategy>.json`` holds it, with its series.
        unit: The strategy (``units.Strategy``).

    Returns:
        The new record. The series stays last, as :func:`dumps` writes it.
    """
    checks = [c for c in record["checks"] if c["name"] != NAME]
    kept = {k: v for k, v in record.items() if k not in (SECTION, SERIES)}
    if unit.source is not None:
        found = split(unit.source, record[SERIES])
        c = check(found)
        checks.append({"name": c.name, "passed": c.passed, "reason": c.reason})
        kept[SECTION] = found
    return kept | {"checks": checks, SERIES: record[SERIES]}
