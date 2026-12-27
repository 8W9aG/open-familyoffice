"""What happens to a pump.fun token after its launch, over every launch of 24 days (#1713).

Two steps, after ``scripts/pumpfun_pull.py``::

    uv run python scripts/pumpfun_study.py tokens            # one row for each token
    uv run python scripts/pumpfun_study.py results --store <folder>

``tokens`` reduces the trades to ``tokens.parquet``, with one row for each launch, and
a bar for each day of the ticker ``PUMPFUN``. ``results`` writes :data:`OUT`: the
launches, the graduations, the returns, who earned what, and the replays. The store has
``observations/fred/DTB3.jsonl``, as on the Modal Volume.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from labinacan.progress import Stages  # noqa: E402
from pumpfun_pull import (  # noqa: E402
    COMMIT,
    EARNED,
    EARNERS,
    END,
    FOLLOW,
    REPO,
    STAGING,
    START,
    connect,
)

from open_familyoffice.memecoins import curve  # noqa: E402
from open_familyoffice.memecoins.curve import Reserves  # noqa: E402
from open_familyoffice.memecoins.replay import DAY, Cohort, Rule, evaluate, replay  # noqa: E402
from open_familyoffice.store.store import Bar, Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "pumpfun.jsonl"
SOL = 30_000_000_000  # the first virtual quote reserve of a coin paired with SOL, in lamports
FIRST_TOKENS = 1_073_000_000_000_000  # the first virtual token reserve of every coin
WAIT = timedelta(seconds=30)  # from the launch, or the graduation, to the purchase
HOLDS = (1, 7, 30)  # days
LAUNCH, GRADUATION = "launch", "graduation"
SLOTS = {LAUNCH: 50_000, GRADUATION: 2_000}  # above the most of any day in the archive
RULES = [Rule(f"buy-each-{what}-{days}d", days, SLOTS[what])
         for what in (LAUNCH, GRADUATION) for days in HOLDS]  # fmt: skip
SOLD_OUT = 0.5  # a creator that sold more than this part of its tokens within a day
AGENT = "BwWK17cbHxwWBKZkUYvzxLcNQ1YVyaFezduWbtm2de6s"  # Mayhem Mode's own trader
QUANTILES = (0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 0.999)
# The groups of wallets, in the order in which a wallet joins the first that fits.
EARNER_GROUPS = ("creator", "mayhem agent", "launch slot", "first 30 seconds", "later",
                 "never bought")  # fmt: skip
DB = duckdb.DuckDBPyConnection
SERIES = Source("pumpfun-archive", "PUMPFUN")


def reduce(db: DB, root: Path) -> None:
    """Reduce the pulled files to tables with one key for each token.

    The tables are ``launches``, ``graduated``, ``trades``, ``swaps`` and ``reserves``. The last
    has the reserves after the last trade of each second, in the units of ``curve.Reserves``.

    Args:
        db: The working database.
        root: The staging folder.
    """
    db.execute("CREATE OR REPLACE MACRO pulled(kind) AS TABLE SELECT * FROM "  # noqa: S608
               f"read_parquet('{root}/' || kind || '/*.parquet', union_by_name=true)")  # fmt: skip
    stages = Stages(5)
    stages.next("launches")
    db.execute(f"""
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
    """, [START, END])  # noqa: S608
    stages.next("graduations")
    db.execute("""
        CREATE OR REPLACE TABLE graduated AS
        SELECT DISTINCT ON (l.id) l.id, g.pool, g.block_time AS moment,
               g.sol_amount::DOUBLE AS quote, g.mint_amount::DOUBLE AS tokens
        FROM pulled('graduate') g JOIN launches l USING (mint) ORDER BY l.id, g.block_time
    """)
    stages.next("curve trades")
    db.execute(f"""
        CREATE OR REPLACE TABLE trades AS
        SELECT DISTINCT l.id, t.block_time AS moment, t.slot, t.tx_index,
               hash(t.trade_user) AS wallet, t.is_buy, t.sol_amount AS quote,
               t.token_amount AS tokens, t.virtual_sol_reserves AS v,
               t.virtual_token_reserves AS n, t.real_sol_reserves AS r, t.fee, t.creator_fee
        FROM pulled('trade') t JOIN launches l USING (mint)
        WHERE l.in_sol AND t.block_time < l.launched + INTERVAL {FOLLOW.days} DAY
    """)  # noqa: S608
    stages.next("pool swaps")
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
    """)  # noqa: S608
    stages.next("reserves")
    # The mean price of a swap in a constant-product pool is the geometric mean of the
    # prices before and after it. That gives the quote reserve after it from its amounts and
    # the pool's product. The product stays as it was at the start: the liquidity of a
    # graduated token is burned, so no one can take it out. The archive doesn't keep the
    # order inside one transaction, so the reserves after it can be those of any of its trades.
    db.execute(f"""
        CREATE OR REPLACE TABLE reserves AS
        WITH pool AS (
            SELECT s.id, s.moment, arg_max(s.is_buy, (s.slot, s.tx_index)) AS is_buy,
                   arg_max(s.quote, (s.slot, s.tx_index))::DOUBLE AS q,
                   arg_max(s.tokens, (s.slot, s.tx_index))::DOUBLE AS n
            FROM swaps s GROUP BY s.id, s.moment),
        after AS (
            SELECT p.id, p.moment, g.quote * g.tokens AS product,
                   CASE WHEN is_buy THEN q ELSE -q END / 2 AS half, q, n
            FROM pool p JOIN graduated g USING (id) WHERE p.moment >= g.moment),
        every AS (
            SELECT id, launched AS moment, 1.0::DOUBLE AS quote, 1.0::DOUBLE AS tokens,
                   0.0::DOUBLE AS real, false AS pooled, 0 AS stage
            FROM launches WHERE in_sol
            UNION ALL
            SELECT id, moment, arg_max(v, (slot, tx_index)) / {SOL}::DOUBLE,
                   arg_max(n, (slot, tx_index)) / {FIRST_TOKENS}::DOUBLE,
                   arg_max(r, (slot, tx_index)) / {SOL}::DOUBLE, false, 1
            FROM trades WHERE v > 0 AND n > 0 GROUP BY id, moment
            UNION ALL
            SELECT g.id, g.moment, g.quote / {SOL}, g.tokens / {FIRST_TOKENS}, g.quote / {SOL},
                   true, 2
            FROM graduated g JOIN launches l USING (id) WHERE l.in_sol AND g.quote > 0
            UNION ALL
            SELECT id, moment, quote / {SOL}, product / quote / {FIRST_TOKENS}, quote / {SOL},
                   true, 3
            FROM (SELECT id, moment, product, half + sqrt(half * half + product * q / n) AS quote
                  FROM after))
        SELECT DISTINCT ON (id, moment) id, moment, quote, tokens, real, pooled FROM every
        ORDER BY id, moment, stage DESC
    """)  # noqa: S608


