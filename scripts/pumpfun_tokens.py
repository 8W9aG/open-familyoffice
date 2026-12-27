"""Reduce pump.fun's pulled files to one row for each token (#1713).

It runs after ``scripts/pumpfun_pull.py`` and before ``scripts/pumpfun_study.py``::

    uv run python scripts/pumpfun_tokens.py

It writes three files, and a bar for each day of the ticker ``PUMPFUN``:

- ``tokens.parquet``: one row for each launch.
- ``chain.parquet``: the chain's own list of the launches.
- ``trades.parquet``: the trades of some tokens.

The tables stay in a working database (:func:`database`), which the study reads.
"""

# ruff: noqa: S608  # the queries hold only this file's constants and local paths

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from labinacan.progress import Stages  # noqa: E402
from pumpfun_pull import END, FOLLOW, STAGING, START, connect  # noqa: E402

from open_familyoffice.memecoins.replay import DAY  # noqa: E402
from open_familyoffice.store.store import Bar, Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

SOL = 30_000_000_000  # the first virtual quote reserve of a coin paired with SOL, in lamports
FIRST_TOKENS = 1_073_000_000_000_000  # the first virtual token reserve of every coin
AGENT = "BwWK17cbHxwWBKZkUYvzxLcNQ1YVyaFezduWbtm2de6s"  # Mayhem Mode's own trader
SERIES = Source("pumpfun-archive", "PUMPFUN")
SAMPLE = 100  # the trades of one token in this many are kept, whether it graduates or not
PARTS = 16  # of the tokens, which are reduced one part after another
DB = duckdb.DuckDBPyConnection


def database(root: Path) -> Path:
    """The working database of a staging folder. It isn't uploaded.

    Args:
        root: The staging folder.

    Returns:
        Its path.
    """
    return root.parents[1] / "work.duckdb"


def rows(db: DB, sql: str, args: Sequence[Any] = ()) -> list[dict[str, Any]]:
    """A query's rows.

    Args:
        db: The working database.
        sql: The query.
        args: Its arguments.

    Returns:
        One dict for each row.
    """
    found = db.execute(sql, list(args))
    names = [d[0] for d in found.description or ()]
    return [dict(zip(names, r, strict=True)) for r in found.fetchall()]


def launched(db: DB, root: Path) -> None:
    """Every launch of the span, from the archive and from the ones that it missed.

    Args:
        db: The working database.
        root: The staging folder.
    """
    query = f"""
        CREATE OR REPLACE TABLE launches AS
        WITH missed AS (
            SELECT unnest(launches) AS l FROM read_json('{root}/missed.jsonl', columns={{
                'signature': 'VARCHAR', 'launches': 'STRUCT(block_time TIMESTAMPTZ,
                slot BIGINT, mint VARCHAR, creator VARCHAR, tx_signer VARCHAR,
                token_name VARCHAR, symbol VARCHAR, virtual_sol_reserves BIGINT,
                virtual_token_reserves BIGINT, is_mayhem_mode BOOLEAN)[]'}})),
        every AS (
            SELECT mint, block_time, slot, creator, tx_signer, token_name, symbol,
                   is_mayhem_mode, virtual_sol_reserves, true AS archived
            FROM pulled('create')
            UNION ALL
            SELECT l.mint, l.block_time, l.slot, l.creator, l.tx_signer, l.token_name,
                   l.symbol, l.is_mayhem_mode, l.virtual_sol_reserves, false FROM missed),
        one AS (
            SELECT DISTINCT ON (mint) * FROM every
            WHERE block_time >= ? AND block_time < ? ORDER BY mint, archived DESC)
        SELECT row_number() OVER (ORDER BY slot, mint)::INTEGER AS id, mint,
               block_time AS launched, slot, creator, hash(creator) AS maker,
               hash(tx_signer) AS signer, token_name AS name, symbol,
               coalesce(is_mayhem_mode, false) AS mayhem,
               virtual_sol_reserves = {SOL} AS in_sol, archived
        FROM one
    """
    # The archive repeats some files, so each token is kept once. A token that is in both sources
    # keeps the archive's row.
    db.execute(query, [START, END])


