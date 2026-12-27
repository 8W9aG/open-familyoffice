"""The study of every pump.fun launch, on a small archive whose results are known (#1713)."""

import importlib.util
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest
from pumpfun_archive import START, build

from open_familyoffice.memecoins import curve
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import pumpfun_tokens as pt  # noqa: E402

spec = importlib.util.spec_from_file_location("pumpfun_study", SCRIPTS / "pumpfun_study.py")
ps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ps)

COST = curve.SIZE * (1 + curve.FEE) + curve.PRIORITY
FLAT = (curve.SIZE * (1 - curve.FEE) - curve.PRIORITY) / COST  # a token that nobody else trades


@pytest.fixture(scope="module")
def staging(tmp_path_factory):
    top = tmp_path_factory.mktemp("pumpfun")
    root = top / "memecoins" / "pumpfun"
    build(root)
    pt.main(["--root", str(root)])
    store = Store(top / "store")
    first = START - timedelta(days=30)
    store.record(Source("fred", "DTB3"), [Bar(first.isoformat(), {"value": 0.0})], first)
    ps.main(["--root", str(root), "--store", str(top / "store"),
             "--out", str(top / "out.jsonl")])  # fmt: skip
    return top


@pytest.fixture(scope="module")
def lines(staging):
    return [json.loads(line) for line in (staging / "out.jsonl").read_text().splitlines()]


@pytest.fixture
def db(staging):
    with ps.connect(pt.database(staging / "memecoins" / "pumpfun")) as found:
        yield found


def _one(lines, **wanted):
    (found,) = [r for r in lines if all(r.get(k) == v for k, v in wanted.items())]
    return found


def test_the_launches_are_compared_with_the_chain(lines):
    found = _one(lines, kind="chain")
    # "before" was launched before the span. "other" names the mint authority but launches nothing.
    assert (found["listed"], found["not_archived"]) == (6, 2)
    assert (found["read"], found["not_launches"]) == (2, 1)


def test_the_graduations_are_compared_with_the_curves_on_the_chain(lines):
    ours, missed = [r for r in lines if r["kind"] == "curves"]
    names = ("archived", "launches", "mayhem", "not_in_sol", "complete_on_chain",
             "graduated_in_archive", "wrongly_graduated")  # fmt: skip
    assert [ours[n] for n in names] == [True, 3, 1, 0, 2, 1, 0]
    assert [missed[n] for n in names] == [False, 1, 0, 0, 1, 0, 0]


def test_every_launch_of_the_span_counts_once_with_the_dead(lines):
    every = _one(lines, kind="tokens", group="all")
    assert (every["launches"], every["graduated"]) == (4, 1)  # not the one that was missed
    assert every["graduated_share"] == 0.25
    assert _one(lines, kind="tokens", group="ordinary, in SOL")["launches"] == 2
    assert _one(lines, kind="tokens", group="mayhem, in SOL")["launches"] == 1
    assert _one(lines, kind="tokens", group="not in SOL")["launches"] == 1
    assert (every["graduated_in_a_day"], every["graduated_in_a_minute"]) == (1, 0)


def test_a_creator_that_sold_everything_within_a_day_is_counted(lines):
    found = _one(lines, kind="tokens", group="ordinary, in SOL")
    assert (found["creator_bought"], found["creator_sold_most"]) == (1, 1)


def test_the_agent_s_trades_are_not_people_s(db):
    found = dict(db.execute("SELECT mint, trades FROM tokens").fetchall())
    assert found == {"dead": 2, "star": 5, "may": 0, "usdc": 0, "lost": 0}


def test_the_trades_of_the_graduated_and_of_a_sample_are_kept(db, tmp_path, monkeypatch):
    kept = "SELECT DISTINCT mint FROM read_parquet(?) JOIN tokens USING (id) ORDER BY mint"
    db.execute("CREATE TEMP MACRO hash(x) AS CASE WHEN x = 'star' THEN 1 ELSE 0 END")
    pt.sampled(db, tmp_path)
    path = str(tmp_path / "trades.parquet")
    assert db.execute(kept, [path]).fetchall() == [("dead",), ("may",), ("star",)]
    monkeypatch.setattr(pt, "SAMPLE", 2**64 - 1)  # nothing is in the sample
    db.execute("DROP MACRO hash")
    pt.sampled(db, tmp_path)
    assert db.execute(kept, [path]).fetchall() == [("star",)]


def test_the_reserves_after_a_swap_follow_from_its_amounts(db):
    quote, tokens = db.execute(
        "SELECT quote, tokens FROM reserves JOIN launches USING (id) WHERE mint = 'star' "
        "ORDER BY moment DESC LIMIT 1").fetchone()  # fmt: skip
    # The swap paid the pool's whole quote reserve for half of its tokens.
    assert quote == pytest.approx(2 * 85 / 30, rel=1e-6)
    assert tokens == pytest.approx(206.9 / 2 / 1073, rel=1e-6)


def test_buying_each_launch_gives_the_returns_worked_out_by_hand(db):
    fills = ps.Fills(db, ps.LAUNCH)
    names = [r[0] for r in db.execute("SELECT mint FROM entries JOIN launches USING (id) "
                                      "ORDER BY id").fetchall()]  # fmt: skip
    day = dict(zip(names, fills.sold(1), strict=True))
    assert names == ["dead", "star", "may"]
    assert fills.causal and fills.bought.all()
    # The creator's 3 SOL were in the curve at the purchase, and gone at the sale.
    amount = (30 / 33) * curve.SIZE / (33 / 30 + curve.SIZE)
    back = amount / (1 - amount) * (1 - curve.FEE) - curve.PRIORITY
    assert day["dead"] == pytest.approx(back / COST, rel=1e-6)
    # The agent doubled the virtual quote, but only 1 SOL and the buyer's own half are there.
    assert day["may"] == pytest.approx(FLAT, rel=0.05) and day["may"] > 0.9
    # The third day's swap raised the star's price to four times that of its pool's start.
    week = dict(zip(names, fills.sold(7), strict=True))
    assert week["star"] > 3 * day["star"] > 3


