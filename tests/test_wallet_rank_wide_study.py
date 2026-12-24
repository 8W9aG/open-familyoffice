"""Tests for the study that ranks Polymarket wallets across series (#3386)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import wallet_copy_measures as wm  # noqa: E402
import wallet_rank_wide_study as ws  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract, Trade  # noqa: E402

T0 = datetime(2025, 3, 1, tzinfo=UTC)
DAY = timedelta(days=1)


def _settled(name, day, wallets):
    return wm.Settled(name, T0 + day * DAY, {w: (1.0, 1.0) for w in wallets})


def test_coverage_counts_the_markets_that_the_wider_set_adds():
    narrow = [_settled("a", 0, [1.0, 2.0]), _settled("b", 1, [1.0, 2.0])]
    extra = [_settled("x", 0, [1.0, 3.0]), _settled("y", 1, [1.0, 3.0]),
             _settled("z", 5, [2.0])]  # fmt: skip
    wide = sorted([*narrow, *extra], key=lambda m: (m.settled, m.market))
    rows = ws.coverage(narrow, wide, [T0 + 2 * DAY, T0 - DAY], min_markets=2)
    assert rows[0] == {"cutoff": "2025-03-03", "eligible": 2, "eligible wider": 3,
                       "share with more": 0.5, "median ratio": 2.0}  # fmt: skip
    assert rows[1]["eligible"] == 0 and rows[1]["share with more"] is None
    assert rows[1]["median ratio"] is None


def test_check_published_stops_on_a_different_decile():
    rows = [{"decile": 1, "mean": 0.1}, {"decile": 2, "mean": 0.2}]
    ws.check_published(rows, [{"mean": 0.1}, {"mean": 0.2 + 1e-7}])
    with pytest.raises(SystemExit, match="decile 2"):
        ws.check_published(rows, [{"mean": 0.1}, {"mean": 0.21}])
    with pytest.raises(ValueError, match="shorter"):
        ws.check_published(rows, [{"mean": 0.1}])


def _contract(market, series, trades, settled):
    return Contract(market, series, T0, settled - DAY, tuple(trades), 1.0, settled)


def test_wide_lines_gives_each_ranking_and_the_gains():
    # Twelve wallets each buy yes at 0.5 in two Bitcoin markets and two other markets.
    wallets = [float(w) for w in range(12)]
    btc = [_contract(f"b{d}", "btc", [Trade(T0 + d * DAY, 0.5, 1.0 + w, True, w)
                                       for w in wallets], T0 + (d + 1) * DAY)
           for d in range(3)]  # fmt: skip
    other = [_contract(f"o{d}", "eth", [Trade(T0 + d * DAY, 0.4, 1.0, True, w)
                                         for w in wallets], T0 + (d + 1) * DAY)
             for d in range(2)]  # fmt: skip
    lines = ws.wide_lines(btc, other, [T0 + 2 * DAY + DAY / 2], min_markets=2)
    kinds = [(x["experiment"], x.get("ranking")) for x in lines]
    assert kinds[:7] == [("coverage", None),
                         ("persistence", "series only"), ("deciles", "series only"),
                         ("persistence", "wider, same wallets"),
                         ("deciles", "wider, same wallets"),
                         ("persistence", "wider, every wallet"),
                         ("deciles", "wider, every wallet")]  # fmt: skip
    gains = {x["ranking"] for x in lines[7:]}
    assert all(x["experiment"] == "latency" for x in lines[7:])
    assert gains == {"series only", "wider, every wallet"}
    assert lines[0]["rows"][0]["share with more"] == 1.0