def graduated(db: DB) -> None:
    """The first graduation of each launch.

    Args:
        db: The working database.
    """
    db.execute("""
        CREATE OR REPLACE TABLE graduated AS
        SELECT DISTINCT ON (l.id) l.id, g.pool, g.block_time AS moment,
               g.sol_amount::DOUBLE AS quote, g.mint_amount::DOUBLE AS tokens
        FROM pulled('graduate') g JOIN launches l USING (mint) ORDER BY l.id, g.block_time
    """)


def traded(db: DB) -> None:
    """The trades on the curves of the coins paired with SOL.

    Args:
        db: The working database.
    """
    db.execute(f"""
        CREATE OR REPLACE TABLE trades AS
        SELECT DISTINCT l.id, t.block_time AS moment, t.slot, t.tx_index,
               hash(t.trade_user) AS wallet, t.is_buy, t.sol_amount AS quote,
               t.token_amount AS tokens, t.virtual_sol_reserves AS v,
               t.virtual_token_reserves AS n, t.real_sol_reserves AS r, t.fee, t.creator_fee
        FROM pulled('trade') t JOIN launches l USING (mint)
        WHERE l.in_sol AND t.block_time < l.launched + INTERVAL {FOLLOW.days} DAY
    """)


def swapped(db: DB) -> None:
    """The swaps in the pools of the graduated coins, with the time of each slot.

    Args:
        db: The working database.
    """
    db.execute("""
        CREATE OR REPLACE TABLE slots AS
        SELECT slot, min(block_time) AS moment FROM pulled('trade') GROUP BY slot
    """)
    db.execute(f"""
        CREATE OR REPLACE TABLE swaps AS
        SELECT s.*, t.moment FROM (
            SELECT DISTINCT g.id, s.slot, s.tx_index, hash(s.trader) AS wallet,
                   s.trader IS NOT NULL AS named, s.is_buy, s.quote_amount AS quote,
                   s.token_amount AS tokens
            FROM pulled('swap') s JOIN graduated g USING (pool) JOIN launches l USING (id)
            WHERE l.in_sol AND s.quote_amount > 0 AND s.token_amount > 0) s
        ASOF JOIN slots t ON s.slot >= t.slot JOIN launches l USING (id)
        WHERE t.moment < l.launched + INTERVAL {FOLLOW.days} DAY
    """)


