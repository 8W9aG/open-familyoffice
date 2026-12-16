"""A portfolio whose weights switch with a market regime (#3126)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import backtests, units
from open_familyoffice.fields import RegistryError
from open_familyoffice.harness import Settings
from open_familyoffice.portfolios import combined, evaluate_portfolio, regime_reader
from open_familyoffice.switching import regime as regime_switch
from open_familyoffice.switching.regime import REGIME, Switch, forced_at, signals, summary
from open_familyoffice.units import Holding, _portfolio
from tests.test_harness import AT, FREE
from tests.test_portfolios import TARGETS, _world
from tests.test_units import RATE, P, _write, root  # noqa: F401 (root is a fixture)

NOW = datetime(2020, 3, 2, tzinfo=UTC)  # inside the walk, so AAA hasn't ended
BLOCK = {"ticker": "AAA", "when": "price > $zero", "parameters": {"zero": 0},
         "then": {"a": 1}, "otherwise": {"b": 1}}  # fmt: skip


def _read(**block):
    return _portfolio(Path("p.yaml"), {
        "name": "P", "description": "D", "status": "prelive", "weighting": REGIME,
        "strategies": [{"strategy": "a"}, {"strategy": "b"}], "regime": {**BLOCK, **block},
    })  # fmt: skip


def _regime_world(when="price > $zero", hold=1):
    """The two-strategy world of the portfolio tests, with a regime on AAA's price."""
    reg, p, records = _world(weights=(None, None))
    regime = _read(when=when, hold=hold).regime
    return reg, replace(p, weighting=REGIME, regime=regime), records


# The registry


def test_the_registry_reads_the_condition_as_a_strategy_on_its_ticker():
    r = _read().regime
    assert (r.signal.id, r.signal.tickers, r.signal.horizon) == ("p-regime", ("AAA",), "daily")
    assert r.signal.rule["when"] == {"gt": {"a": {"price": {}}, "b": {"value": {"name": "zero"}}}}
    assert (r.hold, r.on, r.off, r.forced) == (1, {"a": 1.0, "b": 0.0}, {"a": 0.0, "b": 1.0}, None)
    assert _read(hold=3, horizon="weekly").regime.hold == 3
    assert _read(horizon="weekly").regime.signal.horizon == "weekly"
    assert _read(then={"a": 0.25, "b": 0.75}).regime.on == {"a": 0.25, "b": 0.75}
    plain = {
        "name": "P",
        "description": "D",
        "status": "prelive",
        "strategies": [{"strategy": "a"}],
    }
    assert _portfolio(Path("p.yaml"), plain).regime is None


@pytest.mark.parametrize(
    ("block", "match"),
    [
        ({"hold": 0}, r"^p\.yaml: the regime's hold is 0: give 1 act or more$"),
        ({"hold": True}, "the regime's hold is True"),
        ({"hold": 1.5}, "the regime's hold is 1.5"),
        ({"then": [1]}, r"^p\.yaml: regime then is not a mapping of strategies to weights$"),
        ({"otherwise": {}}, "regime otherwise is not a mapping"),
        ({"then": {"a": 0.5, "c": 0.5}}, r"^p\.yaml: regime then names c, which the portfolio "),
        ({"then": {"a": 1.5, "b": -0.5}}, r"^p\.yaml: regime then gives b -0\.5: give 0 or more$"),
        ({"then": {"a": True}}, "regime then gives a True"),
        ({"then": {"a": "half"}}, "regime then gives a 'half'"),
        ({"otherwise": {"a": 0.5}}, r"^p\.yaml: regime otherwise sums to 0\.5, not 1$"),
        ({"when": "price > nothing"}, r"^p\.yaml: the regime's condition: .*unknown operator"),
        ({"colour": "red"}, r"^p\.yaml: unknown colour$"),
    ],
)  # fmt: skip
def test_a_bad_regime_is_refused(block, match):
    with pytest.raises(RegistryError, match=match):
        _read(**block)


