"""UMA on-chain outcome proposal times for Polymarket markets (#5146).

Polymarket's Data API ``/v2/resolutions`` and Gamma API record final resolution times, not
when an outcome was first proposed on-chain. Each UMA resolution record gives the Polygon
``transaction_hash`` that emitted ``RequestPrice`` on UMA's Optimistic Oracle V2. Calling
``getRequest`` on that oracle returns ``expirationTime`` and ``customLiveness``. The
proposal timestamp is ``expirationTime - liveness``.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from email.message import Message
from typing import Any

from open_familyoffice.betting.prediction_series import TOO_MANY, patient
from open_familyoffice.data.markets import web

PROPOSED = "proposed"  # the bar field recording an on-chain UMA outcome proposal
RPC_URL = "https://polygon.drpc.org"  # keyless Polygon JSON-RPC endpoint
RPC_TIMEOUT = 30  # seconds to wait for one RPC response
LIMIT_EXCEEDED = -32005  # the JSON-RPC error code of a rate limit (EIP-1474)
# Topic0 of UMA's RequestPrice(address,bytes32,uint256,bytes,address,uint256,uint256) event.
REQUEST_PRICE_TOPIC = "0xf1679315ff325c257a944e0ca1bfe7b26616039e9511f9610d4ba3eca851027b"
# First 4 bytes of keccak256("getRequest(address,bytes32,uint256,bytes)").
GET_REQUEST_SELECTOR = bytes.fromhex("a9904f9b")
DEFAULT_LIVENESS = 7200  # UMA Optimistic Oracle V2 default liveness, in seconds
PROPOSED_STATUSES = frozenset({"proposed", "disputed", "resolved"})
_WORD = 32  # EVM ABI word size in bytes
_REQUEST_WORDS = 16  # words returned by OptimisticOracleV2.getRequest
_LIVENESS_WORD = 10  # RequestSettings.customLiveness slot in the returned struct
_EXPIRATION_WORD = 13  # Request.expirationTime slot in the returned struct

Rpc = Callable[[str, list[Any]], Any]  # calls one Polygon JSON-RPC method


def _once(method: str, params: list[Any], url: str) -> Any:
    """Call one Polygon JSON-RPC method once and return its ``result`` field.

    A provider can report an error in a reply with HTTP status 200. Such a reply has no
    ``result``, so it must not read as a null one, which means "no such record" (#5220).

    Args:
        method: The JSON-RPC method name, such as ``eth_call``.
        params: The positional JSON-RPC parameters.
        url: The Polygon RPC endpoint URL.

    Returns:
        The decoded ``result`` value, or None when it is null.

    Raises:
        urllib.error.HTTPError: The HTTP status is an error, or the reply's error is a rate
            limit (:data:`LIMIT_EXCEEDED`), which is raised as a 429.
        RuntimeError: The reply has any other error, or has no ``result``.
    """
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    # urllib normalises header names, so their case is equivalent.
    headers = {
        "Content-Type": "application/json",  # pragma: no mutate, equivalent
        "User-Agent": web.AGENT,  # pragma: no mutate, equivalent
    }
    request = urllib.request.Request(url, data=body, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=RPC_TIMEOUT) as response:  # noqa: S310 (a fixed https URL)
        raw = web.read(response, url)
    reply = json.loads(raw)
    error = reply.get("error")
    if error is None and "result" in reply:
        return reply["result"]
    what = f"{url} {method}: {web.note(reply)}"
    if isinstance(error, dict) and error.get("code") == LIMIT_EXCEEDED:
        raise urllib.error.HTTPError(url, TOO_MANY, what, Message(), None)
    raise RuntimeError(f"no result from {what}")


def rpc(method: str, params: list[Any], url: str = RPC_URL) -> Any:
    """Call one Polygon JSON-RPC method, and try again after each wait on a rate limit.

    Args:
        method: The JSON-RPC method name, such as ``eth_call``.
        params: The positional JSON-RPC parameters.
        url: The Polygon RPC endpoint URL.

    Returns:
        The decoded ``result`` value, or None when it is null. Any error of :func:`_once`,
        or a rate limit after the last wait, is raised. So a market whose lookup fails is not
        recorded, and the next pull asks again.
    """
    return patient(lambda at: _once(method, params, at))(url)


def _request_calldata(log: dict[str, Any]) -> tuple[str, str]:
    """Build the ``getRequest`` target address and calldata from one ``RequestPrice`` log.

    Args:
        log: One Polygon transaction receipt log for ``RequestPrice``.

    Returns:
        ``(oracle_address, calldata_hex)``.
    """
    requester = bytes.fromhex(log["topics"][1][2:])
    data = bytes.fromhex(log["data"][2:])
    identifier, req_ts = data[0:_WORD], data[_WORD : 2 * _WORD]
    anc_off = int.from_bytes(data[2 * _WORD : 3 * _WORD])
    anc_len = int.from_bytes(data[anc_off : anc_off + _WORD])
    padded = ((anc_len + _WORD - 1) // _WORD) * _WORD
    anc_block = data[anc_off : anc_off + _WORD + padded]
    # The fourth argument (bytes ancillaryData) starts after four 32-byte head slots.
    head_offset = (4 * _WORD).to_bytes(_WORD)
    calldata = GET_REQUEST_SELECTOR + requester + identifier + req_ts + head_offset + anc_block
    return log["address"], "0x" + calldata.hex()


def _decode_proposal(raw: str | None) -> datetime | None:
    """Decode ``expirationTime - liveness`` from a ``getRequest`` return payload.

    Args:
        raw: Hex-encoded return data from ``eth_call``, or None.

    Returns:
        The UTC proposal time, or None when unproposed or malformed, such as an expiration
        out of the range of a timestamp.
    """
    if not raw or len(raw) < 2 + _REQUEST_WORDS * _WORD * 2:
        return None
    out = bytes.fromhex(raw[2:])
    custom_liveness = int.from_bytes(out[_LIVENESS_WORD * _WORD : (_LIVENESS_WORD + 1) * _WORD])
    expiration = int.from_bytes(out[_EXPIRATION_WORD * _WORD : (_EXPIRATION_WORD + 1) * _WORD])
    if not expiration:
        return None
    try:
        return datetime.fromtimestamp(expiration - (custom_liveness or DEFAULT_LIVENESS), UTC)
    except (OverflowError, ValueError, OSError):  # which one depends on the size and platform
        return None


def proposal_time(resolution: dict[str, Any] | None, call: Rpc = rpc) -> datetime | None:
    """Look up a market's on-chain UMA proposal timestamp from its resolution record.

    Args:
        resolution: One record from Polymarket's ``/v2/resolutions``, or None.
        call: Calls one Polygon JSON-RPC method.

    Returns:
        The UTC proposal time, or None when unavailable or not yet proposed.
    """
    if not resolution or resolution.get("status") not in PROPOSED_STATUSES:
        return None
    tx_hash = resolution.get("transaction_hash")
    if not tx_hash:
        return None
    receipt = call("eth_getTransactionReceipt", [tx_hash])
    if not receipt:
        return None
    # Match the RequestPrice log emitted by either legacy or managed UMA Optimistic Oracle V2.
    log = next(
        (
            entry
            for entry in receipt.get("logs", ())
            if len(entry.get("topics", ())) >= 2
            and entry["topics"][0].lower() == REQUEST_PRICE_TOPIC
        ),
        None,
    )
    if log is None:
        return None
    oracle, calldata = _request_calldata(log)
    return _decode_proposal(call("eth_call", [{"to": oracle, "data": calldata}, "latest"]))
