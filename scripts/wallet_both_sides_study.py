"""Rank Polymarket wallets on both sides of each fill, and test the ranking again (#3408).

``scripts/wallet_rank_wide_study.py`` ranked each wallet on its taker rows only, because the
``polymarket-wallets`` dataset holds only the taker's side of each fill. The dataset
``polymarket-wallet-makers`` holds the maker's side. This study adds each market's maker
rows to its taker rows, and ranks each wallet on both. Then it asks the questions of the
earlier study again, on the daily Bitcoin series:

- Does the ranking at a cut-off predict a wallet's next 30 days there
  (:func:`wallet_copy_measures.persistence`)? :data:`RANKINGS` gives the runs. The outcome
  is the wallet's taker rows, as in the published tables, except in the last run, which
  reads both sides.
- What does a follower of each ranking's groups earn at each delay
  (:func:`wallet_copy_measures.follow_gains`)? The follower copies the leader's taker trades,
  as before, since a follower can't see a maker's order before it fills.

It also reports how much of each market's taker shares the maker rows match
(:func:`maker_shares`). Each fill has a maker, so the ratio should be near 1.

The run ends at the time of the family's recorded run, as the earlier papers' did. The
taker-only rows must match the published deciles, or the study stops. No run here is a new
trial. The results go to ``papers/polymarket-wallet-wide-ranking/results-both-sides.jsonl``:

    uv run python scripts/wallet_both_sides_study.py

Copy each series of both datasets from the Volume into the store of
``scripts/pull_series.py`` first, as the paper's *Reproduce* appendix says.
"""

from __future__ import annotations

import dataclasses
import json
import statistics
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wallet_copy_measures as wm  # noqa: E402
import wallet_copy_study as study  # noqa: E402
import wallet_rank_wide_study as wide_study  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract  # noqa: E402
from open_familyoffice.data.markets import polymarket_wallet_makers, polymarket_wallets  # noqa: E402
from open_familyoffice.strategies.polymarket.wallet_book import MIN_MARKETS  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

OUT = study.ROOT / "papers" / wide_study.SLUG / "results-both-sides.jsonl"
# The persistence runs: (name, the outcome on both sides, the ranking's markets, same wallets).
# The ranking's markets are "series" (the daily Bitcoin series) or "wider" (every series),
# each on both sides. The first run is the published one, on taker rows only.
RANKINGS = (
    ("taker side, series only", False, None, False),
    ("both sides, series only, same wallets", False, "series", True),
    ("both sides, series only, every wallet", False, "series", False),
    ("both sides, wider, every wallet", False, "wider", False),
    ("both sides, outcome on both sides", True, "series", False),
)
QUANTILES = (0.05, 0.5, 0.95)  # the quantiles of the maker shares that the study reports


def both_sides(takers: Sequence[Contract], makers: Sequence[Contract]) -> list[Contract]:
    """Each taker contract with its maker rows added to its trades, in time order.

    Args:
        takers: The contracts of the taker rows.
        makers: The contracts of the maker rows, from the same series.

    Returns:
        The contracts, in the order of ``takers``. A contract with no maker contract keeps
        its taker rows only. Two trades at one time keep their order: taker rows first.
    """
    found = {(c.series, c.market): c.trades for c in makers}
    return [dataclasses.replace(c, trades=tuple(sorted(
        (*c.trades, *found.get((c.series, c.market), ())), key=lambda t: t.time)))
        for c in takers]  # fmt: skip


def maker_shares(takers: Sequence[Contract], makers: Sequence[Contract]) -> dict[str, Any]:
    """How many of each market's taker shares its maker rows match.

    A fill's taker shares are the sum of its makers' shares. So when the maker rows are
    complete, the ratio of the two sums is 1.

    Args:
        takers: The contracts of the taker rows.
        makers: The contracts of the maker rows.

    Returns:
        The markets with taker rows and those with maker rows too. Also the quantiles of
        :data:`QUANTILES` of the ratio of maker shares to taker shares, over the markets
        with both. The quantiles are None with fewer than 2 such markets.
    """
    own = {(c.series, c.market): sum(t.size for t in c.trades) for c in makers}
    ratios = sorted(own[k] / shares for c in takers
                    if (shares := sum(t.size for t in c.trades)) > 0
                    and (k := (c.series, c.market)) in own)  # fmt: skip
    traded = sum(1 for c in takers if c.trades)
    cuts = (statistics.quantiles(ratios, n=100, method="inclusive") if len(ratios) > 1
            else None)  # fmt: skip
    return {"markets": traded, "with makers": len(ratios),
            "quantiles": {f"{q:.2f}": cuts[round(q * 100) - 1] if cuts else None
                          for q in QUANTILES}}  # fmt: skip


