"""What Solana's public RPC says of pump.fun's launches, for ``scripts/pumpfun_pull.py`` (#1713)."""

from __future__ import annotations

import json
import struct
import time
import urllib.request
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from typing import Any

RPC = "https://api.mainnet-beta.solana.com"
MINT_AUTHORITY = "TSLvdd1pWpHVjahSpsvCXUbgwsL3JAcvokwaKt1eokM"
PROGRAM = "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P"  # pump.fun's program
PAGE = 1000  # the most signatures that one request gives
PAGES = 1000  # the most requests for one span: the longest had 21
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

    Raises:
        ValueError: The RPC gave no short page in :data:`PAGES` requests.
    """
    for _ in range(PAGES):
        span = {"limit": PAGE, "before": before, "until": until}
        page = call("getSignaturesForAddress", [MINT_AUTHORITY, span])
        for row in page:
            yield {"signature": row["signature"], "slot": row["slot"], "time": row["blockTime"],
                   "ok": row["err"] is None}  # fmt: skip
        if len(page) < PAGE:
            return
        before = page[-1]["signature"]
    raise ValueError(f"the signatures before {before} have no end in {PAGES} pages")


def launches(transaction: dict[str, Any]) -> list[dict[str, Any]]:
    """The launches in one transaction, from the events that pump.fun's program writes.

    Any program can call another with the bytes of such an event, so the instruction must be to
    :data:`PROGRAM` itself. That program takes an event from no other (#4805).

    Args:
        transaction: The RPC's answer to ``getTransaction``.

    Returns:
        One row for each launch, with the archive's column names.
    """
    found = []
    # An instruction names its program by its place in the message's accounts, then the loaded ones.
    loaded = transaction["meta"].get("loadedAddresses") or {}
    accounts = [*transaction["transaction"]["message"]["accountKeys"],
                *loaded.get("writable", ()), *loaded.get("readonly", ())]  # fmt: skip
    for group in transaction["meta"]["innerInstructions"]:
        for instruction in group["instructions"]:
            if accounts[instruction["programIdIndex"]] != PROGRAM:
                continue
            data = b58decode(instruction.get("data", ""))
            if not data.startswith(EVENT):
                continue
            at, texts = len(EVENT), []
            for _ in range(3):  # the name, the symbol and the address of the picture
                size = struct.unpack_from("<I", data, at)[0]
                texts.append(data[at + 4 : at + 4 + size].decode(errors="replace"))
                at += 4 + size
            mint, account, user, creator = (b58encode(data[at + n * 32 : at + n * 32 + 32])
                                           for n in range(4))  # fmt: skip
            stamp, tokens, quote = struct.unpack_from("<qQQ", data, at + 128)
            # The real token reserve, the supply and the token's program come before the flag.
            mayhem = len(data) > at + 200 and data[at + 200] == 1
            found.append({
                "block_time": datetime.fromtimestamp(stamp, UTC).isoformat(),
                "slot": transaction["slot"], "mint": mint, "bonding_curve": account,
                "creator": creator, "tx_signer": user,
                "token_name": texts[0], "symbol": texts[1], "virtual_sol_reserves": quote,
                "virtual_token_reserves": tokens, "is_mayhem_mode": mayhem,
            })  # fmt: skip
    return found
