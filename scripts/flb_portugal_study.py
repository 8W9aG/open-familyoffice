"""Run the experiments of the paper on ``football-flb-calibration-portugal`` (#3169).

Each run is the harness's own betting replay (``betting.replay``) on the ``P1`` matches that
``scripts/backtest.py`` read. The study wraps the rule's ``step`` to keep each bet. The first run
must match the recorded backtest (``backtests/football-flb-calibration-portugal.json``) on each
day. The results go to ``papers/football-flb-calibration-portugal/results.jsonl``:

    uv run python scripts/flb_portugal_study.py

The matches are in the local staging folder of ``football-data``, and the bills in the unit's
local backtest store. Every number is a description of the recorded rule: no run here is a new
trial of the family.
"""

from __future__ import annotations

import json
import statistics
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import flb_portugal_measures as fm  # noqa: E402
from taker_flow_fade_study import factor_line  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import betting  # noqa: E402
from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (  # noqa: E402
    best_three,
)

ROOT = Path(__file__).resolve().parents[1]
UNIT = "football-flb-calibration-portugal"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice"
MATCHES = CACHE / "volume-staging" / "football-data"  # matches/P1.jsonl
BILLS = CACHE / "backtests" / UNIT  # the unit's store, with DTB3
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SPLIT = date(2017, 12, 31)  # the source's sample end, as the record splits it
CLUBS = ("Porto", "Benfica", "Sp Lisbon", "Sp Braga")  # football-data's names of the four
PRICE_EDGES = (0.5, 0.6, 0.7, 0.8)  # the bands of 1 / best odds in the calibration
Z_SCORES = (1.645, 1.96, 2.576)  # the grid's lower edges, the rule's in the middle
MIN_MATCHES = (500, 1000, 2000)  # the grid's histories before a fit, the rule's in the middle
MANY_CLOSES = ("1920", "2021", "2122", "2223", "2324", "2425")  # closes of several bookmakers
LATE = ("1819", "1920", "2021", "2122", "2223", "2324", "2425")  # full seasons after the split


def replay(  # pragma: no cover (local store)
    matches: Sequence[betting.Match],
    step: Callable[..., Any],
    params: dict[str, Any],
    bills: list[dict[str, Any]],
) -> tuple[Any, list[fm.Placed]]:
    """Replay a step, and keep each of its bets as a :class:`flb_portugal_measures.Placed`.

    Args:
        matches: The completed matches.
        step: The rule's or a control's ``step``.
        params: Its parameters.
        bills: The bill rate's lines.

    Returns:
        (the replay, its bets in the replay's order).
    """
    by_key = {m.key: m for m in matches}
    bets: list[fm.Placed] = []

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
            match = by_key[fc.match_key]
            bets.extend(fm.placed(match, b, betting._closing_probs(match)) for b in fc.bets)
        return forecasts, state

    rep = betting.replay(matches, kept, params, bills, unit_stake=float(params["unit_stake"]))
    # The kept bets must be the replay's own, in its order, or the paper's groups would describe
    # bets that the harness never settled.
    pairs = zip(bets, rep.unit_pnls, strict=False)
    if len(bets) != rep.bets or any(abs(b.pnl - u) > 1e-9 for b, u in pairs):
        raise SystemExit("the kept bets differ from the replay's")
    return rep, bets


def run_line(name: str, rep: Any, bets: Sequence[fm.Placed]) -> dict[str, Any]:  # pragma: no cover
    """A results line for one replay: its bets and its bankroll.

    Args:
        name: The run's name.
        rep: The replay.
        bets: Its bets.

    Returns:
        The line.
    """
    rows = fm.monthly(rep.times, rep.returns, rep.bills)
    years = (datetime.fromisoformat(rep.times[-1]) - datetime.fromisoformat(rep.times[0])).days
    wealth, w = [], 1.0
    for r in rep.returns:
        w *= 1.0 + r
        wealth.append(w)
    before = [b for b in bets if b.played <= SPLIT]
    after = [b for b in bets if b.played > SPLIT]
    return {"experiment": "run", "run": name, **fm.summary([b.pnl for b in bets]),
            "won_share": sum(b.won for b in bets) / len(bets),
            "a_year": rows[-1][1] ** (365.25 / years) - 1.0,
            "bills_a_year": rows[-1][2] ** (365.25 / years) - 1.0,
            "drawdown": fm.drawdown(wealth), "start": rep.times[0][:10],
            "before": fm.summary([b.pnl for b in before]),
            "after": fm.summary([b.pnl for b in after])}  # fmt: skip


