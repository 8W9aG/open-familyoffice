"""A portfolio's recorded backtest, ``backtests/portfolios/<id>.json`` (#614, #1351, #1519).

``scripts/backtest_portfolios.py`` writes it. It holds only derived results: the verdict, the
checks, the metrics, each period's returns and each held strategy's returns alone.
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest as bt  # noqa: E402

from open_familyoffice import backtests, units  # noqa: E402
from open_familyoffice.costs.capital import CAPITAL_USED  # noqa: E402
from open_familyoffice.evaluation.verdict import PROTOCOL  # noqa: E402
from open_familyoffice.phases import portfolio_backtests  # noqa: E402
from open_familyoffice.switching.regime import ON_SHARE, SWITCHES  # noqa: E402
from open_familyoffice.units import Portfolio  # noqa: E402


def portfolio_record(  # long-function: one record, key by key
    registry: units.Registry,
    unit: Portfolio,
    result: Any,
    when: datetime,
) -> dict[str, Any]:
    """Build a serializable ``backtests/portfolios/<id>.json`` record, with its return series.

    Args:
        registry: Loaded registry.
        unit: The portfolio unit.
        result: Evaluation from ``portfolios.evaluate_portfolio``.
        when: Evaluation timestamp.

    Returns:
        Derived summary dictionary for ``backtests/portfolios/<id>.json``, with each period's
        net and benchmark returns and each held strategy's returns alone, which are derived
        results.
    """
    done = result.to_dict()
    series = done["series"]
    start, end = datetime.fromisoformat(series[0][0]), datetime.fromisoformat(series[-1][0])
    years = (end - start).days / bt.YEAR
    bills = [float(b) for b in done.get(backtests.BILLS, [])]  # the ratios are over them (#1348)
    return {
        "portfolio": unit.id,
        "fingerprint": portfolio_backtests.portfolio_fingerprint(registry, unit),
        # Kept apart from the fingerprint, so a held ticker's new cost makes it stale (#3747).
        "context": portfolio_backtests.portfolio_context(registry, unit),
        # The context leaves the rule's version out, so the record names it (#3942).
        **({PROTOCOL: int(p["value"])} if (p := done["metrics"].get(PROTOCOL)) else {}),
        "run": when.isoformat(),
        "start": series[0][0],
        "end": series[-1][0],
        "periods": len(series),
        "verdict": done["verdict"],
        "checks": done["checks"],
        backtests.NET: bt.summary([float(r[1]) for r in series], years, bills),
        backtests.BENCHMARK: bt.summary([float(r[2]) for r in series], years, bills),
        "metrics": {
            k: v["value"]
            for k, v in done["metrics"].items()
            if k in backtests.KEPT or k.startswith(CAPITAL_USED) or k in (ON_SHARE, SWITCHES)
        },  # (#1427, #3126)
        backtests.SERIES: backtests.compact(series),  # the page's charts are drawn from it (#1040)
        **({backtests.BILLS: [round(b, backtests.DIGITS) for b in bills]} if bills else {}),
        **bt.factor_fits(done["metrics"]),  # the factor fits (#1842)
        # Each strategy alone on the portfolio's times, which the page draws beside it (#1351).
        backtests.MEMBERS: {
            sid: [round(float(r), backtests.DIGITS) for r in rs]
            for sid, rs in done.get(backtests.MEMBERS, {}).items()
        },
        # Each strategy's mean weight, and its share of the mean return a period (#1519).
        # The share uses the weight in force in each period. A rule such as HRP changes it.
        backtests.WEIGHTS: {
            sid: round(float(w), backtests.DIGITS) for sid, w in done.get("weights", {}).items()
        },
        backtests.CONTRIBUTIONS: {
            sid: round(float(done["metrics"][key]["value"]), backtests.DIGITS)
            for sid in done.get(backtests.MEMBERS, {})
            if (key := f"contribution {sid} return") in done["metrics"]
        },
    }
