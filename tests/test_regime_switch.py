"""A portfolio whose weights switch with a market regime (#3126)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import unit_links, units
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.fields import RegistryError
from open_familyoffice.phases import portfolio_backtests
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
    full = {k: v for k, v in {**BLOCK, **block}.items() if v is not None}  # None drops a key
    return _portfolio(Path("p.yaml"), {
        "name": "P", "description": "D", "status": "prelive", "weighting": REGIME,
        "strategies": [{"strategy": "a"}, {"strategy": "b"}], "regime": full,
    })  # fmt: skip


BLENDED = {"when": None, "blend": "ratio(price, $top)", "parameters": {"top": 200}}


def _regime_world(when="price > $zero", hold=1, **block):
    """The two-strategy world of the portfolio tests, with a regime on AAA's price."""
    reg, p, records = _world(weights=(None, None))
    regime = _read(when=when, hold=hold, **block).regime
    return reg, replace(p, weighting=REGIME, regime=regime), records


def _blend_world(**block):
    """The same world, with a blend on AAA's price over 200."""
    reg, p, records = _world(weights=(None, None))
    regime = _read(**{**BLENDED, **block}).regime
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
        ({"when": None}, r"^p\.yaml: a regime gives a when or a blend: give one of them$"),
        ({"blend": "price"}, r"^p\.yaml: a regime gives a when or a blend: give one of them$"),
        ({**BLENDED, "hold": 2}, r"^p\.yaml: a regime blend has no switch, so it takes no hold$"),
        ({**BLENDED, "blend": "price > nothing"}, "the regime's condition: .*unknown operator"),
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
        with pytest.raises(RegistryError, match=r"^p\.yaml: a regime block goes with the regime "
                                                "weighting, and only with it$"):  # fmt: skip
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
        (_regime_yaml(ticker="ZZZ"), "^portfolios/switch: regime ticker 'ZZZ' is not in the"),
        (_regime_yaml(dataset="nowhere"), "^portfolios/switch: regime dataset 'nowhere' is not"),
        (_regime_yaml(symbol="DGS2"), "^portfolios/switch: the regime reads rates DGS2, which is "
                                      "no ticker's source$"),
        (_regime_yaml(symbol="DGS2}\n    - {dataset: rates, symbol: DGS5"),
         "the regime reads rates DGS2, rates DGS5, which"),
    ):  # fmt: skip
        _write(root, "portfolios", "switch", text)
        with pytest.raises(RegistryError, match=match):
            units.load(root)


def test_a_regime_portfolio_can_be_live(root):  # noqa: F811
    for unit in ("hold-a", "pair"):
        path = root / "strategies" / f"{unit}.yaml"
        path.write_text(path.read_text().replace("status: prelive", "status: live"))
    _write(root, "portfolios", "switch", _regime_yaml(status="live"))
    reg = units.load(root)
    assert reg.portfolios["switch"].status == "live"  # the tick keeps its state (#3272)
    unit_links.regime(reg, reg.portfolios["switch"])  # it raises nothing


def test_the_registry_reads_a_blend_as_the_scale_of_a_holding_of_its_ticker():
    r = _read(**BLENDED).regime
    assert r.blend and r.hold == 1 and "when" not in r.signal.rule
    assert r.signal.rule["scale"] == {"ratio": {"a": {"price": {}},
                                                "b": {"value": {"name": "top"}}}}  # fmt: skip
    assert not _read().regime.blend
    bare = _read(when=None, blend="calm(markov)", parameters=None).regime  # no parameters
    assert bare.blend and dict(bare.signal.parameters) == {}
    assert r.hashed() == {"hold": 1, "on": r.on, "off": r.off, "blend": True}
    assert "blend" not in _read().regime.hashed()  # a switch's fingerprint is as before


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
    last_on = {AT: False, AT + timedelta(days=2): True}
    assert not forced_at(sorted(last_on), last_on, AT - timedelta(days=1))  # not the last one