def groups(bets: Sequence[fm.Placed]) -> list[dict[str, Any]]:  # pragma: no cover
    """The subgroups of the rule's bets, and its seasons.

    Args:
        bets: The rule's bets.

    Returns:
        The lines.
    """
    cuts: list[tuple[str, Callable[[fm.Placed], bool]]] = [
        ("all", lambda _b: True),
        ("to 2017", lambda b: b.played <= SPLIT), ("after 2017", lambda b: b.played > SPLIT),
        ("home", lambda b: b.home), ("away", lambda b: not b.home),
        ("odds below 1.50", lambda b: b.odds < 1.5),
        ("odds 1.50 to 2.50", lambda b: 1.5 <= b.odds < 2.5),
        ("odds 2.50 or more", lambda b: b.odds >= 2.5),
        ("booksum below 1", lambda b: b.booksum < 1.0),
        ("booksum 1 to 1.02", lambda b: 1.0 <= b.booksum < 1.02),
        ("booksum 1.02 or more", lambda b: b.booksum >= 1.02),
        *((club, lambda b, c=club: b.team == c) for club in CLUBS),
        ("other clubs", lambda b: b.team not in CLUBS),
        ("without Interwetten", lambda b: b.book != "IW"),
    ]  # fmt: skip
    lines = [fm.group(name, [b for b in bets if keep(b)]) for name, keep in cuts]
    books = Counter(b.book for b in bets)
    lines += [{**fm.group(book, [b for b in bets if b.book == book], "book")}
              for book, _ in books.most_common()]  # fmt: skip
    seasons = sorted({b.season for b in bets})
    lines += [{**fm.group(s, [b for b in bets if b.season == s], "season")} for s in seasons]
    return lines


def prices(bets: Sequence[fm.Placed]) -> list[dict[str, Any]]:  # pragma: no cover
    """The same bets at the average price, at the best closing price and at Shin's closing odds.

    The best closing price is Pinnacle's alone before 2019/20, and Pinnacle's prices are
    unreliable from July 2025. So a fourth line keeps only the seasons between.

    Args:
        bets: The rule's bets.

    Returns:
        The lines, each with the bets at the best price that have the other price.
    """
    lines = []
    for name, price in (("average price", lambda b: b.average),
                        ("best closing price", lambda b: b.closing_best),
                        ("fair closing odds", lambda b: 1.0 / b.closing if b.closing else None),
                        ("best closing price, 2019/20 to 2024/25",
                         lambda b: b.closing_best if b.season in MANY_CLOSES else None)
                        ):  # fmt: skip
        same = [b for b in bets if price(b) is not None]
        lines.append({"experiment": "price", "price": name,
                      **fm.summary(fm.at_price(same, price)),
                      "best": fm.summary([b.pnl for b in same])})  # fmt: skip
    return lines


def sides(matches: Sequence[betting.Match], start: date) -> list[fm.Placed]:  # pragma: no cover
    """Every home and away side at its best price, from the rule's first bet.

    Args:
        matches: The completed matches.
        start: The rule's first bet.

    Returns:
        One :class:`flb_portugal_measures.Placed` for each side of each match with best prices.
    """
    found = []
    for m in matches:
        best = best_three(m) if m.played >= start else None
        if best is not None:
            closing = betting._closing_probs(m)
            found += [fm.placed(m, betting.Bet(i, 1.0, best[i][0], best[i][1]), closing)
                      for i in (0, 2)]  # fmt: skip
    return found


def calibrations(
    bets: Sequence[fm.Placed], every: Sequence[fm.Placed]
) -> list[dict[str, Any]]:  # pragma: no cover
    """The calibration bands of the bets and of every side.

    Args:
        bets: The rule's bets.
        every: Every side from the rule's first bet.

    Returns:
        The lines.
    """
    return [{"experiment": "calibration", "of": of, **line}
            for of, chosen in (("bets", bets), ("every side", every))
            for line in fm.calibration(chosen, PRICE_EDGES)]  # fmt: skip