def summarise(db: DB, root: Path) -> None:
    """Write one row for each token to ``tokens.parquet``.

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
        pooled AS (SELECT id, count(*) AS swaps, sum(quote) / 1e9 AS pool_sol, max(moment) AS last_swap
                   FROM swaps GROUP BY id),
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
    """)  # noqa: S608
    db.execute(f"COPY tokens TO '{root}/tokens.parquet' (FORMAT parquet, COMPRESSION zstd)")


def bars(db: DB) -> list[Bar]:
    """One bar for each day of the span, for the ticker ``PUMPFUN``.

    Args:
        db: The working database.

    Returns:
        The bars. Each one is public at the end of its day, which ``known`` states.
    """
    found = rows(db, f"""
        WITH days AS (
            SELECT date_trunc('day', launched) AS day, count(*) AS launches,
                   count(*) FILTER (mayhem) AS mayhem_launches FROM launches GROUP BY day),
        done AS (SELECT date_trunc('day', block_time) AS day, count(DISTINCT mint) AS graduations
                 FROM pulled('graduate') GROUP BY day),
        volume AS (
            SELECT date_trunc('day', block_time) AS day, sum(sol_amount) / 1e9 AS curve_sol
            FROM (SELECT DISTINCT * FROM pulled('trade'))
            WHERE virtual_sol_reserves > 0 AND trade_user <> '{AGENT}' GROUP BY day)
        SELECT day, launches, mayhem_launches, coalesce(graduations, 0) AS graduations,
               coalesce(curve_sol, 0) AS curve_sol
        FROM days LEFT JOIN done USING (day) LEFT JOIN volume USING (day) ORDER BY day
    """)  # noqa: S608
    return [Bar(r["day"].isoformat(), {"known": (r["day"] + DAY).timestamp(),
                                       **{k: float(v) for k, v in r.items() if k != "day"}})
            for r in found]  # fmt: skip


