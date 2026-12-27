"""What happens to a pump.fun token after its launch, over every launch of 24 days (#1713).

It runs after ``scripts/pumpfun_pull.py`` and ``scripts/pumpfun_tokens.py``::

    uv run python scripts/pumpfun_study.py --store <folder>

It writes :data:`OUT`: the launches, the graduations, the returns, who earned what, and the
replays. The store has ``observations/fred/DTB3.jsonl``, as on the Modal Volume.
"""

# ruff: noqa: S608  # the queries hold only this file's constants and local paths

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from labinacan.progress import Stages  # noqa: E402
from pumpfun_pull import (  # noqa: E402
    COMMIT,
    EARNED,
    EARNERS,
    END,
    REPO,
    STAGING,
    START,
    connect,
)
from pumpfun_tokens import AGENT, DB, SOL, database, rows  # noqa: E402

from open_familyoffice.memecoins import curve  # noqa: E402
from open_familyoffice.memecoins.curve import Reserves  # noqa: E402
from open_familyoffice.memecoins.replay import DAY, Cohort, Rule, evaluate, replay  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "pumpfun.jsonl"
WAIT = timedelta(seconds=30)  # from the launch, or the graduation, to the purchase
HOLDS = (1, 7, 30)  # days
LAUNCH, GRADUATION = "launch", "graduation"
SLOTS = {LAUNCH: 50_000, GRADUATION: 2_000}  # above the most of any day in the archive
RULES = [Rule(f"buy-each-{what}-{days}d", days, SLOTS[what])
         for what in (LAUNCH, GRADUATION) for days in HOLDS]  # fmt: skip
SOLD_OUT = 0.5  # a creator that sold more than this part of its tokens within a day
QUANTILES = (0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 0.999)
# The groups of wallets, in the order in which a wallet joins the first that fits.
EARNER_GROUPS = ("creator", "mayhem agent", "launch slot", "first 30 seconds", "later",
                 "never bought")  # fmt: skip