def test_the_block_and_the_weighting_go_together():
    held = [{"strategy": "a"}, {"strategy": "b"}]
    base = {"name": "P", "description": "D", "status": "prelive", "strategies": held}
    alone = ({"weighting": REGIME}, {"regime": BLOCK}, {"weighting": "equal", "regime": BLOCK})
    for fields in alone:
        with pytest.raises(RegistryError, match="a regime block goes with the regime weighting"):
            _portfolio(Path("p.yaml"), {**base, **fields})


def _regime_yaml(ticker="AAA", status="prelive", dataset="rates", symbol="DGS10"):
    return (P.replace("prelive", status) + "  - strategy: hold-a\n  - strategy: pair\n"
            f"weighting: regime\nregime:\n  ticker: {ticker}\n"
            f"  datasets:\n    - {{dataset: {dataset}, symbol: {symbol}}}\n"
            "  when: series(rates.DGS10) > $level\n  parameters: {level: 3}\n"
            "  then: {pair: 1}\n  otherwise: {hold-a: 1}\n")  # fmt: skip


def test_the_registry_checks_the_condition_s_ticker_and_series(root):  # noqa: F811
    _write(root, "tickers", "DGS10", RATE)  # an untradable series may clock the condition
    _write(root, "portfolios", "switch", _regime_yaml(ticker="DGS10"))
    p = units.load(root).portfolios["switch"]
    assert p.regime.signal.datasets == (units.Source("rates", "DGS10"),)
    assert p.tickers == ["AAA", "BBB"]  # the condition's ticker isn't held
    for text, match in (
        (_regime_yaml(ticker="ZZZ"), "regime ticker"),
        (_regime_yaml(dataset="nowhere"), "regime dataset"),
        (_regime_yaml(symbol="DGS2"), "the regime reads rates DGS2, which is no ticker's source"),
    ):  # fmt: skip
        _write(root, "portfolios", "switch", text)
        with pytest.raises(RegistryError, match=match):
            units.load(root)


def test_a_regime_portfolio_can_t_be_live_yet(root):  # noqa: F811
    for unit in ("hold-a", "pair"):
        path = root / "strategies" / f"{unit}.yaml"
        path.write_text(path.read_text().replace("status: prelive", "status: live"))
    _write(root, "portfolios", "switch", _regime_yaml(status="live"))
    with pytest.raises(RegistryError, match="a regime portfolio can't be live yet"):
        units.load(root)


def test_signals_lists_only_the_regime_portfolios_conditions():
    regime = _read()
    plain = replace(regime, regime=None)
    assert signals([plain, regime, plain]) == [regime.regime.signal]


# The switch


def test_with_a_hold_of_1_the_switch_follows_each_reading():
    s = Switch(1)
    assert [s.step(x) for x in (False, True, False, False, True)] == [False, True, False, False,
                                                                      True]  # fmt: skip


def test_the_switch_keeps_a_new_state_for_its_hold():
    s = Switch(2)
    assert [s.step(x) for x in (True, False, False, True, True, False)] == [
        True, True, False, False, True, True]  # fmt: skip


def test_a_forced_reading_is_false_before_the_first_and_the_last_one_after():
    f = {AT: True, AT + timedelta(days=2): False}
    times = sorted(f)
    assert not forced_at(times, f, AT - timedelta(days=1))
    assert forced_at(times, f, AT + timedelta(days=1))
    assert not forced_at(times, f, AT + timedelta(days=3))


def test_the_summary_is_empty_for_a_portfolio_without_a_regime():
    assert summary({}) == {}
    assert summary({AT: True}) == {"regime on share": 1.0, "regime switches": 0.0}


# The harness