def tokens(root: Path) -> None:
    """Run the first step.

    Args:
        root: The staging folder.
    """
    with connect(root.parents[1] / "work.duckdb") as db:
        reduce(db, root)
        summarise(db, root)
        Store(root.parents[1]).record(SERIES, bars(db), datetime.now(UTC))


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


class Fills:
    """What a purchase of every token gives, at each later time.

    Attributes:
        days: The midnight before each purchase.
        mayhem: Whether each token is in Mayhem Mode.
        bought: Whether each purchase could be made.
        causal: Whether no reserves were read from after the time that they are for.
    """

    def __init__(self, db: DB, what: str) -> None:
        """Buy every token.

        Args:
            db: The working database.
            what: :data:`LAUNCH` or :data:`GRADUATION`.
        """
        self.db = db
        self.causal = True
        base = "l.launched" if what == LAUNCH else "g.moment"
        db.execute(f"""
            CREATE OR REPLACE TEMP TABLE entries AS
            SELECT l.id, l.mayhem, {base} + INTERVAL {WAIT.seconds} SECOND AS moment
            FROM launches l LEFT JOIN graduated g USING (id)
            WHERE l.in_sol AND {base} >= ? AND {base} < ?
        """, [START, END - WAIT])  # noqa: S608
        found = db.execute("SELECT mayhem, epoch(date_trunc('day', moment))::BIGINT AS day "
                           "FROM entries ORDER BY id").fetchnumpy()  # fmt: skip
        self.mayhem = np.asarray(found["mayhem"], dtype=bool)
        self.days = np.asarray(found["day"], dtype=np.int64)
        self.amount, self.cost = curve.buy(self.reserves("moment"))
        self.bought = np.isfinite(self.amount)

    def reserves(self, when: str) -> Reserves:
        """The reserves of every token at a time.

        Args:
            when: The time, as an expression over the table ``entries``.

        Returns:
            The last reserves at or before it, in the order of the entries.
        """
        found = self.db.execute(f"""
            SELECT r.quote, r.tokens, r.real, r.pooled, r.moment <= e.moment AS known
            FROM (SELECT id, {when} AS moment FROM entries) e
            ASOF JOIN reserves r ON e.id = r.id AND e.moment >= r.moment ORDER BY e.id
        """).fetchnumpy()  # noqa: S608
        self.causal = self.causal and bool(np.all(found["known"]))
        quote, tokens, real = (np.asarray(found[k], dtype=np.float64)
                               for k in ("quote", "tokens", "real"))  # fmt: skip
        return Reserves(quote, tokens, real, np.asarray(found["pooled"], dtype=np.bool_))

    def worth(self, when: str) -> curve.Floats:
        """What each holding gives when it is sold at a time.

        Args:
            when: The time, as an expression over the table ``entries``.

        Returns:
            The proceeds after fees, as a multiple of the cost.
        """
        return curve.sell(self.reserves(when), self.amount) / self.cost

    def sold(self, days: int) -> curve.Floats:
        """What each holding gives after a number of days.

        Args:
            days: The days from the purchase.

        Returns:
            The proceeds, as :meth:`worth` gives them.
        """
        return self.worth(f"moment + INTERVAL {days} DAY")

    def midnight(self, nights: int) -> curve.Floats:
        """What each holding is worth at a midnight after its purchase.

        Args:
            nights: Which midnight.

        Returns:
            The proceeds of a sale then, as :meth:`worth` gives them.
        """
        return self.worth(f"date_trunc('day', moment) + INTERVAL {nights} DAY")