def reserved(db: DB) -> None:
    """The reserves after the last trade of each second.

    The archive doesn't keep the order of the trades inside one transaction. After several buys,
    the last one left the fewest tokens, and after several sales the most. So those are taken.

    The mean price of a swap in a constant-product pool is the geometric mean of the prices
    before and after it. That gives the quote reserve after it from its amounts and the pool's
    product. The product stays as it was at the start: the liquidity of a graduated token is
    burned, so no one can take it out.

    Args:
        db: The working database.
    """
    db.execute("CREATE OR REPLACE TABLE reserves (id INTEGER, moment TIMESTAMPTZ, quote DOUBLE, "
               "tokens DOUBLE, real DOUBLE, pooled BOOLEAN)")  # fmt: skip
    for part in range(PARTS):  # hundreds of millions of trades don't fit in memory at once
        db.execute(f"""
            INSERT INTO reserves
            WITH swapped AS (
                SELECT id, moment, unnest(arg_max({{'q': quote::DOUBLE, 'n': tokens::DOUBLE,
                       'half': CASE WHEN is_buy THEN quote ELSE -quote END / 2}},
                       (slot, tx_index, is_buy, quote)))
                FROM swaps WHERE id % {PARTS} = {part} GROUP BY id, moment),
            after AS (
                SELECT s.id, s.moment, g.quote * g.tokens AS product,
                       half + sqrt(half * half + g.quote * g.tokens * q / n) AS quote
                FROM swapped s JOIN graduated g USING (id) WHERE s.moment >= g.moment),
            traded AS (
                SELECT id, moment, unnest(arg_max({{'v': v, 'n': n, 'r': r}},
                       (slot, tx_index, CASE WHEN is_buy THEN -n ELSE n END)))
                FROM trades WHERE id % {PARTS} = {part} AND v > 0 AND n > 0 GROUP BY id, moment),
            every AS (
                SELECT id, launched AS moment, 1.0::DOUBLE AS quote, 1.0::DOUBLE AS tokens,
                       0.0::DOUBLE AS real, false AS pooled, 0 AS stage
                FROM launches WHERE in_sol AND id % {PARTS} = {part}
                UNION ALL
                SELECT id, moment, v / {SOL}::DOUBLE, n / {FIRST_TOKENS}::DOUBLE,
                       r / {SOL}::DOUBLE, false, 1 FROM traded
                UNION ALL
                SELECT g.id, g.moment, g.quote / {SOL}, g.tokens / {FIRST_TOKENS},
                       g.quote / {SOL}, true, 2
                FROM graduated g JOIN launches l USING (id)
                WHERE l.in_sol AND g.quote > 0 AND g.id % {PARTS} = {part}
                UNION ALL
                SELECT id, moment, quote / {SOL}, product / quote / {FIRST_TOKENS},
                       quote / {SOL}, true, 3 FROM after)
            SELECT DISTINCT ON (id, moment) id, moment, quote, tokens, real, pooled
            FROM every ORDER BY id, moment, stage DESC
        """)


def reduce(db: DB, root: Path) -> None:
    """Reduce the pulled files to tables with one key for each token.

    The tables are ``launches``, ``graduated``, ``trades``, ``swaps`` and ``reserves``. The last
    has the reserves after the last trade of each second, in the units of ``curve.Reserves``.

    Args:
        db: The working database.
        root: The staging folder.
    """
    db.execute("CREATE OR REPLACE MACRO pulled(kind) AS TABLE SELECT * FROM "
               f"read_parquet('{root}/' || kind || '/*.parquet', union_by_name=true)")  # fmt: skip
    stages = Stages(5)
    stages.next("launches")
    launched(db, root)
    stages.next("graduations")
    graduated(db)
    stages.next("curve trades")
    traded(db)
    stages.next("pool swaps")
    swapped(db)
    stages.next("reserves")
    reserved(db)


def summarise(db: DB, root: Path) -> None:
    """Write one row for each token, and one for each launch that the chain lists.

    Args:
        db: The working database.
        root: The staging folder.
    """
    db.execute(f"""
        CREATE OR REPLACE TABLE tokens AS
        WITH traded AS (
            SELECT id, count(*) AS trades, count(DISTINCT wallet) AS wallets,
                   sum(quote) / 1e9 AS curve_sol, max(moment) AS last_curve_trade
            FROM trades WHERE wallet <> hash('{AGENT}') GROUP BY id),
        made AS (
            SELECT t.id, sum(t.tokens) FILTER (t.is_buy) AS bought,
                   sum(t.tokens) FILTER (NOT t.is_buy AND t.moment < l.launched + INTERVAL 1 DAY)
                       AS sold
            FROM trades t JOIN launches l USING (id)
            WHERE t.wallet IN (l.maker, l.signer) GROUP BY t.id),
        pooled AS (SELECT id, count(*) AS swaps, sum(quote) / 1e9 AS pool_sol,
                          max(moment) AS last_swap FROM swaps GROUP BY id),
        price AS (SELECT id, max(quote / tokens) AS peak, arg_max(quote / tokens, moment) AS final
                  FROM reserves GROUP BY id)
        SELECT l.id, l.mint, l.name, l.symbol, l.creator, l.launched, l.mayhem, l.in_sol,
               l.archived, g.moment AS graduated, g.pool, g.quote / 1e9 AS pool_first_sol,
               coalesce(trades, 0) AS trades, coalesce(wallets, 0) AS wallets,
               coalesce(curve_sol, 0) AS curve_sol, coalesce(swaps, 0) AS swaps,
               coalesce(pool_sol, 0) AS pool_sol,
               greatest(l.launched, last_curve_trade, last_swap) AS last_trade, peak, final,
               coalesce(bought, 0) / 1e6 AS creator_bought,
               coalesce(sold, 0) / 1e6 AS creator_sold_1d
        FROM launches l LEFT JOIN graduated g USING (id) LEFT JOIN traded USING (id)
        LEFT JOIN made USING (id) LEFT JOIN pooled USING (id) LEFT JOIN price USING (id)
        ORDER BY l.id
    """)
    db.execute(f"COPY tokens TO '{root}/tokens.parquet' (FORMAT parquet, COMPRESSION zstd)")
    # The chain's list has the launches that the archive missed, by their signature and time. A few
    # of its lines are pools that people made, not launches.
    db.execute(f"""
        COPY (SELECT signature, to_timestamp(any_value(time)) AS launched,
                     signature IN (SELECT signature FROM pulled('create')) AS archived
              FROM read_json('{root}/chain/*.jsonl') WHERE ok GROUP BY signature
              ORDER BY launched, signature)
        TO '{root}/chain.parquet' (FORMAT parquet, COMPRESSION zstd)
    """)


