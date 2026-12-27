"""A futures venue, roll costs, and costs against the Sharpe ratio (#391)."""

import math
import re
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.costs import futures
from open_familyoffice.costs.contracts import Contract, LastDay
from open_familyoffice.costs.costs import VENUES, percent
from open_familyoffice.costs.futures import Maturity, Roll, continuous
from open_familyoffice.evaluation.harness import Market, Run, simulate
from open_familyoffice.evaluation.harness_checks import SPEED_LIMIT, speed
from open_familyoffice.fees import rolls

IBKR = VENUES["ibkr-us-futures"]
GOLD = Contract(100, ("G", "J", "M", "Q", "V", "Z"), "Yahoo's front month", "provider", "none")


def _cost(*args):
    """The cost of the rolls in a period, over every fill."""
    return rolls.total(rolls.roll_fills(*args))


def _trade_cost(*args, **kwargs):
    """The cost of both fills of one realized roll."""
    return sum(rolls.leg_costs(*args, **kwargs))


def test_the_futures_venue_charges_0_85_a_contract():
    assert IBKR.fee(2000.0 * 100, 3, False) == pytest.approx(2.55)
    assert IBKR.sourcing == "extract" and IBKR.margin_spread == 0.0
    assert "0.85" in IBKR.notes and "#391" in IBKR.notes


def test_a_fill_of_units_is_charged_as_contracts():
    # 200 ounces of gold at 2,000 a point, 100 ounces a contract: 2 contracts.
    assert futures.fill(IBKR, 2000.0, 200.0, 0.0, 100.0) == pytest.approx(2 * 0.85)
    # Half a 1.0 spread on each of 200 ounces, the same in contracts: 100.
    assert futures.fill(IBKR, 2000.0, 200.0, 1.0, 100.0) == pytest.approx(1.70 + 100.0)
    stock = VENUES["ibkr-us-stocks"]
    assert futures.fill(stock, 50.0, 1000.0, 0.0, 1.0) == stock.charge(50.0, 1000.0)


def test_the_roll_days_are_five_days_before_the_end_of_the_month_before_expiry():
    days = futures.roll_days(GOLD.months, date(2025, 1, 1), date(2025, 6, 30))
    # G (February): 31 January less 5 days. J (April): 31 March. M (June): 31 May.
    assert days == {date(2025, 1, 26), date(2025, 3, 26), date(2025, 5, 26)}
    assert futures.roll_days(("F",), date(2025, 12, 1), date(2026, 1, 31)) == {date(2025, 12, 26)}
    multipliers, rolls = futures.setup({"GC": GOLD}, date(2025, 1, 1), date(2025, 2, 1))
    assert multipliers == {"GC": 100.0} and rolls == {"GC": {date(2025, 1, 26)}}


T0 = datetime(2025, 1, 24, 21, tzinfo=UTC)
DAYS = [T0 + timedelta(days=i) for i in range(5)]


def _market(rolls=True):
    closes = {"GC": dict.fromkeys(DAYS, 2000.0)}
    m = Market(DAYS, closes, {"GC": {}}, {"GC": {}})
    return replace(m, multipliers={"GC": 100.0},
                   rolls={"GC": {date(2025, 1, 26)}} if rolls else {})  # fmt: skip


def test_a_position_held_through_a_roll_pays_two_fills():
    units = {"GC": 50.0}  # half a contract
    m = _market()
    assert _cost(IBKR, units, m, DAYS[1], DAYS[2]) == pytest.approx(2 * 0.5 * 0.85)
    spread_m = replace(m, spreads={"GC": {"2025-01": 0.001}})
    assert _cost(IBKR, units, spread_m, DAYS[1], DAYS[2]) == pytest.approx(
        2 * futures.fill(IBKR, 2000.0, 50.0, 2.0, 100.0)
    )
    assert _cost(IBKR, units, m, DAYS[2], DAYS[3]) == 0.0  # no roll in it
    assert _cost(IBKR, {}, m, DAYS[1], DAYS[2]) == 0.0  # nothing held
    gone = replace(m, closes={"GC": {d: p for d, p in m.closes["GC"].items() if d != DAYS[1]}})
    assert _cost(IBKR, units, gone, DAYS[1], DAYS[2]) == 0.0  # no price then