def spread(multiples: curve.Floats, days: Any) -> dict[str, Any]:
    """The distribution of what one unit of cost became.

    Args:
        multiples: What each holding gave, as a multiple of its cost.
        days: The day of each purchase.

    Returns:
        The mean with its standard error, the quantiles and the shares. The error comes from the
        means of the days, because tokens of one day aren't independent.
    """
    ordered = np.sort(multiples)
    top = max(1, len(ordered) // 1000)
    daily = [float(multiples[days == d].mean()) for d in np.unique(days)]
    return {
        "count": len(ordered), "mean": float(ordered.mean()),
        "error": statistics.stdev(daily) / math.sqrt(len(daily)) if len(daily) > 1 else None,
        "mean_without_top_0.1pct": float(ordered[:-top].mean()) if len(ordered) > top else None,
        "quantiles": {str(q): float(np.quantile(ordered, q)) for q in QUANTILES},
        "highest": float(ordered[-1]), "made_money": float((ordered > 1).mean()),
        "lost_90pct": float((ordered < 0.1).mean()),
    }  # fmt: skip


def returns(db: DB, bills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The returns of every rule, and its replay.

    Args:
        db: The working database.
        bills: DTB3's stored lines.

    Returns:
        A line for each rule and group of tokens, then a line for each rule's replay.
    """
    lines, runs, causal = [], [], True
    end = END + (max(HOLDS) + 2) * DAY
    stages = Stages(2)
    for what in (LAUNCH, GRADUATION):
        stages.next(what)
        fills = Fills(db, what)
        marks = [fills.midnight(n) for n in range(1, max(HOLDS) + 1)]
        for rule in RULES:
            if what not in rule.name:
                continue
            sold = fills.sold(rule.days)
            for group, picked in (("all", fills.bought),
                                  ("ordinary", fills.bought & ~fills.mayhem),
                                  ("mayhem", fills.bought & fills.mayhem)):  # fmt: skip
                if picked.any():
                    lines.append({"kind": "returns", "rule": rule.name, "group": group,
                                  "refused": int((~fills.bought).sum()),
                                  **spread(sold[picked], fills.days[picked])})  # fmt: skip
            cohorts = []
            for day in np.unique(fills.days):
                own = fills.bought & (fills.days == day)
                if own.any():
                    cohorts.append(Cohort(
                        datetime.fromtimestamp(int(day), START.tzinfo), int(own.sum()),
                        tuple(float(m[own].mean()) for m in marks[: rule.days]),
                        float(sold[own].mean())))  # fmt: skip
            runs.append(replay(rule, cohorts, START, end, bills))
        causal = causal and fills.causal
    for n, rule in enumerate(RULES):
        ev = evaluate(RULES, runs, n, end, causal)
        lines.append({
            "kind": "replay", "rule": rule.name, "start": START.isoformat(),
            "end": end.isoformat(), "bought": runs[n].bought, "trials": len(RULES),
            "total": math.prod(1 + r for r in runs[n].returns) - 1, "verdict": ev.verdict,
            "failed": [c.name for c in ev.checks if not c.passed],
            "metrics": {name: found.value for name, found in ev.metrics.items()},
        })  # fmt: skip
    return lines


def counts(db: DB) -> list[dict[str, Any]]:
    """The launches and what became of them.

    Args:
        db: The working database.

    Returns:
        A line for each group of tokens, and a line for each day.
    """
    groups = {"all": "true", "ordinary, in SOL": "in_sol AND NOT mayhem",
              "mayhem, in SOL": "in_sol AND mayhem", "not in SOL": "NOT in_sol"}  # fmt: skip
    lines = []
    for group, where in groups.items():
        lines += rows(db, f"""
            SELECT 'tokens' AS kind, '{group}' AS "group", count(*) AS launches,
                   count(*) FILTER (NOT archived) AS missed_by_archive,
                   count(graduated) AS graduated, count(graduated) / count(*) AS graduated_share,
                   count(*) FILTER (graduated < launched + INTERVAL 1 MINUTE)
                       AS graduated_in_a_minute,
                   count(*) FILTER (graduated < launched + INTERVAL 1 DAY) AS graduated_in_a_day,
                   count(*) FILTER (graduated IS NOT NULL AND pool_first_sol < 80)
                       AS graduated_below_80_sol,
                   count(*) FILTER (trades = 0) AS untraded,
                   count(*) FILTER (last_trade < launched + INTERVAL 1 HOUR)
                       AS last_trade_in_an_hour,
                   count(*) FILTER (last_trade < launched + INTERVAL 1 DAY)
                       AS last_trade_in_a_day,
                   count(*) FILTER (creator_bought > 0) AS creator_bought,
                   count(*) FILTER (creator_sold_1d > {SOLD_OUT} * creator_bought
                                    AND creator_bought > 0) AS creator_sold_most,
                   median(peak) AS median_peak, count(*) FILTER (peak >= 10) AS peak_10x,
                   median(final) AS median_final, count(*) FILTER (final < 1.1) AS final_at_launch
            FROM tokens WHERE {where}
        """)  # noqa: S608
    return lines + rows(db, """
        SELECT 'day' AS kind, strftime(launched, '%Y-%m-%d') AS day, count(*) AS launches,
               count(*) FILTER (mayhem) AS mayhem, count(graduated) AS graduated,
               count(graduated) FILTER (NOT mayhem) AS graduated_ordinary,
               sum(curve_sol) AS curve_sol, sum(pool_sol) AS pool_sol
        FROM tokens GROUP BY day ORDER BY day
    """)


def wash(db: DB) -> list[dict[str, Any]]:
    """The part of the volume in which one wallet bought and sold a token in the same slot.

    Args:
        db: The working database.

    Returns:
        A line for the curve and one for the pools. The pools' line has only the swaps whose
        trader was kept.
    """
    return [line for table, kept in (("trades", f"wallet <> hash('{AGENT}')"), ("swaps", "named"))
            for line in rows(db, f"""
                SELECT 'wash' AS kind, '{"curve" if table == "trades" else "pool"}' AS market,
                       sum(quote) / 1e9 AS volume_sol,
                       sum(quote) FILTER (buys > 0 AND buys < n) / sum(quote) AS share
                FROM (SELECT sum(quote) AS quote, count(*) AS n, count(*) FILTER (is_buy) AS buys
                      FROM {table} WHERE {kept} GROUP BY id, wallet, slot)
            """)]  # fmt: skip # noqa: S608


def earners(db: DB) -> list[dict[str, Any]]:
    """Who made money on the launches before :data:`EARNERS`, in the days after each launch.

    A wallet's gain is what it sold for, less what it paid, with the fees of the curve, and with
    the tokens that it still has at their price then. A creator also gets the creator fee.

    Args:
        db: The working database.

    Returns:
        A line for each group of wallets.
    """
    db.execute(f"""
        CREATE OR REPLACE TEMP TABLE flows AS
        WITH picked AS (SELECT * FROM launches WHERE in_sol AND launched < ?),
        acts AS (
            SELECT t.id, wallet, is_buy, quote, tokens, fee + creator_fee AS fees, slot, moment
            FROM trades t WHERE id IN (SELECT id FROM picked)
            UNION ALL
            SELECT id, wallet, is_buy, quote, tokens, 0, slot, moment
            FROM swaps WHERE named AND id IN (SELECT id FROM picked)),
        ends AS (
            SELECT e.id, r.quote * {SOL} / (r.tokens * {FIRST_TOKENS}) AS price
            FROM (SELECT id, launched + INTERVAL {EARNED.days} DAY AS moment FROM picked) e
            ASOF JOIN reserves r ON e.id = r.id AND e.moment >= r.moment),
        each AS (
            SELECT a.id, a.wallet, any_value(p.maker) AS maker, any_value(p.signer) AS signer,
                   sum(CASE WHEN is_buy THEN -quote - fees ELSE quote - fees END) AS cash,
                   sum(CASE WHEN is_buy THEN tokens ELSE -tokens END)::DOUBLE AS left_over,
                   sum(quote + fees) FILTER (is_buy) AS spent,
                   min(a.slot) FILTER (is_buy) - any_value(p.slot) AS slots,
                   min(a.moment) FILTER (is_buy) - any_value(p.launched) AS waited
            FROM acts a JOIN picked p USING (id)
            WHERE a.moment < p.launched + INTERVAL {EARNED.days} DAY GROUP BY a.id, a.wallet)
        SELECT CASE WHEN wallet IN (maker, signer) THEN 'creator'
                    WHEN wallet = hash('{AGENT}') THEN 'mayhem agent'
                    WHEN slots IS NULL THEN 'never bought'
                    WHEN slots <= 0 THEN 'launch slot'
                    WHEN waited <= INTERVAL {WAIT.seconds} SECOND THEN 'first 30 seconds'
                    ELSE 'later' END AS "group",
               coalesce(spent, 0) / 1e9 AS spent,
               (cash + greatest(left_over, 0) * price * {1 - curve.FEE}) / 1e9 AS gain
        FROM each JOIN ends USING (id)
    """, [EARNERS])  # noqa: S608
    found = {r["group"]: r for r in rows(db, """
        SELECT 'earners' AS kind, "group", count(*) AS positions, sum(spent) AS spent_sol,
               sum(gain) AS gain_sol, median(gain) AS median_gain_sol,
               count(*) FILTER (gain > 0) / count(*) AS made_money
        FROM flows GROUP BY "group"
    """)}  # fmt: skip
    fees = rows(db, f"""
        SELECT 'fees' AS kind, count(DISTINCT id) AS tokens, sum(fee) / 1e9 AS platform_sol,
               sum(creator_fee) / 1e9 AS creator_sol
        FROM trades t JOIN launches l USING (id)
        WHERE l.launched < ? AND t.moment < l.launched + INTERVAL {EARNED.days} DAY
    """, [EARNERS])  # noqa: S608
    return [found[g] for g in EARNER_GROUPS if g in found] + fees


def checked(db: DB, root: Path) -> dict[str, Any]:
    """How the archive's launches compare with the chain's list.

    Args:
        db: The working database.
        root: The staging folder.

    Returns:
        The line of the results.
    """
    return rows(db, f"""
        WITH chain AS (SELECT DISTINCT signature FROM read_json('{root}/chain/*.jsonl') WHERE ok),
        archive AS (SELECT DISTINCT signature FROM pulled('create')
                    WHERE block_time >= ? AND block_time < ?),
        missed AS (SELECT signature, len(launches) AS n FROM read_json('{root}/missed.jsonl'))
        SELECT 'chain' AS kind, '{REPO}' AS archive, '{COMMIT}' AS "commit",
               (SELECT count(*) FROM chain) AS on_chain, (SELECT count(*) FROM archive) AS archived,
               (SELECT count(*) FROM archive ANTI JOIN chain USING (signature)) AS not_on_chain,
               (SELECT sum(n) FROM missed) AS missed_launches,
               (SELECT count(*) FROM missed WHERE n = 0) AS not_launches
    """, [START, END])[0]  # noqa: S608


def results(root: Path, store: Store, out: Path) -> None:
    """Run the second step.

    Args:
        root: The staging folder.
        store: The store with the bill rate.
        out: The file to write.
    """
    with connect(root.parents[1] / "work.duckdb") as db:
        lines = [checked(db, root), *counts(db), *wash(db), *earners(db),
                 *returns(db, store.records(Source("fred", "DTB3")))]  # fmt: skip
    out.write_text("".join(json.dumps(line) + "\n" for line in lines))


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("tokens", "results"))
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging folder")
    parser.add_argument("--store", type=Path, help="the store's folder")
    parser.add_argument("--out", type=Path, default=OUT, help="the file to write")
    args = parser.parse_args(argv)
    if args.step == "tokens":
        tokens(args.root)
    elif args.store is None:
        parser.error("results needs --store")
    else:
        results(args.root, Store(args.store), args.out)


if __name__ == "__main__":
    main()
