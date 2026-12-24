"""The ``regime`` and ``calm`` inputs, and a rule's ``scale`` (#1532)."""

import math
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest

from open_familyoffice import strategies
from open_familyoffice.evaluation import conditions
from open_familyoffice.evaluation.harness import simulate
from open_familyoffice.regimes import reads as regime_reads
from open_familyoffice.regimes import scale
from open_familyoffice.rules import expr, ready, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker
from tests.test_harness import FREE
from tests.test_stress import _market

DAY = timedelta(days=1)
START = datetime(2020, 1, 1, tzinfo=UTC)
PX = Source("prices", "A")
PB = Source("prices", "B")
VIX, SPREAD = conditions.FACTORS
REGIME = {"regime": {"model": "markov"}}
CALM = {"calm": {"model": "mixture"}}
LONG = {"weights": "equal", "side": "long"}
FIRST, STEP = 12, 5  # a short refit schedule, so the tests run fast


@pytest.fixture(autouse=True)
def _short_schedule(monkeypatch):
    monkeypatch.setattr(conditions, "FIRST", FIRST)
    monkeypatch.setattr(conditions, "REFIT", STEP)


def _registry(strategies_=None):
    """Two stocks with prices, and the factors' dataset."""
    datasets = {name: Dataset(name, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for name in ("prices", "fred")}  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "NYSE", True, "USD", (Source("prices", t),))
               for t in ("A", "B")}  # fmt: skip
    return Registry(datasets, tickers, strategies_ or {}, {})