def test_the_summary_is_empty_for_a_portfolio_without_a_regime():
    assert summary({}) == {}
    assert summary({AT: True}) == {"regime on share": 1.0, "regime switches": 0.0}


def test_a_blend_s_summary_is_its_mean_weight_and_the_sum_of_its_moves():
    days = [AT + timedelta(days=d) for d in range(4)]
    out = summary(dict(zip(days, (0.2, 0.6, 0.1, 0.1), strict=True)))
    assert out == {"regime on share": pytest.approx(0.25), "regime switches": pytest.approx(0.9)}


def test_a_blend_is_the_signal_s_target_clipped_to_0_and_1():
    assert regime_switch.blended({}) == 0.0
    assert regime_switch.blended({"AAA": 0.3}) == 0.3
    assert regime_switch.blended({"AAA": -0.5}) == 0.0
    assert regime_switch.blended({"AAA": 2.0}) == 1.0


def test_a_blend_s_weights_mix_the_two_states():
    r = _read(**BLENDED, then={"a": 0.8, "b": 0.2}).regime
    assert regime_switch.weights(r, 0.5) == pytest.approx({"a": 0.4, "b": 0.6})
    assert regime_switch.weights(r, 0.0) == {"a": 0.0, "b": 1.0}
    assert regime_switch.weights(r, 1.0) == pytest.approx({"a": 0.8, "b": 0.2})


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


def test_a_blend_portfolio_holds_each_strategy_by_the_blend():
    reg, p, records = _blend_world()
    states = {}
    out = combined(reg, p, records, TARGETS, states=states)(NOW, {})
    b = states[NOW]
    assert 0 < b < 1  # AAA's walk stays below 200
    assert out == pytest.approx({"AAA": b, "BBB": 1 - b})
    reg, p, records = _blend_world(parameters={"top": 1})  # far above 1: all on then
    assert combined(reg, p, records, TARGETS)(NOW, {}) == pytest.approx({"AAA": 1.0, "BBB": 0.0})


def test_a_blend_reads_no_switch_and_takes_forced_weights():
    reg, p, records = _blend_world()

    def blind(_lines, _now, _horizon):
        return []

    assert regime_reader(reg, p.regime, records, blind, None)(NOW) == (0.0, {"a": 0.0, "b": 1.0})
    later = NOW + timedelta(days=1)
    forced = replace(p, regime=replace(p.regime, forced={NOW: 0.25, later: 0.75}))
    state = regime_reader(reg, forced.regime, records, blind, None)
    assert state(NOW) == (0.25, {"a": 0.25, "b": 0.75})
    assert state(later) == (0.75, {"a": 0.75, "b": 0.25})  # no hold keeps the first weight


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
    print_of = portfolio_backtests.portfolio_fingerprint
    assert print_of(reg, plain) == print_of(reg, replace(plain, regime=None))
    base = portfolio_backtests.portfolio_fingerprint(reg, p)
    assert base != portfolio_backtests.portfolio_fingerprint(reg, plain)
    for changed in (replace(p.regime, hold=2), replace(p.regime, on={"a": 0.5, "b": 0.5}),
                    replace(p.regime, off={"a": 1.0, "b": 0.0}),
                    _regime_world(when="price < $zero")[1].regime,
                    replace(p.regime, blend=True)):  # fmt: skip
        assert portfolio_backtests.portfolio_fingerprint(reg, replace(p, regime=changed)) != base


def test_a_regime_portfolio_without_weights_is_equal_outside_the_harness():
    # The tick reads a regime's weights from switching.paper; the plain weights are equal.
    from open_familyoffice.portfolios import weights

    _reg, p, _records = _regime_world()
    assert weights(p, {"a": {"AAA": 1.0}, "b": {"BBB": 1.0}}, {}) == {"a": 0.5, "b": 0.5}
    assert p.holdings == (Holding("a", None), Holding("b", None))
    assert regime_switch.weights(p.regime, True) is not p.regime.on  # a copy