def length(bets: Sequence[fm.Placed]) -> dict[str, Any]:  # pragma: no cover
    """The bets and the seasons that a paper trade needs, at the edge and at half of it.

    Args:
        bets: The rule's bets.

    Returns:
        The line.
    """
    s = fm.summary([b.pnl for b in bets])
    late = [sum(b.season == x for b in bets) for x in LATE]
    full, half = fm.bets_needed(s["roi"], s["sd"]), fm.bets_needed(s["roi"] / 2, s["sd"])
    a_season = statistics.fmean(late)
    return {"experiment": "length", "roi": s["roi"], "sd": s["sd"], "bets_full": full,
            "bets_half": half, "a_season": a_season, "seasons": list(LATE),
            "seasons_full": full / a_season, "seasons_half": half / a_season}  # fmt: skip


def variant_lines(  # pragma: no cover (local store)
    matches: Sequence[betting.Match],
    step: Callable[..., Any],
    params: dict[str, Any],
    bills: list[dict[str, Any]],
    done: Callable[[], None],
) -> list[dict[str, Any]]:
    """The two controls and the parameter grid.

    Args:
        matches: The completed matches.
        step: The rule's ``step``.
        params: Its parameters, with ``start``, the rule's first bet.
        bills: The bill rate's lines.
        done: Called after each replay, for the progress bar.

    Returns:
        Each control's run and curve, then each run of the grid.
    """
    lines = []
    for name, pick in (("favourite", fm.favourite), ("short", fm.short)):
        crep, cbets = replay(matches, fm.control_step(pick), params, bills)
        done()
        lines += [run_line(name, crep, cbets),
                  {"experiment": "curve", "run": name,
                   "rows": fm.monthly(crep.times, crep.returns, crep.bills)}]  # fmt: skip
    for z in Z_SCORES:
        for least in MIN_MATCHES:
            grep, gbets = replay(matches, step, {**params, "z_score": z, "min_matches": least},
                                 bills)  # fmt: skip
            done()
            lines.append({**run_line(f"z {z} min {least}", grep, gbets), "experiment": "grid",
                          "z_score": z, "min_matches": least})  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    from labinacan.progress import Progress

    from open_familyoffice.costs.cash import RISK_FREE
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Store

    recorded = json.loads(RECORD.read_text())
    at = datetime.fromisoformat(recorded["run"])
    unit = units.load().strategies[UNIT]
    matches = betting.load_matches(MATCHES, ["P1"], at)
    bills = Store(BILLS).records(RISK_FREE, DAILY)
    params = dict(unit.parameters)
    step = betting.step_for(unit)
    bar = Progress("betting replays", 3 + len(Z_SCORES) * len(MIN_MATCHES))
    rep, bets = replay(matches, step, params, bills)
    bar.step()
    worst = max(abs(r - s[1]) for r, s in zip(rep.returns, recorded["series"], strict=True))
    if worst > TOLERANCE or rep.bets != recorded["metrics"]["bets"]:
        raise SystemExit(f"the replay differs from the record by {worst}")
    start = bets[0].played
    lines: list[dict[str, Any]] = [
        {"experiment": "check", "periods": len(rep.returns), "largest_difference": worst,
         "bets": rep.bets, "first_bet": start.isoformat(), "matches": len(matches),
         "run": recorded["run"]},
        {"experiment": "record", "verdict": recorded["verdict"], "checks": recorded["checks"],
         "net": recorded["strategy, net"], "bills": recorded["buy and hold"],
         "metrics": recorded["metrics"], "out_of_sample": recorded["out of sample"],
         "start": recorded["start"], "end": recorded["end"], "periods": recorded["periods"]},
        run_line("rule", rep, bets),
        {"experiment": "curve", "run": "rule", "rows": fm.monthly(rep.times, rep.returns,
                                                                    rep.bills)},
    ]  # fmt: skip
    lines += variant_lines(matches, step, {**params, "start": start}, bills, bar.step)
    lines += groups(bets) + prices(bets) + calibrations(bets, sides(matches, start))
    lines.append(length(bets))
    lines.append(factor_line(recorded, datetime.now(UTC))[1])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT}")


if __name__ == "__main__":  # pragma: no cover
    main()
