"""Run the experiments of the paper on ``kalshi-cpi-nowcast-value`` (#2845).

Each run is the harness's own contract replay (``event_replay.replay``) on the series that
``scripts/backtest.py`` read. The study wraps the rule's ``step`` and the replay's ``fill``.
So each position comes from the replay itself, with the chance that the rule read
(``cpi_nowcast_value_measures``). The first run must match the recorded backtest
(``backtests/kalshi-cpi-nowcast-value.json``) on each day. The results go to
``papers/kalshi-cpi-nowcast-value/results.jsonl``:

    uv run python scripts/cpi_nowcast_value_study.py

The Kalshi CPI contracts are in the store of ``scripts/pull_series.py``, or in the local
backtest store. The bills, the Cleveland Fed nowcast, the CPI release times (FRED release 10,
in ``macro-calendar``) and the factors are in the shared local cache.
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

import cpi_nowcast_value_measures as cm  # noqa: E402
import taker_flow_fade_measures as tm  # noqa: E402
import taker_flow_fade_nulls as tn  # noqa: E402
from taker_flow_fade_study import factor_line  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import event_replay as er  # noqa: E402
from open_familyoffice.betting.event_contracts import Contract  # noqa: E402
from open_familyoffice.costs.cash import RISK_FREE  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "kalshi-cpi-nowcast-value"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice"
STAGING = CACHE / "volume-staging" / "prediction-markets"  # the store of pull_series.py
SHARED = CACHE / "backtests" / "shared"  # the bills, the nowcast, the releases, the factors
RELEASE = Source("macro-calendar", "release.10")  # FRED's release 10: the CPI
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SCALES = (10, 100)  # the multiples of the capital in the capacity runs
ERRORS = (0.14, 0.20, 0.28)  # the nowcast errors of the sensitivity grid, in points
GAPS = (0.05, 0.10, 0.15)  # its gaps, in dollars


@dataclass(frozen=True)
class Lab:  # pragma: no cover (local store)
    """The unit, its contracts, its signals, its bills and the release times.

    Attributes:
        unit: The registered unit.
        contracts: Its contracts, as the backtest read them.
        signals: The nowcast's lines.
        bills: The bill rate's stored lines.
        releases: The CPI release times, in order.
        at: The time of the recorded run.
    """

    unit: units.Strategy
    contracts: list[Contract]
    signals: dict[Source, list[dict[str, Any]]]
    bills: list[dict[str, Any]]
    releases: list[datetime]
    at: datetime

    def run(self, params: Mapping[str, Any] | None = None, *, capital: float = CAPITAL,
            fee: Any = None, fill: Callable[..., Any] | None = None
            ) -> tuple[Any, list[cm.Position]]:  # fmt: skip
        """Replay the rule, and keep its positions.

        Args:
            params: The parameters, or None for the unit's own.
            capital: The starting bankroll.
            fee: The fee on each fill, or None for the venue's.
            fill: Wraps the replay's ``fill``, or None for the replay's own.

        Returns:
            (the replay, its positions).
        """
        params = dict(self.unit.parameters if params is None else params)
        noter = cm.Noter(er.step_for(self.unit))
        rec = cm.Recorder(er.fill if fill is None else fill(er.fill, self.releases),
                          noter.notes, self.releases)  # fmt: skip
        with mock.patch.object(er, "fill", rec):
            rep = er.replay(self.contracts, noter, params, self.at, self.bills, capital,
                            fee=fee, signals=self.signals)  # fmt: skip
        return rep, rec.found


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
    from open_familyoffice.strategies import bars_of

    registry = units.load()
    unit = registry.strategies[UNIT]
    at = datetime.fromisoformat(recorded["run"])
    sources = er.series_of(registry, unit)
    found = next((Store(c) for c in (CACHE / "backtests" / UNIT, STAGING)
                  if all(Store(c).bars(s) for s in sources)), None)  # fmt: skip
    if found is None:
        raise SystemExit(f"no store holds {sources}: run scripts/pull_series.py first")
    shared = Store(SHARED)
    contracts = er.load(found, sources, at, er.venues_of(registry, [unit]))
    signals = {s: shared.records(s, bars_of(s, unit.horizon)) for s in unit.datasets}
    releases = sorted({datetime.fromisoformat(x["time"]) for x in shared.records(RELEASE)})
    return Lab(unit, contracts, signals, shared.records(RISK_FREE, DAILY), releases, at)


def verdict_line(
    lab_: Lab, name: str, fill: Callable[..., Any]
) -> dict[str, Any]:  # pragma: no cover (local store)
    """The harness's verdict on the rule when its fills follow one of the study's fills.

    Args:
        lab_: The lab.
        name: The run's name.
        fill: Wraps the replay's ``fill``.

    Returns:
        The line: the verdict, the DSR and each check.
    """
    from open_familyoffice.backtests import recorded_family

    registry = units.load()
    with mock.patch.object(er, "fill", fill(er.fill, lab_.releases)):
        got = er.evaluate(lab_.unit, lab_.contracts, er.step_for(lab_.unit), lab_.at,
                          bill_records=lab_.bills, family=recorded_family(registry, lab_.unit),
                          signals=lab_.signals)  # fmt: skip
    return {"experiment": "verdict", "run": name, "verdict": got.verdict,
            "dsr": got.metrics["dsr"].value,
            "checks": [{"name": c.name, "passed": c.passed, "reason": c.reason}
                       for c in got.checks]}  # fmt: skip


def variant_lines(lab_: Lab, step: Callable[[], None]) -> list[dict[str, Any]]:  # pragma: no cover
    """The release runs, the run before fees, the capacity runs and the sensitivity grid.

    Args:
        lab_: The lab.
        step: Called after each replay, for the progress bar.

    Returns:
        The lines.
    """
    lines = []
    for name, fill in (("until the release", cm.until_release),
                       ("without the release hour", cm.without_hour)):  # fmt: skip
        rep, positions = lab_.run(fill=fill)
        step()
        settled = [p for p in positions if p.payout is not None]
        lines += [tm.run_line(name, rep, positions),
                  {**cm.described(name, settled), "experiment": "variant group"},
                  {**cm.described(f"{name}, without the best", sorted(
                      settled, key=lambda p: p.profit or 0.0, reverse=True)[1:]),
                   "experiment": "variant group"},
                  verdict_line(lab_, name, fill), {**tm.curve_line(rep), "run": name}]  # fmt: skip
        step()
    lines.append(tm.run_line("before fees", *lab_.run(fee=tm.no_fee)))
    step()
    for scale in SCALES:
        big, bigs = lab_.run(capital=CAPITAL * scale)
        step()
        lines.append({**tm.run_line(f"capital x{scale}", big, bigs), "scale": scale,
                      "fill_share": tm.filled(bigs)})  # fmt: skip
    params = dict(lab_.unit.parameters)
    for error in ERRORS:
        for gap in GAPS:
            rep, positions = lab_.run({**params, "error": error, "gap": gap})
            step()
            lines.append({**tm.run_line(f"error {error} gap {gap}", rep, positions),
                          "experiment": "grid", "error": error, "gap": gap})  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    from labinacan.progress import Progress

    recorded = json.loads(RECORD.read_text())
    lab_ = lab(recorded)
    progress = Progress("contract replays", 6 + len(SCALES) + len(ERRORS) * len(GAPS))
    rep, positions = lab_.run()
    progress.step()
    diff = max(abs(r - s[1]) for r, s in zip(rep.returns, recorded["series"], strict=True))
    if diff > TOLERANCE:
        raise SystemExit(f"the replay differs from the record by {diff:.2e}")
    settled = [p for p in positions if p.payout is not None]
    years = (lab_.at - datetime.fromisoformat(recorded["start"])).days / tm.YEAR
    _, fits = factor_line(recorded, datetime.now(UTC))
    lines = [
        tm.record_line(recorded),
        {"experiment": "replication", "max_diff": diff, "days": len(rep.returns)},
        {**tm.run_line("rule", rep, positions), "fill_share": tm.filled(positions),
         "sharpe_se": cm.sharpe_se(recorded["strategy, net"]["sharpe"], len(rep.returns),
                                   len(rep.returns) / years)},
        {"experiment": "positions", "rows": cm.position_rows(positions)},
        *cm.groups(positions), *cm.calibration(settled), cm.wins_line(settled),
        cm.releases_line(settled),
        {"experiment": "bootstrap",
         **tm.bootstrap([p.ret or 0.0 for p in settled], [p.cost for p in settled])},
        *variant_lines(lab_, progress.step),
        tn.paper_trade([p.ret or 0.0 for p in settled], len(settled) / years,
                       recorded["strategy, net"]["sharpe"]),
        fits, {**tm.curve_line(rep), "run": "rule"},
    ]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
