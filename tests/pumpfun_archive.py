"""A small copy of pump.fun's pulled files, with five coins whose results are known (#1713)."""

import json
from datetime import UTC, datetime, timedelta

import duckdb

START = datetime(2026, 8, 9, tzinfo=UTC)
SOL, TOKEN = 10**9, 10**6
QUOTE, SUPPLY = 30 * SOL, 1_073 * 10**6 * TOKEN
AGENT = "BwWK17cbHxwWBKZkUYvzxLcNQ1YVyaFezduWbtm2de6s"
COLUMNS = {
    "create": "block_time TIMESTAMPTZ, slot BIGINT, tx_index INT, signature VARCHAR, mint VARCHAR, "
              "bonding_curve VARCHAR, creator VARCHAR, tx_signer VARCHAR, token_name VARCHAR, "
              "symbol VARCHAR, is_mayhem_mode BOOLEAN, virtual_sol_reserves BIGINT, "
              "virtual_token_reserves BIGINT",
    "graduate": "block_time TIMESTAMPTZ, slot BIGINT, tx_index INT, mint VARCHAR, pool VARCHAR, "
                "sol_amount BIGINT, mint_amount BIGINT",
    "trade": "block_time TIMESTAMPTZ, slot BIGINT, tx_index INT, mint VARCHAR, trade_user VARCHAR, "
             "is_buy BOOLEAN, sol_amount BIGINT, token_amount BIGINT, virtual_sol_reserves BIGINT, "
             "virtual_token_reserves BIGINT, real_sol_reserves BIGINT, fee BIGINT, "
             "creator_fee BIGINT",
    "swap": "slot BIGINT, tx_index INT, pool VARCHAR, mint VARCHAR, is_buy BOOLEAN, "
            "token_amount BIGINT, quote_amount BIGINT, trader VARCHAR",
}  # fmt: skip


def slot(at):
    """A slot is one second here."""
    return 1000 + int((at - START).total_seconds())


class Curve:
    """A coin on its curve, which writes the row of each trade."""

    def __init__(self, mint, launched, rows):
        self.mint, self.launched, self.rows = mint, launched, rows
        self.quote, self.tokens = QUOTE, SUPPLY

    def trade(self, who, seconds, quote=0, tokens=0, index=5, fee=0.0125, real=None):
        """Buy with some quote, or sell some tokens. Returns the tokens or the quote."""
        at = self.launched + timedelta(seconds=seconds)
        product = QUOTE * SUPPLY
        if quote:
            self.quote += quote
            tokens = self.tokens - product // self.quote
            self.tokens -= tokens
        else:
            self.tokens += tokens
            quote_out = self.quote - product // self.tokens
            self.quote -= quote_out
        amount = quote or quote_out
        self.rows.append((at, slot(at), index, self.mint, who, bool(quote), amount, tokens,
                          self.quote, self.tokens, self.quote - QUOTE if real is None else real,
                          round(amount * fee * 0.76), round(amount * fee * 0.24)))  # fmt: skip
        return tokens if quote else amount


def create(mint, launched, creator, mayhem=False, quote=QUOTE):
    """The row of a launch."""
    return (launched, slot(launched), 1, f"sig-{mint}", mint, f"curve-{mint}", creator,
            creator, f"Coin {mint}", mint, mayhem, quote, SUPPLY)  # fmt: skip


def write(root, tables):
    """Write each table's rows, all twice, as the archive repeats some files."""
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        for kind, columns in COLUMNS.items():
            (root / kind).mkdir(parents=True)
            db.execute(f"CREATE TABLE {kind}_rows ({columns})")
            marks = ", ".join("?" * len(columns.split(",")))
            db.executemany(f"INSERT INTO {kind}_rows VALUES ({marks})", tables[kind])
            for n in (1, 2):
                db.execute(f"COPY {kind}_rows TO '{root}/{kind}/{n}.parquet' (FORMAT parquet)")


def build(root):
    """Write the archive, the chain's list and the launches that the archive missed.

    - ``dead``: the creator buys 3 SOL at the launch and sells it all an hour later.
    - ``star``: a bot buys in the launch's slot, another wallet after 10 seconds, a third after
      an hour. It graduates after 2 hours, and one swap doubles its pool's quote on day 3.
    - ``may``: a Mayhem coin whose agent moves the virtual reserves.
    - ``usdc``: paired with another coin.
    - ``lost``: the archive missed it.
    """
    trades = []
    dead = Curve("dead", START + timedelta(hours=1), trades)
    got = dead.trade("maker", 0, quote=3 * SOL)
    dead.trade("maker", 3600, tokens=got)
    star = Curve("star", START + timedelta(hours=2), trades)
    star.trade("bot", 0, quote=2 * SOL)
    star.trade("early", 10, quote=SOL)
    churn = star.trade("washer", 20, quote=SOL)
    star.trade("washer", 20, tokens=churn, index=6)
    star.trade("late", 3600, quote=82 * SOL)
    may = Curve("may", START + timedelta(days=1), trades)
    may.trade(AGENT, 5, quote=30 * SOL, fee=0, real=SOL)
    end = star.launched + timedelta(hours=2)
    pool_quote, pool_tokens = 85 * SOL, 206_900_000 * TOKEN
    swapped = pool_tokens // 2
    after = START + timedelta(days=3)
    trades.append((after, slot(after), 1, "old", "x", True, 1, 1, 1, 1, 1, 0, 0))  # its slot's time
    write(root, {
        "create": [create("dead", dead.launched, "maker"), create("star", star.launched, "nobody"),
                   create("may", may.launched, "maker2", mayhem=True),
                   create("usdc", START + timedelta(days=2), "maker3", quote=4_292 * TOKEN),
                   create("before", START - timedelta(seconds=1), "maker4")],
        "graduate": [(end, slot(end), 3, "star", "pool", pool_quote, pool_tokens),
                     (end, slot(end), 4, "before", "pool2", 1, 1)],
        "trade": trades,
        "swap": [(slot(after), 2, "pool", "star", True, swapped, pool_quote, "late")],
    })  # fmt: skip
    (root / "chain").mkdir()
    days = {"dead": 0, "star": 0, "may": 1, "usdc": 2, "lost": 4, "other": 4}
    chain = [{"signature": f"sig-{m}", "slot": 1, "ok": True,
              "time": int((START + timedelta(days=d)).timestamp())}
             for m, d in days.items()]  # fmt: skip
    chain.append({"signature": "failed", "slot": 1, "time": 1, "ok": False})
    (root / "chain" / "a.jsonl").write_text("".join(json.dumps(r) + "\n" for r in chain))
    launched = START + timedelta(days=4)
    lost = {"block_time": launched.isoformat(), "slot": slot(launched), "mint": "lost",
            "bonding_curve": "curve-lost",
            "creator": "maker5", "tx_signer": "maker5", "token_name": "Lost", "symbol": "LOST",
            "virtual_sol_reserves": QUOTE, "virtual_token_reserves": SUPPLY,
            "is_mayhem_mode": False}  # fmt: skip
    (root / "missed.jsonl").write_text(
        json.dumps({"signature": "sig-lost", "launches": [lost]}) + "\n"
        + json.dumps({"signature": "sig-other", "launches": []}) + "\n")  # fmt: skip
    complete = {"dead": False, "star": True, "may": True, "lost": True}
    (root / "curves.jsonl").write_text("".join(
        json.dumps({"mint": m, "complete": c}) + "\n" for m, c in complete.items()))  # fmt: skip
