"""Rank Polymarket wallets on every market that they traded, in every category (#3539).

The paper ``papers/polymarket-wallet-wide-ranking`` ranked each wallet on six series. This study
ranks the same wallets on their whole record. That is each settled or closed position that the
Data API gives for the wallet (``polymarket-wallet-positions``). The outcome stays each wallet's
taker trades in the next 30 days of the daily Bitcoin series, at the same cut-offs.

- :data:`RANKINGS` gives the rankings: the log that ranks, the wallets that are ranked, and the
  skill (``wallet_record_measures``).
- The first two repeat the paper's first two columns of Table 2. They must match its recorded
  deciles, or the study stops.
- The ranking on the daily Bitcoin markets of the new dataset is a bridge. It has the markets of
  the first ranking, and the source and the dollars of the new ones.
- ``halves`` asks how often a skilled wallet is skilled again, and ``stayed`` how many wallets of
  each decile trade on.

The run ends at the time of the earlier paper's run. No run here is a new trial. The results
go to ``papers/polymarket-wallet-every-category/results.jsonl``:

    uv run python scripts/wallet_every_category_study.py --root <store>

``scripts/pull_wallet_positions.py`` makes the store, as the paper's *Reproduce* appendix says.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pull_wallet_positions as pulled  # noqa: E402
import wallet_copy_measures as wm  # noqa: E402
import wallet_copy_study as study  # noqa: E402
import wallet_rank_wide_study as wide_study  # noqa: E402
import wallet_record_measures as rm  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract  # noqa: E402
from open_familyoffice.data.markets.polymarket_wallets import DATASET, wallet_id  # noqa: E402
from open_familyoffice.data.markets.wallets import positions  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies.polymarket.wallet_book import MIN_MARKETS  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

SLUG = "polymarket-wallet-every-category"
OUT = study.ROOT / "papers" / SLUG / "results.jsonl"
LEAST = 1.0  # the fewest dollars of a market in a wallet's record
WORKERS = 8  # the processes that read the wallets' files
# The logs: the daily Bitcoin trades, the six series' trades, every position, and the positions
# in the daily Bitcoin markets, outside crypto and in crypto.
BITCOIN, SIX, EVERY = "bitcoin", "six", "every"
BRIDGE, OUTSIDE, CRYPTO = "bitcoin positions", "outside crypto", "crypto"
POSSIBLE = "possible"  # every position, without the impossible rows (``rm.possible``)
# The wallets that are ranked. SAME has enough markets in the daily Bitcoin series, and MIXED
# has enough outside crypto too. WIDER has enough in the six series. SAMPLE is one trader in ten.
SAME, MIXED, WIDER, SAMPLE = "same", "mixed", "wider", "sample"
RANKINGS = tuple((log, pool, skill) for pool, logs in (
    (SAME, (BITCOIN, SIX, BRIDGE, EVERY, POSSIBLE)),
    (MIXED, (EVERY, CRYPTO, OUTSIDE)),
    (WIDER, (SIX, EVERY, POSSIBLE)),
    (SAMPLE, (EVERY, POSSIBLE)),
) for log in logs for skill in (rm.EQUAL, rm.STAKE))  # fmt: skip
PAIRS = (  # each comparison of two rankings' spreads, at the same cut-offs
    ((EVERY, SAME, rm.EQUAL), (BITCOIN, SAME, rm.EQUAL)),
    ((EVERY, SAME, rm.EQUAL), (SIX, SAME, rm.EQUAL)),
    ((EVERY, SAME, rm.EQUAL), (BRIDGE, SAME, rm.EQUAL)),
    ((SIX, SAME, rm.EQUAL), (BITCOIN, SAME, rm.EQUAL)),
    ((EVERY, SAME, rm.STAKE), (EVERY, SAME, rm.EQUAL)),
    ((EVERY, SAME, rm.STAKE), (SIX, SAME, rm.STAKE)),
    ((POSSIBLE, SAME, rm.EQUAL), (SIX, SAME, rm.EQUAL)),
    ((OUTSIDE, MIXED, rm.EQUAL), (CRYPTO, MIXED, rm.EQUAL)),
    ((OUTSIDE, MIXED, rm.STAKE), (CRYPTO, MIXED, rm.STAKE)),
    ((EVERY, MIXED, rm.EQUAL), (CRYPTO, MIXED, rm.EQUAL)),
    ((EVERY, MIXED, rm.STAKE), (CRYPTO, MIXED, rm.STAKE)),
    ((EVERY, WIDER, rm.EQUAL), (SIX, WIDER, rm.EQUAL)),
)
FOLLOWED = (
    (SIX, rm.EQUAL),
    (EVERY, rm.EQUAL),
    (EVERY, rm.STAKE),
    (POSSIBLE, rm.EQUAL),
)  # the follower's rankings


def name(log: str, pool: str, skill: str) -> str:
    """A ranking's name in the results.

    Args:
        log: The log that ranks.
        pool: The wallets that are ranked.
        skill: The skill.

    Returns:
        The name, such as "every, same, equal".
    """
    return f"{log}, {pool}, {skill}"


def rankings(markets: Sequence[wm.Settled], cutoffs: Sequence[datetime],
             logs: Mapping[str, rm.Log], sample: set[float], min_markets: int = MIN_MARKETS
             ) -> dict[str, list[dict[str, Any]]]:  # fmt: skip
    """The persistence rows of each ranking of :data:`RANKINGS`.

    Args:
        markets: The settled daily Bitcoin markets, which give the outcome.
        cutoffs: The cut-offs.
        logs: The logs, by name.
        sample: The wallets of the sample of every trader.
        min_markets: The fewest markets of a ranked wallet.

    Returns:
        The rows, by the ranking's name.
    """
    own = rm.pool_of(logs[BITCOIN], min_markets, cutoffs)
    six = rm.pool_of(logs[SIX], min_markets, cutoffs)
    held = set(np.unique(logs[EVERY].wallet).tolist())  # the wallets that were pulled
    outside = rm.pool_of(logs[OUTSIDE], min_markets, cutoffs)
    pools = {SAME: own, MIXED: lambda cut: own(cut) & outside(cut),
             WIDER: lambda cut: six(cut) & held, SAMPLE: lambda _: sample}  # fmt: skip
    # The same wallets were chosen on the trades, so their skill needs no further markets.
    return {name(log, pool, skill): rm.persistence(
                markets, cutoffs, logs[log], skill, min_markets if pool == SAMPLE else 2,
                pools[pool])
            for log, pool, skill in RANKINGS}  # fmt: skip


def check(rows: Mapping[str, list[dict[str, Any]]], earlier: Sequence[dict[str, Any]]) -> None:
    """Stop unless the first two rankings give the earlier paper's deciles.

    Args:
        rows: The rows of :func:`rankings`.
        earlier: The earlier paper's results.
    """
    for log, was in ((BITCOIN, "series only"), (SIX, "wider, same wallets")):
        published = next(x["rows"] for x in earlier if x["experiment"] == "deciles"
                         and x["ranking"] == was)  # fmt: skip
        wide_study.check_published(wm.by_decile(rows[name(log, SAME, rm.EQUAL)]), published)


def record_lines(logs: Mapping[str, rm.Log], cutoffs: Sequence[datetime], own: set[float]
                 ) -> list[dict[str, Any]]:  # fmt: skip
    """How much of the same wallets' record each log shows at the last cut-off.

    Args:
        logs: The logs, by name.
        cutoffs: The cut-offs.
        own: The wallets ranked on the daily Bitcoin series at the last cut-off.

    Returns:
        One line a log: the wallets, the median, the mean and the 90th percentile of their
        markets, and the dollars paid.
    """
    lines = []
    for key, log in logs.items():
        part = log.where((log.known <= cutoffs[-1].timestamp()) & np.isin(log.wallet, list(own)))
        sums = rm.Sums(part)
        sums.upto(cutoffs[-1])
        n = list(sums.counts().values()) or [0]
        lines.append({"experiment": "record", "log": key, "wallets": len(sums.wallets),
                      "median": float(np.median(n)), "mean": float(np.mean(n)),
                      "p90": float(np.percentile(n, 90)), "markets": int(sum(n)),
                      "dollars": float(part.dollars.sum())})  # fmt: skip
    return lines


def study_lines(contracts: Sequence[Contract], markets: Sequence[wm.Settled],
                cutoffs: Sequence[datetime], logs: Mapping[str, rm.Log], sample: set[float],
                earlier: Sequence[dict[str, Any]] | None, min_markets: int = MIN_MARKETS
                ) -> list[dict[str, Any]]:  # fmt: skip
    """Every line of the results but the sample's.

    Args:
        contracts: The daily Bitcoin series' contracts.
        markets: Their settled markets.
        cutoffs: The cut-offs.
        logs: The logs, by name.
        sample: The wallets of the sample of every trader.
        earlier: The earlier paper's results, which the first two rankings must match. None
            checks nothing.
        min_markets: The fewest markets of a ranked wallet.

    Returns:
        The lines.
    """
    rows = rankings(markets, cutoffs, logs, sample, min_markets)
    if earlier is not None:
        check(rows, earlier)
    own = rm.pool_of(logs[BITCOIN], min_markets, cutoffs)(cutoffs[-1])
    lines = record_lines(logs, cutoffs, own)
    for key, found in rows.items():
        lines += [{"experiment": "persistence", "ranking": key, "rows": found},
                  {"experiment": "deciles", "ranking": key, "rows": wm.by_decile(found)},
                  {"experiment": "stayed", "ranking": key, "rows": rm.stayed(found)}]  # fmt: skip
    lines += [{"experiment": "paired", "ranking": name(*a), "against": name(*b),
               **rm.paired(rows[name(*a)], rows[name(*b)])} for a, b in PAIRS]  # fmt: skip
    middle = cutoffs[len(cutoffs) // 2]
    picked = logs[EVERY].where(np.isin(logs[EVERY].wallet, list(sample)))
    # Only the sample is fair here. The other wallets were pulled because they had enough markets
    # by the end. So they left less often than a wallet that was chosen at the split.
    lines += [{"experiment": "halves", "wallets": SAMPLE, **rm.halves(picked, middle, kind,
                                                                     min_markets)}
              for kind in (rm.EQUAL, rm.STAKE)]  # fmt: skip
    for log, kind in FOLLOWED:
        gains = rm.follow(contracts, study.fee_of, logs[log], kind, min_markets if log == SIX
                          else 2, logs[SIX])  # fmt: skip
        lines += [{**line, "ranking": name(log, WIDER, kind)} for line in wm.gain_lines(gains)]
    return lines


def _read(task: tuple[Path, str, float]) -> Any:  # pragma: no cover (a worker process)
    """One wallet's rows of the log of every position.

    Args:
        task: The store's root, the wallet's address and the run's time.

    Returns:
        The rows, with the fields of ``wallet_record_measures.Log`` in order.
    """
    root, address, at = task
    bars = [(datetime.fromisoformat(b.time).timestamp(), b.values)
            for b in Store(root).bars(Source(positions.DATASET, address))]  # fmt: skip
    rows = rm.merged([b for b in bars if b[0] <= at], wallet_id(address), LEAST)
    return np.array(rows, dtype=float).reshape(-1, 6)


def run_time(earlier: Sequence[dict[str, Any]]) -> datetime:
    """The time at which the earlier paper's run ends.

    The family's backtest can be recorded again, with a later time. So the time comes from the
    paper's own results, and both studies read the same markets.

    Args:
        earlier: The earlier paper's results.

    Returns:
        The time.
    """
    return datetime.fromisoformat(next(x["at"] for x in earlier if x["experiment"] == "sample"))


def load_series(root: Path, at: datetime
                ) -> tuple[list[Contract], list[Contract]]:  # pragma: no cover  # fmt: skip
    """The contracts of the six series, as known at a time.

    Args:
        root: The staging store.
        at: The time.

    Returns:
        The daily Bitcoin contracts and those of the other series.
    """
    from open_familyoffice import units
    from open_familyoffice.betting import event_replay as er

    registry, store = units.load(), Store(root)
    unit = registry.strategies[study.FAMILY]
    own = er.load(store, er.series_of(registry, unit), at, er.venues_of(registry, [unit]))
    return own, er.load(store, [Source(DATASET, s) for s in wide_study.WIDE], at)


def load_positions(root: Path, wallets: Sequence[str], at: datetime) -> rm.Log:  # pragma: no cover
    """Every wallet's positions that were final at a time.

    Args:
        root: The staging store.
        wallets: The wallets' addresses.
        at: The time.

    Returns:
        The log.
    """
    from labinacan.progress import Progress

    progress, tables = Progress("Wallets loaded", len(wallets)), []
    with ProcessPoolExecutor(WORKERS) as workers:
        tasks = [(root, w, at.timestamp()) for w in wallets]
        for table in workers.map(_read, tasks, chunksize=20):
            tables.append(table)
            progress.step()
    return rm.log_of(np.concatenate(tables))


def main() -> None:  # pragma: no cover (local store)
    """Run every experiment, and write the results."""
    from labinacan.progress import Stages

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=study.STAGING, help="the staging store")
    root = parser.parse_args().root
    stages = Stages(4)
    stages.next("Loading the six series")
    earlier = [json.loads(x) for x in wide_study.OUT.read_text().splitlines()]
    at = run_time(earlier)
    contracts, others = load_series(root, at)
    markets, six = (wm.settled_markets(c) for c in (contracts, [*contracts, *others]))
    cutoffs = [markets[0].settled + study.STEP * k for k in range(
        1, (markets[-1].settled - markets[0].settled) // study.STEP + 1)]  # fmt: skip
    stages.next("Loading the wallets' positions")
    addresses = json.loads((root / pulled.WALLETS).read_text())
    wallets = pulled.chosen(addresses, wide_study.counts(six))
    every = load_positions(root, wallets, at)
    own = np.isin(every.market, [positions.market_id(c.market) for c in contracts])
    logs = {BITCOIN: rm.settled_log(markets), SIX: rm.settled_log(six), EVERY: every,
            BRIDGE: every.where(own), OUTSIDE: every.where(every.crypto == 0),
            CRYPTO: every.where(every.crypto == 1),
            POSSIBLE: (sound := rm.possible(every))}  # fmt: skip
    stages.next("Ranking on every market")
    sample = {wallet_id(w) for w in wallets if pulled.sampled(w)}
    lines = study_lines(contracts, markets, cutoffs, logs, sample, earlier)
    stages.next("Writing the results")
    lines.append({"experiment": "sample", "at": at.isoformat(), "wallets": len(wallets),
                  "sampled": len(sample), "records": len(every.known),
                  "markets": len(np.unique(every.market)),
                  "outside crypto": float((every.crypto == 0).mean()),
                  "impossible": len(every.known) - len(sound.known),
                  "dollars": float(sound.dollars.sum())})  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(study.ROOT)}")


if __name__ == "__main__":
    main()
