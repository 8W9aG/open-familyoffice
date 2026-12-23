"""The related records that the paper on ``sports-weekly-afl-credit-dollar-hrp`` reads (#3997).

``scripts/afl_credit_dollar_study.py`` calls these. Each reads recorded backtests from
``backtests/``: the trials for the deflated Sharpe ratio, and the members' own records.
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

import flb_margin_free_equal_measures as fm  # noqa: E402
from afl_credit_dollar_study import PORTFOLIOS, ROOT, UNIT  # noqa: E402
from earning_families_hrp_study import load, rows  # noqa: E402

from open_familyoffice import metrics  # noqa: E402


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
        # An hourly book pays costs on another scale: three of them are below -19 a year.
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
