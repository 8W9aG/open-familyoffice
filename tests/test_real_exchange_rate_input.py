"""The ``real_exchange_rate`` input: each pair's base currency's real effective rate (#5079)."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import strategies, unit_links, units
from open_familyoffice.costs import a_shares, pairs
from open_familyoffice.costs.pairs import Rates
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.fields import RegistryError
from open_familyoffice.grammar import own_series, window_slices
from open_familyoffice.rules import expr, interpreter_context, spec
from open_familyoffice.rules.interpreter import Context, Short, clock_of, interpret, value
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.strategies import own
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

DAY = timedelta(days=1)
T0 = datetime(2024, 1, 1, tzinfo=UTC)
AT = datetime(2025, 6, 1, tzinfo=UTC)
PX = {t: Source("prices", t) for t in ("P1", "P2", "P3")}
R1, R2 = Source("fred", "RBX1"), Source("fred", "RBX2")
REAL = {"real_exchange_rate": {}}
CHANGE = {"return": {"of": REAL, "window": "months"}}


def _registry():
    """Two pairs that name a real rate, one pair that names none, and the two rates."""
    datasets = {d: Dataset(d, d, "D", "p", "https://example.org/", "free", ("daily",), "free",
                           "raw") for d in ("prices", "fred")}  # fmt: skip
    pair = Ticker("P3", "Pair", "fx", "X", False, "USD", (PX["P3"],), rates=Rates("X1", "X2"))
    return Registry(datasets, {
        "P1": replace(pair, id="P1", sources=(PX["P1"],), real_exchange_rate="X1"),
        "P2": replace(pair, id="P2", sources=(PX["P2"],), real_exchange_rate="X2"),
        "P3": pair,
        **{t: Ticker(t, t, "economic", "BIS", False, "USD", (src,), tradable=False)
           for t, src in (("X1", R1), ("X2", R2))},
    }, {}, {})  # fmt: skip


def _strategy(rule, tickers=("P1", "P2", "P3")):
    return Strategy("c", "C", "d", "daily", "prelive", tickers, (), {"months": 2, "zero": 0},
                    rule=rule)  # fmt: skip


def _closes(n=12):
    return {src: [{"time": (T0 + i * DAY).isoformat(),
                   "seen_at": (T0 + i * DAY + timedelta(hours=1)).isoformat(),
                   "values": {"Close": 100.0 + i}} for i in range(n)]
            for src in PX.values()}  # fmt: skip


def _real(level, day, known):
    """An index line for T0 + ``day`` days, public at T0 + ``known`` days."""
    return {"time": (T0 + day * DAY).isoformat(), "seen_at": AT.isoformat(),
            "values": {"value": level, KNOWN: (T0 + known * DAY).timestamp()}}  # fmt: skip


RECORDS = {
    R1: [_real(100.0, -90, -80), _real(105.0, -60, -50), _real(110.0, -30, 4)],
    R2: [_real(100.0, -90, -80), _real(95.0, -60, -50), _real(80.0, -30, 4)],
}


def test_the_operator_parses_and_has_a_schema():
    assert expr.parse("real_exchange_rate") == REAL
    assert expr.parse("return(real_exchange_rate, months)") == CHANGE
    spec.node(CHANGE, {"months": 60}, "rule.score")
    with pytest.raises(spec.SpecError, match="real_exchange_rate"):
        spec.node({"real_exchange_rate": {"field": "x"}}, {}, "rule.score")
    nodes = expr.schema()["$defs"]["node"]["oneOf"]
    assert any("real_exchange_rate" in str(n) for n in nodes)


def test_it_keeps_the_clock_of_its_own_series():
    assert clock_of(REAL, {}) == clock_of(CHANGE, {}) == "series"
    assert clock_of({"difference": {"a": CHANGE, "b": {"price": {}}}}, {}) == "bars"


def test_sources_come_once_each_and_only_from_pairs_that_name_one():
    reg = _registry()
    assert own_series.source(reg, "P1") == R1
    assert own_series.source(reg, "P3") is None
    assert own_series.sources(reg, ["P2", "P1", "P3", "P2"]) == [R2, R1]


def test_a_rule_that_reads_it_pulls_each_pair_s_series():
    reg = _registry()
    sizing = {"weights": "equal", "side": "long"}
    assert own.filed(reg, _strategy({"score": CHANGE, "sizing": sizing})) == [R1, R2]
    assert own.filed(reg, _strategy({"score": {"price": {}}, "sizing": sizing})) == []


def test_fields_name_the_series_that_each_input_reads():
    data = strategies.Data(_registry(), {})
    assert own_series.fields(data, "real_exchange_rate", {}, "P2") == {
        "dataset": "fred", "symbol": "RBX2"}  # fmt: skip
    assert own_series.fields(data, "real_exchange_rate", {}, "P3") is None
    # The other inputs need no registry, so a feed without one can read them.
    named = {"dataset": "fred", "symbol": "DGS10"}
    assert own_series.fields(None, "series", named, "P1") is named
    assert own_series.fields(None, "cot", {"report": "tff", "field": "lev_net"}, "P1") == {
        "dataset": "cftc-cot", "symbol": "tff.P1", "field": "lev_net"}  # fmt: skip


def _policy(rule):
    s = _strategy(rule)
    return strategy_policy(_registry(), s, {**_closes(), **RECORDS},
                           interpret(s.rule, s.tickers, s.parameters))  # fmt: skip


def test_the_window_counts_monthly_values_that_are_public():
    rule = {"score": {"difference": {"a": {"value": {"name": "zero"}}, "b": CHANGE}},
            "sizing": {"weights": "score", "side": "long_short"}}  # fmt: skip
    policy = _policy(rule)
    # The third value is public on day 4, so a change over two values has no answer before it.
    assert policy(T0 + 3 * DAY, {}) == {}
    # P1 gained 10% in real terms and P2 lost 20%. P3 names no series, so it isn't held.
    assert policy(T0 + 5 * DAY, {}) == {"P1": pytest.approx(-0.5), "P2": pytest.approx(0.5)}


def test_beside_a_bar_input_it_still_counts_its_own_values():
    data = strategies.Data(_registry(), {})
    ctx = Context(data, ("P3",), {"months": 2}, "P3", T0)
    assert ctx.input("real_exchange_rate", {}) == ([], 0)
    with pytest.raises(Short):
        value(REAL, ctx)
    # The price change is the same for each pair, so only the real change can rank them.
    price = {"return": {"of": {"price": {}}, "window": "months"}}
    rule = {"score": {"difference": {"a": price, "b": CHANGE}},
            "sizing": {"weights": "score", "side": "long_short"}}  # fmt: skip
    assert _policy(rule)(T0 + 5 * DAY, {}) == {
        "P1": pytest.approx(-0.5), "P2": pytest.approx(0.5)}  # fmt: skip


def test_only_a_tradable_pair_may_name_one():
    path, block = Path("x.yaml"), {"real_exchange_rate": "RBJPBIS"}
    assert pairs.real_exchange_rate(path, {}, False) is None
    assert pairs.real_exchange_rate(path, block, True) == "RBJPBIS"
    text = ("^x.yaml: real_exchange_rate names one ticker, "
            "and only a tradable ticker in fx has it$")  # fmt: skip
    for fields, pair in ((block, False), ({"real_exchange_rate": ["RBJPBIS"]}, True)):
        with pytest.raises(RegistryError, match=text):
            pairs.real_exchange_rate(path, fields, pair)


def test_the_named_ticker_must_exist():
    reg = _registry()
    unit_links.tickers(reg)
    reg.tickers["P1"] = replace(reg.tickers["P1"], real_exchange_rate="NOPE")
    with pytest.raises(
        RegistryError, match="^tickers/P1: real exchange rate 'NOPE' is not in the registry$"
    ):
        unit_links.tickers(reg)


def test_a_ticker_file_keeps_the_fields_read_beside_the_real_rate():
    base = {"name": "N", "venue": "V", "currency": "USD", "regulated": True,
            "sources": [{"dataset": "prices", "symbol": "S"}]}  # fmt: skip
    path = Path("S.yaml")
    pair = units._ticker(
        path,
        base
        | {"market": "fx", "rates": {"base": "RB", "quote": "RQ"}, "real_exchange_rate": "RBX"},
    )
    assert (pair.real_exchange_rate, pair.a_share, pair.share_class, pair.borrow) == (
        "RBX", None, None, None)  # fmt: skip
    fee = {"percent": 2, "source": "https://example.org/", "checked": date(2026, 12, 1)}
    share = units._ticker(path, base | {"market": "equities", "share_class": "B", "borrow": fee})
    assert (share.share_class, share.borrow.rate) == ("B", pytest.approx(0.02))
    board = next(b for b in a_shares.BOARDS if b != a_shares.STAR)
    china = {"market": "equities", "currency": a_shares.CURRENCY, "a_share": board}
    assert units._ticker(path, base | china).a_share == board


def test_a_block_s_error_names_the_ticker_s_file():
    base = {"name": "N", "venue": "V", "currency": "USD", "regulated": True,
            "sources": [{"dataset": "prices", "symbol": "S"}]}  # fmt: skip
    share = base | {"market": "equities"}
    assert units._ticker(Path("S.yaml"), share | {"share_count": "B"}).share_count == "B"
    for fields in (share | {"real_exchange_rate": "RBX"}, share | {"team": 3}):
        with pytest.raises(RegistryError, match="^S.yaml: "):
            units._ticker(Path("S.yaml"), fields)


def test_only_inputs_on_the_bars_or_with_their_own_clock_are_sliced():
    ctx = Context(strategies.Data(_registry(), {}), ("P1",), {"months": 2}, "P1", T0)
    assert window_slices.sliceable({"price": {}}, ctx)
    assert window_slices.sliceable(REAL, ctx)
    lag = {"lag": {"of": {"price": {}}, "bars": "months"}}
    for node in (lag, {"regime": {}}, {"calm": {}}):
        assert not window_slices.sliceable(node, ctx)


def test_a_change_below_a_bar_node_reads_its_own_clock_as_of_that_bar():
    bars = [Bar((T0 + i * DAY).isoformat(), {"Close": 100.0 + i}) for i in range(6)]
    data = strategies.Data(_registry(), {PX["P1"]: bars})
    ctx = Context(data, ("P1",), {"months": 2}, "P1", T0 + 5 * DAY)
    price = {"price": {}}
    on_bars, back = interpreter_context._clocked(price, "price", replace(ctx, on_bars=False), 3)
    assert (on_bars.on_bars, back) == (True, 3)
    below = replace(ctx, on_bars=True)
    own_clock, back = interpreter_context._clocked(CHANGE, "return", below, 2)
    assert (own_clock.on_bars, own_clock.asof, back) == (False, below.cutoff(2), 0)
    assert own_clock.asof is not None
