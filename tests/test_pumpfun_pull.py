"""The pull of pump.fun's archive and of the chain's list of launches, with no network (#1713)."""

import base64
import importlib.util
import io
import json
import struct
import sys
import urllib.error
from datetime import UTC, datetime, timedelta
from pathlib import Path

import duckdb
import pytest
from pumpfun_archive import START, build

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pumpfun_pull.py"
spec = importlib.util.spec_from_file_location("pumpfun_pull", SCRIPT)
pp = importlib.util.module_from_spec(spec)
sys.modules.setdefault("pumpfun_pull", pp)
spec.loader.exec_module(pp)
import pumpfun_chain as chain  # noqa: E402  (beside the script above)


def _event(mayhem=True, name="Doge é"):
    texts = b"".join(struct.pack("<I", len(t.encode())) + t.encode() for t in (name, "DG", "u"))
    keys = b"".join(bytes([n]) * 32 for n in (1, 2, 3, 4))
    data = chain.EVENT + texts + keys + struct.pack("<qQQQQ", 1786233600, 1073, 30, 793, 1000)
    return data + bytes([5]) * 32 + bytes([mayhem])


def _transaction(*datas, program=2, loaded=None):
    """A transaction whose accounts are the payer, another program and, last, pump.fun's."""
    found = [{"data": chain.b58encode(d), "programIdIndex": program} for d in datas]
    inner = [{"instructions": [*found, {"programIdIndex": 2}]}]
    keys = ["payer", "other", *([] if loaded else [chain.PROGRAM])]
    return {"slot": 7, "transaction": {"message": {"accountKeys": keys}},
            "meta": {"innerInstructions": inner, "loadedAddresses": loaded}}  # fmt: skip


@pytest.mark.parametrize("data", [b"", b"\0\0\1", bytes(range(40))])
def test_base58_goes_both_ways(data):
    assert chain.b58decode(chain.b58encode(data)) == data


def test_a_known_address_decodes_to_32_bytes():
    assert len(chain.b58decode(chain.MINT_AUTHORITY)) == 32


def test_a_launch_is_read_from_the_event_of_the_program():
    (found,) = chain.launches(_transaction(b"other", _event()))
    assert found["token_name"] == "Doge é" and found["symbol"] == "DG" and found["slot"] == 7
    assert found["mint"] == chain.b58encode(bytes([1]) * 32)
    assert found["tx_signer"] == chain.b58encode(bytes([3]) * 32)
    assert found["creator"] == chain.b58encode(bytes([4]) * 32)
    assert (found["virtual_token_reserves"], found["virtual_sol_reserves"]) == (1073, 30)
    assert found["block_time"] == "2026-08-09T00:00:00+00:00" and found["is_mayhem_mode"] is True


def test_an_event_with_no_flag_or_a_false_one_is_not_mayhem():
    found = chain.launches(_transaction(_event(mayhem=False), _event()[:-33]))
    assert [f["is_mayhem_mode"] for f in found] == [False, False]
    assert chain.launches(_transaction(b"other")) == []


def test_an_event_that_another_program_was_sent_is_not_a_launch():  # #4805
    assert chain.launches(_transaction(_event(), program=1)) == []
    loaded = {"writable": ["pool"], "readonly": ["x", chain.PROGRAM]}
    assert [len(chain.launches(_transaction(_event(), program=n, loaded=loaded)))
            for n in (2, 3, 4)] == [0, 0, 1]  # fmt: skip


def test_the_signatures_must_end(monkeypatch):  # #4805
    monkeypatch.setattr(chain, "PAGE", 1)
    monkeypatch.setattr(chain, "PAGES", 3)
    asked = []

    def call(method, params):
        asked.append(params[1]["before"])
        return [{"signature": f"s{len(asked)}", "slot": 1, "blockTime": 2, "err": None}]

    with pytest.raises(ValueError, match="^the signatures before s3 have no end in 3 pages$"):
        list(chain.signatures("e", "a", call))
    assert asked == ["e", "s1", "s2"]


