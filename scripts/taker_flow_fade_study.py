"""Run the experiments of the paper on ``polymarket-btc-monthly-taker-flow-fade`` (#1982).

Each run is the harness's own contract replay (``event_replay.replay``) on the series that
``scripts/backtest.py`` read. The study wraps the replay's ``fill``, so that each position
comes from the replay itself (``taker_flow_fade_measures.Recorder``). The first run must
match the recorded backtest (``backtests/polymarket-btc-monthly-taker-flow-fade.json``) on
each day. The results go to ``papers/polymarket-btc-monthly-taker-flow-fade/results.jsonl``:

    uv run python scripts/taker_flow_fade_study.py

The series is in the store of ``scripts/pull_series.py``, or in the local backtest store. The
bills, the factors and Bitcoin's hourly bars are in the shared local cache. The questions of
the markets that the rule ordered come from Polymarket's Gamma API. A local cache keeps them
after the first read.
"""

from __future__ import annotations

import json
import statistics
import sys
import urllib.parse
import urllib.request
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import taker_flow_fade_measures as tm  # noqa: E402
import taker_flow_fade_nulls as tn  # noqa: E402
from factor_records import refit  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import event_replay as er  # noqa: E402
from open_familyoffice.betting.event_contracts import Contract  # noqa: E402
from open_familyoffice.costs.cash import RISK_FREE  # noqa: E402
from open_familyoffice.evaluation import factors  # noqa: E402
from open_familyoffice.evaluation.betas import MARKET  # noqa: E402
from open_familyoffice.evaluation.harness import CAPITAL  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "polymarket-btc-monthly-taker-flow-fade"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice"
STAGING = CACHE / "volume-staging" / "prediction-markets"  # the store of pull_series.py
SHARED = CACHE / "backtests" / "shared"  # the bills, the factors and Bitcoin's bars
QUESTIONS = CACHE / "paper-1982" / "questions.json"  # Gamma's question of each market ordered
GAMMA = "https://gamma-api.polymarket.com/markets"
BTC = Source("coinbase-exchange", "BTC-USD")  # Bitcoin's hourly bars, for the move
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SCALES = (10, 100, 1000)  # the multiples of the capital in the capacity runs
EDGES = (0.5, 0.6, 0.7, 0.8, 0.9)  # the imbalance edges of the sensitivity grid
LOOKBACKS = (3, 7, 14)  # its lookbacks, in days


@dataclass(frozen=True)
class Lab:  # pragma: no cover (local store)
    """The unit, its contracts and its bills, to replay variants on.

    Attributes:
        unit: The registered unit.
        contracts: Its contracts, as the backtest read them.
        bills: The bill rate's stored lines.
        at: The time of the recorded run.
    """

    unit: units.Strategy
    contracts: list[Contract]
    bills: list[dict[str, Any]]
    at: datetime

    def run(self, params: Mapping[str, Any] | None = None, *, capital: float = CAPITAL,
            fee: Any = None, mirror: bool = False) -> tuple[Any, list[tm.Position]]:  # fmt: skip
        """Replay the rule, and keep its positions.

        Args:
            params: The parameters, or None for the unit's own.
            capital: The starting bankroll.
            fee: The fee on each fill, or None for the venue's.
            mirror: True to buy the takers' side.

        Returns:
            (the replay, its positions).
        """
        params = dict(self.unit.parameters if params is None else params)
        rec = tm.Recorder(er.fill, params)
        step = er.step_for(self.unit)
        with mock.patch.object(er, "fill", rec):
            rep = er.replay(self.contracts, tm.follow(step) if mirror else step, params, self.at,
                            self.bills, capital, fee=fee)  # fmt: skip
        return rep, rec.found


