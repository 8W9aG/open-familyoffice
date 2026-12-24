"""Rank Polymarket wallets across series. Test the ranking on daily Bitcoin markets (#3386).

The paper ``papers/polymarket-wallet-copy`` ranked each wallet on its taker trades in one
series, ``series:btc-up-or-down-daily``. This study also reads the series of :data:`WIDE`.
It ranks each wallet on every settled market that it traded there. Then it asks the same two
questions of the daily Bitcoin series:

- Does the wider ranking at a cut-off predict a wallet's next 30 days there
  (:func:`wallet_copy_measures.persistence`)? It runs three times. The first run ranks on the
  series alone, as the paper did. The second ranks the same wallets on the wider markets. The
  third ranks each wallet with enough settled markets in any series.
- What does a follower of each ranking's groups earn at each delay
  (:func:`wallet_copy_measures.follow_gains`)? It is run on the series alone and on the wider
  markets, for every wallet.

The run ends at the time of the family's recorded run, as the paper's did. So the series-only
rows must match the paper's own results, and the study stops if they don't. No run here is a
new trial. The results go to ``papers/polymarket-wallet-wide-ranking/results.jsonl``:

    uv run python scripts/wallet_rank_wide_study.py

Copy each series from the Volume's ``observations/polymarket-wallets`` into the store of
``scripts/pull_series.py`` first, as the paper's *Reproduce* appendix says.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wallet_copy_measures as wm  # noqa: E402
import wallet_copy_study as study  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract  # noqa: E402
from open_familyoffice.data.markets.polymarket_wallets import DATASET  # noqa: E402
from open_familyoffice.strategies.polymarket.wallet_book import MIN_MARKETS  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

SLUG = "polymarket-wallet-wide-ranking"
OUT = study.ROOT / "papers" / SLUG / "results.jsonl"
PUBLISHED = study.ROOT / "papers" / study.SLUG / "results.jsonl"  # the paper's own results
# The other series that the wider ranking reads, each pulled with the Modal task
# ``pull-polymarket-wallets`` (#3386).
WIDE = (
    "series:eth-up-or-down-daily",
    "series:solana-up-or-down-daily",
    "series:xrp-up-or-down-daily",
    "series:bitcoin-hit-price-monthly",
    "tag:fed-rates",
)
# The three rankings of the persistence test: (name, ranks on the wider markets, same wallets).
RANKINGS = (("series only", False, False), ("wider, same wallets", True, True),
            ("wider, every wallet", True, False))  # fmt: skip


def coverage(narrow: Sequence[wm.Settled], wide: Sequence[wm.Settled], cutoffs: Sequence[datetime],
             min_markets: int = MIN_MARKETS) -> list[dict[str, Any]]:  # fmt: skip
    """How much more of each eligible wallet's record the wider markets show, at each cut-off.

    Args:
        narrow: The settled markets of the one series.
        wide: The settled markets of every series, the one series included.
        cutoffs: The cut-offs.
        min_markets: The fewest settled markets of an eligible wallet.

    Returns:
        One row a cut-off: the wallets eligible on the one series, those eligible on the wider
        markets, the share of the first with a market in another series, and the median ratio
        of their markets in every series to their markets in the one series.
    """
    rows = []
    for cut in cutoffs:
        own = counts(m for m in narrow if m.settled <= cut)
        every = counts(m for m in wide if m.settled <= cut)
        eligible = [w for w, n in own.items() if n >= min_markets]
        ratios = sorted(every[w] / own[w] for w in eligible)
        rows.append({"cutoff": cut.date().isoformat(), "eligible": len(eligible),
                     "eligible wider": sum(n >= min_markets for n in every.values()),
                     "share with more": (sum(r > 1 for r in ratios) / len(ratios)
                                         if ratios else None),
                     "median ratio": ratios[len(ratios) // 2] if ratios else None})  # fmt: skip
    return rows


def counts(markets: Iterable[wm.Settled]) -> dict[float, int]:
    """Each wallet's number of settled markets.

    Args:
        markets: The settled markets.

    Returns:
        The counts.
    """
    found: dict[float, int] = {}
    for m in markets:
        for w in m.flows:
            found[w] = found.get(w, 0) + 1
    return found


def check_published(rows: Sequence[dict[str, Any]], published: Sequence[dict[str, Any]]) -> None:
    """Stop unless the series-only deciles are the paper's own.

    Args:
        rows: The series-only rows of :func:`wallet_copy_measures.by_decile`.
        published: The paper's ``deciles`` rows.

    Raises:
        SystemExit: A decile's mean differs from the paper's by more than
            ``wallet_copy_study.TOLERANCE``.
    """
    for got, was in zip(rows, published, strict=True):
        if abs(got["mean"] - was["mean"]) > study.TOLERANCE:
            raise SystemExit(f"decile {got['decile']}: {got['mean']} is not the paper's "
                             f"{was['mean']}")  # fmt: skip


def wide_lines(contracts: Sequence[Contract], others: Sequence[Contract],
               cutoffs: Sequence[datetime], min_markets: int = MIN_MARKETS
               ) -> list[dict[str, Any]]:  # fmt: skip
    """The lines of the three persistence tests, the coverage and the follower's gains.

    Args:
        contracts: The daily Bitcoin series' contracts.
        others: The other series' contracts.
        cutoffs: The cut-offs of the persistence test.
        min_markets: The fewest settled markets of an eligible wallet.

    Returns:
        The lines.
    """
    narrow = wm.settled_markets(contracts)
    wide = wm.settled_markets([*contracts, *others])
    covered = coverage(narrow, wide, cutoffs, min_markets)
    lines: list[dict[str, Any]] = [{"experiment": "coverage", "rows": covered}]
    for name, wider, same in RANKINGS:
        rows = wm.persistence(narrow, cutoffs, min_markets, ranked_on=wide if wider else None,
                              same_wallets=same)  # fmt: skip
        lines += [{"experiment": "persistence", "ranking": name, "rows": rows},
                  {"experiment": "deciles", "ranking": name,
                   "rows": wm.by_decile(rows)}]  # fmt: skip
    for name, ranked_on in (("series only", None), ("wider, every wallet", wide)):
        found = wm.follow_gains(contracts, study.fee_of, min_markets, ranked_on=ranked_on)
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
    wide = [Source(DATASET, s) for s in WIDE]
    missing = [s for s in [*sources, *wide] if not store.bars(s)]
    if missing:
        raise SystemExit(f"{study.STAGING} has no {missing}: copy them from the Volume first")
    at = datetime.fromisoformat(json.loads((study.ROOT / "backtests" / f"{study.FAMILY}.json")
                                           .read_text())["run"])  # fmt: skip
    contracts = er.load(store, sources, at, er.venues_of(registry, [unit]))
    others = er.load(store, wide, at)
    markets = wm.settled_markets(contracts)
    first, last = markets[0].settled, markets[-1].settled
    cutoffs = [first + study.STEP * k for k in range(1, (last - first) // study.STEP + 1)]
    stages.next("Ranking across the series")
    lines = wide_lines(contracts, others, cutoffs)
    published = [json.loads(x) for x in PUBLISHED.read_text().splitlines()]
    was = next(x["rows"] for x in published if x.get("experiment") == "deciles")
    check_published(next(x["rows"] for x in lines if x.get("experiment") == "deciles"), was)
    stages.next("Writing the results")
    sample = {}
    for symbol in WIDE:
        mine = [c for c in others if c.series == symbol]
        sample[symbol] = {"markets": len(mine), "settled": sum(c.payout is not None for c in mine),
                          "trades": sum(len(c.trades) for c in mine),
                          "wallets": len({t.wallet for c in mine for t in c.trades})}  # fmt: skip
    lines.append({"experiment": "sample", "at": at.isoformat(), "series": sample})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(study.ROOT)}")


if __name__ == "__main__":
    main()
