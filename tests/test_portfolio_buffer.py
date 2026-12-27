"""A portfolio's trading buffer on its net weights (#1640)."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from open_familyoffice import tick
from open_familyoffice.evaluation.harness import Settings, market, simulate, strategy_policy
from open_familyoffice.fields import RegistryError
from open_familyoffice.paper_trading import portfolio_targets
from open_familyoffice.phases import portfolio_backtests
from open_familyoffice.portfolios import combined, simulated_portfolio
from open_familyoffice.sizing.weights import apply_buffer, net_buffer
from open_familyoffice.store.store import Store
from open_familyoffice.tick_reads import drifted_at
from open_familyoffice.units import Holding, load
from tests.test_harness import AT, FREE
from tests.test_portfolio_weighting import _read
from tests.test_portfolios import TARGETS, _world
from tests.test_tick import T0, Fetchers, _status, code, root  # noqa: F401 (root is a fixture)
from tests.test_units import _write

# The registry


def test_a_portfolio_reads_its_buffer():
    assert _read(buffer=0.1).buffer == 0.1
    assert _read(buffer=1).buffer == 1.0
    assert _read().buffer is None


@pytest.mark.parametrize("value", [0, -0.1, 1.5, True, "half"])
def test_a_bad_buffer_is_refused(value):
    with pytest.raises(RegistryError, match=f"the buffer is {value!r}: give a share above 0"):
        _read(buffer=value)


def test_the_fingerprint_reads_the_buffer_and_keeps_the_others():
    reg, p, _ = _world()
    none = portfolio_backtests.portfolio_fingerprint(reg, p)
    assert portfolio_backtests.portfolio_fingerprint(reg, replace(p, buffer=0.1)) != none
    assert portfolio_backtests.portfolio_fingerprint(reg, replace(p, buffer=0.2)) != (
        portfolio_backtests.portfolio_fingerprint(reg, replace(p, buffer=0.1)))  # fmt: skip


# The rule


def test_a_net_weight_inside_the_buffer_is_kept():
    assert net_buffer({"A": 0.5, "B": 0.5}, {"A": 0.54, "B": 0.46}, 0.1) == {"A": 0.54, "B": 0.46}


def test_a_net_weight_past_the_buffer_trades_to_its_target():
    assert net_buffer({"A": 0.5, "B": 0.5}, {"A": 0.6, "B": 0.4}, 0.1) == {"A": 0.5, "B": 0.5}
    # Each ticker is judged alone: A is kept, B is not.
    assert net_buffer({"A": 0.5, "B": 0.5}, {"A": 0.48, "B": 0.4}, 0.1) == {"A": 0.48, "B": 0.5}


def test_an_entry_and_an_exit_always_trade():
    assert net_buffer({"A": 0.5}, {}, 0.5) == {"A": 0.5}  # entry
    assert net_buffer({}, {"A": 0.5}, 1.0) == {}  # exit, even with the widest buffer
    assert apply_buffer({}, {"A": 0.5}, 1.0, 1.0) == {}  # a strategy's buffer too


def test_a_kept_weight_never_levers_the_book_past_its_target_or_1():
    # Kept, A and B would hold 1.08 against a target of 1: so both trade to the target.
    assert net_buffer({"A": 0.5, "B": 0.5}, {"A": 0.54, "B": 0.54}, 0.1) == {"A": 0.5, "B": 0.5}
    # A levered target of 1.5 lets a kept weight take the book up to 1.5, not past it.
    assert net_buffer({"A": 1.0, "B": 0.5}, {"A": 1.0, "B": 0.48}, 0.1) == {"A": 1.0, "B": 0.48}
    assert net_buffer({"A": 0.4}, {"A": 0.42}, 0.1) == {"A": 0.42}  # below 1, the cap is 1


# The backtest


def test_the_combined_policy_keeps_a_drifted_net_weight_inside_the_buffer():
    reg, p, records = _world(weights=(0.5, 0.5))
    plain = combined(reg, p, records, TARGETS)
    banded = combined(reg, replace(p, buffer=0.1), records, TARGETS)
    drifted = {"AAA": 0.53, "BBB": 0.47}
    assert plain(AT, drifted) == {"AAA": 0.5, "BBB": 0.5}
    assert banded(AT, drifted) == drifted
    assert banded(AT, {"AAA": 0.6, "BBB": 0.4}) == {"AAA": 0.5, "BBB": 0.5}
    assert banded(AT, {}) == {"AAA": 0.5, "BBB": 0.5}  # the first bar enters at the target


def test_a_buffered_portfolio_trades_less_than_an_unbuffered_one():
    reg, p, records = _world(weights=(0.5, 0.5))
    m = market({s.symbol: lines for s, lines in records.items()}, AT)
    plain = simulate(m, combined(reg, p, records, TARGETS), FREE, 100_000.0)
    banded = simulate(m, combined(reg, replace(p, buffer=0.2), records, TARGETS), FREE, 100_000.0)
    assert banded.turnover < plain.turnover
    assert len(banded.trades) < len(plain.trades)


# The tick


def test_the_ledger_weights_drift_with_the_prices():
    line = {"at": "2026-01-02T00:00:00+00:00", "targets": {"A": 0.5, "B": 0.5},
            "prices": {"A": 80.0, "B": 100.0}}  # fmt: skip
    at = datetime(2026, 1, 5, tzinfo=UTC)
    held = drifted_at([line], at, {"A": 100.0, "B": 100.0})
    assert held == {"A": pytest.approx(0.625 / 1.125), "B": pytest.approx(0.5 / 1.125)}
    # A ticker with no price at either end keeps its weight.
    assert drifted_at([line], at, {"B": 100.0}) == {"A": 0.5, "B": 0.5}
    assert drifted_at([{**line, "prices": {"A": 0.0}}], at, {"A": 1.0}) == {"A": 0.5, "B": 0.5}
    # A book worth nothing keeps its weights, and a ledger with no action by now gives none.
    short = {**line, "targets": {"A": -2.0}, "prices": {"A": 50.0}}
    assert drifted_at([short], at, {"A": 100.0}) == {"A": -2.0}
    assert drifted_at([line], datetime(2026, 1, 1, tzinfo=UTC), {"A": 1.0}) == {}
    # A line with no prices keeps its weights.
    bare = {k: v for k, v in line.items() if k != "prices"}
    assert drifted_at([bare], at, {"A": 100.0}) == {"A": 0.5, "B": 0.5}


@pytest.mark.parametrize(("before", "then", "want"), [
    ({"AAA": 0.55, "BBB": 0.45}, {"AAA": 100.0, "BBB": 100.0}, {"AAA": 0.55, "BBB": 0.45}),
    ({"AAA": 0.5, "BBB": 0.5}, {"AAA": 80.0, "BBB": 100.0}, {"AAA": 0.625 / 1.125,
                                                            "BBB": 0.5 / 1.125}),
    ({"AAA": 0.7, "BBB": 0.3}, {"AAA": 100.0, "BBB": 100.0}, {"AAA": 0.5, "BBB": 0.5}),
])  # fmt: skip
def test_the_tick_buffers_a_live_portfolio_as_the_backtest_does(root, tmp_path, monkeypatch,  # noqa: F811
                                                                 before, then, want):  # fmt: skip
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", "name: M\ndescription: D\nstatus: live\nbuffer: 0.2\n"
           "strategies:\n  - strategy: hold-a\n  - strategy: pair\n")  # fmt: skip
    for reader in (tick, portfolio_targets):
        monkeypatch.setattr(reader, "fills", lambda *_a, **_k: {"AAA": 100.0, "BBB": 100.0})
    store = Store(tmp_path)
    store.act("portfolios", "mix", datetime(2026, 1, 1, tzinfo=UTC), before, then)
    tick.run(load(root), store, T0, Fetchers(), code({"hold-a": {"AAA": 1.0},
                                                      "pair": {"BBB": 1.0}}))  # fmt: skip
    targets = store.ledger("portfolios", "mix")[-1]["targets"]
    assert targets == {t: pytest.approx(w) for t, w in want.items()}


# A buffered member (#3473)


def _member(weight_a, with_b=True):
    """A portfolio whose member ``a`` buffers by 0.2, and whose ``b`` holds BBB, if it is in.

    Args:
        weight_a: Member ``a``'s weight.
        with_b: Whether the portfolio also holds ``b``, at the rest of the weight.

    Returns:
        The registry, the portfolio and the records.
    """
    reg, p, records = _world()
    a = replace(reg.strategies["a"], rule={"sizing": {"buffer": "band"}}, parameters={"band": 0.2})
    holdings = (Holding("a", weight_a), *((Holding("b", 1 - weight_a),) if with_b else ()))
    p = replace(p, holdings=holdings)
    return replace(reg, strategies={**reg.strategies, "a": a}), p, records


def _swing(_d, now):
    """A target that moves by less than the buffer on most days, and past it on some."""
    return {"AAA": (0.5, 0.55, 0.8, 0.52)[now.toordinal() % 4]}


SWING = {"a": _swing, "b": TARGETS["b"]}


def _runs(weight_a, with_b=True):
    """The portfolio's run and member ``a``'s run alone, on one market."""
    reg, p, records = _member(weight_a, with_b)
    m = market({s.symbol: lines for s, lines in records.items()}, AT)
    alone = strategy_policy(reg, reg.strategies["a"], records, _swing)
    policy = combined(reg, p, records, SWING, closes=m.closes)
    return (simulate(m, policy, FREE, 100_000.0),
            simulate(m, alone, FREE, 100_000.0))  # fmt: skip


def test_a_buffered_member_alone_in_a_portfolio_makes_its_own_trades():
    together, alone = _runs(1.0, with_b=False)
    both = (together, alone)
    held, quantities = ([[h.get("AAA") for h in r.held] for r in both],
                        [[t.quantity for t in r.trades] for r in both])  # fmt: skip
    assert held[0] == pytest.approx(held[1]) and quantities[0] == pytest.approx(quantities[1])
    assert [(t.asset, t.day) for t in together.trades] == [(t.asset, t.day) for t in alone.trades]


def test_a_buffered_member_keeps_its_own_held_weight_beside_another_member():
    together, alone = _runs(0.5)
    mine = [h["AAA"] for h in alone.held]
    # The member's buffer kept a drifted weight at least once, so the test reads the buffer.
    assert any(w not in (0.5, 0.55, 0.8, 0.52) for w in mine)
    assert [h["AAA"] / 0.5 for h in together.held] == pytest.approx(mine)


def test_a_member_buffers_against_its_own_book_not_the_portfolios():
    reg, p, records = _member(0.5)
    wants = iter([0.9, 0.8])
    policy = combined(reg, p, records, {"a": lambda _d, _n: {"AAA": next(wants)},
                                        "b": TARGETS["b"]})  # fmt: skip
    assert policy(AT, {}) == {"AAA": pytest.approx(0.45), "BBB": pytest.approx(0.5)}
    # With no closes, member a's book does not drift: it holds 0.9. Its new target of 0.8 is
    # within 0.2 of that, so it keeps 0.9. Against the portfolio's 0.45, 0.8 would trade.
    assert policy(AT, {"AAA": 0.45, "BBB": 0.5})["AAA"] == pytest.approx(0.45)


def test_the_portfolio_run_drifts_a_buffered_members_book_by_the_markets_closes():
    reg, p, records = _member(0.5)
    sim = simulated_portfolio(reg, records, p, SWING, AT, Settings(FREE))
    _together, alone = _runs(0.5)
    # Without the market's closes, the member's book would not drift, and its buffer would
    # keep other weights.
    assert [h["AAA"] / 0.5 for h in sim.run.held] == pytest.approx([h["AAA"] for h in alone.held])