def test_the_portfolio_holds_the_then_weights_while_the_condition_holds():
    reg, p, records = _regime_world()
    states = {}
    assert combined(reg, p, records, TARGETS, states=states)(NOW, {}) == {"AAA": 1.0, "BBB": 0.0}
    assert states == {NOW: True}
    reg, p, records = _regime_world(when="price < $zero")
    assert combined(reg, p, records, TARGETS)(NOW, {}) == {"AAA": 0.0, "BBB": 1.0}


def test_the_condition_reads_through_the_portfolio_s_feed():
    reg, p, records = _regime_world()

    def blind(_lines, _now, _horizon):
        return []

    state = regime_reader(reg, p.regime, records, blind, None)
    assert state(NOW) == (False, {"a": 0.0, "b": 1.0})  # with no bars the condition can't hold


def test_the_portfolio_reads_forced_states_in_place_of_its_condition():
    reg, p, records = _regime_world(hold=2)
    later = NOW + timedelta(days=1)
    forced = replace(p, regime=replace(p.regime, forced={NOW: False, later: True}))
    policy, states = combined(reg, forced, records, TARGETS, states=(states := {})), states
    assert policy(NOW, {}) == {"AAA": 0.0, "BBB": 1.0}
    assert policy(later, {}) == {"AAA": 0.0, "BBB": 1.0}  # the hold keeps the first state
    assert policy(later + timedelta(days=1), {}) == {"AAA": 1.0, "BBB": 0.0}
    assert list(states.values()) == [False, False, True]


def test_a_regime_portfolio_s_record_has_its_on_share_and_its_switches():
    reg, p, records = _regime_world()
    settings = Settings(FREE)
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, settings)
    # At the first act, no close is known yet, so the condition can't hold: one switch.
    assert e.metrics["regime on share"].value == pytest.approx(118 / 119)
    assert e.metrics["regime switches"].value == 1.0
    assert e.weights == {"a": pytest.approx(118 / 119), "b": pytest.approx(1 / 119)}
    start = datetime(2020, 1, 1, tzinfo=UTC)  # the walk's first day
    flip = {start + timedelta(days=d): d % 40 < 20 for d in range(0, 120, 10)}
    forced = replace(p, regime=replace(p.regime, forced=flip))
    e = evaluate_portfolio(reg, records, forced, TARGETS, AT, settings)
    assert 0 < e.metrics["regime on share"].value < 1 and e.metrics["regime switches"].value > 1
    plain = replace(p, weighting=None, regime=None)
    assert "regime on share" not in evaluate_portfolio(reg, records, plain, TARGETS, AT,
                                                       settings).metrics  # fmt: skip


def test_the_fingerprint_reads_the_regime_and_keeps_the_others():
    reg, p, _records = _regime_world()
    plain = replace(p, weighting=None, regime=None)
    assert backtests.portfolio_fingerprint(reg, plain) == backtests.portfolio_fingerprint(
        reg, replace(plain, regime=None))  # fmt: skip
    base = backtests.portfolio_fingerprint(reg, p)
    assert base != backtests.portfolio_fingerprint(reg, plain)
    for changed in (replace(p.regime, hold=2), replace(p.regime, on={"a": 0.5, "b": 0.5}),
                    replace(p.regime, off={"a": 1.0, "b": 0.0}),
                    _regime_world(when="price < $zero")[1].regime):  # fmt: skip
        assert backtests.portfolio_fingerprint(reg, replace(p, regime=changed)) != base


def test_a_regime_portfolio_without_weights_is_equal_outside_the_harness():
    # The tick can't hold a regime portfolio (#3272); the plain weights fall back to equal.
    from open_familyoffice.portfolios import weights

    _reg, p, _records = _regime_world()
    assert weights(p, {"a": {"AAA": 1.0}, "b": {"BBB": 1.0}}, {}) == {"a": 0.5, "b": 0.5}
    assert p.holdings == (Holding("a", None), Holding("b", None))
    assert regime_switch.weights(p.regime, True) is not p.regime.on  # a copy