def test_a_list_of_files_that_is_too_large_is_refused(tmp_path, monkeypatch):  # #4805
    monkeypatch.setattr(pp.urllib.request, "urlopen", lambda url, timeout: io.BytesIO(b"[ ]"))
    monkeypatch.setattr(pp, "LISTING", 3)
    pp.archive(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(pp.TABLES)
    monkeypatch.setattr(pp, "LISTING", 2)
    with pytest.raises(ValueError, match="^the archive's list of files is over 2 bytes$"):
        pp.archive(tmp_path)


def test_the_pages_of_signatures_follow_each_other(monkeypatch):
    monkeypatch.setattr(chain, "PAGE", 2)
    asked = []
    pages = [["d", "c"], ["b"]]

    def call(method, params):
        asked.append(params[1]["before"])
        assert params[0] == chain.MINT_AUTHORITY and params[1]["until"] == "a"
        return [{"signature": s, "slot": 1, "blockTime": 2, "err": "x" if s == "c" else None}
                for s in pages.pop(0)]  # fmt: skip

    found = list(chain.signatures("e", "a", call))
    assert [(f["signature"], f["ok"]) for f in found] == [("d", True), ("c", False), ("b", True)]
    assert asked == ["e", "c"]


def test_the_rpc_waits_and_asks_again(monkeypatch):
    answers = [urllib.error.URLError("busy"), {"error": "slow down"}, {"result": 5}]
    waits = []

    def urlopen(request, timeout):
        assert json.loads(request.data)["method"] == "getSlot" and timeout == 60
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return io.BytesIO(json.dumps(answer).encode())

    monkeypatch.setattr(pp.urllib.request, "urlopen", urlopen)
    assert chain.rpc("getSlot", [], sleep=waits.append) == 5
    assert waits == [2, 4]
    answers[:] = [{"error": "no"}] * 2
    with pytest.raises(RuntimeError, match="^getSlot failed 2 times: no$"):
        chain.rpc("getSlot", [], tries=2, sleep=waits.append)


def test_only_the_files_of_a_table_that_reach_into_the_span_are_read():
    end = pp.END + pp.FOLLOW + timedelta(days=1)
    names = [f"trade/trade_{end + timedelta(seconds=n):%Y%m%dT%H%M%S}.parquet" for n in (1, 0)]
    tree = [{"path": p} for p in (*names, "swap/swap_20260810T000000.parquet", "trade/a.md",
                                  "trade/trade_20260810T000000.parquet")]  # fmt: skip
    assert pp.listed("trade", tree) == ["trade/trade_20260810T000000.parquet", names[1]]


def test_the_traders_are_read_only_for_the_first_weeks(tmp_path):
    early, late = "swap/swap_20260824T000000.parquet", "swap/swap_20260824T000001.parquet"
    assert ", trader FROM" in pp.query("swap", early, tmp_path, "u")
    assert ", trader" not in pp.query("swap", late, tmp_path, "u")
    assert "read_parquet('u')" in pp.query("create", early, tmp_path, "u")


def _raw(folder):
    """The archive's own files: a pool of a graduated coin, and another pool."""
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        when = "TIMESTAMPTZ '2026-08-09 01:00:00+00' AS block_time, 5::BIGINT AS slot, 1 tx_index"
        rows = {
            "create": f"SELECT {when}, 's' AS signature, 'm' AS mint, 'c' AS bonding_curve, "
                      "'w' AS creator, 'w' AS tx_signer, 'n' AS token_name, 'n' AS symbol, "
                      "false AS is_mayhem_mode, 30 AS virtual_sol_reserves, "
                      "1073 AS virtual_token_reserves",
            "graduate": f"SELECT {when}, 'm' AS mint, 'p' AS pool, 85 AS sol_amount, "
                        "207 AS mint_amount",
            "trade": f"SELECT {when}, 'm' AS mint, 'w' AS trade_user, NULL::BOOLEAN AS is_buy, "
                     "1 AS sol_amount, 2 AS token_amount, 3 AS virtual_sol_reserves, "
                     "4 AS virtual_token_reserves, 5 AS real_sol_reserves, 6 AS fee, "
                     "7 AS creator_fee",
            "swap": f"SELECT {when}, t.* FROM (VALUES ('p', 'm', 'SOL', 10, 20, 'a'), "
                    "('p', 'SOL', 'm', 30, 40, 'b'), ('q', 'x', 'SOL', 1, 1, 'c')) "
                    "t(pool, input_mint, output_mint, input_amount, output_amount, trader)",
        }  # fmt: skip
        for kind, sql in rows.items():
            db.execute(f"COPY ({sql}) TO '{folder}/{kind}.parquet' (FORMAT parquet)")


@pytest.fixture
def archive(tmp_path, monkeypatch):
    """The archive as local files, with no request to install DuckDB's reader of web pages."""
    _raw(tmp_path)
    tree = [{"path": f"{k}/{k}_20260810T000000.parquet"} for k in pp.TABLES]
    monkeypatch.setattr(pp.urllib.request, "urlopen",
                        lambda *a, **k: io.BytesIO(json.dumps(tree).encode()))  # fmt: skip
    monkeypatch.setattr(pp, "stored", lambda p: str(tmp_path / f"{Path(p).parent.name}.parquet"))
    monkeypatch.setattr(pp, "web", lambda db: None)
    return tmp_path / "root"


def test_the_archive_is_reduced_to_the_columns_and_the_graduated_pools(archive):
    pp.main(["archive", "--root", str(archive)])
    with duckdb.connect() as db:
        read = lambda kind: db.execute(  # noqa: E731
            f"SELECT * EXCLUDE (slot, tx_index) FROM read_parquet('{archive}/{kind}/*.parquet')"
        )
        assert read("swap").fetchall() == [("p", "m", False, 10, 20, "a"),
                                           ("p", "m", True, 40, 30, "b")]  # fmt: skip
        trade = read("trade")
        names = [d[0] for d in trade.description]
        assert dict(zip(names, trade.fetchone(), strict=True))["is_buy"] is False
        assert "real_sol_reserves" in names
    assert not list(archive.rglob("*.part"))
    made = {p: p.stat().st_mtime_ns for p in archive.rglob("*.parquet")}
    pp.archive(archive)  # a second run has nothing to do
    assert {p: p.stat().st_mtime_ns for p in archive.rglob("*.parquet")} == made


def test_a_file_that_can_not_be_read_is_tried_again_and_then_fails(archive, monkeypatch, capsys):
    waits = []
    monkeypatch.setattr(pp.time, "sleep", waits.append)

    def stored(path):
        raise OSError("429")

    monkeypatch.setattr(pp, "stored", stored)
    with pytest.raises(OSError, match="429"):
        pp.archive(archive)
    assert waits == [60, 120, 180, 240]
    assert "create_20260810T000000.parquet: try 5: 429" in capsys.readouterr().out


def test_the_address_of_a_file_is_looked_up_with_one_small_request(monkeypatch):
    class Reply(io.BytesIO):
        def geturl(self):
            return "https://cdn/x"

    def urlopen(request, timeout):
        assert request.full_url == pp.FILES + "a.parquet"
        assert request.get_header("Range") == "bytes=0-3" and timeout == 60
        return Reply()

    monkeypatch.setattr(pp.urllib.request, "urlopen", urlopen)
    assert pp.stored("a.parquet") == "https://cdn/x"


def test_an_address_stays_one_text_in_the_query(tmp_path):
    path, url = "create/create_20260810T000000.parquet", "https://cdn/x'); SELECT ('y"
    query = pp.query("create", path, tmp_path, url)
    assert query.endswith("read_parquet('https://cdn/x''); SELECT (''y')")
    assert len(duckdb.extract_statements(query)) == 1


@pytest.mark.parametrize("name", ["a'b_20260810T000000.parquet", "a b_20260810T000000.parquet",
                                  "x_20260810T000000.parquet.txt"])  # fmt: skip
def test_a_file_with_an_odd_name_is_left_out(name):
    plain = "data/create/create_20260810T000000.parquet"
    assert pp.listed("create", [{"path": f"create/{name}"}, {"path": plain}]) == [plain]


@pytest.fixture
def pulled(tmp_path, monkeypatch):
    build(tmp_path)
    for old in (*(tmp_path / "chain").iterdir(), tmp_path / "missed.jsonl"):
        old.unlink()
    monkeypatch.setattr(pp, "END", START + timedelta(days=1))
    monkeypatch.setattr(pp, "SHARD", timedelta(hours=12))
    return tmp_path


def test_the_chain_is_listed_between_the_archive_s_launches(pulled):
    asked = []

    def call(method, params):
        asked.append((params[1]["before"], params[1]["until"]))
        rows = [("new", None), ("bad", {"e": 1})] if params[1]["until"] == "sig-before" else []
        return [{"signature": s, "slot": 2, "blockTime": 3, "err": e} for s, e in rows]

    pp.chain(pulled, call)
    assert sorted(asked) == [("sig-star", "sig-before"), ("sig-star", "sig-star")]
    lines = (pulled / "chain" / "20260809T00.jsonl").read_text().splitlines()
    assert [json.loads(x)["signature"] for x in lines] == ["sig-star", "new", "bad"]
    pp.chain(pulled, None)  # nothing is left to list


def test_the_archive_must_reach_back_to_the_first_launch(pulled, monkeypatch):
    monkeypatch.setattr(pp, "START", datetime(2026, 8, 1, tzinfo=UTC))
    with pytest.raises(ValueError, match="no launch before 2026-08-01"):
        pp.shards(pulled)


def test_each_missed_launch_is_read_once(pulled):
    folder = pulled / "chain"
    rows = [("sig-dead", True), ("gone", True), ("failed", False)]
    lines = [json.dumps({"signature": s, "slot": 1, "time": 1, "ok": ok}) for s, ok in rows]
    (folder / "a.jsonl").write_text("\n".join(lines))
    asked = []

    def call(method, params):
        asked.append(params[0])
        return _transaction(_event())

    pp.gaps(pulled, call)
    pp.gaps(pulled, call)
    assert asked == ["gone"]
    (line,) = (pulled / "missed.jsonl").read_text().splitlines()
    assert json.loads(line)["launches"][0]["symbol"] == "DG"


def test_only_a_sample_of_the_missed_launches_is_read(pulled, monkeypatch):
    monkeypatch.setattr(pp, "MISSED", 2)
    lines = [json.dumps({"signature": s, "slot": 1, "time": 1, "ok": True}) for s in "cab"]
    (pulled / "chain" / "a.jsonl").write_text("\n".join(lines))
    pp.gaps(pulled, lambda method, params: _transaction(_event()))
    found = [json.loads(x) for x in (pulled / "missed.jsonl").read_text().splitlines()]
    assert [f["signature"] for f in found] == ["a", "b"]


def test_the_curves_of_the_missed_and_of_a_sample_are_read(pulled, monkeypatch):
    monkeypatch.setattr(pp, "END", START + timedelta(days=5))
    monkeypatch.setattr(pp, "ACCOUNTS", 2)
    missed = {"signature": "s", "launches": [{"mint": "lost", "bonding_curve": "curve-lost"}]}
    (pulled / "missed.jsonl").write_text(json.dumps(missed) + "\n")
    asked = []

    def call(method, params):
        assert method == "getMultipleAccounts" and params[1] == {"encoding": "base64"}
        asked.append(len(params[0]))
        blob = {c: bytes(48) + bytes([c != "curve-dead"]) + bytes(9) for c in params[0]}
        return {"value": [None if c == "curve-usdc" else
                          {"data": [base64.b64encode(blob[c]).decode(), "base64"]}
                          for c in params[0]]}  # fmt: skip

    pp.curves(pulled, call)
    lines = (pulled / "curves.jsonl").read_text().splitlines()
    found = {r["mint"]: r["complete"] for r in map(json.loads, lines)}
    # "before" was launched before the span, and the account of "usdc" is gone.
    assert found == {"lost": True, "dead": False, "star": True, "may": True}
    assert sorted(asked) == [1, 2, 2]
