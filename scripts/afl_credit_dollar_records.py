"""New sleeves' weights and related records for ``sports-weekly-afl-credit-dollar-hrp`` (#3997).

``scripts/afl_credit_dollar_study.py`` calls these. One reads the weights of each new sleeve.
The others read recorded backtests from ``backtests/``: the trials for the deflated Sharpe
ratio, and the members' own records.
"""

from __future__ import annotations

import math
import statistics
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

import afl_credit_dollar_measures as am  # noqa: E402
import flb_margin_free_equal_measures as fm  # noqa: E402
from afl_credit_dollar_study import (  # noqa: E402
    DOLLAR,
    LUCK,
    PORTFOLIOS,
    RATING,
    ROOT,
    UNIT,
)
from earning_families_hrp_study import load, rows  # noqa: E402

from open_familyoffice.evaluation.stats import metrics  # noqa: E402

STARTS = {DOLLAR: ("2003-12-29", "2005-01-01"), RATING: ("2013-03-18", "2014-01-01"),
          LUCK: ("2013-03-18", "2014-01-01")}  # fmt: skip
JUMP = 0.1  # an AFL sleeve's weight above this in its first weeks counts as its start's jump


def start_line(hrp: am.Replay, sleeves: dict[str, list[float]], bills: list[float],
               times: list[datetime]) -> dict[str, Any]:  # fmt: skip
    """The weight of each new sleeve in the weeks after its first trade, and what it then gave.

    Args:
        hrp: The replay of the portfolio.
        sleeves: Each sleeve's returns.
        bills: The bills.
        times: The dates.

    Returns:
        The line: each sleeve's weight at each rebalance of its span in :data:`STARTS`, and
        for each AFL sleeve its first run of weeks with more than :data:`JUMP`.
    """
    out, jumps = {}, {}
    for n, (a, b) in STARTS.items():
        weeks = [i for i in hrp.rebalances if a <= times[i].date().isoformat() < b]
        out[n] = [[times[i].date().isoformat(), hrp.path[n][i]] for i in weeks]
        if n == DOLLAR:
            continue  # its usual weight is above the line
        first = next(k for k, i in enumerate(weeks) if hrp.path[n][i] > JUMP)
        last = next(k for k, i in enumerate(weeks) if k > first and hrp.path[n][i] <= JUMP)
        jumps[n] = {"from": out[n][first][0], "until": out[n][last][0], "weeks": last - first,
                    "excess": am.parts(hrp.path, sleeves, bills,
                                       range(weeks[first], weeks[last]))}  # fmt: skip
    return {"experiment": "starts", "weights": out, "jumps": jumps,
            "peak": {n: max(r, key=lambda x: x[1]) for n, r in out.items()}}  # fmt: skip


def scaled_dsr(selected: Sequence[float], ratios: Sequence[float], a_year: float) -> float:
    """The DSR against trials on other calendars, whose Sharpe ratios are put on one scale.

    Args:
        selected: The selected trial's excess returns.
        ratios: Every trial's Sharpe ratio a year, the selected one included.
        a_year: The selected trial's rows a year.

    Returns:
        The DSR, or the PSR for one trial.
    """
    if len(ratios) < 2:
        return metrics.psr(selected)
    return metrics.dsr(selected, len(ratios), statistics.variance(ratios) / a_year)


def trial_line(returns: list[float], bills: list[float], times: list[datetime],
               ) -> dict[str, Any]:  # pragma: no cover (local files)  # fmt: skip
    """The DSR over wider counts of trials, from the recorded portfolios.

    Args:
        returns: The portfolio's returns.
        bills: The bills.
        times: The dates.

    Returns:
        The line.
    """
    ratios, verdicts, weightings = {}, {}, {}
    for path in sorted(PORTFOLIOS.glob("*.json")):
        t, r, b, _, _ = rows(rec := load(path))
        spec = yaml.safe_load((ROOT / "registry" / "portfolios" / f"{path.stem}.yaml").read_text())
        ex = fm.excess(r, b) if b else []
        # An hourly book pays costs on another scale: the worst is below -19 a year.
        if "-hourly-" in path.stem or len(ex) < 2 or statistics.stdev(ex) == 0:
            continue
        ratios[path.stem] = (statistics.fmean(ex) / statistics.stdev(ex)
                             * math.sqrt(len(ex) / fm.span_years(t)))  # fmt: skip
        verdicts[path.stem], weightings[path.stem] = rec["verdict"], spec.get("weighting")
    bets = [u for u in ratios if u.startswith(("football-", "sports-"))]
    worst = min(bets, key=ratios.__getitem__)
    sets = {"recorded": [UNIT], "hrp": [u for u in ratios if weightings[u] == "hrp"],
            "bets": bets, "bets without the worst": [u for u in bets if u != worst],
            "all": list(ratios),
            "all without the worst": [u for u in ratios if u != worst]}  # fmt: skip
    mine, a_year = fm.excess(returns, bills), len(times) / fm.span_years(times)
    return {"experiment": "dsr", "worst": [worst, ratios[worst]], "rows": [
        [name, len(units), scaled_dsr(mine, [ratios[u] for u in units], a_year),
         statistics.stdev([ratios[u] for u in units]) if len(units) > 1 else 0.0,
         sum(verdicts[u] == "paper trade" for u in units)]
        for name, units in sets.items()]}  # fmt: skip


def member_line(names: Sequence[str]) -> dict[str, Any]:  # pragma: no cover (local files)
    """Each member's own record: its verdict, its span, its Sharpe ratio and its checks.

    Args:
        names: The members' ids.

    Returns:
        The line.
    """
    recs = {n: load(ROOT / "backtests" / f"{n}.json") for n in names}
    return {"experiment": "members", "rows": [
        {"name": n, "verdict": r["verdict"], "start": r["start"][:10], "end": r["end"][:10],
         "sharpe": r["strategy, net"]["sharpe"],
         "checks": {c["name"]: [c["passed"], c["reason"]] for c in r["checks"]}}
        for n, r in recs.items()]}  # fmt: skip