def test_a_run_holding_a_future_pays_its_fill_and_its_roll():
    rolled = simulate(_market(), lambda _n, _w: {"GC": 1.0}, IBKR, 200_000.0)
    plain = simulate(_market(rolls=False), lambda _n, _w: {"GC": 1.0}, IBKR, 200_000.0)
    # 200,000 buys 100 ounces (1 contract) at 0.85; the roll scales to post-fee equity (#652).
    assert plain.costs == pytest.approx(0.85)
    assert rolled.costs == pytest.approx(0.85 + 2 * 0.85 * (199_999.15 / 200_000.0))


def _run(returns, drag):
    """A run whose costs take ``drag`` of its capital in each period."""
    start = datetime(2025, 1, 1, tzinfo=UTC)
    times = tuple((start + timedelta(days=i)).isoformat() for i in range(len(returns)))
    return Run(times, tuple(returns), 0.0, 0.0, (), False, drags=(drag,) * len(returns))


def test_speed_is_the_costs_share_of_the_return_before_costs():
    run = _run([0.001, 0.002, 0.0, 0.003] * 63, drag=0.00002)
    pace, (check,) = speed(run)
    cost = 0.00002 * 252
    assert pace["costs' share of the sharpe ratio"].value == pytest.approx(
        cost / (sum(run.returns) + cost)
    )
    assert check.passed and check.reason == (
        "a warning that doesn't change the verdict (#391): its costs take 1% of its Sharpe "
        "ratio before costs, within Carver's limit of a third"
    )
    _, (slow,) = speed(_run([0.001, 0.002, 0.0, 0.003] * 63, drag=0.01))
    assert not slow.passed and "over Carver's limit of a third" in slow.reason
    assert pytest.approx(1 / 3) == SPEED_LIMIT
    # A third exactly is within the limit: 0.25 over 0.5 + 0.25.
    _, (edge,) = speed(_run([0.125, 0.375], drag=0.125))
    assert edge.passed and "within Carver's limit" in edge.reason


def _trader(n=101, step=2**0.1):
    """A run that rebalances between 100% and 50% of a ticker that rises ``step`` a period."""
    times = [T0 + timedelta(days=i) for i in range(n)]
    m = Market(times, {"X": {t: step**i for i, t in enumerate(times)}}, {"X": {}}, {"X": {}})
    flip = {t: 1.0 - 0.5 * (i % 2) for i, t in enumerate(times)}
    return m, (lambda now, _w: {"X": flip[now]})


def test_speed_does_not_grow_with_the_wealth():
    # The same fee rate each period: the capital grows over 100 times, or stays flat (#1873).
    venue, free = replace(IBKR, fee=percent(0.001, 0.001)), replace(IBKR, fee=percent(0.0, 0.0))
    for step, low, high in ((2**0.1, 100, 1000), (1.0001, 0.5, 2)):
        m, policy = _trader(step=step)
        run, before = simulate(m, policy, venue, 1.0), simulate(m, policy, free, 1.0)
        assert low < math.prod(1 + r for r in run.returns) < high
        gross = math.fsum(before.returns)  # the summed returns before costs
        share = speed(run)[0]["costs' share of the sharpe ratio"].value
        assert share == pytest.approx((gross - math.fsum(run.returns)) / gross)
        assert speed(replace(run, costs=run.costs * 1000)) == speed(run)  # not the currency total


def test_speed_says_so_when_nothing_is_earned_before_costs_and_skips_a_flat_run():
    pace, (check,) = speed(_run([-0.002, -0.001] * 50, drag=0.0001))
    assert pace == {} and not check.passed
    assert check.reason == ("a warning that doesn't change the verdict (#391): its return "
                            "before costs isn't positive, so its costs take all of its Sharpe "
                            "ratio")  # fmt: skip
    assert speed(_run([0.01], 1.0)) == ({}, ())
    assert speed(_run([0.01, 0.01, 0.01], 1.0)) == ({}, ())


def test_simulate_records_the_return_the_costs_took_each_period():
    def hold(_now, _weights):
        return {"GC": 1.0}

    run = simulate(_market(rolls=False), hold, IBKR, 200_000.0)
    free = simulate(_market(rolls=False), hold, replace(IBKR, fee=percent(0.0, 0.0)), 200_000.0)
    assert run.drags[0] > 0 and all(d == 0 for d in run.drags[1:])  # one fill, at the start
    before = [r + d for r, d in zip(run.returns, run.drags, strict=True)]
    assert before == pytest.approx(free.returns)