def _levels(count, seed=3):
    """Each day's VIX and term spread: calm days, then a stretch of fear."""
    rng = np.random.default_rng(seed)
    calm = np.c_[rng.normal(14, 1, count // 2), rng.normal(1.0, 0.1, count // 2)]
    fear = np.c_[rng.normal(40, 8, count - count // 2), rng.normal(0.0, 0.6, count - count // 2)]
    return np.r_[calm, fear].tolist()


def _factor(column, levels, days, late=DAY):
    """A factor's daily bars on ``days``, each public ``late`` after its day starts."""
    return [Bar((START + d * DAY).isoformat(),
                {"value": levels[d][column], KNOWN: (START + d * DAY + late).timestamp()})
            for d in days]  # fmt: skip


def _closes(count):
    """Daily closes at 21:00 UTC each day from START."""
    return [Bar((START + i * DAY + timedelta(hours=21)).isoformat(), {"Close": 10.0 + i})
            for i in range(count)]  # fmt: skip


def _data(count, levels=None, vix_days=None):
    """The prices and both factors over ``count`` days."""
    levels = levels or _levels(count)
    days = range(count)
    return strategies.Data(_registry(), {
        PX: _closes(count),
        VIX: _factor(0, levels, vix_days if vix_days is not None else days),
        SPREAD: _factor(1, levels, days)})  # fmt: skip


def _at(day):
    """The end of a day's bar: what a reading on that day sees."""
    return START + day * DAY + timedelta(hours=22)


# The grammar


def test_regime_and_calm_parse_and_check_their_model():
    assert expr.parse("regime(markov)") == REGIME
    assert expr.parse("calm(mixture)") == CALM
    rule = {"score": REGIME, "sizing": LONG}
    assert spec.check(rule, {}) == rule
    with pytest.raises(spec.SpecError, match=r"regime\.model: one of mixture, markov"):
        spec.check({**rule, "score": {"regime": {"model": "hsmm"}}}, {})
    with pytest.raises(spec.SpecError, match=r"calm\.model: one of mixture, markov"):
        spec.check({**rule, "score": {"calm": {"model": "smoothed"}}}, {})


def test_scale_is_an_optional_node_of_the_rule_and_compiles_from_an_expression():
    rule = expr.compile_rule({"score": "price", "scale": "calm(mixture)", "sizing": LONG})
    assert rule["scale"] == CALM
    assert spec.check(rule, {}) == rule
    with pytest.raises(spec.SpecError, match="unknown operator"):
        spec.check({**rule, "scale": {"nothing": {}}}, {})


def test_each_regime_choice_is_a_new_family_and_a_threshold_a_new_trial():
    def rule(model, op="le"):
        return {
            "score": {"price": {}},
            "sizing": LONG,
            "when": {op: {"a": {"regime": {"model": model}}, "b": {"value": {"name": "k"}}}},
        }

    # The model and the condition are in the rule, so they make another family (#7).
    assert spec.family(rule("markov")) != spec.family(rule("mixture"))
    assert spec.family(rule("markov")) != spec.family(rule("markov", "lt"))
    # The threshold is a parameter, so a new value is another trial of the same family.
    assert spec.trial(rule("markov"), {"k": 0}) != spec.trial(rule("markov"), {"k": 1})


# The reading


def test_the_values_are_the_filtered_probabilities_of_the_factor_rows():
    count = 40
    levels = _levels(count)
    data = _data(count, levels)
    ctx = Context(data, ("A",), {}, "A", _at(count - 1))
    probs = {name: conditions.probabilities(levels, memory, conditions.STATES, FIRST, STEP)
             for name, memory in conditions.MODELS.items()}  # fmt: skip
    for name in conditions.MODELS:
        calm = regime_reads.on_bars(ctx, "calm", name)
        found = regime_reads.on_bars(ctx, "regime", name)
        # A day's row is public when the next day starts. So the bar of day d sees the row of
        # day d − 1. Row FIRST is the first with probabilities, and day FIRST + 1 sees it.
        assert len(calm) == len(found) == count - FIRST - 1
        expected = probs[name][FIRST : count - 1]
        assert calm == pytest.approx([p[0] for p in expected])
        assert found == [float(np.argmax(p)) for p in expected]
        assert all(0.0 <= c <= 1.0 for c in calm)
        assert set(found) <= set(map(float, range(conditions.STATES)))
    # The newest bar reads at the time of the reading: a later reading sees the day's row.
    late = Context(data, ("A",), {}, "A", START + count * DAY + timedelta(hours=1))
    assert regime_reads.on_bars(late, "calm", "mixture")[-1] == pytest.approx(
        probs["mixture"][count - 1][0]
    )
    # The reading keeps its list, so the next read of the same input is the same list.
    assert regime_reads.on_bars(ctx, "calm", "markov") is regime_reads.on_bars(
        ctx, "calm", "markov"
    )


def test_before_the_first_fit_there_is_no_value_and_the_gate_holds_bills():
    levels = _levels(30)
    parameters = {"k": 3}  # every condition passes, so only a missing value shuts the gate
    rule = spec.check(expr.compile_rule({"score": "price", "when": "regime(markov) <= $k",
                                         "sizing": LONG}), parameters)  # fmt: skip
    held = interpret(rule, ("A",), parameters)
    # The feed holds the bars up to the reading. Row FIRST is public on day FIRST + 1.
    before, after = _data(FIRST + 1, levels), _data(FIRST + 2, levels)
    assert held(before, _at(FIRST)) == {}
    assert held(after, _at(FIRST + 1)) == {"A": 1.0}
    with pytest.raises(Short):
        value(REGIME, Context(before, ("A",), {}, "A", _at(FIRST)))
    first = Context(after, ("A",), {}, "A", _at(FIRST + 1))
    assert value(REGIME, first) in {float(j) for j in range(conditions.STATES)}
    assert value(REGIME, first) == regime_reads.on_bars(first, "regime", "markov")[-1]
    with pytest.raises(Short):
        value(REGIME, first, 1)  # the bar before has no value
    # With no prices, or no rows yet, the inputs read nothing.
    empty = strategies.Data(_registry(), {PX: []})
    assert regime_reads.on_bars(Context(empty, ("A",), {}, "A", _at(0)), "calm", "markov") == []
    blank = Context(_data(1, levels), ("A",), {}, "A", _at(0))
    assert regime_reads.on_bars(blank, "regime", "mixture") == []


def test_a_value_never_changes_when_later_days_are_added():
    levels = _levels(60)
    early = Context(_data(35, levels), ("A",), {}, "A", _at(34))
    later = Context(_data(60, levels), ("A",), {}, "A", _at(59))
    for op in ("calm", "regime"):
        for name in conditions.MODELS:
            before = regime_reads.on_bars(early, op, name)
            after = regime_reads.on_bars(later, op, name)
            assert after[: len(before)] == pytest.approx(before)


def test_a_row_needs_every_factor_on_its_date_and_waits_for_the_last_to_be_public():
    count = 30
    levels = _levels(count)
    # The VIX has no value on day 5, so day 5 has no row and the rows skip it.
    data = _data(count, levels, vix_days=[d for d in range(count) if d != 5])
    ctx = Context(data, ("A",), {}, "A", _at(count - 1))
    state = regime_reads.factors(ctx)
    rows = [levels[d] for d in range(count - 1) if d != 5]
    assert state.runs["mixture"].rows == rows
    # The newest day's values are public at the start of the next day, after the reading.
    assert state.known[-1] == (START + (count - 1) * DAY).timestamp()
    # A row public at the very time of the reading counts: day 9's row is public at day 10.
    exact = regime_reads.factors(Context(data, ("A",), {}, "A", START + 10 * DAY))
    assert len(exact.known) == 9 and exact.known[-1] == (START + 10 * DAY).timestamp()
    # A late spread holds the row back until it is public, even with the VIX's value public.
    series = dict(data.series)
    series[SPREAD] = _factor(1, levels, range(count), late=3 * DAY)
    slow = Context(strategies.Data(_registry(), series), ("A",), {}, "A", _at(count - 1))
    assert len(regime_reads.factors(slow).known) == count - 3 - 1  # day 5 has no row


def test_the_reading_keeps_its_work_as_the_feed_grows_and_starts_again_on_a_new_list():
    count = 30
    levels = _levels(count)
    full = _data(count, levels)
    feed = {PX: [], VIX: [], SPREAD: []}  # each list grows in place as the run moves on
    data = strategies.Data(_registry(), feed)
    history: dict = {}
    kept = None
    for day in range(count):
        for source, bars in feed.items():
            bars.extend(full.series[source][len(bars) : day + 1])
        ctx = Context(data, ("A",), {}, "A", _at(day), history=history)
        state = regime_reads.factors(ctx)
        assert kept is None or state is kept
        assert len(state.known) == day  # each day's row is public the next day
        kept = state
    whole = Context(full, ("A",), {}, "A", _at(count - 1))
    assert regime_reads.on_bars(ctx, "calm", "markov") == pytest.approx(
        regime_reads.on_bars(whole, "calm", "markov")
    )
    # A new list, as when the feed rebuilds its view, starts the work again.
    feed[VIX] = list(feed[VIX])
    again = regime_reads.factors(Context(data, ("A",), {}, "A", _at(count - 1), history=history))
    assert again is not kept and again.known == kept.known


# The sizing


def _scaled_rule(scale):
    return spec.check(expr.compile_rule({"score": "price", "scale": scale, "sizing": LONG}),
                      {"two": 2, "nan": math.nan, "half": 0.5, "held": 1.0})  # fmt: skip


def test_scale_multiplies_each_share_by_calm():
    count = 40
    levels = _levels(count)
    data = _data(count, levels)
    parameters = {"two": 2, "nan": math.nan, "half": 0.5}
    held = interpret(_scaled_rule("calm(mixture)"), ("A",), parameters)
    calms = []
    for day in range(FIRST + 1, count):
        upto = _data(day + 1, levels)
        calms.append(value(CALM, Context(upto, ("A",), {}, "A", _at(day))))
        expected = {"A": pytest.approx(calms[-1])} if calms[-1] >= scale.HELD else {}
        assert held(upto, _at(day)) == expected
    assert min(calms) < 0.5  # so an unscaled book, at 1.0, would differ
    assert held(_data(FIRST + 1, levels), _at(FIRST)) == {}  # no calm yet: nothing is held
    # A scale is clipped to at most 1, so it can only shrink the book. One that isn't finite,
    # or is below HELD, holds nothing.
    assert interpret(_scaled_rule("$half"), ("A",), parameters)(data, _at(3)) == {"A": 0.5}
    assert interpret(_scaled_rule("$two"), ("A",), parameters)(data, _at(3)) == {"A": 1.0}
    negative = _scaled_rule("difference($half, $two)")
    assert interpret(negative, ("A",), parameters)(data, _at(3)) == {}
    assert interpret(_scaled_rule("$held"), ("A",), {**parameters, "held": scale.HELD})(
        data, _at(3)
    ) == {"A": scale.HELD}
    tiny = {**parameters, "held": scale.HELD / 2}
    assert interpret(_scaled_rule("$held"), ("A",), tiny)(data, _at(3)) == {}
    assert interpret(_scaled_rule("$nan"), ("A",), parameters)(data, _at(3)) == {}


def test_a_scale_that_rounds_a_share_to_0_units_makes_no_trade_and_the_run_completes(monkeypatch):
    # HELD is patched to 0, so the scale keeps the share and the harness must skip the order.
    monkeypatch.setattr(scale, "HELD", 0.0)
    rule = _scaled_rule("$held")
    tiny = {"two": 2, "nan": math.nan, "half": 0.5, "held": 5e-324}
    policy = interpret(rule, ("A",), tiny)
    data = _data(5)
    assert policy(data, _at(3)) == {"A": 5e-324}
    m = _market({"A": [100.0] * 3, "B": [100.0] * 3})
    # 5e-324 of a capital of 10, at a price of 100, rounds to 0 units.
    run = simulate(m, lambda _n, _w: {"B": 0.5} | policy(data, _at(3)), FREE, 10.0)
    assert [t.asset for t in run.trades] == ["B"]
    assert len(run.returns) == 2 and all("A" not in h for h in run.held)


def test_a_scale_with_no_value_passes_over_its_ticker_and_not_the_next():
    def read(node, ctx):
        if ctx.ticker == "B":
            raise Short
        return 0.5

    ctx = Context(_data(5), ("B", "A"), {}, None, _at(4))
    assert scale.scaled({"x": {}}, {"B": 1.0, "A": 0.4}, ctx, read) == {"A": 0.2}
    assert scale.scaled(None, {"B": 1.0}, ctx, read) == {"B": 1.0}


def test_a_run_is_ready_only_where_its_scale_has_a_value():
    levels = _levels(30)
    rule = _scaled_rule("calm(markov)")

    def evaluable(day):
        data = _data(day + 1, levels)
        closes = {"A": {datetime.fromisoformat(b.time): b.values["Close"]
                        for b in data.series[PX]}}  # fmt: skip
        now = START + day * DAY + timedelta(hours=21)
        return ready.evaluable(rule, ("A",), {}, data, now, closes, {}, {})

    assert not evaluable(FIRST)
    assert evaluable(FIRST + 1)


# The pull plan


def test_a_rule_that_reads_the_regime_reads_the_factors_once():
    rule = {"score": {"price": {}}, "when": REGIME, "sizing": LONG}
    s = Strategy("r", "R", "d", "daily", "prelive", ("A",), (), {}, rule=rule)
    reg = _registry({"r": s})
    assert strategies.filed(reg, s) == list(conditions.FACTORS)
    calm = replace(s, rule={**rule, "when": None, "scale": CALM})
    assert strategies.filed(reg, calm) == list(conditions.FACTORS)
    # A factor that the strategy lists already isn't read twice.
    assert strategies.filed(reg, replace(s, datasets=(VIX,))) == [SPREAD]
    assert strategies.filed(reg, replace(s, rule={**rule, "when": {"price": {}}})) == []


def test_a_ticker_with_no_value_is_passed_over_and_the_next_still_counts():
    count = 30
    levels = _levels(count)
    data = _data(count, levels)
    # B prices only the last two days, so its 5-bar return and its calm have no value early.
    series = {**data.series, PB: _closes(count)[-2:]}
    both = strategies.Data(_registry(), series)
    parameters = {"w": 5, "half": 0.5}
    tickers = ("B", "A")  # B first, so a stop at B would leave A out
    rule = spec.check(expr.compile_rule({"score": "return(price, w)", "sizing": LONG}),
                      parameters)  # fmt: skip
    closes = {t: {datetime.fromisoformat(b.time): b.values["Close"] for b in series[src]}
              for t, src in (("A", PX), ("B", PB))}  # fmt: skip
    now = START + (count - 1) * DAY + timedelta(hours=21)
    assert ready.evaluable(rule, tickers, parameters, both, now, closes, {}, {})
    # The scale: B is held by its score, but has no calm before its own first bar's row. The
    # scale is 0.5 wherever calm has a value, so a calm below scale.HELD doesn't hide the skip.
    half = "difference($half, difference(calm(markov), calm(markov)))"
    scaled = spec.check(expr.compile_rule({"score": "$half", "scale": half, "sizing": LONG}),
                        parameters)  # fmt: skip
    only_b = {**series, PB: _closes(count)[-1:]}
    one = strategies.Data(_registry(), only_b)
    held = interpret(scaled, tickers, parameters)(one, _at(count - 1))
    assert set(held) == {"A", "B"}
    # With no bars for B at all, B has no calm, and A is still held.
    none_b = strategies.Data(_registry(), {**series, PB: []})
    held = interpret(scaled, tickers, parameters)(none_b, _at(count - 1))
    assert set(held) == {"A"}


def test_one_bar_reads_the_last_row_and_no_bars_read_nothing_with_rows():
    count = 30
    levels = _levels(count)
    data = _data(count, levels)
    one = strategies.Data(_registry(), {**data.series, PX: _closes(count)[-1:]})
    ctx = Context(one, ("A",), {}, "A", _at(count - 1))
    probs = conditions.probabilities(levels, False, conditions.STATES, FIRST, STEP)
    assert regime_reads.on_bars(ctx, "calm", "mixture") == pytest.approx([probs[count - 2][0]])
    assert regime_reads.at(ctx, "calm", "mixture", 0) == pytest.approx(probs[count - 2][0])
    none = strategies.Data(_registry(), {**data.series, PX: []})
    empty_ctx = Context(none, ("A",), {}, "A", _at(count - 1))
    assert regime_reads.on_bars(empty_ctx, "calm", "mixture") == []
    with pytest.raises(Short):
        regime_reads.at(empty_ctx, "calm", "mixture", 0)


def test_at_matches_on_bars_across_offsets_and_reading_times():
    count = 40
    levels = _levels(count)
    data = _data(count, levels)
    # A late reading time advances only the newest bar (back == 0), never earlier bars.
    late = Context(data, ("A",), {}, "A", START + count * DAY + timedelta(hours=1))
    for op, node in (("regime", REGIME), ("calm", CALM)):
        model = node[op]["model"]
        expected = regime_reads.on_bars(late, op, model)
        for back in range(len(expected)):
            assert regime_reads.at(late, op, model, back) == pytest.approx(expected[-1 - back])
            assert value(node, late, back) == pytest.approx(expected[-1 - back])
        # The bar just before the first fitted row has no value.
        with pytest.raises(Short):
            regime_reads.at(late, op, model, len(expected))
        # An offset at or past the number of bars raises Short.
        with pytest.raises(Short):
            regime_reads.at(late, op, model, count)
    # Confirm back == 0 saw the late row while back == 1 stayed on its own bar's time.
    probs = conditions.probabilities(levels, False, conditions.STATES, FIRST, STEP)
    assert regime_reads.at(late, "calm", "mixture", 0) == pytest.approx(probs[count - 1][0])
    assert regime_reads.at(late, "calm", "mixture", 1) == pytest.approx(probs[count - 3][0])
    # Confirm value() takes the single-offset fast path instead of rebuilding on_bars().
    for op, node in (("regime", REGIME), ("calm", CALM)):
        fresh = Context(data, ("A",), {}, "A", _at(count - 1))
        assert value(node, fresh, 0) == pytest.approx(
            regime_reads.at(fresh, op, node[op]["model"], 0)
        )
        assert (op, node[op]["model"], "A") not in fresh.cache
    # Empty known list raises Short even when bars exist.
    no_factors = strategies.Data(_registry(), {PX: _closes(3)})
    with pytest.raises(Short):
        regime_reads.at(Context(no_factors, ("A",), {}, "A", _at(2)), "regime", "markov", 0)
