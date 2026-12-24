"""Rerun one strategy's backtest and record its largest share of volume in each year (#2436).

``stress.liquidity`` keeps only the largest share of the whole run, which may fall in a thin
early year. This reruns ``scripts/backtest.py``'s harness on the local store. It wraps
``stress.liquidity`` to keep each run's yearly shares too
(``order_book_depth_study.yearly_shares``). Nothing is recorded: the store keeps no new
evaluation, ``backtests/`` is not written, and no trial is added. It appends one line to
``order-book-depth-years.jsonl`` in the local store, which the study then reads:

    uv run python scripts/order_book_depth_rerun.py <strategy>
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import order_book_depth_study as study  # noqa: E402

from open_familyoffice.evaluation.stats import stress  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402


def finite(v: object) -> object:
    """A value for JSON: ``"inf"`` for an infinite float, else the value unchanged.

    Args:
        v: The value.

    Returns:
        ``"inf"``, or the value.
    """
    return "inf" if isinstance(v, float) and math.isinf(v) else v


def main() -> None:  # pragma: no cover  # long-function: the wrapped stress, then one rerun
    """Rerun the strategy named on the command line, and append its yearly shares."""
    import backtest

    strategy = sys.argv[1]
    seen: list[tuple[float, dict[int, dict]]] = []
    original = stress.liquidity

    def liquidity(run, m, capital):  # type: ignore[no-untyped-def]
        """``stress.liquidity``, which also keeps the run's shares by year.

        Args:
            run: The run.
            m: Its market.
            capital: Its starting capital.

        Returns:
            What ``stress.liquidity`` returns.
        """
        out = original(run, m, capital)
        if "max share of daily volume" in out:
            seen.append(
                (out["max share of daily volume"].value, study.yearly_shares(run, m, capital))
            )
        return out

    stress.liquidity = liquidity
    Store.evaluate = lambda *_: None  # keep the store's evaluations as they were
    _, result, _ = backtest.run(strategy, CACHE, "ibkr-us-stocks", "uk", lone=True)
    wanted = result.metrics["max share of daily volume"].value
    years = next(
        y for share, y in seen if share == wanted or (math.isinf(share) and math.isinf(wanted))
    )
    line = {
        "kind": "years",
        "id": strategy,
        "share": wanted if math.isfinite(wanted) else "inf",
        "years": {str(k): {n: finite(v) for n, v in y.items()} for k, y in sorted(years.items())},
    }
    with study.YEARS.open("a") as out:
        out.write(json.dumps(line, sort_keys=True) + "\n")
    print(f"{strategy}: {len(years)} years")


if __name__ == "__main__":
    main()