def test_priced_sets_the_multipliers_and_rolls_of_futures_only():
    m = futures.priced(Market(DAYS, {}, {}, {}), {"GC": GOLD, "SPY": None})
    assert m.multipliers == {"GC": 100.0} and m.rolls == {"GC": {date(2025, 1, 26)}}
    # A roll on the run's last day counts.
    assert futures.priced(Market(DAYS[:3], {}, {}, {}), {"GC": GOLD}).rolls == {
        "GC": {date(2025, 1, 26)}
    }


def test_a_providers_future_loses_its_bars_of_0_and_fills_in_full_there():
    m = _market()
    zeros = dict.fromkeys(m.times, 1e6) | {m.times[1]: 0.0}
    m = replace(m, closes={t: next(iter(m.closes.values())) for t in ("PL", "OWN", "SPY")},
                spreads={t: {} for t in ("PL", "OWN", "SPY")},
                volumes={t: zeros for t in ("PL", "OWN", "SPY")})  # fmt: skip
    own = _spec("volume", "none")
    got = futures.priced(m, {"PL": replace(own, trigger="provider"), "OWN": own, "SPY": None})
    assert m.times[1] not in got.volumes["PL"] and len(got.volumes["PL"]) == len(m.times) - 1
    assert got.volumes["OWN"] == got.volumes["SPY"] == zeros
    held = {}
    for ticker in ("PL", "SPY"):
        want = {ticker: 0.5}
        run = simulate(got, lambda n, _w, w=want: w if n != m.times[0] else {},
                       VENUES["ibkr-us-stocks"], 100_000.0)  # fmt: skip
        held[ticker] = (run.held[1].get(ticker, 0.0), run.unvolumed, run.capped)
    assert held["PL"] == (pytest.approx(0.5), 1, 0)
    assert held["SPY"] == (0.0, 0, 1)


def test_priced_keeps_a_stated_rules_roll_bars():
    days = [T0 + timedelta(days=i) for i in range(40)]
    stated = replace(
        GOLD, months=("H",), adjustment="ratio", last_trading_day=LastDay(-1, "end", 0)
    )
    own = [t for t in days if t.date() == date(2025, 3, 1)]
    m = futures.priced(Market(days, {}, {}, {}), {"GC": stated}, {"GC": own, "SPY": own})
    assert m.roll_bars == {"GC": own}  # SPY has no contract here
    assert m.rolls == {}


def _rec(day: datetime, close: float, *, vol: float = 100.0, oi: float = 100.0,
         seen: datetime | None = None, ohlc: bool = False) -> dict:  # fmt: skip
    values = {"Close": close, "Volume": vol, "Open Interest": oi}
    if ohlc:
        values.update({"Open": close - 1.0, "High": close + 1.0, "Low": close - 2.0})
    return {"time": day.isoformat(), "values": values, "seen_at": (seen or day).isoformat()}


def _chain_days(n: int) -> list[datetime]:
    start = datetime(2025, 2, 10, 21, tzinfo=UTC)
    return [start + timedelta(days=i) for i in range(n)]


def _spec(trigger: str = "volume", adjustment: str = "ratio") -> Contract:
    return Contract(100, ("G", "J", "M"), "test roll", trigger, adjustment)