def test_a_night_s_mark_is_what_a_sale_would_give_then(db):
    fills = ps.Fills(db, ps.LAUNCH)
    assert fills.midnight(1)[2] == pytest.approx(FLAT, rel=0.05)
    assert np.allclose(fills.midnight(7), fills.sold(7))


def test_buying_at_the_graduation_uses_the_pool(db):
    fills = ps.Fills(db, ps.GRADUATION)
    quote, tokens = 85 / 30, 206.9 / 1073
    amount = tokens * curve.SIZE / (quote + curve.SIZE)
    back = quote * amount / (tokens + amount) * (1 - curve.FEE) - curve.PRIORITY
    assert fills.sold(1) == pytest.approx([back / COST], rel=1e-6)


def test_each_wallet_is_in_the_first_group_that_fits(lines):
    found = {r["group"]: r for r in lines if r["kind"] == "earners"}
    assert {k: v["positions"] for k, v in found.items()} == {
        "creator": 1, "mayhem agent": 1, "launch slot": 1,
        "first 30 seconds": 2, "later": 1}  # fmt: skip
    # The creator bought and sold alone, so it lost its fees.
    assert found["creator"]["gain_sol"] == pytest.approx(-3 * 0.0125 * 2, rel=1e-3)
    assert found["creator"]["spent_sol"] == pytest.approx(3 * 1.0125, rel=1e-6)
    # The bot still holds its tokens, and they count for nothing, whatever their price is.
    assert found["launch slot"]["gain_sol"] == pytest.approx(-2 * 1.0125, rel=1e-6)


def test_the_fees_and_the_quote_that_is_left_have_a_line_of_their_own(lines):
    found = _one(lines, kind="fees")
    paid = (3 + 3 + 2 + 1 + 1 + 1 + 82) * 0.0125
    assert found["tokens"] == 3
    assert found["platform_sol"] == pytest.approx(paid * 0.76, rel=1e-6)
    assert found["creator_sol"] == pytest.approx(paid * 0.24, rel=1e-6)
    assert found["to_pools_sol"] == pytest.approx(85)
    # The star's pool after its swap, and the agent's coin with 1 SOL.
    assert found["left_sol"] == pytest.approx(2 * 85 + 1, rel=1e-6)


def test_a_round_trip_in_one_slot_is_wash_trading(lines):
    found = _one(lines, kind="wash", market="curve")
    assert found["share"] * found["volume_sol"] == pytest.approx(2, rel=1e-6)
    assert found["volume_sol"] == pytest.approx(3 + 3 + 2 + 1 + 1 + 1 + 82, rel=1e-6)
    assert _one(lines, kind="wash", market="pool")["share"] is None


def test_each_rule_has_a_replay_that_counts_every_trial(lines):
    found = [r for r in lines if r["kind"] == "replay"]
    assert [r["rule"] for r in found] == [r.name for r in ps.RULES]
    assert {r["trials"] for r in found} == {6} and {r["verdict"] for r in found} == {"rejected"}
    assert [r["bought"] for r in found] == [3, 3, 3, 1, 1, 1]


def test_the_groups_of_returns_leave_out_the_empty_ones(lines):
    found = [(r["rule"], r["group"], r["count"]) for r in lines if r["kind"] == "returns"]
    assert ("buy-each-launch-1d", "mayhem", 1) in found
    assert ("buy-each-graduation-1d", "ordinary", 1) in found
    assert not [r for r in found if r[0].startswith("buy-each-graduation") and r[1] == "mayhem"]


def test_the_ticker_has_a_bar_for_each_day_known_at_its_end(staging):
    bars = Store(staging).bars(pt.SERIES)
    assert [b.values["launches"] for b in bars] == [2, 1, 1, 2]
    assert bars[0].time == START.isoformat()
    assert bars[0].values["known"] == (START + timedelta(days=1)).timestamp()
    assert bars[0].values["graduations"] == 2  # with the coin from before the span
    assert bars[0].values["curve_sol"] == pytest.approx(93, rel=1e-6)
    assert "mayhem_launches" not in bars[1].values and bars[1].values["curve_sol"] == 0


def test_the_spread_of_one_token_has_no_error_and_no_tail():
    found = ps.spread(np.array([0.5]), np.array([0]))
    assert (found["error"], found["mean_without_top_0.1pct"]) == (None, None)
    assert (found["made_money"], found["lost_90pct"], found["highest"]) == (0, 0, 0.5)


def test_the_error_comes_from_the_days_means():
    found = ps.spread(np.array([1.0, 3.0, 4.0, 4.0, 0.05]), np.array([0, 0, 1, 1, 2]))
    assert found["error"] == pytest.approx(float(np.std([2, 4, 0.05], ddof=1)) / 3**0.5)
    assert found["mean_without_top_0.1pct"] == pytest.approx((1 + 3 + 4 + 0.05) / 4)
    assert (found["made_money"], found["lost_90pct"]) == (0.6, 0.2)


def test_the_results_need_a_store(capsys):
    with pytest.raises(SystemExit):
        ps.main([])
    assert "--store" in capsys.readouterr().err


def test_the_follow_up_ends_before_the_archive_does():
    assert ps.END + (max(ps.HOLDS) + 2) * ps.DAY < datetime(2026, 10, 8, tzinfo=UTC)
