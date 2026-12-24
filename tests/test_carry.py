"""The ``carry`` input: a currency pair's base short rate less its quote short rate (#1415)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies, tick
from open_familyoffice.costs import fxcarry
from open_familyoffice.costs.costs import FX_VENUE, VENUES
from open_familyoffice.costs.pairs import Rates
from open_familyoffice.data.markets.actions import known_at
from open_familyoffice.evaluation.harness import Settings, evaluate, strategy_policy
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker
from tests.test_harness import FREE

CARRY = {"carry": {}}
DAY = timedelta(days=1)
T0 = datetime(2024, 1, 1, tzinfo=UTC)  # the first close
NOW = T0 + 10 * DAY  # the start of the bar after the last close
AT = datetime(2025, 6, 1, tzinfo=UTC)  # when an evaluation is made, after every line
PX = {t: Source("prices", t) for t in ("P1", "P2", "AAA")}
BASE, Q1, Q2 = Source("fred", "BASE"), Source("fred", "Q1"), Source("fred", "Q2")
RANK = {"score": CARRY, "sizing": {"weights": "equal", "side": "long_short", "top": "top"}}


@pytest.fixture(autouse=True)
def _free_fx_fills(monkeypatch):
    """A pair's fills cost nothing here (``VENUES[FX_VENUE]``, #1189)."""
    monkeypatch.setitem(VENUES, FX_VENUE, replace(FREE, venue=FX_VENUE))


def _registry():
    """Two pairs that share a base rate, a fund with no rates, and the three rate tickers."""
    datasets = {d: Dataset(d, d, "D", "p", "https://example.org/", "free", ("daily",), "free",
                           "derived") for d in ("prices", "fred")}  # fmt: skip
    tickers = {
        "P1": Ticker("P1", "Pair 1", "fx", "X", False, "JPY", (PX["P1"],), rates=Rates("RB", "R1")),
        "P2": Ticker("P2", "Pair 2", "fx", "X", False, "CHF", (PX["P2"],), rates=Rates("RB", "R2")),
        "AAA": Ticker("AAA", "A fund", "equities", "X", True, "USD", (PX["AAA"],)),
        **{
            t: Ticker(t, t, "bonds", "FRED", False, "USD", (src,), tradable=False)
            for t, src in (("RB", BASE), ("R1", Q1), ("R2", Q2))
        },  # fmt: skip
    }
    return Registry(datasets, tickers, {}, {})


def _strategy(rule, tickers=("P1", "P2", "AAA")):
    """A daily strategy on ``tickers`` with ``rule``."""
    return Strategy("c", "C", "d", "daily", "prelive", tickers, (), {"top": 1}, rule=rule)


def _closes(n=10):
    """Each ticker's daily closes from T0, each seen an hour after its time."""
    return {src: [{"time": (T0 + i * DAY).isoformat(),
                   "seen_at": (T0 + i * DAY + timedelta(hours=1)).isoformat(),
                   "values": {"Close": 100.0 + i}} for i in range(n)]
            for src in PX.values()}  # fmt: skip


def _rate(rate, known, day=-1):
    """A rate line dated T0 + ``day`` days, public at ``known``."""
    return {"time": (T0 + day * DAY).isoformat(), "seen_at": AT.isoformat(),
            "values": {"value": rate, KNOWN: known.timestamp()}}  # fmt: skip


EARLY = T0 - 30 * DAY
RATES = {BASE: [_rate(5.0, EARLY)], Q1: [_rate(1.0, EARLY)], Q2: [_rate(6.0, EARLY)]}


def _read(rates, now=NOW, ticker="P1", backs=range(10), rule=None):
    """The carry that a rule reading ``carry`` sees at ``now``, through the harness's own feed.

    Returns:
        Each offset's value, newest first, with None where the input has no value. Also the
        series that the strategy's data held.
    """
    seen: dict[str, object] = {}

    def probe(data, at):
        ctx = Context(data, ("P1", "P2", "AAA"), {}, ticker, at)
        out = []
        for back in backs:
            try:
                out.append(value(CARRY, ctx, back))
            except Short:
                out.append(None)
        seen["values"], seen["series"] = out, set(data.series)
        return {}

    s = _strategy(rule or RANK)
    strategy_policy(_registry(), s, {**_closes(), **rates}, probe)(now, {})
    return seen["values"], seen["series"]


# The grammar


def test_carry_parses_bare_or_called_and_takes_no_field():
    assert expr.parse("carry") == CARRY
    assert expr.parse("carry()") == CARRY
    assert expr.parse("mean(carry, n)") == {"mean": {"of": CARRY, "window": "n"}}
    spec.node(CARRY, {}, "rule.score")
    spec.node({"carry": None}, {}, "rule.score")
    with pytest.raises(spec.SpecError, match=r"^rule.score.carry: unknown field base$"):
        spec.node({"carry": {"base": "x"}}, {}, "rule.score")
    [entry] = [e for e in expr.schema()["$defs"]["node"]["oneOf"] if "carry" in e["properties"]]
    assert entry["properties"]["carry"]["anyOf"][1] == {"type": "null"}


# Reading the carry


def test_a_pair_with_both_rates_known_reads_base_less_quote_at_each_bar():
    values, series = _read(RATES)
    assert values == [4.0] * 10
    assert _read(RATES, ticker="P2")[0] == [-1.0] * 10
    # The rule names the pairs' rates, so the strategy sees them. The harness's bill doesn't.
    assert series == {*PX.values(), BASE, Q1, Q2}