def test_unadjusted_shows_roll_gap_and_ratio_and_difference_remove_it():
    ds = _chain_days(5)
    # Contango chain: F->G rolls on ds[1] (102 -> 112.2, ratio 1.1, diff +10.2).
    # G->H rolls on ds[3] (115 -> 138, ratio 1.2, diff +23).
    # On ds[2], F's volume rebounds above G to verify rolls never go backward.
    f = Maturity("CLF", date(2025, 2, 20), [
        _rec(ds[0], 100.0, vol=500, ohlc=True),
        _rec(ds[1], 102.0, vol=200, ohlc=True),
        _rec(ds[2], 103.0, vol=900, ohlc=True),
    ])  # fmt: skip
    g = Maturity("CLG", date(2025, 4, 20), [
        _rec(ds[0], 110.0, vol=100, ohlc=True),
        _rec(ds[1], 112.2, vol=600, ohlc=True),
        _rec(ds[2], 113.3, vol=300, ohlc=True),
        _rec(ds[3], 115.0, vol=200, ohlc=True),
    ])  # fmt: skip
    h = Maturity("CLH", date(2025, 6, 20), [
        _rec(ds[2], 136.0, vol=50, ohlc=True),
        _rec(ds[3], 138.0, vol=700, ohlc=True),
        _rec(ds[4], 140.0, vol=750, ohlc=True),
    ])  # fmt: skip
    # Pass out of expiry order to verify sorting by expiry.
    mats = [h, f, g]

    unadj = continuous(mats, _spec("volume", "none"), ds[4])
    assert unadj.rolls == (
        Roll(ds[1], "CLF", "CLG", 102.0, 112.2),
        Roll(ds[3], "CLG", "CLH", 115.0, 138.0),
    )
    assert unadj.active == {ds[0]: "CLF", ds[1]: "CLG", ds[2]: "CLG", ds[3]: "CLH", ds[4]: "CLH"}
    assert unadj.actual == {ds[0]: 100.0, ds[1]: 112.2, ds[2]: 113.3, ds[3]: 138.0, ds[4]: 140.0}
    assert unadj.maturities == {
        "CLF": date(2025, 2, 20),
        "CLG": date(2025, 4, 20),
        "CLH": date(2025, 6, 20),
    }
    assert unadj.prices[ds[1]] == {"CLF": 102.0, "CLG": 112.2}
    # Unadjusted jumps from 100 to 112.2 (+12.2%) instead of F's true +2% move.
    assert [b.values["Close"] for b in unadj.bars] == [100.0, 112.2, 113.3, 138.0, 140.0]

    ratio = continuous(mats, _spec("volume", "ratio"), ds[4])
    # ds[0] scales by 1.1 * 1.2 = 1.32; ds[1], ds[2] scale by 1.2; ds[3], ds[4] unscaled.
    assert [b.values["Close"] for b in ratio.bars] == pytest.approx(
        [132.0, 134.64, 135.96, 138.0, 140.0]
    )
    assert ratio.bars[0].values["Open"] == pytest.approx(99.0 * 1.32)
    assert ratio.bars[0].values["High"] == pytest.approx(101.0 * 1.32)
    assert ratio.bars[0].values["Low"] == pytest.approx(98.0 * 1.32)
    assert ratio.bars[0].values["Volume"] == 500.0  # quantities are never rescaled
    # Ratio-adjusted return across roll 1 matches F's true 2% move with zero roll gap.
    assert ratio.bars[1].values["Close"] / ratio.bars[0].values["Close"] - 1 == pytest.approx(0.02)
    assert ratio.bars[3].values["Close"] / ratio.bars[2].values["Close"] - 1 == pytest.approx(
        115.0 / 113.3 - 1
    )

    diff = continuous(mats, _spec("volume", "difference"), ds[4])
    # ds[0] shifts by +10.2 + 23 = +33.2; ds[1], ds[2] shift by +23; ds[3], ds[4] unshifted.
    assert [b.values["Close"] for b in diff.bars] == pytest.approx(
        [133.2, 135.2, 136.3, 138.0, 140.0]
    )
    assert diff.bars[0].values["Open"] == pytest.approx(99.0 + 33.2)
    assert diff.bars[0].values["Volume"] == 500.0
    # Price-point change across roll 1 matches F's true +2.0 move with zero roll gap.
    assert diff.bars[1].values["Close"] - diff.bars[0].values["Close"] == pytest.approx(2.0)


