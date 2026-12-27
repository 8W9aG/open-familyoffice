"""Pull pump.fun's launches and trades, and check the launches against the chain (#1713).

The archive is a public set of Parquet files on Hugging Face (CC BY 4.0), at one fixed commit.
Its author recorded it from a Solana node. A recorder can miss launches, so this script doesn't
trust it alone. Each launch names pump.fun's mint authority, and Solana's public RPC lists every
transaction that names an account. The steps, in order::

    uv run python scripts/pumpfun_pull.py archive   # the columns that the study needs
    uv run python scripts/pumpfun_pull.py chain     # every launch's signature, from the chain
    uv run python scripts/pumpfun_pull.py gaps      # the launches that the archive missed

Each step skips the files that it already has, so a stopped run goes on from where it was. The
files go to :data:`STAGING`, outside the repository.
"""

from __future__ import annotations

import argparse
import json
import struct
import threading
import time
import urllib.request
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import duckdb
from labinacan.progress import Progress

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/pumpfun/memecoins/pumpfun"
REPO = "Slinky21/Pumpfun_v2_dataset"
COMMIT = "5e7101aa39db6d16b6f05335d1ec9e0be8d03bc4"
TREE = f"https://huggingface.co/api/datasets/{REPO}/tree/{COMMIT}?recursive=true&limit=1000"
FILES = f"https://huggingface.co/datasets/{REPO}/resolve/{COMMIT}/"
RPC = "https://api.mainnet-beta.solana.com"
MINT_AUTHORITY = "TSLvdd1pWpHVjahSpsvCXUbgwsL3JAcvokwaKt1eokM"
START, END = datetime(2026, 8, 9, tzinfo=UTC), datetime(2026, 9, 2, tzinfo=UTC)  # of the launches
FOLLOW = timedelta(days=31)  # how long the trades are kept after the last launch
SHARD = timedelta(hours=6)
PAGE = 1000  # the most signatures that one request gives
WORKERS = 4  # the public RPC refuses more requests at once
EARNERS = START + timedelta(days=7)  # wallets' gains are measured on the launches before this
EARNED = timedelta(days=7)  # for how long after a launch
# The columns kept of each table, and where they come from. ``{file}`` is the archive's file. A
# swap's slot gives its time, and its pool gives the coin, so neither column is read: each costs
# gigabytes. ``{wallet}`` is the trader's column, in the files that the wallets' gains need.
TABLES = {
    "create": "SELECT block_time, slot, tx_index, signature, mint, bonding_curve, creator, "
              "tx_signer, token_name, symbol, is_mayhem_mode, virtual_sol_reserves, "
              "virtual_token_reserves FROM {file}",
    "graduate": "SELECT block_time, slot, tx_index, mint, pool, sol_amount, mint_amount "
                "FROM {file}",
    "trade": "SELECT block_time, slot, tx_index, mint, trade_user, "
             "coalesce(is_buy, false) AS is_buy, sol_amount, token_amount, virtual_sol_reserves, "
             "virtual_token_reserves, real_sol_reserves, fee, creator_fee FROM {file}",
    "swap": "SELECT slot, tx_index, pool, mint, input_mint <> mint AS is_buy, "
            "CASE WHEN input_mint = mint THEN input_amount ELSE output_amount END AS token_amount, "
            "CASE WHEN input_mint = mint THEN output_amount ELSE input_amount END AS quote_amount"
            "{wallet} FROM {file} JOIN (SELECT DISTINCT pool, mint FROM "
            "read_parquet('{root}/graduate/*.parquet')) USING (pool)",
}  # fmt: skip
# Anchor writes an event as an instruction to the program itself: these 8 bytes, then the
# event's own 8 bytes, then its fields.
EVENT = bytes.fromhex("e445a52e51cb9a1d1b72a94ddeeb6376")
ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
Call = Callable[[str, list[Any]], Any]


