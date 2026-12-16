"""The related records that the paper on ``futures-monthly-earning-families-hrp`` reads (#3206).

``scripts/earning_families_hrp_study.py`` calls these. Each reads recorded backtests from
``backtests/``: the trials for the deflated Sharpe ratio, the related portfolios, and the
members' own records.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import flb_margin_free_equal_measures as fm  # noqa: E402
from earning_families_hrp_study import (  # noqa: E402
    FAMILY,
    PORTFOLIOS,
    ROOT,
    SAME_SLEEVES,
    UNIT,
    load,
    rows,
)


def trial_lines(
    returns: list[float], bills: list[float]
) -> list[dict[str, Any]]:  # pragma: no cover
    """The DSR at the recorded trial and over three wider sets of daily portfolios.

    Args:
        returns: The portfolio's returns.
        bills: The bills.

    Returns:
        The lines.
    """
    mine = fm.excess(returns, bills)
    # A per-period Sharpe ratio of hourly returns is not on the scale of a daily one.
    futures = sorted(p.stem for p in PORTFOLIOS.glob("futures-*.json") if "-hourly-" not in p.stem)
    sets = {"recorded": [UNIT], "family": list(FAMILY), "same sleeves": list(SAME_SLEEVES),
            "futures portfolios": futures}  # fmt: skip
    out = []
    for name, units in sets.items():
        recs = {u: load(PORTFOLIOS / f"{u}.json") for u in units}
        trials = [[float(r[1]) - float(b) for r, b in zip(rec["series"], rec["bills"], strict=True)]
                  for rec in recs.values()]  # fmt: skip
        out.append({"experiment": "dsr", "set": name, "trials": len(trials),
                    "dsr": fm.deflated(mine, trials),
                    "verdicts": {u: rec["verdict"] for u, rec in recs.items()}})  # fmt: skip
    return out


def peer_lines(start: datetime) -> list[dict[str, Any]]:  # pragma: no cover (local files)
    """Related portfolios' summaries, on their own recorded dates from ``start``.

    Args:
        start: The first date kept.

    Returns:
        The line.
    """
    out = []
    for unit in (*FAMILY, *SAME_SLEEVES[:-1], "futures-weekly-three-families-minvar"):
        rec = load(PORTFOLIOS / f"{unit}.json")
        times, returns, bills, _, _ = rows(rec)
        keep = [i for i, t in enumerate(times) if t >= start]
        full = fm.summarise(returns, bills, times)
        late = fm.summarise([returns[i] for i in keep], [bills[i] for i in keep],
                            [times[i] for i in keep])  # fmt: skip
        out.append(
            {
                "unit": unit,
                "verdict": rec["verdict"],
                "start": times[0].date().isoformat(),
                "sharpe_full": full["sharpe"],
                "sharpe_common": late["sharpe"],
                "max_drawdown_common": late["max drawdown"],
            }
        )
    return [{"experiment": "peers", "rows": out}]


def member_lines(record: Mapping[str, Any]) -> list[dict[str, Any]]:  # pragma: no cover
    """Each member's own record: its verdict, its DSR in its own family, and its start.

    Args:
        record: The portfolio's record.

    Returns:
        The line.
    """
    out = []
    for name in record["members"]:
        rec = load(ROOT / "backtests" / f"{name}.json")
        dsr = next(c["reason"] for c in rec["checks"] if c["name"] == "deflated Sharpe ratio")
        out.append(
            {
                "name": name,
                "verdict": rec["verdict"],
                "dsr_reason": dsr,
                "start": rec["start"][:10],
                "sharpe": rec["strategy, net"]["sharpe"],
            }
        )
    return [{"experiment": "members", "rows": out}]
