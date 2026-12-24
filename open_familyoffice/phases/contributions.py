"""Each holding's weight in force and its contribution to a portfolio's return and risk.

:func:`portfolios.simulated_portfolio` reads the weights that its policy set at each act, and
each strategy's returns alone. From these it gives each holding's share of the portfolio's
return and of its risk, for the tearsheet (#236, #1519).
"""

from __future__ import annotations

import statistics
from bisect import bisect_right
from collections.abc import Mapping, Sequence
from datetime import datetime

from open_familyoffice.evaluation.evaluation import Estimate


def in_force(seen: Mapping[datetime, Mapping[str, float]], starts: Sequence[datetime],
             ids: Sequence[str]) -> dict[str, tuple[float, ...]]:  # fmt: skip
    """Each strategy's weight in each period: the weight that the policy last set (#1519).

    ``simulate`` holds the targets that the policy sets at a period's start until its end,
    and drifts them until the policy acts again. So a period's weight is the one set at
    the last time the policy acted, at or before the period's start.

    Args:
        seen: The weights that the policy set each time it acted, by the time.
        starts: Each period's start, in time order.
        ids: The strategies' ids.

    Returns:
        Each strategy's weight in each period, by its id. A period before the policy's
        first act, or a strategy that the policy gave no weight, has a weight of 0.

    Examples:
        >>> from datetime import datetime as d
        >>> seen = {d(2026, 1, 2): {"a": 0.25, "b": 0.75}, d(2026, 1, 4): {"a": 1.0}}
        >>> in_force(seen, [d(2026, 1, 1), d(2026, 1, 2), d(2026, 1, 3), d(2026, 1, 4)], ["a", "b"])
        {'a': (0.0, 0.25, 0.25, 1.0), 'b': (0.0, 0.75, 0.75, 0.0)}
    """
    acts = sorted(seen)
    now = [seen[acts[i - 1]] if (i := bisect_right(acts, t)) else {} for t in starts]
    return {sid: tuple(w.get(sid, 0.0) for w in now) for sid in ids}


def contributions(alone: Mapping[str, Sequence[float]], path: Mapping[str, Sequence[float]],
                  total: Sequence[float]) -> dict[str, Estimate]:  # fmt: skip
    """Each holding's contribution to the portfolio's return and to its risk.

    The holding's part of each period's return is $w_{i,t} r_{i,t}$, its weight in that
    period times its own return. The return's share is the mean of that part. The risk's
    is the Euler share $\\mathrm{cov}(w_{i,t} r_{i,t}, r_p)/\\mathrm{var}(r_p)$. With fixed
    weights, these are $w_i \\bar r_i$ and $w_i\\,\\mathrm{cov}(r_i, r_p)/\\mathrm{var}(r_p)$.
    The shares sum to 1 when the portfolio's return is the holdings' weighted sum. Costs,
    netting and the weights' drift between rebalances make the sums close to, not exactly,
    the portfolio's own (#1519).

    Args:
        alone: Each strategy's returns alone, on the portfolio's times, by its id.
        path: Each strategy's weight in each period, by its id (:func:`in_force`).
        total: The portfolio's returns.

    Returns:
        Two metrics per holding: "contribution <id> return" and "contribution <id> risk".
        A portfolio whose return doesn't vary gives each a risk share of 0.
    """
    spread = statistics.variance(total)
    out = {}
    for sid, returns in alone.items():
        part = [w * r for w, r in zip(path[sid], returns, strict=True)]
        out[f"contribution {sid} return"] = Estimate(statistics.fmean(part))
        share = statistics.covariance(part, total) / spread if spread else 0.0
        out[f"contribution {sid} risk"] = Estimate(share)
    return out