def sampled(db: DB, root: Path) -> None:
    """Write the curve trades of the graduated tokens and of a random sample to ``trades.parquet``.

    Its ``id`` is the one in ``tokens.parquet``. The other trades stay in the public archive.

    Args:
        db: The working database.
        root: The staging folder.
    """
    db.execute(f"""
        COPY (SELECT id, moment, slot, tx_index, wallet, is_buy, quote, tokens, fee, creator_fee
              FROM trades JOIN tokens t USING (id)
              WHERE t.graduated IS NOT NULL OR hash(t.mint) % {SAMPLE} = 0
              ORDER BY id, slot, tx_index)
        TO '{root}/trades.parquet' (FORMAT parquet, COMPRESSION zstd)
    """)


def bars(db: DB, root: Path) -> list[Bar]:
    """One bar for each day of the span, for the ticker ``PUMPFUN``.

    Args:
        db: The working database.
        root: The staging folder.

    Returns:
        The bars. Each one is public at the end of its day, which ``known`` states.
    """
    found = rows(
        db,
        f"""
        WITH days AS (
            SELECT date_trunc('day', launched) AS day, count(*) AS launches
            FROM read_parquet('{root}/chain.parquet') WHERE launched >= ? GROUP BY day),
        done AS (SELECT date_trunc('day', block_time) AS day, count(DISTINCT mint) AS graduations
                 FROM pulled('graduate') GROUP BY day),
        volume AS (
            SELECT date_trunc('day', block_time) AS day, sum(sol_amount) / 1e9 AS curve_sol
            FROM (SELECT DISTINCT * FROM pulled('trade'))
            WHERE virtual_sol_reserves > 0 AND trade_user <> '{AGENT}' GROUP BY day)
        SELECT day, launches, coalesce(graduations, 0) AS graduations,
               coalesce(curve_sol, 0) AS curve_sol
        FROM days LEFT JOIN done USING (day) LEFT JOIN volume USING (day) ORDER BY day
    """,
        [START],
    )
    return [Bar(r["day"].isoformat(), {"known": (r["day"] + DAY).timestamp(),
                                       **{k: float(v) for k, v in r.items() if k != "day"}})
            for r in found]  # fmt: skip


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging folder")
    root = parser.parse_args(argv).root
    with connect(database(root)) as db:
        reduce(db, root)
        summarise(db, root)
        sampled(db, root)
        Store(root.parents[1]).record(SERIES, bars(db, root), datetime.now(UTC))


if __name__ == "__main__":
    main()