def lab(recorded: Mapping[str, Any]) -> Lab:  # pragma: no cover (local store)
    """The unit and its contracts, from the first store that holds its series.

    Args:
        recorded: The recorded backtest.

    Returns:
        The :class:`Lab`.

    Raises:
        SystemExit: No store holds the series.
    """
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Store

    registry = units.load()
    unit = registry.strategies[UNIT]
    at = datetime.fromisoformat(recorded["run"])
    sources = er.series_of(registry, unit)
    found = next((Store(c) for c in (CACHE / "backtests" / UNIT, STAGING)
                  if all(Store(c).bars(s) for s in sources)), None)  # fmt: skip
    if found is None:
        raise SystemExit(f"no store holds {sources}: run scripts/pull_series.py first")
    contracts = er.load(found, sources, at, er.venues_of(registry, [unit]))
    return Lab(unit, contracts, Store(SHARED).records(RISK_FREE, DAILY), at)


def questions(markets: Sequence[str]) -> dict[str, str]:  # pragma: no cover (network)
    """Gamma's question of each market, from the local cache or from Gamma.

    Args:
        markets: The condition ids.

    Returns:
        Each market's question.
    """
    kept = json.loads(QUESTIONS.read_text()) if QUESTIONS.exists() else {}
    for market in (m for m in markets if m not in kept):
        quoted = urllib.parse.quote(market)
        url = f"{GAMMA}?condition_ids={quoted}&closed=true"
        req = urllib.request.Request(url, headers={"User-Agent": "research-script"})  # noqa: S310
        with urllib.request.urlopen(req, timeout=30) as r:  # noqa: S310 (a fixed host)
            got = json.load(r)
        if not got:
            url = req.full_url.replace("&closed=true", "")
            with urllib.request.urlopen(url, timeout=30) as r:  # noqa: S310 (a fixed host)
                got = json.load(r)
        kept[market] = got[0]["question"] if got else ""
    QUESTIONS.parent.mkdir(parents=True, exist_ok=True)
    QUESTIONS.write_text(json.dumps(kept, indent=1, sort_keys=True))
    return kept


def btc_closes() -> dict[datetime, float]:  # pragma: no cover (local store)
    """Bitcoin's hourly closes from the shared cache, by each hour's start.

    Returns:
        The closes.
    """
    from open_familyoffice.schedule import HOURLY
    from open_familyoffice.store.store import Store

    bars = Store(SHARED).bars(BTC, HOURLY)
    return {datetime.fromisoformat(b.time): float(b.values["Close"]) for b in bars}


def factor_line(
    record: Mapping[str, Any], at: datetime
) -> tuple[dict[str, Any], dict[str, Any]]:  # pragma: no cover
    """The record's factor fits, from the shared cache's factors (#1842).

    Args:
        record: The recorded backtest.
        at: When the factors are read.

    Returns:
        (the record with its fits, the line of the results).
    """
    from open_familyoffice.store.store import Store

    store = Store(SHARED)
    lines = {s: store.records(s) for s in dict.fromkeys([MARKET, *factors.SOURCES])}
    new = refit(record, lines, at)
    return new, {"experiment": "factors", "fits": new.get(factors.FACTORS, {})}


def position_lines(
    positions: Sequence[tm.Position], lookback: float
) -> list[dict[str, Any]]:  # pragma: no cover (network)
    """The positions' rows, their groups, the win test and the bootstrap.

    Args:
        positions: The recorded run's positions.
        lookback: The rule's lookback, in days.

    Returns:
        The lines.
    """
    rows = tm.position_rows(positions, questions([p.market for p in positions]), btc_closes(),
                            lookback)  # fmt: skip
    settled = [p for p in positions if p.payout is not None]
    wins = sum(p.payout == 1.0 for p in settled)
    return [
        {"experiment": "positions", "rows": rows}, *tm.groups(positions, rows),
        {"experiment": "wins", "won": wins, "count": len(settled),
         "expected": sum(p.price for p in settled),
         "p_value": tm.at_least(wins, [p.price for p in settled]),
         "p_value_cost": tm.at_least(wins, [p.unit_cost for p in settled])},
        {"experiment": "bootstrap",
         **tm.bootstrap([p.ret or 0.0 for p in settled], [p.cost for p in settled])},
    ]  # fmt: skip


