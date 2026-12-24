"""Measure Kalshi's quotes on football matches, and the dispersion rule's bets at them (#3719).

For each division, the study counts the matches with three offers at the decision time. It gives
their spread, the contracts traded by then and by kick-off, and what the three contracts cost
together. It also gives how far Kalshi's mid price is from the bookmakers' average. None of these
numbers reads a result.

Then it replays ``football-odds-dispersion-kalshi`` as the harness does, and describes its bets:
the return per unit staked, and how many contracts had traded by the decision against the number
that the stake buys. No run here is a new trial.

    uv run python scripts/kalshi_matches_study.py <store>

The store is a folder with the ``matches/`` and ``kalshi_matches/`` tables. It writes
:data:`OUT`, one line per division and one for the bets, and prints them.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice import units
from open_familyoffice.betting import betting, odds
from open_familyoffice.betting.betting_checks import mean_estimate
from open_familyoffice.data import kalshi_matches as km
from open_familyoffice.data.markets import football
from open_familyoffice.evaluation.harness import CAPITAL
from open_familyoffice.strategies.football.pricing import football_odds_dispersion_kalshi as rule

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "kalshi-match-quotes.jsonl"
STAGES = (football.PRE, football.CLOSING)


def offered(sides: Mapping[str, Mapping[str, float] | None]) -> bool:
    """Whether a match has an offer on each of its three contracts.

    Args:
        sides: Each outcome's quote at one time, or None.

    Returns:
        True when each has an ask that a taker can buy at.
    """
    return all(q is not None and km.net_odds(q["ask"]) is not None for q in sides.values())


def stage_numbers(quotes: Sequence[Mapping[str, Any]], stage: str) -> dict[str, Any]:
    """The liquidity of a division's matches at one time.

    Args:
        quotes: The division's rows (:func:`km.read`).
        stage: The time, a stage of :mod:`football`.

    Returns:
        The matches with three offers, the median spread of a contract in cents, the median
        contracts traded on a match by then, and the median cost of all three contracts with the
        fee, in dollars. The medians are None with no such match.
    """
    found = [q["quotes"][stage] for q in quotes if offered(q["quotes"][stage])]
    if not found:
        return {"offered": 0, "spread": None, "traded": None, "cost": None}
    spreads = [s["ask"] - s["bid"] for sides in found for s in sides.values()]
    costs = [sum(1 / (km.net_odds(s["ask"]) or 1) for s in sides.values()) for sides in found]
    traded = [sum(s["traded"] for s in sides.values()) for sides in found]
    return {"offered": len(found), "spread": round(100 * statistics.median(spreads), 2),
            "traded": round(statistics.median(traded)),
            "cost": round(statistics.median(costs), 4)}  # fmt: skip


def gaps(quotes: Sequence[Mapping[str, Any]],
         matches: Mapping[tuple[str, str, str], betting.Match]) -> list[float]:  # fmt: skip
    """Kalshi's mid price less the bookmakers' average, at the decision time.

    Args:
        quotes: The division's rows.
        matches: The matches by :attr:`betting.Match.key`.

    Returns:
        The difference for each contract, in points of probability. The average's margin is taken
        off first, in proportion, as the rule's forecast does. A match without three offers or an
        average has none.
    """
    out = []
    for q in quotes:
        match = matches.get((q["date"], q["home"], q["away"]))
        mean = match.three_way("Avg", football.PRE) if match else None
        sides = q["quotes"][football.PRE]
        if mean is None or not offered(sides):
            continue
        fair, _ = odds.probabilities(mean, "basic")
        mids = [(sides[o]["bid"] + sides[o]["ask"]) / 2 for o in betting.OUTCOMES]
        # Both have one item per outcome.
        out += [100 * (m - p) for m, p in zip(mids, fair, strict=True)]
    return out


def division_line(root: Path, division: str, matches: Sequence[betting.Match]) -> dict[str, Any]:
    """One division's measurements.

    Args:
        root: The store's root.
        division: The division's code.
        matches: Every completed match.

    Returns:
        The results line.
    """
    quotes = km.read(root, division)
    found = gaps(quotes, {m.key: m for m in matches if m.division == division})
    return {
        "kind": "division", "division": division, "matches": len(quotes),
        "first": min((q["date"] for q in quotes), default=None),
        "last": max((q["date"] for q in quotes), default=None),
        **{stage: stage_numbers(quotes, stage) for stage in STAGES},
        "gap": round(statistics.fmean(abs(g) for g in found), 2) if found else None,
        "bias": round(statistics.fmean(found), 2) if found else None,
    }  # fmt: skip


def bets_line(root: Path, matches: Sequence[betting.Match],
              params: Mapping[str, Any]) -> dict[str, Any]:  # fmt: skip
    """What the rule bought, and whether as many contracts had traded.

    Args:
        root: The store's root.
        matches: Every completed match, with Kalshi's odds.
        params: The strategy's parameters.

    Returns:
        The results line: the bets, how many won, their mean price, the sum of their chances by
        the bookmakers' fair average, and the return per unit staked with its standard error. It
        has the bets and the return by division and outcome too. ``filled`` counts the bets whose
        contract had traded enough by the decision: as many contracts as the first day's stake
        buys.
    """
    traded = {((q["date"], q["home"], q["away"]), o): s["traded"]
              for d in {m.division for m in matches} for q in km.read(root, d)
              for o, s in q["quotes"][football.PRE].items() if s}  # fmt: skip
    rows = []
    for match in matches:
        if (fc := rule.forecast(match.blind(), float(params["alpha"]))) is None:
            continue
        for bet in fc.bets:
            side = betting.OUTCOMES[bet.outcome]
            wanted = CAPITAL * float(params["unit_stake"]) * bet.odds
            rows.append({"division": match.division, "side": side, "price": 1 / bet.odds,
                         "fair": fc.probs[bet.outcome], "won": match.outcome == bet.outcome,
                         "pnl": betting.payoff(match, bet.outcome, bet.odds, bet.bookmaker),
                         "filled": traded[match.key, side] >= wanted})  # fmt: skip

    def group(part: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
        """The bets and the return per unit staked of some of the bets.

        Args:
            part: The bets.

        Returns:
            The two numbers. The return is None with no bet.
        """
        mean = round(statistics.fmean(r["pnl"] for r in part), 4) if part else None
        return {"bets": len(part), "roi": mean}

    error = mean_estimate([r["pnl"] for r in rows]).se if rows else None
    return {
        "kind": "bets", **group(rows), "se": None if error is None else round(error, 4),
        "won": sum(r["won"] for r in rows),
        "expected": round(sum(r["fair"] for r in rows), 1),
        "price": round(statistics.fmean(r["price"] for r in rows), 4) if rows else None,
        "filled": group([r for r in rows if r["filled"]]),
        "unfilled": group([r for r in rows if not r["filled"]]),
        "by_division": {d: group([r for r in rows if r["division"] == d])
                        for d in sorted({r["division"] for r in rows})},
        "by_side": {o: group([r for r in rows if r["side"] == o]) for o in betting.OUTCOMES},
    }  # fmt: skip


def main(argv: Sequence[str] | None = None) -> None:
    """Measure each division and the rule's bets, and write :data:`OUT`.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # type: ignore[union-attr]
    parser.add_argument("store", type=Path, help="the folder with the match and quote tables")
    root = parser.parse_args(argv).store
    unit = units.load().strategies["football-odds-dispersion-kalshi"]
    matches = betting.load_matches(root, unit.tickers, datetime.now(UTC))
    lines = [division_line(root, d, matches) for d in unit.tickers]
    lines.append(bets_line(root, matches, unit.parameters))
    text = "".join(json.dumps(line) + "\n" for line in lines)
    OUT.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