def both_lines(contracts: Sequence[Contract], others: Sequence[Contract],
               makers: Sequence[Contract], cutoffs: Sequence[datetime],
               min_markets: int = MIN_MARKETS) -> list[dict[str, Any]]:  # fmt: skip
    """The lines of the persistence tests, the follower's gains and the maker shares.

    Args:
        contracts: The daily Bitcoin series' contracts, taker rows only.
        others: The other series' contracts, taker rows only.
        makers: Every series' contracts of maker rows.
        cutoffs: The cut-offs of the persistence test.
        min_markets: The fewest settled markets of an eligible wallet.

    Returns:
        The lines.
    """
    narrow = wm.settled_markets(contracts)
    both = both_sides(contracts, makers)
    ranked = {
        "series": wm.settled_markets(both),
        "wider": wm.settled_markets([*both, *both_sides(others, makers)]),
    }
    lines: list[dict[str, Any]] = [
        {"experiment": "maker shares", "series": series,
         **maker_shares([c for c in [*contracts, *others] if c.series == series], makers)}
        for series in dict.fromkeys(c.series for c in [*contracts, *others])
    ]  # fmt: skip
    for name, outcome_both, on, same in RANKINGS:
        rows = wm.persistence(ranked["series"] if outcome_both else narrow, cutoffs,
                              min_markets, ranked_on=ranked[on] if on else None,
                              same_wallets=same)  # fmt: skip
        lines += [{"experiment": "persistence", "ranking": name, "rows": rows},
                  {"experiment": "deciles", "ranking": name,
                   "rows": wm.by_decile(rows)}]  # fmt: skip
    for name, on in (
        ("taker side, series only", None),
        ("both sides, series only", "series"),
        ("both sides, wider", "wider"),
    ):
        found = wm.follow_gains(contracts, study.fee_of, min_markets,
                                ranked_on=ranked[on] if on else None)  # fmt: skip
        lines += [{**line, "ranking": name} for line in wm.gain_lines(found)]
    return lines


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    from labinacan.progress import Stages

    from open_familyoffice import units
    from open_familyoffice.betting import event_replay as er
    from open_familyoffice.store.store import Store

    stages = Stages(3)
    stages.next("Loading the contracts")
    registry = units.load()
    unit = registry.strategies[study.FAMILY]
    sources = er.series_of(registry, unit)
    store = Store(study.STAGING)
    wide = [Source(polymarket_wallets.DATASET, s) for s in wide_study.WIDE]
    made = [Source(polymarket_wallet_makers.DATASET, s.symbol) for s in [*sources, *wide]]
    missing = [s for s in [*sources, *wide, *made] if not store.bars(s)]
    if missing:
        raise SystemExit(f"{study.STAGING} has no {missing}: copy them from the Volume first")
    at = datetime.fromisoformat(json.loads((study.ROOT / "backtests" / f"{study.FAMILY}.json")
                                           .read_text())["run"])  # fmt: skip
    contracts = er.load(store, sources, at, er.venues_of(registry, [unit]))
    others = er.load(store, wide, at)
    makers = er.load(store, made, at)
    markets = wm.settled_markets(contracts)
    first, last = markets[0].settled, markets[-1].settled
    cutoffs = [first + study.STEP * k for k in range(1, (last - first) // study.STEP + 1)]
    stages.next("Ranking on both sides")
    lines = both_lines(contracts, others, makers, cutoffs)
    published = [json.loads(x) for x in wide_study.PUBLISHED.read_text().splitlines()]
    was = next(x["rows"] for x in published if x.get("experiment") == "deciles")
    wide_study.check_published(next(x["rows"] for x in lines
                                    if x.get("experiment") == "deciles"), was)  # fmt: skip
    stages.next("Writing the results")
    lines.append({"experiment": "sample", "at": at.isoformat(),
                  "maker rows": sum(len(c.trades) for c in makers),
                  "maker wallets": len({t.wallet for c in makers for t in c.trades}),
                  "taker rows": sum(len(c.trades) for c in [*contracts, *others])})  # fmt: skip
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(study.ROOT)}")


if __name__ == "__main__":
    main()