def test_a_bar_with_one_rate_unknown_has_no_carry():
    # The quote rate is public from the start of day 4: the bars before then have no carry.
    late = {**RATES, Q1: [_rate(1.0, T0 + 4 * DAY)]}
    assert _read(late)[0] == [4.0] * 6 + [None] * 4
    # With no quote rate stored, no bar has a carry, and the pair isn't held.
    assert _read({BASE: RATES[BASE]})[0] == [None] * 10
    # Read at the bar, before the quote rate is public, the newest bar has none either.
    assert _read(late, now=T0 + 3 * DAY, backs=range(1))[0] == [None]


def test_a_base_rate_known_after_the_quote_rate_counts_from_then_too():
    late = {**RATES, BASE: [_rate(5.0, T0 + 7 * DAY)]}
    assert _read(late)[0] == [4.0] * 3 + [None] * 7


def test_a_ticker_with_no_rates_has_no_carry_and_is_not_held():
    assert _read(RATES, ticker="AAA")[0] == [None] * 10
    assert strategies.Data(_registry(), {}).registry.tickers["AAA"].rates is None
    rule = spec.check({"score": CARRY, "sizing": {"weights": "equal", "side": "long"}}, {})
    data = strategies.Data(_registry(), {
        PX[t]: [Bar((T0 + i * DAY).isoformat(), {"Close": 1.0}) for i in range(3)]
        for t in ("P1", "AAA")} | {src: [Bar((T0 - DAY).isoformat(), {"value": v})]
                                   for src, v in ((BASE, 5.0), (Q1, 1.0))})  # fmt: skip
    # P1 is the one ticker with a score, so the rule holds it alone.
    assert interpret(rule, ("P1", "AAA"), {})(data, NOW) == {"P1": 1.0}


def test_a_rate_revised_after_the_bar_reads_its_first_release_at_that_bar():
    # The base rate's first release, 5%, is public early. A revision to 7% is public on day 6.
    revised = {**RATES, BASE: [_rate(5.0, EARLY), _rate(7.0, T0 + 6 * DAY)]}
    assert _read(revised, now=T0 + 5 * DAY, backs=range(1))[0] == [4.0]
    assert _read(revised, now=T0 + 6 * DAY, backs=range(1))[0] == [6.0]
    # A new value dated after the bar, public later, isn't read at the bar either.
    later = {**RATES, BASE: [*RATES[BASE], _rate(9.0, T0 + 8 * DAY, day=7)]}
    assert _read(later, now=T0 + 7 * DAY, backs=range(1))[0] == [4.0]
    assert _read(later, now=T0 + 9 * DAY, backs=range(1))[0] == [8.0]


def test_the_rule_ranks_pairs_by_their_carry():
    rule = spec.check(RANK, {"top": 1})
    targets = []

    def run(data, at):
        targets.append(interpret(rule, ("P1", "P2", "AAA"), {"top": 1})(data, at))
        return targets[-1]

    strategy_policy(_registry(), _strategy(RANK), {**_closes(), **RATES}, run)(NOW, {})
    # P1 carries 4% a year and P2 -1%: long the highest, short the lowest. AAA has no score.
    assert targets == [{"P1": 0.5, "P2": -0.5}]


# The pull plan


def test_a_rule_that_reads_carry_pulls_each_pair_s_rates_once():
    reg = _registry()
    reads_carry = _strategy(RANK)
    assert strategies.filed(reg, reads_carry) == [BASE, Q1, Q2]
    assert strategies.reads(reg, reads_carry) == [*PX.values(), BASE, Q1, Q2]
    assert strategies.filed(reg, replace(reads_carry, tickers=("AAA",))) == []
    prices_only = replace(reads_carry, rule={"score": {"price": {}}, "sizing": {}})
    assert strategies.filed(reg, prices_only) == []
    # Without carry, the strategy doesn't see the pairs' rates, which the harness reads.
    assert _read(RATES, rule=prices_only.rule)[1] == set(PX.values())


def test_the_tick_pulls_the_rates_daily_for_a_live_rule_that_reads_carry():
    reg = _registry()
    reg.strategies["c"] = replace(_strategy(RANK), status="live")
    wanted = tick.needs(reg, [])
    assert all(wanted[src, "daily"] == "daily" for src in (BASE, Q1, Q2))
    assert fxcarry.rate_sources(reg, "P1") == (BASE, Q1)
    assert fxcarry.rate_sources(reg, "AAA") is None


# The look-ahead oracle


def test_the_oracle_still_catches_a_planted_look_ahead_with_a_carry_rule():
    reg, s = _registry(), _strategy(RANK)
    rule = spec.check(RANK, {"top": 1})
    targets = interpret(rule, s.tickers, {"top": 1})
    records = {**_closes(40), **RATES}
    sound = evaluate(reg, records, s, targets, AT, Settings(FREE))
    assert sound.checks[0].name == "look-ahead oracle" and sound.checks[0].passed

    def leaky(lines, _t, _delay):  # a bug that hands over every bar, the future too
        return [Bar(b.time.isoformat(), b.values) for b in known_at(lines, AT)]

    leaked = evaluate(reg, records, s, targets, AT, Settings(FREE, feed=leaky))
    assert not leaked.checks[0].passed and leaked.verdict == "rejected"