def b58decode(text: str) -> bytes:
    """The bytes of a base58 string.

    Args:
        text: The string.

    Returns:
        The bytes, with a zero byte for each leading ``1``.
    """
    number = 0
    for char in text:
        number = number * 58 + ALPHABET.index(char)
    body = number.to_bytes((number.bit_length() + 7) // 8, "big")
    return b"\0" * (len(text) - len(text.lstrip("1"))) + body


def b58encode(data: bytes) -> str:
    """The base58 string of some bytes, such as an address.

    Args:
        data: The bytes.

    Returns:
        The string.
    """
    number, text = int.from_bytes(data, "big"), ""
    while number:
        number, digit = divmod(number, 58)
        text = ALPHABET[digit] + text
    return "1" * (len(data) - len(data.lstrip(b"\0"))) + text


def rpc(method: str, params: list[Any], tries: int = 8,
        sleep: Callable[[float], None] = time.sleep) -> Any:  # fmt: skip
    """Ask Solana's public RPC, and wait when it refuses.

    Args:
        method: The method's name.
        params: Its parameters.
        tries: How many times to ask.
        sleep: How to wait.

    Returns:
        The ``result`` of the answer.

    Raises:
        RuntimeError: Every try failed.
    """
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    headers = {"Content-Type": "application/json", "User-Agent": "research-client"}
    problem: object = None
    for n in range(tries):
        if n:
            sleep(min(2.0**n, 30))
        try:
            request = urllib.request.Request(RPC, body, headers)
            with urllib.request.urlopen(request, timeout=60) as reply:  # noqa: S310
                answer = json.load(reply)
        except (OSError, ValueError) as error:
            problem = error
            continue
        if "error" not in answer:
            return answer["result"]
        problem = answer["error"]
    raise RuntimeError(f"{method} failed {tries} times: {problem}")


def signatures(before: str, until: str, call: Call = rpc) -> Iterator[dict[str, Any]]:
    """Every transaction that names the mint authority between two others, newest first.

    Args:
        before: The signature after the last one.
        until: The signature before the first one.
        call: How to ask the RPC.

    Yields:
        Each one's signature, slot, block time and whether it succeeded.
    """
    while True:
        span = {"limit": PAGE, "before": before, "until": until}
        page = call("getSignaturesForAddress", [MINT_AUTHORITY, span])
        for row in page:
            yield {"signature": row["signature"], "slot": row["slot"], "time": row["blockTime"],
                   "ok": row["err"] is None}  # fmt: skip
        if len(page) < PAGE:
            return
        before = page[-1]["signature"]


def launches(transaction: dict[str, Any]) -> list[dict[str, Any]]:
    """The launches in one transaction, from the events that pump.fun's program writes.

    Args:
        transaction: The RPC's answer to ``getTransaction``.

    Returns:
        One row for each launch, with the archive's column names.
    """
    found = []
    for group in transaction["meta"]["innerInstructions"]:
        for instruction in group["instructions"]:
            data = b58decode(instruction.get("data", ""))
            if not data.startswith(EVENT):
                continue
            at, texts = len(EVENT), []
            for _ in range(3):  # the name, the symbol and the address of the picture
                size = struct.unpack_from("<I", data, at)[0]
                texts.append(data[at + 4 : at + 4 + size].decode(errors="replace"))
                at += 4 + size
            mint, _curve, user, creator = (b58encode(data[at + n * 32 : at + n * 32 + 32])
                                           for n in range(4))  # fmt: skip
            stamp, tokens, quote = struct.unpack_from("<qQQ", data, at + 128)
            # The real token reserve, the supply and the token's program come before the flag.
            mayhem = len(data) > at + 200 and data[at + 200] == 1
            found.append({
                "block_time": datetime.fromtimestamp(stamp, UTC).isoformat(),
                "slot": transaction["slot"], "mint": mint, "creator": creator, "tx_signer": user,
                "token_name": texts[0], "symbol": texts[1], "virtual_sol_reserves": quote,
                "virtual_token_reserves": tokens, "is_mayhem_mode": mayhem,
            })  # fmt: skip
    return found


def connect(path: str | Path = ":memory:") -> duckdb.DuckDBPyConnection:
    """A DuckDB connection in UTC that uses a part of the machine.

    Args:
        path: The database's file, or none for one in memory.

    Returns:
        The connection.
    """
    db = duckdb.connect(str(path))
    db.sql("SET TimeZone='UTC'")
    db.sql("SET memory_limit='12GB'")
    db.sql("SET threads=4")
    return db


def closed(path: str) -> datetime:
    """When the archive closed a file, which its name states. Its rows are all earlier.

    Args:
        path: The file's path.

    Returns:
        The time.
    """
    stamp = datetime.strptime(Path(path).stem.split("_")[-1], "%Y%m%dT%H%M%S")  # noqa: DTZ007
    return stamp.replace(tzinfo=UTC)


def web(db: duckdb.DuckDBPyConnection) -> None:
    """Let a connection read files from the web.

    Args:
        db: The connection.
    """
    db.sql("INSTALL httpfs")
    db.sql("LOAD httpfs")
    db.sql("SET http_retries=8")
    db.sql("SET allow_asterisks_in_http_paths=true")  # a signed address has some


def listed(kind: str, tree: list[dict[str, Any]]) -> list[str]:
    """The archive's files of one table that can hold the span's rows.

    Args:
        kind: The table.
        tree: Hugging Face's list of the files.

    Returns:
        The paths, oldest first.
    """
    paths = {closed(i["path"]): i["path"] for i in tree
             if i["path"].endswith(".parquet") and Path(i["path"]).parent.name == kind}  # fmt: skip
    late = END + FOLLOW + timedelta(days=1)  # a file can be closed a day after its rows
    return [paths[at] for at in sorted(paths) if at <= late]


def stored(path: str) -> str:
    """Where Hugging Face stores a file.

    DuckDB reads a file in hundreds of small ranges. Hugging Face counts each request to its own
    address against a quota, but none to the storage behind it. So the file's address is looked
    up once.

    Args:
        path: The file's path in the archive.

    Returns:
        The signed address, which is valid for about an hour.
    """
    request = urllib.request.Request(FILES + path, headers={"Range": "bytes=0-3"})  # noqa: S310
    with urllib.request.urlopen(request, timeout=60) as reply:  # noqa: S310
        return str(reply.geturl())


def query(kind: str, path: str, root: Path, url: str) -> str:
    """The query that reduces one file of the archive.

    Args:
        kind: The table.
        path: The file's path in the archive.
        root: The staging folder.
        url: Where to read the file.

    Returns:
        The query.
    """
    wallet = ", trader" if closed(path) <= EARNERS + EARNED + timedelta(days=1) else ""
    return TABLES[kind].format(file=f"read_parquet('{url}')", root=root, wallet=wallet)


def archive(root: Path, workers: int = 6) -> None:
    """Copy the needed columns of the archive.

    Args:
        root: The staging folder.
        workers: How many files to read at once.
    """
    with urllib.request.urlopen(TREE, timeout=60) as reply:  # noqa: S310
        tree = json.load(reply)
    for kind in TABLES:
        folder = root / kind
        folder.mkdir(parents=True, exist_ok=True)
        todo = [p for p in listed(kind, tree) if not (folder / Path(p).name).exists()]
        progress, lock = Progress(f"pumpfun {kind}", len(todo)), threading.Lock()

        def copy(path: str, kind: str = kind, folder: Path = folder,
                 progress: Progress = progress, lock: threading.Lock = lock) -> None:  # fmt: skip
            part = folder / (Path(path).name + ".part")
            for n in range(5):
                try:
                    with connect() as db:
                        web(db)
                        db.sql(f"COPY ({query(kind, path, root, stored(path))}) TO '{part}' "
                               "(FORMAT parquet, COMPRESSION zstd)")  # fmt: skip
                        db.sql(f"FROM parquet_file_metadata('{part}')").fetchall()  # it parses
                    break
                except (duckdb.Error, OSError) as error:
                    print(f"{Path(path).name}: try {n + 1}: {str(error)[:200]}", flush=True)
                    if n == 4:
                        raise
                    time.sleep(60 * (n + 1))
            part.rename(folder / Path(path).name)
            with lock:
                progress.step()

        with ThreadPoolExecutor(workers) as pool:
            list(pool.map(copy, todo))


def shards(root: Path) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    """The spans of the chain to list, each between two launches that the archive has.

    Args:
        root: The staging folder.

    Returns:
        Each span's name, and its first and last launch.
    """
    edges = []
    with connect() as db:
        for n in range((END - START) // SHARD + 1):
            at = START + n * SHARD
            row = db.execute(
                f"SELECT signature, slot, epoch(block_time)::BIGINT "  # noqa: S608
                f"FROM read_parquet('{root}/create/*.parquet') WHERE block_time < ? "
                "ORDER BY slot DESC, tx_index DESC LIMIT 1", [at]).fetchone()  # fmt: skip
            if row is None:
                raise ValueError(f"the archive has no launch before {at.isoformat()}")
            edges.append({"signature": row[0], "slot": row[1], "time": row[2], "ok": True})
    return [(f"{START + n * SHARD:%Y%m%dT%H}", a, b)
            for n, (a, b) in enumerate(zip(edges, edges[1:], strict=False))]  # fmt: skip


def chain(root: Path, call: Call = rpc) -> None:
    """List every launch's signature from the chain.

    Args:
        root: The staging folder.
        call: How to ask the RPC.
    """
    folder = root / "chain"
    folder.mkdir(parents=True, exist_ok=True)
    todo = [s for s in shards(root) if not (folder / f"{s[0]}.jsonl").exists()]
    progress, lock = Progress("pumpfun chain spans", len(todo)), threading.Lock()

    def one(shard: tuple[str, dict[str, Any], dict[str, Any]]) -> None:
        name, first, last = shard
        rows = [last, *signatures(last["signature"], first["signature"], call)]
        part = folder / f"{name}.part"
        part.write_text("".join(json.dumps(r) + "\n" for r in rows))
        part.rename(folder / f"{name}.jsonl")
        with lock:
            progress.step()

    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(one, todo))


def gaps(root: Path, call: Call = rpc) -> None:
    """Read the launches that the archive missed, from the chain.

    Args:
        root: The staging folder.
        call: How to ask the RPC.
    """
    out = root / "missed.jsonl"
    done = {json.loads(line)["signature"] for line in out.read_text().splitlines()} \
        if out.exists() else set()  # fmt: skip
    with connect() as db:
        missed = [r[0] for r in db.sql(
            f"SELECT signature FROM read_json('{root}/chain/*.jsonl') WHERE ok AND signature "  # noqa: S608
            f"NOT IN (SELECT signature FROM read_parquet('{root}/create/*.parquet')) ORDER BY slot"
        ).fetchall()]  # fmt: skip
    todo = [s for s in missed if s not in done]
    progress, lock = Progress("pumpfun missed launches", len(todo)), threading.Lock()
    options = {"encoding": "json", "maxSupportedTransactionVersion": 1}

    def one(signature: str) -> None:
        found = launches(call("getTransaction", [signature, options]))
        with lock:
            with out.open("a") as file:
                file.write(json.dumps({"signature": signature, "launches": found}) + "\n")
            progress.step()

    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(one, todo))


STEPS: dict[str, Callable[[Path], None]] = {"archive": archive, "chain": chain, "gaps": gaps}


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=STEPS)
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging folder")
    args = parser.parse_args(argv)
    args.root.mkdir(parents=True, exist_ok=True)
    STEPS[args.step](args.root)


if __name__ == "__main__":
    main()
