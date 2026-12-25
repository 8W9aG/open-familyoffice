"""Run the experiments of the paper on ``football-odds-dispersion-named-books`` (#3466).

Each run is the harness's own betting replay (``betting.replay``) on the twelve divisions that
``scripts/backtest.py`` read. The study wraps the rule's ``step`` to keep each bet. The first run
must match the recorded backtest (``backtests/football-odds-dispersion-named-books.json``) on
each day. The results go to ``papers/football-odds-dispersion-named-books/results.jsonl``:

    uv run python scripts/odds_named_books_study.py

The matches are in the local staging folder of ``football-data``, and the bills in the unit's
local backtest store. Every number is a description of the recorded rule or of its recorded
parent: no run here is a new trial of the family.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import flb_portugal_measures as fm  # noqa: E402
import odds_named_books_measures as nm  # noqa: E402
from taker_flow_fade_study import factor_line  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting import betting  # noqa: E402
from open_familyoffice.data.markets import football  # noqa: E402
from open_familyoffice.strategies.football.pricing.football_odds_dispersion import BEST, CONSENSUS  # noqa: E402
from open_familyoffice.strategies.football.pricing.football_odds_dispersion_named_books import (  # noqa: E402
    named_books,
)

ROOT = Path(__file__).resolve().parents[1]
UNIT = "football-odds-dispersion-named-books"
PARENT = "football-odds-dispersion-all-divisions"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
CACHE = Path.home() / ".cache" / "open-familyoffice"
MATCHES = CACHE / "volume-staging" / "football-data"  # matches/<division>.jsonl
BILLS = CACHE / "backtests" / UNIT  # the unit's store, with DTB3
TOLERANCE = 1e-6  # the recorded returns keep 7 decimals
SPLIT = date(2015, 12, 31)  # the source's sample end, as the record splits it
EARLY = ("0506", "0607")  # the two seasons in which the parent lost most
ODDS_BANDS = ((0.0, 2.5, "odds below 2.50"), (2.5, 5.0, "odds 2.50 to 5"),
              (5.0, float("inf"), "odds 5 or more"))  # fmt: skip
OUTCOMES = ("home", "draw", "away")


def replay(  # pragma: no cover (local store)
    matches: Sequence[betting.Match],
    step: Callable[..., Any],
    params: dict[str, Any],
    bills: list[dict[str, Any]],
) -> tuple[Any, list[nm.Placed]]:
    """Replay a step, and keep each of its bets as a :class:`odds_named_books_measures.Placed`.

    Args:
        matches: The completed matches.
        step: The rule's or the parent's ``step``.
        params: Its parameters.
        bills: The bill rate's lines.

    Returns:
        (the replay, its bets in the replay's order).
    """
    by_key = {m.key: m for m in matches}
    bets: list[nm.Placed] = []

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
            closing = betting._closing_probs(match)
            bets.extend(_placed(match, b, closing) for b in fc.bets)
        return forecasts, state

    rep = betting.replay(matches, kept, params, bills, unit_stake=float(params["unit_stake"]))
    # The kept bets must be the replay's own, in its order, or the paper's groups would describe
    # bets that the harness never settled.
    pairs = zip(bets, rep.unit_pnls, strict=False)
    if len(bets) != rep.bets or any(abs(b.pnl - u) > 1e-9 for b, u in pairs):
        raise SystemExit("the kept bets differ from the replay's")
    return rep, bets


def _placed(
    match: betting.Match, bet: betting.Bet, closing: tuple[float, float, float] | None
) -> nm.Placed:  # pragma: no cover
    """A bet of the rule, or of the parent, whose price is ``Max`` and names no bookmaker.

    Args:
        match: The completed match.
        bet: The bet.
        closing: Shin's closing probabilities, or None.

    Returns:
        The rule's bet as :func:`odds_named_books_measures.placed` reads it. A parent's bet keeps
        only what the paper compares: the key, the price, the outcome and the season.
    """
    if bet.bookmaker != BEST:
        return nm.placed(match, bet, closing)
    mean = match.three_way(CONSENSUS, football.PRE) or (1.0, 1.0, 1.0)
    return nm.Placed(match.played, match.season, match.division, (*match.key, bet.outcome),
                     BEST, bet.odds, match.outcome == bet.outcome, 0.0,
                     0.0, 0.0, bet.odds, mean[bet.outcome], None, None, None)  # fmt: skip


def run_line(name: str, rep: Any, bets: Sequence[nm.Placed]) -> dict[str, Any]:  # pragma: no cover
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
    return {"experiment": "run", "run": name, **fm.summary([b.pnl for b in bets]),
            "won_share": sum(b.won for b in bets) / len(bets),
            "a_year": rows[-1][1] ** (365.25 / years) - 1.0,
            "bills_a_year": rows[-1][2] ** (365.25 / years) - 1.0,
            "drawdown": fm.drawdown(wealth), "start": rep.times[0][:10],
            "early": fm.summary([b.pnl for b in bets if b.season in EARLY]),
            "later": fm.summary([b.pnl for b in bets if b.season not in EARLY])}  # fmt: skip


def groups(bets: Sequence[nm.Placed]) -> list[dict[str, Any]]:  # pragma: no cover
    """The subgroups of the rule's bets, its bookmakers, its divisions and its seasons.

    Args:
        bets: The rule's bets.

    Returns:
        The lines.
    """
    cuts: list[tuple[str, Callable[[nm.Placed], bool]]] = [
        ("all", lambda _b: True),
        ("to 2015", lambda b: b.played <= SPLIT), ("after 2015", lambda b: b.played > SPLIT),
        ("2005/06 and 2006/07", lambda b: b.season in EARLY),
        ("from 2007/08", lambda b: b.season not in EARLY),
        ("above Max", lambda b: b.above_max), ("at or under Max", lambda b: not b.above_max),
        *((f"{era}, {side}", lambda b, e=era, a=above: b.era == e and b.above_max == a)
          for era in ("Betbrain", "Oddsportal")
          for side, above in (("above Max", True), ("at or under Max", False))),
        *((label, lambda b, lo=lo, hi=hi: lo <= b.odds < hi) for lo, hi, label in ODDS_BANDS),
        *((name, lambda b, i=i: b.key[3] == i) for i, name in enumerate(OUTCOMES)),
        ("without Stan James", lambda b: b.book != "SJ"),
    ]  # fmt: skip
    lines = [nm.group(name, [b for b in bets if keep(b)]) for name, keep in cuts]
    for kind, field in (("book", "book"), ("division", "division"), ("season", "season")):
        names = sorted({getattr(b, field) for b in bets})
        if kind == "book":
            names = [n for n, _ in Counter(b.book for b in bets).most_common()]
        lines += [nm.group(n, [b for b in bets if getattr(b, field) == n], kind) for n in names]
    return lines


def prices(bets: Sequence[nm.Placed]) -> list[dict[str, Any]]:  # pragma: no cover
    """The same bets at ``Max`` where it is lower, at the average price, and at the closing.

    Args:
        bets: The rule's bets.

    Returns:
        The lines, each with the bets at the price taken that have the other price.
    """
    lines = []
    for name, price in (("capped at Max", nm.capped),
                        ("average price", lambda b: b.average),
                        ("best named closing price", lambda b: b.closing_best),
                        ("fair closing odds", lambda b: 1.0 / b.closing if b.closing else None)
                        ):  # fmt: skip
        same = [b for b in bets if price(b) is not None]
        lines.append({"experiment": "price", "price": name,
                      **fm.summary(nm.at_price(same, price)),
                      "taken": fm.summary([b.pnl for b in same])})  # fmt: skip
    return lines


def market(
    matches: Sequence[betting.Match], start: date
) -> list[dict[str, Any]]:  # pragma: no cover
    """In each era, the share of matches in which a named price is above ``Max``.

    Args:
        matches: The completed matches.
        start: The rule's first bet.

    Returns:
        One line per era: the matches with ``Avg``, ``Max`` and a named bookmaker, and the share
        of them in which some named bookmaker's price on some outcome is above ``Max``.
    """
    counts: dict[str, list[int]] = {"Betbrain": [0, 0], "Oddsportal": [0, 0]}
    for m in matches:
        best = m.three_way(BEST, football.PRE)
        if m.played < start or best is None or m.three_way(CONSENSUS, football.PRE) is None:
            continue
        quotes = [q for b in named_books(m) if (q := m.three_way(b, football.PRE))]
        if not quotes:
            continue
        era = "Oddsportal" if m.season >= nm.ODDSPORTAL_FROM else "Betbrain"
        counts[era][0] += 1
        counts[era][1] += any(q[i] > best[i] for q in quotes for i in range(3))
    return [{"experiment": "market", "era": era, "matches": n, "above": k, "share": k / n}
            for era, (n, k) in counts.items()]  # fmt: skip


def length(bets: Sequence[nm.Placed]) -> dict[str, Any]:  # pragma: no cover
    """The bets and the seasons that a paper trade needs, at three sizes of the edge.

    Args:
        bets: The rule's bets.

    Returns:
        The line: the edge of all bets, of the bets at or under ``Max`` and half of all, the
        bets that each needs, and the bets a season in the Oddsportal era.
    """
    s = fm.summary([b.pnl for b in bets])
    under = fm.summary([b.pnl for b in bets if not b.above_max])
    late = sorted({b.season for b in bets if b.era == "Oddsportal"})
    a_season = sum(b.era == "Oddsportal" for b in bets) / len(late)
    edges = {"full": s["roi"], "under": under["roi"], "half": s["roi"] / 2}
    needed = {k: fm.bets_needed(e, s["sd"]) for k, e in edges.items()}
    clv = fm.summary([c for b in bets if (c := b.clv) is not None])
    needed |= {"clv": fm.bets_needed(clv["roi"], clv["sd"]),
               "clv_half": fm.bets_needed(clv["roi"] / 2, clv["sd"])}  # fmt: skip
    return {"experiment": "length", "sd": s["sd"], "edges": edges, "bets": needed,
            "a_season": a_season, "seasons": late,
            "years": {k: n / a_season for k, n in needed.items()}}  # fmt: skip


def describe(
    bets: Sequence[nm.Placed], parent: Sequence[nm.Placed]
) -> list[dict[str, Any]]:  # pragma: no cover
    """The lines that read the bets themselves: medians, closing prices and the overlap.

    Args:
        bets: The rule's bets.
        parent: The parent's bets on the same matches.

    Returns:
        The lines.
    """
    splits = (("all", bets), ("above Max", [b for b in bets if b.above_max]),
              ("at or under Max", [b for b in bets if not b.above_max]))  # fmt: skip
    lines = [{"experiment": "medians", "group": name, **nm.medians(chosen)}
             for name, chosen in splits]  # fmt: skip
    lines += [{"experiment": "clv", "group": name,
               **fm.summary([c for b in chosen if (c := b.clv) is not None])}
              for name, chosen in splits]  # fmt: skip
    lines.append({"experiment": "held", **nm.held(bets)})
    keys = [b.key for b in parent]
    shared = [b for b in bets if b.key in set(keys)]
    lines.append({"experiment": "overlap", "rule": len(bets), "parent": len(parent),
                  "shared": nm.overlap(bets, keys),
                  "shared_roi": fm.summary([b.pnl for b in shared]),
                  "parent_early": fm.summary([b.pnl for b in parent if b.season in EARLY]),
                  "rule_seasons": Counter(b.season for b in bets),
                  "parent_seasons": Counter(b.season for b in parent)})  # fmt: skip
    return lines


def head_lines(
    recorded: dict[str, Any],
    worst: float,
    matches: int,
    rule: tuple[Any, list[nm.Placed]],
    parent: tuple[Any, list[nm.Placed]],
) -> list[dict[str, Any]]:  # pragma: no cover
    """The check against the record, the record, and the runs and curves of the rule and parent.

    Args:
        recorded: The recorded backtest.
        worst: The largest difference of the replay's returns from the record's.
        matches: The count of matches read.
        rule: The rule's replay and its bets.
        parent: The parent's replay and its bets.

    Returns:
        The lines.
    """
    rep, bets = rule
    lines: list[dict[str, Any]] = [
        {"experiment": "check", "periods": len(rep.returns), "largest_difference": worst,
         "bets": rep.bets, "first_bet": bets[0].played.isoformat(), "matches": matches,
         "run": recorded["run"]},
        {"experiment": "record", "verdict": recorded["verdict"], "checks": recorded["checks"],
         "net": recorded["strategy, net"], "bills": recorded["buy and hold"],
         "metrics": recorded["metrics"], "out_of_sample": recorded["out of sample"],
         "start": recorded["start"], "end": recorded["end"], "periods": recorded["periods"]},
    ]  # fmt: skip
    for name, (r, b) in (("rule", rule), ("parent", parent)):
        lines += [run_line(name, r, b),
                  {"experiment": "curve", "run": name,
                   "rows": fm.monthly(r.times, r.returns, r.bills)}]  # fmt: skip
    return lines


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    from labinacan.progress import Progress

    from open_familyoffice.costs.cash import RISK_FREE
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Store

    recorded = json.loads(RECORD.read_text())
    at = datetime.fromisoformat(recorded["run"])
    strategies = units.load().strategies
    unit = strategies[UNIT]
    matches = betting.load_matches(MATCHES, list(unit.tickers), at)
    bills = Store(BILLS).records(RISK_FREE, DAILY)
    params = dict(unit.parameters)
    bar = Progress("betting replays", 2)
    rep, bets = replay(matches, betting.step_for(unit), params, bills)
    bar.step()
    # The paper describes the recorded run, so stop unless the replay is that run on each day.
    worst = max(abs(r - s[1]) for r, s in zip(rep.returns, recorded["series"], strict=True))
    if worst > TOLERANCE or rep.bets != recorded["metrics"]["bets"]:
        raise SystemExit(f"the replay differs from the record by {worst}")
    # The parent runs on the same matches and bills, so the two rules differ only in the price.
    parent = strategies[PARENT]
    prep, pbets = replay(matches, betting.step_for(parent), dict(parent.parameters), bills)
    bar.step()
    lines = head_lines(recorded, worst, len(matches), (rep, bets), (prep, pbets))
    lines += groups(bets) + prices(bets) + market(matches, bets[0].played)
    lines += describe(bets, pbets)
    lines.append(length(bets))
    lines.append(factor_line(recorded, datetime.now(UTC))[1])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT}")


if __name__ == "__main__":  # pragma: no cover
    main()