class Fills:
    """What a purchase of every token gives, at each later time.

    Attributes:
        days: The midnight before each purchase.
        mayhem: Whether each token is in Mayhem Mode.
        amount: The tokens that each purchase gives.
        bought: Whether each purchase could be made.
        causal: Whether no reserves were read from after the time that they are for.
    """

    def __init__(self, db: DB, what: str) -> None:
        """Buy every token, and look up its reserves at each time that the study needs.

        A launch that the archive missed isn't bought: its first trades are missing too.

        Args:
            db: The working database.
            what: :data:`LAUNCH` or :data:`GRADUATION`.
        """
        base = "l.launched" if what == LAUNCH else "g.moment"
        db.execute(
            f"""
            CREATE OR REPLACE TEMP TABLE entries AS
            SELECT l.id, l.mayhem, {base} + INTERVAL {WAIT.seconds} SECOND AS moment
            FROM launches l LEFT JOIN graduated g USING (id)
            WHERE l.in_sol AND l.archived AND {base} >= ? AND {base} < ?
        """,
            [START, END - WAIT],
        )
        found = db.execute("SELECT mayhem, epoch(date_trunc('day', moment))::BIGINT AS day "
                           "FROM entries ORDER BY id").fetchnumpy()  # fmt: skip
        self.mayhem = np.asarray(found["mayhem"], dtype=bool)
        self.days = np.asarray(found["day"], dtype=np.int64)
        # One join for all the times: each one reads every reserve of the span.
        sales = [f"moment + INTERVAL {n} DAY" for n in HOLDS]
        nights = [f"date_trunc('day', moment) + INTERVAL {n + 1} DAY" for n in range(max(HOLDS))]
        found = db.execute(f"""
            SELECT r.quote, r.tokens, r.real, r.pooled, r.moment <= e.moment AS known
            FROM (SELECT id, unnest(range({1 + len(sales) + len(nights)})) AS part,
                         unnest([{", ".join(["moment", *sales, *nights])}]) AS moment
                  FROM entries) e
            ASOF JOIN reserves r ON e.id = r.id AND e.moment >= r.moment ORDER BY e.part, e.id
        """).fetchnumpy()
        self.causal = bool(np.all(found["known"]))
        quote, tokens, real = (
            np.asarray(found[k], dtype=np.float64).reshape(-1, len(self.days))
            for k in ("quote", "tokens", "real"))  # fmt: skip
        pooled = np.asarray(found["pooled"], dtype=np.bool_).reshape(quote.shape)
        self._at = [Reserves(*row) for row in zip(quote, tokens, real, pooled, strict=True)]
        self.amount, self.cost = curve.buy(self._at[0])
        self.bought = np.isfinite(self.amount)

    def _worth(self, part: int) -> curve.Floats:
        """What each holding gives when it is sold at one of the times.

        Args:
            part: The place of the time among the ones that were looked up.

        Returns:
            The proceeds after fees, as a multiple of the cost.
        """
        return curve.sell(self._at[part], self.amount) / self.cost

    def sold(self, days: int) -> curve.Floats:
        """What each holding gives after a number of days.

        Args:
            days: The days from the purchase, one of :data:`HOLDS`.

        Returns:
            The proceeds after fees, as a multiple of the cost.
        """
        return self._worth(1 + HOLDS.index(days))

    def midnight(self, nights: int) -> curve.Floats:
        """What each holding is worth at a midnight after its purchase.

        Args:
            nights: Which midnight, from 1.

        Returns:
            The proceeds of a sale then, as :meth:`sold` gives them.
        """
        return self._worth(len(HOLDS) + nights)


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
        lines += rows(
            db,
            f"""
            SELECT 'tokens' AS kind, '{group}' AS "group", count(*) AS launches,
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
            FROM tokens WHERE archived AND {where}
        """,
        )
    return lines + rows(
        db,
        """
        SELECT 'day' AS kind, strftime(launched, '%Y-%m-%d') AS day, count(*) AS launches,
               count(*) FILTER (mayhem) AS mayhem, count(graduated) AS graduated,
               count(graduated) FILTER (NOT mayhem) AS graduated_ordinary,
               sum(curve_sol) AS curve_sol, sum(pool_sol) AS pool_sol
        FROM tokens WHERE archived GROUP BY day ORDER BY day
    """,
    )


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
            """)]  # fmt: skip


def flows(db: DB) -> None:
    """Make the table ``flows``: the gain of each wallet on each launch before :data:`EARNERS`.

    Args:
        db: The working database.
    """
    query = f"""
        CREATE OR REPLACE TEMP TABLE flows AS
        WITH picked AS (SELECT * FROM launches WHERE in_sol AND archived AND launched < ?),
        acts AS (
            SELECT t.id, wallet, is_buy, quote, fee + creator_fee AS fees, slot, moment
            FROM trades t WHERE id IN (SELECT id FROM picked)
            UNION ALL
            SELECT id, wallet, is_buy, quote, 0, slot, moment
            FROM swaps WHERE named AND id IN (SELECT id FROM picked)),
        each AS (
            SELECT a.id, a.wallet, any_value(p.maker) AS maker, any_value(p.signer) AS signer,
                   sum(CASE WHEN is_buy THEN -quote - fees ELSE quote - fees END) AS cash,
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
               cash / 1e9 AS gain
        FROM each
    """
    # A wallet is put in one group for each coin, and the first case that fits decides which one.
    # So a creator that also buys in the launch's slot stays a creator. The tokens still held count
    # for nothing, because they can't all be sold at their last price. ``left_sol`` in the results
    # is all the quote that is there to pay for them.
    db.execute(query, [EARNERS])


def earners(db: DB) -> list[dict[str, Any]]:
    """Who made money on the launches before :data:`EARNERS`, in the days after each launch.

    A wallet's gain is what it sold for, less what it paid, after the fees. The creator fee is in
    a line of its own.

    Args:
        db: The working database.

    Returns:
        A line for each group of wallets.
    """
    flows(db)
    found = {r["group"]: r for r in rows(db, """
        SELECT 'earners' AS kind, "group", count(*) AS positions, sum(spent) AS spent_sol,
               sum(gain) AS gain_sol, median(gain) AS median_gain_sol,
               count(*) FILTER (gain > 0) / count(*) AS made_money
        FROM flows GROUP BY "group"
    """)}  # fmt: skip
    fees = rows(
        db,
        f"""
        WITH picked AS (SELECT id, launched + INTERVAL {EARNED.days} DAY AS moment
                        FROM launches WHERE in_sol AND archived AND launched < ?),
        paid AS (SELECT sum(fee) / 1e9 AS platform_sol, sum(creator_fee) / 1e9 AS creator_sol
                 FROM trades t JOIN picked p USING (id) WHERE t.moment < p.moment),
        moved AS (SELECT sum(quote) / 1e9 AS to_pools_sol
                  FROM graduated g JOIN picked p USING (id) WHERE g.moment < p.moment),
        remaining AS (SELECT sum(r.real) * {SOL} / 1e9 AS left_sol
                      FROM picked p ASOF JOIN reserves r ON p.id = r.id AND p.moment >= r.moment)
        SELECT 'fees' AS kind, (SELECT count(*) FROM picked) AS tokens, *
        FROM paid, moved, remaining
    """,
        [EARNERS],
    )
    return [found[g] for g in EARNER_GROUPS if g in found] + fees


def checked(db: DB, root: Path) -> list[dict[str, Any]]:
    """How the archive compares with the chain.

    The chain's list also has the pools that people make on PumpSwap, which aren't launches. Only
    a transaction that was read in full tells one from the other.

    Args:
        db: The working database.
        root: The staging folder.

    Returns:
        A line for the launches, and one for each sample whose curves were read from the chain.
    """
    launches = f"""
        SELECT 'chain' AS kind, '{REPO}' AS archive, '{COMMIT}' AS "commit", count(*) AS listed,
               count(*) FILTER (NOT archived) AS not_archived,
               (SELECT count(*) FROM read_json('{root}/missed.jsonl')) AS read,
               (SELECT count(*) FROM read_json('{root}/missed.jsonl') WHERE len(launches) = 0)
                   AS not_launches
        FROM read_parquet('{root}/chain.parquet')
    """
    samples = f"""
        SELECT 'curves' AS kind, archived, count(*) AS launches, count(*) FILTER (mayhem) AS mayhem,
               count(*) FILTER (NOT in_sol) AS not_in_sol,
               count(*) FILTER (complete) AS complete_on_chain,
               count(graduated) AS graduated_in_archive,
               count(graduated) FILTER (NOT complete) AS wrongly_graduated
        FROM read_json('{root}/curves.jsonl') JOIN tokens USING (mint)
        GROUP BY archived ORDER BY archived DESC
    """
    return rows(db, launches) + rows(db, samples)


def results(root: Path, store: Store, out: Path) -> None:
    """Write every line of the results.

    Args:
        root: The staging folder.
        store: The store with the bill rate.
        out: The file to write.
    """
    with connect(database(root)) as db:
        lines = [*checked(db, root), *counts(db), *wash(db), *earners(db),
                 *returns(db, store.records(Source("fred", "DTB3")))]  # fmt: skip
    out.write_text("".join(json.dumps(line) + "\n" for line in lines))


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging folder")
    parser.add_argument("--store", type=Path, required=True, help="the store's folder")
    parser.add_argument("--out", type=Path, default=OUT, help="the file to write")
    args = parser.parse_args(argv)
    results(args.root, Store(args.store), args.out)


if __name__ == "__main__":
    main()