def test_past_prices_and_backtest_do_not_change_when_a_later_roll_is_added():
    ds = _chain_days(5)
    f = Maturity(
        "CLF", date(2025, 2, 20), [_rec(ds[0], 100.0, vol=500), _rec(ds[1], 102.0, vol=200)]
    )
    g = Maturity("CLG", date(2025, 4, 20), [
        _rec(ds[0], 110.0, vol=100),
        _rec(ds[1], 112.2, vol=600),
        _rec(ds[2], 113.3, vol=600),
        _rec(ds[3], 115.0, vol=200),
    ])  # fmt: skip
    h = Maturity("CLH", date(2025, 6, 20), [
        _rec(ds[2], 136.0, vol=900, seen=ds[4]),  # unseen at ds[2]: must not cause look-ahead
        _rec(ds[3], 138.0, vol=700),
        _rec(ds[4], 140.0, vol=750),
    ])  # fmt: skip
    spec = _spec("volume", "ratio")

    # Before roll 1 happens, ds[0] is unadjusted.
    at_d0 = continuous([f, g], spec, ds[0])
    assert at_d0.rolls == () and [b.values["Close"] for b in at_d0.bars] == [100.0]

    # At ds[2], adding a third contract with a later roll at ds[3] changes nothing at ds[2].
    before = continuous([f, g], spec, ds[2])
    after = continuous([f, g, h], spec, ds[2])
    assert after == before
    assert [b.values["Close"] for b in after.bars] == pytest.approx([110.0, 112.2, 113.3])

    # Back-fill delay makes a bulk-pulled bar visible at bar time + delay.
    backfilled = Maturity("CLF", date(2025, 2, 20), [
        _rec(ds[0], 100.0, seen=ds[4]),
        _rec(ds[1], 102.0, seen=ds[4]),
    ])  # fmt: skip
    delayed = continuous([backfilled], spec, ds[1], delay=timedelta(days=1))
    assert [b.time for b in delayed.bars] == [ds[0].isoformat()]


def test_open_interest_and_days_before_expiry_and_expiry_fallback_triggers():
    ds = _chain_days(5)
    # Tie on ds[0] keeps front; OI crossover on ds[1] rolls; volume ignored by open interest.
    f = Maturity("CLF", date(2025, 2, 14), [
        _rec(ds[0], 50.0, vol=10, oi=500),
        _rec(ds[1], 51.0, vol=999, oi=500),  # equal OI does not roll
        _rec(ds[2], 52.0, vol=999, oi=400),
    ])  # fmt: skip
    g = Maturity("CLG", date(2025, 2, 16), [
        _rec(ds[0], 55.0, vol=999, oi=500),
        _rec(ds[1], 56.0, vol=10, oi=500),
        _rec(ds[2], 57.0, vol=10, oi=600),
        _rec(ds[3], 58.0, vol=10, oi=600),
    ])  # fmt: skip
    oi = continuous([f, g], _spec("open interest", "none"), ds[3])
    assert oi.rolls == (Roll(ds[2], "CLF", "CLG", 52.0, 57.0),)

    # Starting when G already leads volume picks G immediately on ds[0].
    vol_start = continuous([f, g], _spec("volume", "none"), ds[0])
    assert vol_start.active == {ds[0]: "CLG"} and vol_start.rolls == ()

    # Days before expiry with lead=2: F expires Feb 14, so ds[1] stays on F.
    # On ds[2] (Feb 12, two days before expiry), it rolls to G.
    dbe = continuous([f, g], _spec("days before expiry", "none"), ds[3], lead=2)
    assert dbe.rolls == (Roll(ds[2], "CLF", "CLG", 52.0, 57.0),)

    # When front is already within lead on ds[0], pick next live; if all within lead, pick first.
    dbe_skip = continuous([f, g], _spec("days before expiry", "none"), ds[0], lead=5)
    assert dbe_skip.active == {ds[0]: "CLG"}
    dbe_all_near = continuous([f, g], _spec("days before expiry", "none"), ds[0], lead=10)
    assert dbe_all_near.active == {ds[0]: "CLF"}

    # When the active contract expires with no bar on ds[2], the roll uses its last close.
    # Bars past every contract's expiry are skipped cleanly.
    f_short = Maturity("CLF", date(2025, 2, 11), [_rec(ds[0], 50.0), _rec(ds[1], 51.0)])
    g_short = Maturity(
        "CLG", date(2025, 2, 13), [_rec(ds[2], 56.0), _rec(ds[3], 57.0), _rec(ds[4], 58.0)]
    )
    expired = continuous([f_short, g_short], _spec("volume", "none"), ds[4])
    assert expired.rolls == (Roll(ds[2], "CLF", "CLG", 51.0, 56.0),)
    assert list(expired.active) == [ds[0], ds[1], ds[2], ds[3]]  # ds[4] is past Feb 13 expiry

    # Single contract expiring leaves no live contract on later bar.
    only_f = continuous([f_short], _spec("volume", "none"), ds[2])
    assert list(only_f.active) == [ds[0], ds[1]]