def null_lines(
    lab_: Lab, settled: Sequence[tm.Position]
) -> list[dict[str, Any]]:  # pragma: no cover
    """The two nulls on the eligible market-days, and the pool's calibration.

    Args:
        lab_: The lab.
        settled: The recorded run's settled positions.

    Returns:
        The lines.
    """
    pool = tn.eligible(lab_.contracts, lab_.unit.parameters, lab_.at)
    seen, n = tn.at_decision(settled), len(settled)
    return [
        tn.summarise("random side", tn.null_draws(pool, None, n), seen),
        tn.summarise("the rule's sides", tn.null_draws(pool, [p.side for p in settled], n), seen),
        {"experiment": "pool", "market_days": len(pool), "markets": len({m for m, _, _ in pool}),
         "yes_won": statistics.fmean(y for _, _, y in pool),
         "yes_price": statistics.fmean(p for _, p, _ in pool)},
    ]  # fmt: skip


def variant_lines(
    lab_: Lab, base: tuple[Any, list[tm.Position]], step: Any
) -> list[dict[str, Any]]:  # pragma: no cover (local store)
    """The mirror, the run before fees, the capacity runs and the sensitivity grid.

    Args:
        lab_: The lab.
        base: The recorded run's replay and positions, reused for its own cell of the grid.
        step: Called after each replay, for the progress bar.

    Returns:
        The lines.
    """
    lines = []
    for name, kwargs in (("mirror", {"mirror": True}), ("before fees", {"fee": tm.no_fee})):
        lines.append(tm.run_line(name, *lab_.run(**kwargs)))
        step()
    rep, positions = base
    lines.append({"experiment": "fill_share", "scale": 1, "fill_share": tm.filled(positions)})
    for scale in SCALES:
        big, bigs = lab_.run(capital=CAPITAL * scale)
        step()
        lines.append({**tm.run_line(f"capital x{scale}", big, bigs), "scale": scale,
                      "fill_share": tm.filled(bigs)})  # fmt: skip
    params = dict(lab_.unit.parameters)
    for edge in EDGES:
        for lookback in LOOKBACKS:
            same = (edge, lookback) == (params["imbalance"], params["lookback"])
            r, ps = base if same else lab_.run({**params, "imbalance": edge, "lookback": lookback})
            step()
            lines.append({**tm.run_line(f"edge {edge} lookback {lookback}", r, ps),
                          "experiment": "grid", "edge": edge, "lookback": lookback})  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover (local store and network)
    """Run every experiment, and write the results."""
    from labinacan.progress import Progress

    from open_familyoffice.backtests import dumps

    recorded = json.loads(RECORD.read_text())
    lab_ = lab(recorded)
    progress = Progress("contract replays", 3 + len(SCALES) + len(EDGES) * len(LOOKBACKS))
    rep, positions = lab_.run()
    progress.step()
    diff = max(abs(r - s[1]) for r, s in zip(rep.returns, recorded["series"], strict=True))
    if diff > TOLERANCE:
        raise SystemExit(f"the replay differs from the record by {diff:.2e}")
    settled = [p for p in positions if p.payout is not None]
    years = (lab_.at - datetime.fromisoformat(recorded["start"])).days / tm.YEAR
    new, fits = factor_line(recorded, datetime.now(UTC))
    lines = [
        tm.record_line(recorded), {"experiment": "replication", "max_diff": diff,
                                   "days": len(rep.returns)},
        tm.run_line("rule", rep, positions),
        *position_lines(positions, lab_.unit.parameters["lookback"]),
        *null_lines(lab_, settled), *variant_lines(lab_, (rep, positions), progress.step),
        tn.paper_trade([p.ret or 0.0 for p in settled], len(settled) / years,
                       recorded["strategy, net"]["sharpe"]),
        fits, tm.curve_line(rep),
    ]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    if new.get(factors.FACTORS) != recorded.get(factors.FACTORS):
        RECORD.write_text(dumps(new))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
