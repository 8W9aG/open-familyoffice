"""Run the experiments of the paper on ``football-price-beats-reference-equal`` (#3173).

Each sleeve's run is the harness's own betting replay (``betting.replay``) on the twelve
divisions' matches. The study wraps each rule's ``step`` to keep each bet, and judges the
portfolio with ``betting_portfolios.evaluate``, as ``scripts/backtest_portfolios.py --betting``
does. That run must match the recorded backtest
(``backtests/portfolios/football-price-beats-reference-equal.json``) on each day. The results go
to ``papers/football-price-beats-reference-equal/results.jsonl``:

    uv run python scripts/price_beats_reference_study.py [--store PATH]

The store holds ``matches/<division>.jsonl`` and DTB3. By default it is the scratch store of the
protocol 12 rerun (#3123). Every number is a description of the recorded portfolio: no run here
is a new trial.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import price_beats_reference_measures as pm  # noqa: E402
import taker_flow_fade_nulls as tn  # noqa: E402
from cpi_nowcast_value_measures import sharpe_se  # noqa: E402
from flb_portugal_measures import monthly  # noqa: E402
from payrolls_two_year_measures import family_line  # noqa: E402
from taker_flow_fade_study import factor_line  # noqa: E402

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.betting import betting_portfolios as bp  # noqa: E402
from open_familyoffice.data.markets import football  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "football-price-beats-reference-equal"
RECORD = ROOT / "backtests" / "portfolios" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
STORE = Path.home() / ".cache" / "open-familyoffice" / "scratch-3123"
PINNACLE = "football-favourites-pinnacle-value-all-divisions"
CONSENSUS = "football-odds-dispersion-all-divisions"
# The other weightings of the portfolio's family, and the families of its two members.
PORTFOLIOS = (
    "football-three-rules-hrp",
    "football-three-rules-equal",
    "football-three-rules-invvol",
)
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SPLIT = date(2015, 12, 31)  # Kaunitz, Zhong and Kreiner's sample end, as the record splits it
ODDS_EDGES = (1.5, 2.0, 3.0, 5.0)  # the bands of the price taken
PROMISE_EDGES = (0.02, 0.05, 0.10, 0.20)  # the bands of the promised edge
CLV_EDGES = (-0.05, 0.0, 0.05, 0.10)  # the bands of closing line value
DRAWS = 1000  # the random orders of the daily returns
SEED = 3173
RECENT = ("2122", "2223", "2324")  # the last full seasons before Pinnacle's prices went stale


def keeper(sleeve: str, step: Callable[..., Any], by_key: dict[Any, betting.Match],
           bets: list[pm.Placed]) -> Callable[..., Any]:  # fmt: skip
    """Wrap a rule's ``step`` so that it keeps each bet as a :class:`Placed`.

    Args:
        sleeve: The rule's id.
        step: Its ``step``.
        by_key: The completed matches, by key.
        bets: The list that the bets go to, in the replay's order.

    Returns:
        The wrapped ``step``.
    """

    def kept(history: Any, upcoming: Any, p: Any, state: Any = None) -> Any:
        """Call the step, and keep each bet that it places.

        Args:
            history: The matches before the date.
            upcoming: The date's blind fixtures.
            p: The parameters.
            state: The step's state from the last call.

        Returns:
            The step's ``(forecasts, state)``.
        """
        forecasts, state = step(history, upcoming, p, state)
        for fc in forecasts:
            m = by_key[fc.match_key]
            closing = betting._closing_probs(m)
            average = m.three_way("Avg", football.PRE)
            bets.extend(pm.Placed(sleeve, m.played, m.season, m.division, b.outcome, b.odds,
                                  b.bookmaker, m.outcome == b.outcome, fc.probs[b.outcome],
                                  closing[b.outcome] if closing else None,
                                  average[b.outcome] if average else None)
                        for b in fc.bets)  # fmt: skip
        return forecasts, state

    return kept


def run(
    store: Path, recorded: dict[str, Any]
) -> tuple[Any, dict[str, Any], list[pm.Placed]]:  # pragma: no cover
    """Replay both sleeves, judge the portfolio, and check both against the record.

    Args:
        store: The store's root.
        recorded: The recorded backtest.

    Returns:
        (the evaluation, each sleeve's replay, every bet).

    Raises:
        SystemExit: The run differs from the record, or the kept bets from a replay's.
    """
    from open_familyoffice.costs import cash
    from open_familyoffice.store.store import Store

    registry = units.load()
    portfolio = registry.portfolios[UNIT]
    at = datetime.fromisoformat(recorded["run"])
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    divisions = sorted({registry.tickers[t].sources[0].symbol for s in held for t in s.tickers})
    matches = betting.load_matches(store, divisions, at)
    bills = Store(store).records(cash.RISK_FREE)
    by_key = {m.key: m for m in matches}
    bets: list[pm.Placed] = []
    steps = {s.id: keeper(s.id, betting.step_for(s), by_key, bets) for s in held}
    replays = bp.replays(registry, portfolio, matches, steps, bills)
    for sid, rep in replays.items():
        mine = [b for b in bets if b.sleeve == sid]
        pairs = zip(mine, rep.unit_pnls, strict=False)
        if len(mine) != rep.bets or any(abs(b.pnl - u) > 1e-9 for b, u in pairs):
            raise SystemExit(f"the kept bets of {sid} differ from its replay's")
    ev = bp.evaluate(portfolio, replays, bp.finest([s.horizon for s in held]), at,
                     bill_records=bills)  # fmt: skip
    worst = max(abs(a[1] - b[1]) for a, b in zip(ev.series, recorded["series"], strict=True))
    if worst > TOLERANCE or len(bets) != recorded["metrics"]["bets"]:
        raise SystemExit(f"the run differs from the record by {worst}")
    return ev, replays, bets


def exposure(ev: Any, replays: dict[str, Any]) -> float:  # pragma: no cover
    """The portfolio's mean gross exposure over its calendar, as the verdict reads it.

    Args:
        ev: The evaluation.
        replays: Each sleeve's replay.

    Returns:
        The mean of the share of the bankroll staked on each date, idle dates included.
    """
    registry = units.load()
    times = [t for t, _, _ in ev.series]
    bills = [b for _, _, b in ev.series]
    members = {sid: bp.aligned(rep, times, bills) for sid, rep in replays.items()}
    _, exposures, _ = bp.combine(registry.portfolios[UNIT], times, "daily", members)
    return statistics.fmean(exposures)


def groups(bets: Sequence[pm.Placed]) -> list[dict[str, Any]]:  # pragma: no cover
    """The groups of each sleeve's bets: in all, by time, side, division, bookmaker and season.

    Args:
        bets: Every bet.

    Returns:
        The lines, each with ``sleeve``: a sleeve's id, or "both".
    """
    lines = []
    for sleeve in (PINNACLE, CONSENSUS, "both"):
        mine = [b for b in bets if sleeve in (b.sleeve, "both")]
        cuts: list[tuple[str, Callable[[pm.Placed], bool]]] = [
            ("all", lambda _b: True),
            ("to 2015", lambda b: b.played <= SPLIT), ("after 2015", lambda b: b.played > SPLIT),
            ("home", lambda b: b.outcome == 0), ("draw", lambda b: b.outcome == 1),
            ("away", lambda b: b.outcome == 2),
            ("without Interwetten", lambda b: b.book != "IW"),
        ]  # fmt: skip
        lines += [{**pm.group(n, [b for b in mine if keep(b)]), "sleeve": sleeve}
                  for n, keep in cuts]  # fmt: skip
        for kind, key in (("division", lambda b: b.division), ("season", lambda b: b.season),
                          ("book", lambda b: b.book)):  # fmt: skip
            found = Counter(key(b) for b in mine)
            lines += [{**pm.group(v, [b for b in mine if key(b) == v], kind), "sleeve": sleeve}
                      for v in sorted(found)]  # fmt: skip
        for kind, value, edges in (("odds band", lambda b: b.odds, ODDS_EDGES),
                                   ("promise band", lambda b: b.promised, PROMISE_EDGES),
                                   ("clv band", lambda b: b.clv, CLV_EDGES)):  # fmt: skip
            lines += [{**x, "sleeve": sleeve, "edges": list(edges)}
                      for x in pm.banded(mine, value, edges, kind)]  # fmt: skip
        closed = [b for b in mine if b.clv is not None]
        lines.append({"experiment": "slopes", "sleeve": sleeve,
                      "promise": pm.slope([b.promised for b in mine], [b.pnl for b in mine]),
                      "clv": pm.slope([b.clv or 0.0 for b in closed], [b.pnl for b in closed]),
                      "closed": len(closed)})  # fmt: skip
    return lines


def bankroll_lines(ev: Any, recorded: dict[str, Any]) -> list[dict[str, Any]]:  # pragma: no cover
    """The portfolio's and the sleeves' bankrolls: curves, years, drawdowns and correlation.

    Args:
        ev: The evaluation.
        recorded: The recorded backtest.

    Returns:
        The lines.
    """
    times = [t for t, _, _ in ev.series]
    returns = [r for _, r, _ in ev.series]
    bills = [b for _, _, b in ev.series]
    members = {sid: list(r) for sid, r in ev.members.items()}
    years = (datetime.fromisoformat(times[-1]) - datetime.fromisoformat(times[0])).days / 365.25
    lines = [{"experiment": "curve", "run": name, "rows": monthly(times, series, bills)}
             for name, series in (("portfolio", returns), *members.items())]  # fmt: skip
    lines += [{"experiment": "drawdown", "run": name, **pm.episode(times, series)}
              for name, series in (("portfolio", returns), *members.items())]  # fmt: skip
    lines.append({"experiment": "years", "rows": pm.yearly(times, returns, bills)})
    excess = {sid: [r - b for r, b in zip(s, bills, strict=True)] for sid, s in members.items()}
    lines.append({"experiment": "correlation", "pearson":
                  statistics.correlation(excess[PINNACLE], excess[CONSENSUS])})  # fmt: skip
    sharpe = recorded["strategy, net"]["sharpe"]
    lines.append(
        {
            "experiment": "sharpe",
            "sharpe": sharpe,
            "periods": len(returns),
            "years": years,
            "se": sharpe_se(sharpe, len(returns), len(returns) / years),
        }
    )
    lines.append(pm.shuffled(returns, DRAWS, SEED))
    net = recorded["strategy, net"]
    lines.append(pm.expected_drawdown(net["a year"], net["volatility"], years))
    return lines


def family() -> list[dict[str, Any]]:  # pragma: no cover (the registry)
    """The DSR of the portfolio over its family's weightings, and over the members' trials too.

    Returns:
        Two :func:`payrolls_two_year_measures.family_line` lines.
    """
    registry = units.load()

    def load(uid: str, folder: Path) -> dict[str, Any]:
        """A recorded backtest.

        Args:
            uid: The unit's id.
            folder: The folder of its record.

        Returns:
            The record.
        """
        return json.loads((folder / f"{uid}.json").read_text())

    # The portfolio's family is its three earlier weightings. The wider count adds each trial
    # of the families that its two members come from, which the record does not count (#1554).
    folder = ROOT / "backtests" / "portfolios"
    own = {u: load(u, folder) for u in (UNIT, *PORTFOLIOS)}
    fams = {registry.strategies[s].family for s in (PINNACLE, CONSENSUS)}
    trials = sorted(s.id for s in registry.strategies.values() if s.family in fams or s.id in fams)
    wider = {**own, **{u: load(u, ROOT / "backtests") for u in trials}}
    return [
        {**family_line(UNIT, own), "scope": "portfolio family"},
        {**family_line(UNIT, wider), "scope": "with the members' families"},
    ]


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=STORE, help="the store with the matches")
    args = parser.parse_args()
    recorded = json.loads(RECORD.read_text())
    ev, replays, bets = run(args.store, recorded)
    years = (datetime.fromisoformat(recorded["end"])
             - datetime.fromisoformat(recorded["start"])).days / 365.25  # fmt: skip
    recent = [b for b in bets if b.season in RECENT]
    clvs = [b.clv for b in bets if b.clv is not None]
    sharpe = recorded["strategy, net"]["sharpe"]
    lines: list[dict[str, Any]] = [
        {"experiment": "check", "periods": len(ev.series), "bets": len(bets),
         "sleeve_bets": {sid: rep.bets for sid, rep in replays.items()},
         "run": recorded["run"], "first": {sid: rep.times[0][:10] for sid, rep in replays.items()},
         "first_bet": {sid: min(b.played for b in bets if b.sleeve == sid).isoformat()
                       for sid in replays},
         "last_bet": {sid: max(b.played for b in bets if b.sleeve == sid).isoformat()
                      for sid in replays}},
        {"experiment": "record", "verdict": recorded["verdict"], "checks": recorded["checks"],
         "net": recorded["strategy, net"], "bills": recorded["buy and hold"],
         "metrics": recorded["metrics"], "weights": recorded["weights"],
         "contributions": recorded["contributions"], "start": recorded["start"],
         "end": recorded["end"], "periods": recorded["periods"],
         "exposure": exposure(ev, replays)},
        {"experiment": "member records", "rows": {
            sid: {k: json.loads((ROOT / "backtests" / f"{sid}.json").read_text())[k]
                  for k in ("verdict", "strategy, net", "metrics", "family")}
            for sid in (PINNACLE, CONSENSUS)}},
        pm.match_days(bets), *groups(bets), *bankroll_lines(ev, recorded), *family(),
        {**tn.paper_trade([b.pnl for b in bets], len(bets) / years, sharpe), "unit": "bet"},
        {**tn.paper_trade([b.pnl for b in bets], len(recent) / len(RECENT), sharpe),
         "unit": "bet at the recent rate", "seasons": list(RECENT)},
        {**tn.paper_trade(clvs, len(recent) / len(RECENT), sharpe), "unit": "closing line value",
         "seasons": list(RECENT)},
        factor_line(recorded, datetime.now(UTC))[1],
    ]  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True, default=str) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":  # pragma: no cover
    main()