def test_continuous_refuses_bad_settings_and_non_positive_ratio_roll():
    ds = _chain_days(2)
    f = Maturity("CLF", date(2025, 2, 20), [_rec(ds[0], 0.0, vol=500), _rec(ds[1], 0.0, vol=100)])
    g = Maturity("CLG", date(2025, 4, 20), [_rec(ds[0], 10.0, vol=100), _rec(ds[1], 10.0, vol=500)])
    with pytest.raises(ValueError, match="^no contracts to build a continuous series from$"):
        continuous([], _spec(), ds[0])
    with pytest.raises(ValueError, match="^trigger 'provider' cannot roll individual contracts$"):
        continuous([f], GOLD, ds[0])
    with pytest.raises(ValueError, match="^unknown adjustment 'bad'$"):
        continuous([f], _spec("volume", "bad"), ds[0])
    with pytest.raises(ValueError, match="^lead -1 is negative$"):
        continuous([f], _spec("days before expiry", "none"), ds[0], lead=-1)
    with pytest.raises(
        ValueError, match="^" + re.escape("roll from CLF has non-positive close 0.0") + "$"
    ):
        continuous([f, g], _spec("volume", "ratio"), ds[1])
    # Difference adjustment handles zero or negative prices (such as April 2020 oil).
    diff = continuous([f, g], _spec("volume", "difference"), ds[1])
    assert [b.values["Close"] for b in diff.bars] == [10.0, 10.0]


def test_contract_level_pricing_and_two_trade_roll_cost_in_harness():
    ds = _chain_days(3)
    # F is flat at 2000; G is flat at 2200 (+10% contango); roll on ds[1].
    f = Maturity(
        "GCG", date(2025, 2, 26), [_rec(ds[0], 2000.0, vol=500), _rec(ds[1], 2000.0, vol=100)]
    )
    g = Maturity("GCJ", date(2025, 4, 28), [
        _rec(ds[0], 2200.0, vol=100),
        _rec(ds[1], 2200.0, vol=600),
        _rec(ds[2], 2200.0, vol=600),
    ])  # fmt: skip
    spec = _spec("volume", "ratio")
    cont = continuous([f, g], spec, ds[2])
    base = Market(ds, {}, {"GC": {}}, {"GC": {"2025-02": 0.001}}, rolls={"GC": {ds[1].date()}})
    m = futures.with_series(base, {"GC": cont}, {"GC": spec})
    assert "GC" not in m.rolls  # realized roll events replace estimated roll days
    assert m.closes["GC"] == {ds[0]: 2000.0, ds[1]: 2200.0, ds[2]: 2200.0}
    assert futures.period_close(m, "GC", ds[1]) == 2000.0
    assert futures.period_close(m, "GC", ds[2]) == 2200.0

    # 200,000 buys 100 units (1 contract) at actual price 2000 (NOT ratio-adjusted 2200).
    run = simulate(m, lambda _n, _w: {"GC": 1.0}, IBKR, 200_000.0)
    assert run.trades[0].price == 2000.0 and run.trades[0].quantity == pytest.approx(100.0)
    entry_cost = futures.fill(IBKR, 2000.0, 100.0, 2.0, 100.0)
    roll_fee = _trade_cost(IBKR, 100.0, cont.rolls[0], 0.001, 100.0)
    expected_roll = futures.fill(IBKR, 2000.0, 100.0, 2.0, 100.0) + futures.fill(
        IBKR, 2200.0, 100.0, 2.2, 100.0
    )
    assert roll_fee == pytest.approx(expected_roll)
    # A roll has two fills. One impact for the two legs is an error, not a free second fill.
    with pytest.raises(ValueError, match="zip"):
        _trade_cost(IBKR, 100.0, cont.rolls[0], 0.001, 100.0, impacts=(0.01,))
    assert run.costs == pytest.approx(entry_cost + expected_roll)
    # Period 1 return reflects flat F minus entry & roll costs: ZERO phantom +10% contango jump!
    assert run.returns[0] == pytest.approx(-(entry_cost + expected_roll) / 200_000.0)
    # Period 2 return reflects flat G with no extra roll cost.
    assert run.returns[1] == pytest.approx(0.0)


