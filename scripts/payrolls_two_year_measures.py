"""The measures of the paper on ``kalshi-payrolls-two-year-yield`` (#3171).

``scripts/payrolls_two_year_study.py`` runs the contract replays. It gives their positions to
these functions. Each function here reads only its arguments, so the tests can check it
without the local store.

The rule buys one side of a Kalshi payrolls market after the 2-year Treasury yield moves 0.10
points in 28 days. All the markets of one report settle on one print of the BLS's first
estimate. So the positions of one release are not independent. These functions report each
measure by position and by release. They reuse the measures of the paper on
``kalshi-gdp-stock-quarter``, whose positions group by quarter in the same way.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, fields
from datetime import datetime
from typing import Any

import gdp_stock_quarter_measures as gm

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.evaluation.stats.independence import dsr_trials
from open_familyoffice.evaluation.stats.metrics import dsr, psr, sharpe
from open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield import LOOKBACK, SIGNAL
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import change

SIZES = ((0.10, 0.20), (0.20, 0.40), (0.40, 10.0))  # the bands of the yield's move, in points


@dataclass
class Noter:
    """The rule's ``step``, wrapped to keep the yield's change that each order read.

    Attributes:
        step: The rule's ``step``.
        notes: The 2-year yield's change over the look-back, by (market, side, decision).
    """

    step: Callable[..., Any]
    notes: dict[tuple[str, str, datetime], float] = field(default_factory=dict)

    def __call__(self, at: datetime, open_: Sequence[Contract], params: Mapping[str, Any],
                 state: Any = None) -> tuple[list[Order], Any]:  # fmt: skip
        """Run the rule, and note the change that each order read.

        Args:
            at: The time of the decision.
            open_: The open contracts.
            params: The rule's parameters, with the yield's bars as known at ``at``.
            state: The rule's state.

        Returns:
            The rule's ``(orders, state)``, unchanged.
        """
        orders, state = self.step(at, open_, params, state)
        moved = change(params.get(SIGNALS, {}).get(SIGNAL),
                       float(params.get("lookback", LOOKBACK)))  # fmt: skip
        if moved is not None:
            for o in orders:
                self.notes[(o.market, o.side, at)] = moved
        return orders, state


@dataclass(frozen=True)
class Position(gm.Position):
    """One position of a replay, with the yield's change that its order read.

    The attributes are those of :class:`gdp_stock_quarter_measures.Position`. Here ``move`` is
    the 2-year yield's change over the look-back, in percentage points.
    """

    @property
    def quarter(self) -> str:
        """The day that the market closes, which names its release.

        The measures of the GDP paper group by this key, so here they group by release.
        """
        return self.closes.date().isoformat()

    @property
    def release(self) -> str:
        """The day that the market closes, at the release of its report."""
        return self.quarter


def as_releases(positions: Sequence[gm.Position]) -> list[Position]:
    """The replay's positions, keyed by release in place of by quarter.

    Args:
        positions: The positions that :class:`gdp_stock_quarter_measures.Recorder` kept.

    Returns:
        The same positions, as :class:`Position`.
    """
    return [Position(**{f.name: getattr(p, f.name) for f in fields(p)}) for p in positions]


def groups(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """The groups of the settled positions that the paper's tables report.

    Args:
        positions: The positions.

    Returns:
        One line a group: all, each side, each band of the yield's move, each year, and all
        but the releases that made the most.
    """
    releases = gm.by_quarter(positions)
    s = [p for r in releases.values() for p in r]
    out = [
        gm.described("all", s),
        gm.described("bought yes", [p for p in s if p.side == YES]),
        gm.described("bought no", [p for p in s if p.side != YES]),
    ]
    for low, high in SIZES:
        out.append(gm.described(f"move {low:.2f} to {high:.2f}",
                                [p for p in s if p.move is not None
                                 and low <= abs(p.move) < high]))  # fmt: skip
    for year in sorted({p.release[:4] for p in s}):
        out.append(gm.described(f"year {year}", [p for p in s if p.release[:4] == year]))
    best = sorted(releases, key=lambda r: sum(p.profit or 0.0 for p in releases[r]),
                  reverse=True)  # fmt: skip
    for n in gm.BEST:
        out.append(gm.described(f"without the {n} best releases",
                                [p for r in best[n:] for p in releases[r]]))  # fmt: skip
    for line in out:
        if "quarters" in line:
            line["releases"] = line.pop("quarters")
    return out


def release_rows(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """One row for each release with a settled position, for Table 2 and Figure 3.

    Args:
        positions: The positions.

    Returns:
        The rows of :func:`gdp_stock_quarter_measures.quarter_rows`, keyed by ``release``.
    """
    rows = gm.quarter_rows(positions)
    for r in rows:
        r["release"] = r.pop("quarter")
    return rows


def releases_line(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The releases as the unit of evidence: the mean profit, its error and a sign test.

    Args:
        rows: The rows of :func:`release_rows`.

    Returns:
        The line of :func:`gdp_stock_quarter_measures.quarters_line`, named ``releases``.
    """
    return {**gm.quarters_line(rows), "experiment": "releases"}


def position_rows(positions: Sequence[Position]) -> list[dict[str, Any]]:
    """Each position as a row of the results.

    Args:
        positions: The positions.

    Returns:
        The rows, in the order of their decisions.
    """
    return [{
        "decided": p.decided.isoformat(), "market": p.market, "release": p.release,
        "side": p.side, "move": p.move, "last": p.last, "price": p.price,
        "unit_cost": p.unit_cost, "payout": p.payout, "ret": p.ret, "profit": p.profit,
        "cost": p.cost,
    } for p in sorted(positions, key=lambda p: (p.decided, p.market))]  # fmt: skip


def excess(record: Mapping[str, Any]) -> dict[str, float]:
    """A recorded run's excess over the bills each period, by the period's time.

    Args:
        record: A recorded backtest, with its ``series`` of (time, return, benchmark) and its
            ``bills``.

    Returns:
        The excess by time.
    """
    return {t: r - b for (t, r, *_), b in zip(record["series"], record["bills"], strict=True)}


def family_line(selected: str, records: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """The DSR of the selected rule if every rule on the same markets counts as a trial.

    Each rule's excess over the bills is read over the periods that all the rules share.

    Args:
        selected: The id of the rule that the paper reports.
        records: The recorded backtest of each rule, by id, with the selected one.

    Returns:
        The line: each rule's verdict and Sharpe ratio over the bills a period, the trials,
        the variance of their Sharpe ratios, the shared periods, and the selected rule's PSR
        against 0 and DSR over all the trials. It also gives the independent trials that the
        rules' correlation implies (``independence.dsr_trials``) and the DSR over them.
    """
    rows = {u: excess(r) for u, r in records.items()}
    shared = sorted(set.intersection(*(set(x) for x in rows.values())))
    series = {u: [x[t] for t in shared] for u, x in rows.items()}
    sharpes = {u: sharpe(v).value for u, v in series.items()}
    variance = statistics.variance(sharpes.values())
    independent = dsr_trials(list(series.values()))
    return {"experiment": "family", "selected": selected, "trials": len(records),
            "periods": len(shared), "variance": variance,
            "units": [{"unit": u, "verdict": records[u]["verdict"], "sharpe": sharpes[u]}
                      for u in sorted(records)],
            "psr": psr(series[selected]),
            "dsr": dsr(series[selected], len(records), variance), "independent": independent,
            "dsr_independent": dsr(series[selected], independent, variance)
            if independent > 1 else psr(series[selected])}  # fmt: skip
