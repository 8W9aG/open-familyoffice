"""Tests for UMA on-chain proposal timestamp lookup on Polygon (#5146)."""

from __future__ import annotations

import io
import json
from datetime import UTC, datetime

import pytest

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.prediction import uma as polymarket_uma

ORACLE = "0x2c0367a9db231ddebd88a94b4f6461a6e47c58b1"
REQUESTER = "0x0000000000000000000000006a9d222616c90fca5754cd1333cfd9b7fb6a4f74"
TX_HASH = "0xafd274bed60ac5657f73453511a72f76a65710e9a80a4e3f23380194bbcad04c"


def _request_price_log(ancillary: bytes = b"q: title: test", topic0: str | None = None) -> dict:
    """Build an ABI-encoded ``RequestPrice`` receipt log."""
    identifier = b"YES_OR_NO_QUERY".ljust(32, b"\x00")
    req_ts = (1727817285).to_bytes(32, "big")
    # 6 head slots: identifier, timestamp, offset(ancillary), currency, reward, finalFee.
    anc_off = (6 * 32).to_bytes(32, "big")
    tail_head = b"\x00" * (3 * 32)
    padded_len = ((len(ancillary) + 31) // 32) * 32
    anc_block = len(ancillary).to_bytes(32, "big") + ancillary.ljust(padded_len, b"\x00")
    data = identifier + req_ts + anc_off + tail_head + anc_block
    return {
        "address": ORACLE,
        "topics": [topic0 or polymarket_uma.REQUEST_PRICE_TOPIC, REQUESTER],
        "data": "0x" + data.hex(),
    }


def _request_reply(expiration: int, custom_liveness: int = 0) -> str:
    """Build a 16-word ABI-encoded ``OptimisticOracleV2.Request`` return value."""
    words = [0] * 16
    words[10] = custom_liveness
    words[13] = expiration
    return "0x" + b"".join(w.to_bytes(32, "big") for w in words).hex()


def test_rpc_posts_json_rpc_payload_and_returns_result(monkeypatch):
    seen = []

    def urlopen(request, timeout):
        seen.append(
            (
                request.full_url,
                json.loads(request.data.decode()),
                request.get_header("User-agent"),
                request.get_header("Content-type"),
                timeout,
            )
        )
        return io.BytesIO(json.dumps({"jsonrpc": "2.0", "id": 1, "result": "0x1"}).encode())

    monkeypatch.setattr(polymarket_uma.urllib.request, "urlopen", urlopen)
    assert polymarket_uma.rpc("eth_call", [{"to": ORACLE}, "latest"]) == "0x1"
    assert seen == [
        (
            polymarket_uma.RPC_URL,
            {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": ORACLE}, "latest"]},
            web.AGENT,
            "application/json",
            polymarket_uma.RPC_TIMEOUT,
        )
    ]
    monkeypatch.setattr(web, "MAX_BYTES", 5)
    with pytest.raises(ValueError, match=polymarket_uma.RPC_URL):
        polymarket_uma.rpc("eth_call", [])


def test_request_calldata_encodes_selector_and_ancillary_bytes():
    log = _request_price_log(b"abcde")  # 5 bytes -> padded to 32 bytes
    oracle, calldata = polymarket_uma._request_calldata(log)
    assert oracle == ORACLE
    raw = bytes.fromhex(calldata[2:])
    assert raw[:4] == polymarket_uma.GET_REQUEST_SELECTOR
    assert raw[4:36] == bytes.fromhex(REQUESTER[2:])
    assert raw[36:68] == b"YES_OR_NO_QUERY".ljust(32, b"\x00")
    assert int.from_bytes(raw[68:100], "big") == 1727817285
    assert int.from_bytes(raw[100:132], "big") == 128
    assert int.from_bytes(raw[132:164], "big") == 5
    assert raw[164:196] == b"abcde".ljust(32, b"\x00")
    assert len(raw) == 196
    # Boundary lengths: 1 byte pads to 32, and 32 bytes stays 32 (not 64) even with trailing words.
    _, one = polymarket_uma._request_calldata(_request_price_log(b"a"))
    exact_log = _request_price_log(b"a" * 32)
    exact_log["data"] += "ff" * 32
    _, exact = polymarket_uma._request_calldata(exact_log)
    assert len(bytes.fromhex(one[2:])) == 196
    assert len(bytes.fromhex(exact[2:])) == 196


def test_decode_proposal_handles_default_and_custom_liveness_and_invalid_payloads():
    exp = 1728912984
    assert polymarket_uma._decode_proposal(_request_reply(exp)) == datetime.fromtimestamp(
        exp - 7200, UTC
    )
    assert polymarket_uma._decode_proposal(_request_reply(exp, 3600)) == datetime.fromtimestamp(
        exp - 3600, UTC
    )
    assert polymarket_uma._decode_proposal(_request_reply(0)) is None
    assert polymarket_uma._decode_proposal(None) is None
    assert polymarket_uma._decode_proposal("") is None
    # One hex nibble short of 16 words is rejected.
    assert polymarket_uma._decode_proposal(_request_reply(exp)[:-1]) is None


@pytest.mark.parametrize("status", ["proposed", "disputed", "resolved"])
def test_proposal_time_reads_request_price_log_and_calls_get_request(status):
    exp = 1728912984
    calls = []
    # Put non-matching logs before the RequestPrice log, and test uppercase topic0 matching.
    receipt = {
        "logs": [
            {"address": ORACLE, "topics": [polymarket_uma.REQUEST_PRICE_TOPIC], "data": "0x"},
            {"address": ORACLE, "topics": ["0xdeadbeef", REQUESTER], "data": "0x"},
            _request_price_log(topic0=polymarket_uma.REQUEST_PRICE_TOPIC.upper()),
        ]
    }

    def fake_rpc(method, params):
        calls.append((method, params))
        if method == "eth_getTransactionReceipt":
            return receipt
        if method == "eth_call":
            return _request_reply(exp)
        raise AssertionError(method)

    res = {"status": status, "transaction_hash": TX_HASH}
    got = polymarket_uma.proposal_time(res, fake_rpc)
    assert got == datetime.fromtimestamp(exp - 7200, UTC)
    assert calls[0] == ("eth_getTransactionReceipt", [TX_HASH])
    assert calls[1][0] == "eth_call"
    assert calls[1][1][0]["to"] == ORACLE and calls[1][1][1] == "latest"
    assert calls[1][1][0]["data"].startswith("0xa9904f9b")


def test_proposal_time_returns_none_when_missing_or_unproposed():
    def fail(_method, _params):
        raise AssertionError("RPC should not be called")

    assert polymarket_uma.proposal_time(None, fail) is None
    assert (
        polymarket_uma.proposal_time({"status": "open", "transaction_hash": TX_HASH}, fail) is None
    )
    assert polymarket_uma.proposal_time({"status": "resolved"}, fail) is None
    assert polymarket_uma.proposal_time({"status": "resolved", "transaction_hash": TX_HASH},
                                        lambda _m, _p: None) is None  # fmt: skip
    assert (
        polymarket_uma.proposal_time(
            {"status": "resolved", "transaction_hash": TX_HASH},
            lambda _m, _p: {"logs": [{"address": ORACLE, "topics": ["0x1", "0x2"], "data": "0x"}]},
        )
        is None
    )
    assert (
        polymarket_uma.proposal_time(
            {"status": "resolved", "transaction_hash": TX_HASH},
            lambda _m, _p: {"status": "0x1"},
        )
        is None
    )