def test_roll_cost_scales_with_current_capital_not_stale_units():
    # Two rolls with a wide spread shrink capital.
    # The second roll must charge on the shrunk capital's units (#652).
    ds = [
        datetime(2025, 1, 20, tzinfo=UTC),
        datetime(2025, 1, 27, tzinfo=UTC),  # roll 1 (CL G roll day Jan 26)
        datetime(2025, 2, 20, tzinfo=UTC),
        datetime(2025, 2, 25, tzinfo=UTC),  # roll 2 (CL H roll day Feb 23)
    ]
    closes = {"CL": {d: 100.0 for d in ds}}
    spreads = {"CL": {"2025-01": 0.20, "2025-02": 0.20}}
    m = Market(
        ds,
        closes,
        {"CL": {}},
        spreads,
        multipliers={"CL": 1000.0},
        rolls={"CL": {date(2025, 1, 26), date(2025, 2, 23)}},
    )
    run = simulate(m, lambda _n, _w: {"CL": 1.0}, IBKR, 100_000.0)
    # Bar 0 entry: 1000 units = 1 contract -> fee 0.85 + half-spread 10,000 = 10,000.85.
    # Roll 1 (bar 0->1): 2 fills of 1000 units = 20,001.70 -> capital after bar 0 = 69,997.45.
    c0 = futures.fill(IBKR, 100.0, 1000.0, 20.0, 1000.0)
    r1 = 2 * futures.fill(IBKR, 100.0, 1000.0, 20.0, 1000.0)
    cap1 = 100_000.0 - c0 - r1
    # Roll 2 (bar 2->3) must charge on cap1 / 100 units (not 1000 units).
    r2 = 2 * futures.fill(IBKR, 100.0, cap1 / 100.0, 20.0, 1000.0)
    assert run.costs == pytest.approx(c0 + r1 + r2)


def test_missing_trigger_field_defaults_to_zero_and_maker_skip_keeps_other_tickers():
    ds = _chain_days(3)
    # Missing Volume defaults to 0.0: 0.5 beats missing on ds[0]/ds[1], and 0.5 rolls on ds[2].
    f = Maturity(
        "CLF",
        date(2025, 2, 20),
        [
            {
                "time": ds[0].isoformat(),
                "values": {"Close": 50.0, "Volume": 0.5},
                "seen_at": ds[0].isoformat(),
            },
            {
                "time": ds[1].isoformat(),
                "values": {"Close": 51.0, "Volume": 0.5},
                "seen_at": ds[1].isoformat(),
            },
            {"time": ds[2].isoformat(), "values": {"Close": 52.0}, "seen_at": ds[2].isoformat()},
        ],
    )
    g = Maturity(
        "CLG",
        date(2025, 4, 20),
        [
            {"time": ds[0].isoformat(), "values": {"Close": 55.0}, "seen_at": ds[0].isoformat()},
            {"time": ds[1].isoformat(), "values": {"Close": 56.0}, "seen_at": ds[1].isoformat()},
            {
                "time": ds[2].isoformat(),
                "values": {"Close": 57.0, "Volume": 0.5},
                "seen_at": ds[2].isoformat(),
            },
        ],
    )
    res = continuous([f, g], _spec("volume", "none"), ds[2])
    assert res.active == {ds[0]: "CLF", ds[1]: "CLF", ds[2]: "CLG"}

    # An unfilled maker limit on ticker A must still fill ticker B in the same bar.
    m = Market(
        ds[:2],
        {"A": {ds[0]: 100.0, ds[1]: 105.0}, "B": {ds[0]: 100.0, ds[1]: 95.0}},
        {"A": {}, "B": {}},
        {"A": {}, "B": {}},
        highs={"A": {ds[1]: 106.0}, "B": {ds[1]: 100.0}},
        lows={"A": {ds[1]: 101.0}, "B": {ds[1]: 94.0}},
    )
    run = simulate(
        m, lambda _n, _w: {"A": 0.5, "B": 0.5}, VENUES["ibkr-us-stocks"], 10_000.0, maker=True
    )
    assert run.unfilled == 1 and [tr.asset for tr in run.trades] == ["B"]
