"""Run the experiments of the paper on ``kalshi-payrolls-two-year-yield`` (#3171).

Each run is the harness's own contract replay (``event_replay.replay``) on the series that
``scripts/backtest.py`` read. The study wraps the rule's ``step`` and the replay's ``fill``.
So each position comes from the replay itself, with the yield's change that the rule read
(``payrolls_two_year_measures``). The first run must match the recorded backtest
(``backtests/kalshi-payrolls-two-year-yield.json``) on each day. No run here is a new trial:
each other run is a diagnostic of the recorded rule. The results go to
``papers/kalshi-payrolls-two-year-yield/results.jsonl``:

    uv run python scripts/payrolls_two_year_study.py

The Kalshi payrolls contracts are in the shared backtest store of ``scripts/backtest.py``, or
in the store of ``scripts/pull_series.py``. The yield and the bills are in the unit's local
backtest store.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gdp_stock_quarter_measures as gm  # noqa: E402
import payrolls_two_year_measures as pm  # noqa: E402
import taker_flow_fade_measures as tm  # noqa: E402
import taker_flow_fade_nulls as tn  # noqa: E402
from cpi_nowcast_value_measures import sharpe_se  # noqa: E402
from taker_flow_fade_study import factor_line  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import event_replay as er  # noqa: E402
from open_familyoffice.betting.event_contracts import Contract  # noqa: E402
from open_familyoffice.costs.cash import RISK_FREE  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "kalshi-payrolls-two-year-yield"
# The other rules on the same payrolls markets, each a trial before this one.
OTHERS = ("kalshi-payrolls-claims", "kalshi-payrolls-adp-bridge", "kalshi-payrolls-base-rate",
          "kalshi-payrolls-claims-agree", "kalshi-payrolls-small-cap-lead")  # fmt: skip
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice"
STAGING = CACHE / "volume-staging" / "prediction-markets"  # the store of pull_series.py
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SCALES = (10, 100)  # the multiples of the capital in the capacity runs
MOVES = (0.05, 0.10, 0.15, 0.20)  # the least moves of the diagnostic grid, in points
LOOKBACKS = (14, 28, 56)  # its look-backs, in days


@dataclass(frozen=True)
class Lab:  # pragma: no cover (local store)
    """The unit, its contracts, its signals and its bills.

    Attributes:
        unit: The registered unit.
        contracts: Its contracts, as the backtest read them.
        signals: The yield's bars.
        bills: The bill rate's stored lines.
        at: The time of the recorded run.
    """

    unit: units.Strategy
    contracts: list[Contract]
    signals: dict[Source, list[Any]]
    bills: list[dict[str, Any]]
    at: datetime

    def run(self, params: Mapping[str, Any] | None = None, *, capital: float = CAPITAL,
            fee: Any = None, flip: bool = False) -> tuple[Any, list[pm.Position]]:  # fmt: skip
        """Replay the rule, and keep its positions.

        Args:
            params: The parameters, or None for the unit's own.
            capital: The starting bankroll.
            fee: The fee on each fill, or None for the venue's.
            flip: True to buy the other side of each order (:func:`gm.opposite`).

        Returns:
            (the replay, its positions).
        """
        params = dict(self.unit.parameters if params is None else params)
        step = er.step_for(self.unit)
        noter = pm.Noter(gm.opposite(step) if flip else step)
        rec = gm.Recorder(er.fill, noter.notes)
        with mock.patch.object(er, "fill", rec):
            rep = er.replay(self.contracts, noter, params, self.at, self.bills, capital,
                            fee=fee, signals=self.signals)  # fmt: skip
        return rep, pm.as_releases(rec.found)


def lab(recorded: Mapping[str, Any]) -> Lab:  # pragma: no cover (local store)
    """The unit and its series, from the first store that holds its contracts.

    Args:
        recorded: The recorded backtest.

    Returns:
        The :class:`Lab`.

    Raises:
        SystemExit: No store holds the contracts.
    """
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Store

    registry = units.load()
    unit = registry.strategies[UNIT]
    at = datetime.fromisoformat(recorded["run"])
    sources = er.series_of(registry, unit)
    own = Store(CACHE / "backtests" / UNIT)
    found = next((Store(c) for c in (own.root, CACHE / "backtests", STAGING)
                  if all(Store(c).bars(s) for s in sources)), None)  # fmt: skip
    if found is None:
        raise SystemExit(f"no store holds {sources}: run scripts/backtest.py {UNIT} first")
    # As scripts/backtest_contracts.py loads them: the release times end each fill (#2852).
    contracts = er.load(found, sources, at, er.venues_of(registry, [unit]),
                        er.event_times(own, registry, [unit]))  # fmt: skip
    signals = er.signal_records(own, unit)
    return Lab(unit, contracts, signals, own.records(RISK_FREE, DAILY), at)


def family() -> dict[str, Any]:
    """The DSR of the rule if each rule on the payrolls markets counts as a trial.

    Returns:
        :func:`payrolls_two_year_measures.family_line` over the recorded runs.
    """
    records = {u: json.loads((ROOT / "backtests" / f"{u}.json").read_text())
               for u in (UNIT, *OTHERS)}  # fmt: skip
    return pm.family_line(UNIT, records)


def variant_lines(lab_: Lab, step: Callable[[], None]) -> list[dict[str, Any]]:  # pragma: no cover
    """The opposite side, the run before fees, the capacity runs and the diagnostic grid.

    Args:
        lab_: The lab.
        step: Called after each replay, for the progress bar.

    Returns:
        The lines.
    """
    rep, positions = lab_.run(flip=True)
    step()
    settled = [p for p in positions if p.payout is not None]
    rows = pm.release_rows(positions)
    lines = [tm.run_line("opposite side", rep, positions),
             {**gm.described("opposite side", settled), "experiment": "variant group"},
             {**pm.releases_line(rows), "run": "opposite side"},
             {"experiment": "release rows", "run": "opposite side", "rows": rows},
             {**tm.curve_line(rep), "run": "opposite side"}]  # fmt: skip
    lines.append(tm.run_line("before fees", *lab_.run(fee=tm.no_fee)))
    step()
    for scale in SCALES:
        big, bigs = lab_.run(capital=CAPITAL * scale)
        step()
        lines.append({**tm.run_line(f"capital x{scale}", big, bigs), "scale": scale,
                      "fill_share": tm.filled(bigs)})  # fmt: skip
    params = dict(lab_.unit.parameters)
    for move in MOVES:
        for lookback in LOOKBACKS:
            rep, positions = lab_.run({**params, "move": move, "lookback": lookback})
            step()
            lines.append({**tm.run_line(f"move {move} lookback {lookback}", rep, positions),
                          "experiment": "grid", "move": move, "lookback": lookback,
                          "releases": len(gm.by_quarter(positions))})  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    from labinacan.progress import Progress

    recorded = json.loads(RECORD.read_text())
    lab_ = lab(recorded)
    progress = Progress("contract replays", 2 + len(SCALES) + len(MOVES) * len(LOOKBACKS) + 1)
    rep, positions = lab_.run()
    progress.step()
    diff = max(abs(r - s[1]) for r, s in zip(rep.returns, recorded["series"], strict=True))
    if diff > TOLERANCE:
        raise SystemExit(f"the replay differs from the record by {diff:.2e}")
    settled = [p for p in positions if p.payout is not None]
    years = (lab_.at - datetime.fromisoformat(recorded["start"])).days / tm.YEAR
    rows = pm.release_rows(positions)
    _, fits = factor_line(recorded, datetime.now(UTC))
    lines = [
        tm.record_line(recorded),
        {"experiment": "replication", "max_diff": diff, "days": len(rep.returns)},
        {**tm.run_line("rule", rep, positions), "fill_share": tm.filled(positions),
         "sharpe_se": sharpe_se(recorded["strategy, net"]["sharpe"], len(rep.returns),
                                len(rep.returns) / years)},
        {"experiment": "positions", "rows": pm.position_rows(positions)},
        {"experiment": "release rows", "run": "rule", "rows": rows},
        {**pm.releases_line(rows), "run": "rule"},
        *pm.groups(positions), *gm.calibration(settled), gm.wins_line(settled),
        {"experiment": "bootstrap",
         **tm.bootstrap([p.ret or 0.0 for p in settled], [p.cost for p in settled])},
        *variant_lines(lab_, progress.step),
        family(),
        tn.paper_trade([p.ret or 0.0 for p in settled], len(settled) / years,
                       recorded["strategy, net"]["sharpe"]),
        {**tn.paper_trade([r["profit"] / r["paid"] for r in rows], len(rows) / years,
                          recorded["strategy, net"]["sharpe"]), "unit": "release"},
        fits, {**tm.curve_line(rep), "run": "rule"},
    ]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
