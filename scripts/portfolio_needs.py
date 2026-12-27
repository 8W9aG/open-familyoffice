"""Write what the live portfolio needs from each market, which weights the draw (#4438).

It counts the strategies in each market that can add a new source of return to the live
portfolio (``open_familyoffice/research/needs.py``). It reads the recorded backtests, and no
backtest runs again. It takes under a minute.

    uv run python scripts/portfolio_needs.py

Run it when another portfolio goes live, at each release, or when a draw notes that the file is
old. A PR for one experiment doesn't run it, because two such PRs would then conflict.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from open_familyoffice import units  # noqa: E402
from open_familyoffice.backtests import BACKTESTS, PORTFOLIO_BACKTESTS, load  # noqa: E402
from open_familyoffice.phases.portfolio_backtests import load_portfolio  # noqa: E402
from open_familyoffice.research import needs  # noqa: E402
from open_familyoffice.research.markets import markets_of  # noqa: E402
from open_familyoffice.site import portfolio_fit  # noqa: E402
from open_familyoffice.sizing.passive import researched  # noqa: E402


def count(registry: units.Registry, folder: Path, now: datetime) -> needs.Needs:
    """Count the strategies in each market that can add a new source to the live portfolio.

    Args:
        registry: The registry.
        folder: The folder of the recorded backtests.
        now: The time of the count.

    Returns:
        The counts, with 0 for a traded market that has none.

    Raises:
        SystemExit: No portfolio is live, or its record has no series.
    """
    live = portfolio_fit.live(registry)
    kept = None if live is None else load_portfolio(
        live, registry, folder / PORTFOLIO_BACKTESTS.name)  # fmt: skip
    if live is None or kept is None or not kept.series:
        raise SystemExit("no live portfolio with a recorded series, so nothing to count")
    base = portfolio_fit.Base(portfolio_fit.daily_excess(kept.series, kept.bills))
    held = {h.strategy for h in live.holdings}
    low = Counter({t.market: 0 for t in registry.tickers.values()
                   if t.tradable and t.market not in units.UNTRADED})  # fmt: skip
    for unit in researched(registry):
        found = None if unit.id in held else load(unit, folder)
        if found is None or found.record["verdict"] not in portfolio_fit.KEPT:
            continue
        fit = base.correlation(portfolio_fit.daily_excess(found.series, found.bills))
        if fit is not None and fit < needs.LOW:
            low.update(markets_of(registry, unit))
    return needs.Needs(live.id, now.isoformat(timespec="seconds"), dict(low))


def main(argv: Sequence[str] | None = None) -> None:
    """Count, write the file, and print each market's need.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--backtests", type=Path, default=BACKTESTS)
    parser.add_argument("--out", type=Path, default=needs.FILE)
    args = parser.parse_args(argv)
    found = count(units.load(), args.backtests, datetime.now(UTC))
    needs.write(args.out, found)
    for market, n in sorted(found.low.items()):
        print(f"{market}: {n} with a low correlation, need {found.of(market):.2f}")
    print(f"against {found.portfolio} -> {args.out}")


if __name__ == "__main__":
    main()
