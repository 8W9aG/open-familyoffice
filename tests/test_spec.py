"""Declarative strategies: the grammar, the interpreter and the sizing (#612)."""

# Reads data: units

import math
import statistics
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.evaluation.harness import Settings, evaluate, strategy_policy
from open_familyoffice.fields import RegistryError
from open_familyoffice.rules import interpreter, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, per_year, size, value
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source
from tests.test_harness import AT, FREE, _registry, _walk

T0 = datetime(2024, 1, 1, tzinfo=UTC)
VIX = Source("fred", "VIXCLS")


class Fake:
    """Each ticker's closes and each series' values, one bar a day from T0."""

    def __init__(self, prices, series=None, step=timedelta(days=1)):
        self.prices, self.step = prices, step
        self.series = {s: self._bars(xs, "value") for s, xs in (series or {}).items()}

    def _bars(self, xs, name):
        return [Bar((T0 + i * self.step).isoformat(), {name: x}) for i, x in enumerate(xs)]

    def ticker(self, ticker):
        return self._bars(self.prices[ticker], "Close")

    def filed(self, ticker, field):
        return self.series.get(Source("sec-xbrl", f"{ticker}.{field}"), [])

    def insider(self, ticker, field):
        return self.series.get(Source("sec-insiders", f"{ticker}.{field}"), [])

    def text(self, ticker, field):
        return self.series.get(Source("sec-text", f"{ticker}.{field}"), [])

    def member(self, ticker, index):
        bars = self.series.get(Source("index-history", f"{index}.{ticker}"), [])
        return [Bar(b.time, {"member": b.values["value"]}) for b in bars]

    def since(self, ticker, event):
        bars = self.series.get(Source("since", f"{event}.{ticker}"), [])
        return [Bar(b.time, {"days": b.values["value"]}) for b in bars]


PRICE = {"price": {}}
P = {"w": 2, "n": 1, "k": 3, "one": 1, "half": 0.5, "two": 2, "flag": True, "word": "x"}


def read(node, prices, ticker="A", back=0, series=None, parameters=P):
    spec.node(node, parameters, "test")
    ctx = Context(Fake(prices, series), tuple(prices), parameters, ticker)
    return value(node, ctx, back)


# The grammar


@pytest.mark.parametrize(
    ("node", "match"),
    [
        ([], "a node is a mapping with one operator"),
        ({"price": {}, "value": {"name": "w"}}, "a node is a mapping with one operator"),
        ({"eval": {}}, "unknown operator 'eval'"),
        ({"return": {"of": PRICE, "window": "w", "x": 1}}, "unknown field x"),
        ({"return": {"of": PRICE}}, "missing field window"),
        ({"return": {"of": PRICE, "window": 20}}, "20 is not the name of a numeric parameter"),
        ({"return": {"of": PRICE, "window": "nope"}}, "'nope' is not the name of a numeric"),
        ({"return": {"of": PRICE, "window": "flag"}}, "'flag' is not the name of a numeric"),
        ({"return": {"of": PRICE, "window": "word"}}, "'word' is not the name of a numeric"),
        ({"and": {"of": []}}, "test.and.of: give a list of nodes"),
        ({"and": {"of": PRICE}}, "test.and.of: give a list of nodes"),
        ({"and": {"of": [PRICE, {"eval": {}}]}}, r"test.and.of\[1\]: unknown operator"),
        ({"series": {"dataset": "fred", "symbol": 3}}, "test.series.symbol: give a text"),
        (
            {
                "lag": {"of": PRICE, "bars": "n"},
            },
            None,
        ),
        ({"rank": "x"}, "test.rank: give its fields as a mapping"),
    ],
)
def test_the_grammar_refuses_what_it_can_t_say(node, match):
    if match is None:
        spec.node(node, P, "test")
        return
    with pytest.raises(spec.SpecError, match=match):
        spec.node(node, P, "test")


def rule(**sizing):
    return {"score": {"return": {"of": PRICE, "window": "one"}},
            "sizing": {"weights": "equal", "side": "long", **sizing}}  # fmt: skip


@pytest.mark.parametrize(
    ("bad", "match"),
    [
        ("text", "^rule: give its fields as a mapping$"),
        ({"sizing": rule()["sizing"]}, "^rule: missing field score$"),
        ({**rule(), "entry": PRICE}, "^rule: unknown field entry$"),
        (
            rule(weights="hrp"),
            "^rule.sizing.weights: one of equal, score, inverse_volatility, forecast, share$",
        ),
        (rule(side="short"), "^rule.sizing.side: one of long, long_short, sign, balanced$"),
        (rule(gross="eleven"), r"^rule.sizing.gross: eleven must be in \(0, 10\]$"),
        (rule(cap="two"), r"^rule.sizing.cap: two must be in \(0, 1\]$"),
        (rule(gross="zero"), r"^rule.sizing.gross: zero must be in \(0, 10\]$"),
        (rule(cap="zero"), r"^rule.sizing.cap: zero must be in \(0, 1\]$"),
        (rule(top="half"), "^rule.sizing.top: half must be a whole number, at least 1$"),
        (rule(top="zero"), "^rule.sizing.top: zero must be a whole number, at least 1$"),
        (rule(weights="inverse_volatility"), "need a window$"),
        (rule(target_volatility="half"), "need a window$"),
        (rule(target_variance="half"), "need a window$"),
        (
            {**rule(), "score": {"price": {"days": "weekends"}}},
            "^rule.score.price.days: one of all, weekdays$",
        ),
        (
            rule(target_variance="half", target_volatility="half", window="w"),
            "^rule.sizing: target_volatility and target_variance can't both be set$",
        ),
        (rule(window="w", spread="w"), "^rule.sizing: unknown field spread$"),
    ],
)
def test_a_bad_rule_is_refused(bad, match):
    with pytest.raises(spec.SpecError, match=match):
        spec.check(bad, {**P, "zero": 0, "eleven": 11})


def test_a_good_rule_passes_with_each_bound():
    assert spec.check(rule(gross="one", cap="half", top="one"), P) == rule(
        gross="one", cap="half", top="one"
    )
    assert spec.check(rule(gross="ten", cap="one"), {**P, "ten": 10}) == rule(
        gross="ten", cap="one"
    )
    assert spec.check(rule(weights="inverse_volatility", window="w"), P)


@pytest.mark.parametrize(
    ("zone", "match"),
    [("Mars/Olympus", "no time zone 'Mars/Olympus'"), ("", "no time zone ''"),
     ("../etc", "no time zone '../etc'")],
)  # fmt: skip
def test_a_clock_needs_a_real_time_zone(zone, match):
    with pytest.raises(spec.SpecError, match=f"^test.clock.zone: {match}$"):
        spec.node({"clock": {"zone": zone}}, P, "test")
    with pytest.raises(spec.SpecError, match="^test.clock: missing field zone$"):
        spec.node({"clock": None}, P, "test")
    spec.node({"clock": {"zone": "America/New_York"}}, P, "test")


def test_a_rule_s_family_ignores_its_parameters_values_and_its_trial_doesn_t():
    r = rule(top="n")
    assert spec.family(r) == spec.family(dict(reversed(list(r.items()))))  # its normal form
    assert spec.family(r) != spec.family(rule(top="k"))  # another name is another rule
    assert spec.trial(r, {"one": 1, "n": 2}) == spec.trial(r, {"n": 2, "one": 1})
    assert spec.trial(r, {"one": 1, "n": 2}) != spec.trial(r, {"one": 1, "n": 3})
    assert len(spec.family(r)) == 64 and spec.family(r) != spec.trial(r, {"one": 1, "n": 2})


# The nodes, each against a value worked by hand


def test_the_inputs_read_the_close_and_a_series_field():
    prices = {"A": [10.0, 11.0, 12.0], "B": [5.0]}
    assert read(PRICE, prices) == 12.0
    assert read(PRICE, prices, back=2) == 10.0
    with pytest.raises(Short):
        read(PRICE, prices, back=3)
    vix = {"series": {"dataset": "fred", "symbol": "VIXCLS"}}
    assert read(vix, prices, series={VIX: [20.0, 30.0]}) == 30.0
    with pytest.raises(Short):  # a series that the data doesn't have
        read(vix, prices)
    other = {"series": {"dataset": "fred", "symbol": "VIXCLS", "field": "high"}}
    with pytest.raises(Short):  # no bar has the field
        read(other, prices, series={VIX: [20.0]})
    assert read({"value": {"name": "half"}}, prices) == 0.5


def test_the_windowed_operators():
    prices = {"A": [10.0, 12.0, 9.0, 15.0]}
    assert read({"return": {"of": PRICE, "window": "w"}}, prices) == pytest.approx(15 / 12 - 1)
    back_one = read({"return": {"of": PRICE, "window": "one"}}, prices, back=1)
    assert back_one == pytest.approx(9 / 12 - 1)  # a bar back, both ends move back
    assert read({"mean": {"of": PRICE, "window": "w"}}, prices) == 12.0
    assert read({"median": {"of": PRICE, "window": "k"}}, prices) == 12.0
    z = (15 - statistics.fmean([15, 9, 12])) / statistics.stdev([15, 9, 12])
    assert read({"zscore": {"of": PRICE, "window": "k"}}, prices) == pytest.approx(z)
    changes = [15 / 9 - 1, 9 / 12 - 1, 12 / 10 - 1]
    vol = read({"volatility": {"of": PRICE, "window": "k"}}, prices)
    assert vol == pytest.approx(statistics.stdev(changes))
    mu = statistics.fmean(changes)
    m2 = statistics.fmean([(c - mu) ** 2 for c in changes])
    m3 = statistics.fmean([(c - mu) ** 3 for c in changes])
    skew = read({"skewness": {"of": PRICE, "window": "k"}}, prices)
    assert skew == pytest.approx(m3 / m2**1.5)
    assert skew > 0  # the one rise of 67% is further from the mean than the fall of 25%
    assert read({"efficiency": {"of": PRICE, "window": "k"}}, prices) == pytest.approx(5 / 11)
    assert read({"efficiency": {"of": PRICE, "window": "w"}}, prices, back=1) == pytest.approx(
        1 / 5
    )
    assert read({"lag": {"of": PRICE, "bars": "n"}}, prices) == 9.0


def test_efficiency_ratio_matches_kaufman_and_edge_cases():
    # Kaufman (2019), Chapter 1, Table 1.1: net 35 over path 595 (~0.06) and 310 over 554 (~0.56).
    noisy = read({"efficiency": {"of": PRICE, "window": "k"}}, {"A": [440.0, 720.0, 440.0, 475.0]})
    assert noisy == pytest.approx(35 / 595)
    assert round(noisy, 2) == 0.06
    trend = read({"efficiency": {"of": PRICE, "window": "k"}}, {"A": [440.0, 562.0, 440.0, 750.0]})
    assert trend == pytest.approx(310 / 554)
    assert round(trend, 2) == 0.56
    # Monotonic moves (up or down) have efficiency 1; a round-trip has efficiency 0.
    assert (
        read({"efficiency": {"of": PRICE, "window": "k"}}, {"A": [10.0, 12.0, 15.0, 20.0]}) == 1.0
    )
    assert (
        read({"efficiency": {"of": PRICE, "window": "k"}}, {"A": [20.0, 15.0, 12.0, 10.0]}) == 1.0
    )
    assert read({"efficiency": {"of": PRICE, "window": "w"}}, {"A": [10.0, 15.0, 10.0]}) == 0.0
    # Window of 1 with a unit move (path = 1.0) is 1.0; zero and negative levels are allowed.
    assert read({"efficiency": {"of": PRICE, "window": "one"}}, {"A": [10.0, 11.0]}) == 1.0
    assert read(
        {"efficiency": {"of": PRICE, "window": "w"}}, {"A": [0.0, 2.0, 1.0]}
    ) == pytest.approx(1 / 3)
    assert read(
        {"efficiency": {"of": PRICE, "window": "w"}}, {"A": [-2.0, 1.0, 0.0]}
    ) == pytest.approx(2 / 4)
    # A non-input child reads through _window_slice's recursive path.
    shifted = {"difference": {"a": PRICE, "b": {"value": {"name": "two"}}}}
    assert read(
        {"efficiency": {"of": shifted, "window": "w"}}, {"A": [10.0, 13.0, 11.0]}
    ) == pytest.approx(1 / 5)


def test_a_zscore_needs_only_two_bars():
    # 1 and 3 have a mean of 2 and a sample deviation of √2.
    assert read({"zscore": {"of": PRICE, "window": "w"}}, {"A": [1.0, 3.0]}) == pytest.approx(
        0.5**0.5
    )


def test_downside_counts_only_the_falls_and_divides_by_every_change():
    def downside(window, prices, back=0):
        return read({"downside": {"of": PRICE, "window": window}}, {"A": prices}, back=back)

    # The changes are -20%, +25% and -40%: two falls, over three changes.
    prices = [10.0, 8.0, 10.0, 6.0]
    assert downside("k", prices) == pytest.approx(((0.2**2 + 0.4**2) / 3) ** 0.5)
    assert downside("w", prices, back=1) == pytest.approx((0.2**2 / 2) ** 0.5)
    # A larger rise changes nothing, and a window with no fall has a downside of 0.
    assert downside("w", [10.0, 8.0, 80.0]) == pytest.approx(downside("w", [10.0, 8.0, 8.0]))
    assert downside("w", [1.0, 2.0, 2.0]) == 0.0
    # The reference is 0, not the mean, so a steady fall isn't 0, and one change is enough.
    assert downside("k", [8.0, 4.0, 2.0, 1.0]) == pytest.approx(0.5)
    assert downside("one", [10.0, 9.0]) == pytest.approx(0.1)


@pytest.mark.parametrize(
    ("node", "prices"),
    [
        ({"return": {"of": PRICE, "window": "one"}}, [0.0, 1.0]),  # a start of 0
        ({"downside": {"of": PRICE, "window": "zero"}}, [1.0, 2.0]),  # a window of 0
        ({"downside": {"of": PRICE, "window": "w"}}, [1.0, 0.0, 2.0]),  # a level of 0
        ({"downside": {"of": PRICE, "window": "w"}}, [1.0, 2.0]),  # too few bars
        ({"zscore": {"of": PRICE, "window": "w"}}, [3.0, 3.0]),  # no spread
        ({"zscore": {"of": PRICE, "window": "one"}}, [3.0]),  # one bar has no spread
        ({"volatility": {"of": PRICE, "window": "one"}}, [1.0, 2.0]),  # a window under 2
        ({"volatility": {"of": PRICE, "window": "w"}}, [1.0, 0.0, 2.0]),  # a level of 0
        ({"skewness": {"of": PRICE, "window": "w"}}, [1.0, 2.0, 3.0]),  # a window under 3
        ({"skewness": {"of": PRICE, "window": "k"}}, [1.0, 0.0, 2.0, 3.0]),  # a level of 0
        ({"skewness": {"of": PRICE, "window": "k"}}, [1.0, 2.0, 4.0, 8.0]),  # no spread
        ({"skewness": {"of": PRICE, "window": "k"}}, [1.0, 2.0, 4.0]),  # too few bars
        ({"efficiency": {"of": PRICE, "window": "w"}}, [3.0, 3.0, 3.0]),  # path sum is 0
        ({"efficiency": {"of": PRICE, "window": "w"}}, [1.0, 2.0]),  # too few bars
        ({"efficiency": {"of": PRICE, "window": "zero"}}, [1.0, 2.0]),  # window of 0
        ({"ratio": {"a": PRICE, "b": {"value": {"name": "zero"}}}}, [1.0]),
        ({"return": {"of": PRICE, "window": "k"}}, [1.0, 2.0]),  # too few bars
    ],
)
def test_a_node_with_no_value_yet_says_so(node, prices):
    with pytest.raises(Short):
        read(node, {"A": prices}, parameters={**P, "zero": 0})


def test_the_pairs_and_the_conditions():
    prices = {"A": [10.0, 8.0]}
    two = {"value": {"name": "two"}}
    assert read({"ratio": {"a": PRICE, "b": two}}, prices) == 4.0
    assert read({"difference": {"a": PRICE, "b": two}}, prices) == 6.0
    assert [read({op: {"a": PRICE, "b": {"value": {"name": "w"}}}}, {"A": [2.0]})
            for op in ("gt", "lt", "ge", "le")] == [0.0, 0.0, 1.0, 1.0]  # fmt: skip
    assert read({"gt": {"a": PRICE, "b": two}}, prices) == 1.0
    yes, no = {"gt": {"a": PRICE, "b": two}}, {"lt": {"a": PRICE, "b": two}}
    assert read({"and": {"of": [yes, no]}}, prices) == 0.0
    assert read({"and": {"of": [yes, yes]}}, prices) == 1.0
    assert read({"or": {"of": [no, yes]}}, prices) == 1.0
    assert read({"or": {"of": [no, no]}}, prices) == 0.0
    assert read({"not": {"of": no}}, prices) == 1.0 and read({"not": {"of": yes}}, prices) == 0.0


def test_a_crossing_compares_now_with_the_bar_before():
    nine = {"value": {"name": "nine"}}
    params = {**P, "nine": 9}
    up = {"crosses_above": {"a": PRICE, "b": nine}}
    down = {"crosses_below": {"a": PRICE, "b": nine}}
    assert read(up, {"A": [8.0, 10.0]}, parameters=params) == 1.0
    assert read(up, {"A": [9.0, 10.0]}, parameters=params) == 1.0  # from equal, as above
    assert read(up, {"A": [10.0, 11.0]}, parameters=params) == 0.0  # it was above already
    assert read(down, {"A": [10.0, 8.0]}, parameters=params) == 1.0
    assert read(down, {"A": [8.0, 7.0]}, parameters=params) == 0.0
    assert read(up, {"A": [10.0, 8.0]}, parameters=params) == 0.0


def test_a_pair_and_a_crossing_read_their_children_at_the_offset():
    prices = {"A": [10.0, 8.0]}
    two = {"value": {"name": "two"}}
    lagged = {"lag": {"of": {"difference": {"a": PRICE, "b": two}}, "bars": "n"}}
    assert read(lagged, prices) == 8.0  # 10 − 2, a bar back
    previous = {"lag": {"of": PRICE, "bars": "n"}}
    up = {"crosses_above": {"a": PRICE, "b": previous}}
    assert read(up, {"A": [5.0, 8.0, 10.0]}) == 0.0  # it rose on the bar before too
    assert read(up, {"A": [9.0, 8.0, 10.0]}) == 1.0  # it fell, then rose


def test_rank_and_percentile_across_the_tickers():
    prices = {"A": [1.0, 3.0], "B": [1.0, 2.0], "C": [1.0, 3.0], "D": [5.0]}  # D: no return
    change = {"return": {"of": PRICE, "window": "one"}}
    assert read({"rank": {"of": change}}, prices, "B") == 1.0
    assert read({"rank": {"of": change}}, prices, "A") == 2.5  # A and C tie: ranks 2 and 3
    assert read({"percentile": {"of": change}}, prices, "A") == pytest.approx(2.5 / 3)
    with pytest.raises(Short):
        read({"rank": {"of": change}}, prices, "D")


# Sizing


def sized(scores, prices=None, parameters=P, **sizing):
    prices = prices or {t: [1.0, 1.0] for t in scores}
    ctx = Context(Fake(prices), tuple(prices), parameters)
    return size(scores, ctx, {"weights": "equal", "side": "long", **sizing})


def test_long_holds_the_top_scores_in_equal_shares():
    scores = {"A": 3.0, "B": 1.0, "C": 2.0}
    assert sized(scores, top="w") == {"A": 0.5, "C": 0.5}
    assert sized(scores) == pytest.approx({"A": 1 / 3, "B": 1 / 3, "C": 1 / 3})
    assert sized({"B": 1.0, "A": 1.0}, top="one") == {"A": 1.0}  # a tie goes by name
    assert sized({}) == {}


def test_score_weights_are_the_distance_from_zero_or_from_the_mean():
    assert sized({"A": 3.0, "B": 1.0, "C": -1.0}, weights="score") == {"A": 0.75, "B": 0.25}
    shares = sized({"A": 3.0, "B": 2.0, "C": 1.0, "D": 2.0}, weights="score", side="long_short")
    assert shares == pytest.approx({"A": 0.5, "C": -0.5})  # B and D sit on the mean of 2


def test_long_short_holds_the_top_long_and_the_bottom_short():
    scores = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "E": 0.0}
    assert sized(scores, side="long_short", top="w") == {"A": 0.25, "B": 0.25, "D": -0.25,
                                                          "E": -0.25}  # fmt: skip
    assert sized(scores, side="long_short", top="k") == sized(scores, side="long_short", top="w")
    assert sized({"A": 1.0}, side="long_short", top="one") == {}  # one ticker can't be both
    assert sized({}, side="long_short") == {}
    assert sized(scores, side="long_short") == {"A": 0.25, "B": 0.25, "D": -0.25, "E": -0.25}


def test_sign_holds_each_ticker_by_the_sign_of_its_score():
    assert sized({"A": 0.2}, side="sign") == {"A": 1.0}  # one ticker, which long_short can't
    assert sized({"A": -0.2}, side="sign") == {"A": -1.0}
    assert sized({"A": 0.0}, side="sign") == {}
    assert sized({}, side="sign") == {}
    scores = {"A": 3.0, "B": 1.0, "C": -2.0, "D": -1.0, "E": 0.0}
    third, quarter = 1 / 3, 0.25
    assert sized(scores, side="sign", gross="half") == pytest.approx(
        {"A": quarter / 2, "B": quarter / 2, "C": -quarter / 2, "D": -quarter / 2}
    )
    assert sized({"A": 3.0, "B": 1.0, "C": -2.0}, side="sign") == pytest.approx(
        {"A": third, "B": third, "C": -third}
    )  # each ticker's share is the same
    assert sized(scores, side="sign", top="one") == {"A": 0.5, "C": -0.5}  # the extremes
    assert sized(scores, side="sign", weights="score") == pytest.approx(
        {"A": 3 / 8 * 0.5 * 2, "B": 1 / 8 * 0.5 * 2, "C": -2 / 3 * 0.5, "D": -1 / 3 * 0.5}
    )


def test_inverse_volatility_weighs_each_ticker_by_one_over_its_volatility():
    calm, wild = [100.0, 101.0, 100.0, 101.0], [100.0, 102.0, 100.0, 102.0]
    shares = sized({"A": 1.0, "B": 1.0}, {"A": calm, "B": wild}, weights="inverse_volatility",
                   window="w")  # fmt: skip
    va = statistics.stdev([101 / 100 - 1, 100 / 101 - 1])
    vb = statistics.stdev([102 / 100 - 1, 100 / 102 - 1])
    assert shares["A"] / shares["B"] == pytest.approx(vb / va)
    assert sum(shares.values()) == pytest.approx(1.0)
    flat = sized({"A": 1.0, "B": 1.0}, {"A": calm, "B": [5.0] * 4}, weights="inverse_volatility",
                 window="w")  # fmt: skip
    assert flat == {"A": 1.0}  # no spread: no weight
    short = sized({"A": 1.0, "B": 1.0}, {"A": calm, "B": [5.0]}, weights="inverse_volatility",
                  window="w")  # fmt: skip
    assert short == {"A": 1.0}  # too few bars: not held


def test_a_ticker_with_too_few_bars_for_its_volatility_leaves_the_others_held():
    prices = {"A": [100.0], "B": [100.0, 101.0, 100.0, 101.0]}  # A has no volatility yet
    shares = sized({"A": 2.0, "B": 1.0}, prices, weights="inverse_volatility", window="w")
    assert shares == {"B": 1.0}


def test_the_cap_and_the_gross_leave_the_rest_in_cash():
    scores = {"A": 3.0, "B": 1.0}
    assert sized(scores, weights="score", cap="half") == {"A": 0.5, "B": 0.25}
    assert sized(scores, gross="half") == {"A": 0.25, "B": 0.25}
    assert sized(scores, side="long_short", cap="half", gross="one") == {"A": 0.5, "B": -0.5}


def test_a_volatility_target_scales_the_book_down_never_up():
    swing = [100.0 * (1.02 if i % 2 else 1.0) for i in range(30)]
    params = {**P, "low": 0.01, "high": 100.0, "days": 20}
    high = sized({"A": 1.0}, {"A": swing}, params, target_volatility="high", window="days")
    assert high == {"A": 1.0}
    low = sized({"A": 1.0}, {"A": swing}, params, target_volatility="low", window="days")
    changes = [swing[-1 - k] / swing[-2 - k] - 1 for k in range(20)]
    # The stub's daily bars fall on every day, Saturdays too, so a year is 365 bars (#2401).
    want = 0.01 / (statistics.stdev(changes) * math.sqrt(365))
    assert low == pytest.approx({"A": want})
    assert (
        sized({"A": 1.0}, {"A": swing[:5]}, params, target_volatility="low", window="days") == {}
    )  # too few bars to measure: hold nothing
    flat = sized({"A": 1.0}, {"A": [1.0] * 30}, params, target_volatility="low", window="days")
    assert flat == {"A": 1.0}  # no volatility: nothing to scale


@pytest.mark.parametrize(
    ("step", "want"),
    [(timedelta(hours=1), 1764), (timedelta(hours=3), 1764), (timedelta(days=1), 252),
     (timedelta(days=5), 365), (timedelta(days=7), 52), (timedelta(days=10), 52),
     (timedelta(days=30), 12), (timedelta(days=45), 12), (timedelta(days=91), 4)],
)  # fmt: skip
def test_the_bars_a_year_follow_the_median_gap(step, want):
    """Bars five days apart from a Monday include a Saturday, so they trade every day (#2401)."""
    times = [(T0 + i * step).isoformat() for i in range(5)]
    assert per_year(times) == want


# The rule end to end


class Hourly:
    """SPY's hourly bars at given UTC times, and one bar with no close."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, times, closes):
        self.bars = [Bar(t, {"Close": c}) for t, c in zip(times, closes, strict=True)]

    def ticker(self, ticker):
        return [Bar("2024-01-02T15:00:00+00:00", {"Volume": 1.0}), *self.bars]


def test_a_clock_reads_the_bar_the_rule_acts_on_in_its_zone_through_daylight_saving():
    times = ["2024-01-02T14:30:00+00:00", "2024-01-02T19:30:00+00:00", "2024-07-01T13:30:00+00:00"]
    clock = {"clock": {"zone": "America/New_York"}}
    # At each bar, the start of the next bar: the bar the rule acted on while it was newest.
    # At the newest bar with no time of reading, the bar after it (#1235).
    ctx = Context(Hourly(times, [1.0, 2.0, 3.0]), ("SPY",), P, "SPY")
    assert [value(clock, ctx, back) for back in (2, 1, 0)] == [14.5, 9.5, 10.5]
    assert value({"clock": {"zone": "UTC"}}, ctx) == 14.5
    with pytest.raises(Short):
        value(clock, ctx, 3)  # the bar with no close isn't read, as price skips it
    # The reading is 2 hours and 7 minutes after the newest bar's start, as at a tick. It
    # acts on the bar that starts 2 hours after the newest bar.
    later = Context(Hourly(times, [1.0, 2.0, 3.0]), ("SPY",), P, "SPY",
                    now=datetime(2024, 7, 1, 15, 37, tzinfo=UTC))  # fmt: skip
    assert value(clock, later) == 11.5


def test_a_rule_can_trade_only_the_bar_its_clock_names():
    times = ["2024-01-02T20:30:00+00:00", "2024-01-03T14:30:00+00:00", "2024-01-03T18:30:00+00:00"]
    parameters = {"one": 1, "start": 14.5, "end": 15}
    clock = {"clock": {"zone": "America/New_York"}}
    rule = {"score": {"return": {"of": {"lag": {"of": PRICE, "bars": "one"}}, "window": "one"}},
            "when": {"and": {"of": [{"ge": {"a": clock, "b": {"value": {"name": "start"}}}},
                                    {"lt": {"a": clock, "b": {"value": {"name": "end"}}}}]}},
            "sizing": {"weights": "equal", "side": "sign"}}  # fmt: skip
    spec.check(rule, parameters)
    targets = interpret(rule, ("SPY",), parameters)
    at_1430 = datetime(2024, 1, 3, 19, 30, tzinfo=UTC)  # 14:30 New York: the bar it names
    assert targets(Hourly(times, [100.0, 99.0, 105.0]), at_1430) == {"SPY": -1.0}  # 99 < 100
    at_1030 = datetime(2024, 1, 3, 15, 30, tzinfo=UTC)
    assert targets(Hourly(times[:2], [100.0, 101.0]), at_1030) == {}  # 10:30 isn't the bar


def test_spy_intraday_momentum_acts_only_on_the_1430_bar_from_the_bars_closed_by_then():
    unit = units.load().strategies["spy-intraday-momentum"]
    targets = targets_for(unit)
    # Two winter days of hourly bars, 09:30 to 15:30 New York time, which is 14:30 to 20:30 UTC.
    day = [f"T{h}:30:00+00:00" for h in range(14, 21)]
    times = [f"2024-01-0{d}{t}" for d in (2, 3) for t in day]
    starts = [datetime.fromisoformat(t) for t in times]
    # The rule acts on day 2's 14:30 bar (index 12) and reads the bars closed by 14:30. Its
    # lag of 5 bars then reads day 1's last bar, 15:30 to 16:00. That is one bar before the
    # first-bar return that its write-up names (#1235).
    up = [100.0] * 6 + [101.0] + [100.0] * 7
    down = [100.0] * 6 + [99.0] + [100.0] * 7
    assert targets(Hourly(times[:12], up[:12]), starts[12]) == {"SPY": 1.0}
    assert targets(Hourly(times[:12], down[:12]), starts[12]) == {"SPY": -1.0}
    assert all(targets(Hourly(times[:i], up[:i]), starts[i]) == {}
               for i in range(1, len(times)) if i != 12)  # fmt: skip


MOMENTUM = {"score": {"return": {"of": PRICE, "window": "one"}},
            "when": {"gt": {"a": PRICE, "b": {"value": {"name": "floor"}}}},
            "sizing": {"weights": "equal", "side": "long", "top": "one"}}  # fmt: skip


def test_the_rule_holds_the_best_ticker_that_meets_its_condition():
    targets = interpret(MOMENTUM, ("A", "B", "C"), {"one": 1, "floor": 5})
    data = Fake({"A": [10.0, 12.0], "B": [1.0, 4.0], "C": [10.0, 11.0]})
    assert targets(data, T0) == {"A": 1.0}  # B rose most, but its price is under the floor
    assert interpret(MOMENTUM, ("A", "B"), {"one": 1, "floor": 5})(Fake({"A": [1.0], "B": [9.0]}),
                                                                   T0) == {}  # fmt: skip


def test_a_score_that_isn_t_finite_isn_t_held():
    huge = {"score": {"ratio": {"a": PRICE, "b": {"value": {"name": "tiny"}}}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    targets = interpret(huge, ("A", "B"), {"tiny": 1e-320})
    assert targets(Fake({"A": [1e300], "B": [1e-300]}), T0) == {"B": 1.0}


def test_a_strategy_with_a_rule_runs_with_no_code_of_its_own():
    registry, s = _registry(["AAA", "BBB"])
    s = replace(s, rule=spec.check(MOMENTUM, {"one": 20, "floor": 1}),
                parameters={"one": 20, "floor": 1})  # fmt: skip
    registry.strategies["s"] = s
    records = {Source("prices", "AAA"): _walk(120, 1), Source("prices", "BBB"): _walk(120, 2)}
    result = evaluate(registry, records, s, targets_for(s), AT, Settings(FREE))
    assert result.metrics["max gross exposure"].value == pytest.approx(1.0)
    assert targets_for(replace(s, rule=None), lambda sid: None) is None


def test_a_rule_can_t_see_a_bar_after_now():
    registry, s = _registry(["AAA", "BBB"])
    s = replace(s, rule=MOMENTUM, parameters={"one": 1, "floor": 1})
    early = {Source("prices", t): _walk(60, i) for i, t in enumerate(("AAA", "BBB"))}
    late = {src: [*lines, *_walk(80, 9)[60:]] for src, lines in early.items()}
    now = datetime.fromisoformat(early[Source("prices", "AAA")][-1]["seen_at"])
    before = strategy_policy(registry, s, early, targets_for(s))(now, {})
    after = strategy_policy(registry, s, late, targets_for(s))(now, {})
    assert before == after and before


# The registry


def test_the_registry_loads_a_rule_and_refuses_a_bad_one(tmp_path):
    loaded = units.load()
    momentum = loaded.strategies["etf-momentum"]
    assert momentum.rule is not None and targets_for(momentum) is not None
    bad = tmp_path / "s.yaml"
    with pytest.raises(RegistryError, match=r"s.yaml: rule.score: unknown operator 'eval'"):
        units._strategy(bad, {"name": "S", "description": "D", "horizon": "daily",
                              "status": "prelive", "tickers": ["SPY"],
                              "rule": {"score": {"eval": {}}, "sizing": {}}})  # fmt: skip
    plain = units._strategy(bad, {"name": "S", "description": "D", "horizon": "daily",
                                  "status": "prelive", "tickers": ["SPY"]})  # fmt: skip
    assert plain.rule is None
    assert interpreter.CLOSE == "Close"


def test_a_variance_target_scales_by_c_over_the_variance_never_up():
    swing = [100.0 * (1.02 if i % 2 else 1.0) for i in range(30)]
    params = {**P, "low": 0.0001, "high": 100.0, "days": 20}
    assert sized({"A": 1.0}, {"A": swing}, params, target_variance="high", window="days") == {
        "A": 1.0
    }
    low = sized({"A": 1.0}, {"A": swing}, params, target_variance="low", window="days")
    changes = [swing[-1 - k] / swing[-2 - k] - 1 for k in range(20)]
    want = 0.0001 / (statistics.stdev(changes) * math.sqrt(365)) ** 2  # every day (#2401)
    assert low == pytest.approx({"A": want})
    short = sized({"A": 1.0}, {"A": swing[:5]}, params, target_variance="low", window="days")
    assert short == {}
    flat = sized({"A": 1.0}, {"A": [1.0] * 30}, params, target_variance="low", window="days")
    assert flat == {"A": 1.0}


def test_price_on_weekdays_leaves_out_the_weekend_s_bars():
    days = {"A": [float(i) for i in range(14)]}  # 1 to 14 January 2024: a Monday to a Sunday
    assert read({"price": {"days": "weekdays"}}, days) == 11.0  # Friday 12 January
    assert read({"price": {"days": "weekdays"}}, days, back=5) == 4.0  # the Friday before
    assert read({"price": {"days": "all"}}, days) == read(PRICE, days) == 13.0
    week = {"return": {"of": {"price": {"days": "weekdays"}}, "window": "five"}}
    assert read(week, days, parameters={**P, "five": 5}) == pytest.approx(11.0 / 4.0 - 1)


# A forecast fitted on past samples only (#824)

FIT = {**P, "win": 6, "ahead": 2, "step": 1}


def _forecast(x="X"):
    y = {"return": {"of": PRICE, "window": "ahead"}}
    return {"forecast": {"y": y, "x": [{"series": {"dataset": "fred", "symbol": x}}],
                         "window": "win", "ahead": "ahead", "step": "step"}}  # fmt: skip


def test_a_forecast_learns_a_past_relation_and_applies_it_to_today():
    # Each return over 2 bars is 0.1 times the signal 2 bars before it began, plus 0.01.
    signal = [0.5, 1.0, 0.2, 0.8, 0.4, 0.6, 0.3, 0.9, 0.1, 0.7, 0.5, 0.25]
    prices = [100.0, 100.0]
    for i in range(2, len(signal)):
        prices.append(prices[i - 2] * (1 + 0.01 + 0.1 * signal[i - 2]))
    fred = {Source("fred", "X"): signal}
    got = read(_forecast(), {"A": prices}, series=fred, parameters=FIT)
    assert got == pytest.approx(0.01 + 0.1 * signal[-1])
    past = read(_forecast(), {"A": prices}, series=fred, parameters=FIT, back=1)
    assert past == pytest.approx(0.01 + 0.1 * signal[-2])


def test_a_forecast_reads_no_bar_after_now_and_needs_every_sample():
    signal = [float(i % 3) for i in range(12)]
    prices = [100.0 + i for i in range(12)]
    fred = {Source("fred", "X"): signal}
    base = read(_forecast(), {"A": prices}, series=fred, parameters=FIT, back=2)
    cut = read(_forecast(), {"A": prices[:-2]}, series={Source("fred", "X"): signal[:-2]},
               parameters=FIT)  # fmt: skip
    assert base == pytest.approx(cut)  # the same reading, with the later bars gone
    with pytest.raises(Short):
        read(_forecast(), {"A": prices[:7]}, series=fred, parameters=FIT)  # 8 bars needed


@pytest.mark.parametrize(
    ("params", "match"),
    [
        ({"win": 2}, "at least 2 more samples than x has nodes"),
        ({"win": 3.5}, "at least 2 more samples than x has nodes"),
        ({"ahead": 0}, "ahead and step must be whole numbers, at least 1"),
        ({"step": 1.5}, "ahead and step must be whole numbers, at least 1"),
    ],
)
def test_a_bad_forecast_is_refused(params, match):
    with pytest.raises(spec.SpecError, match=match):
        spec.node(_forecast(), {**FIT, **params}, "rule.score")


# A ticker's own filings, and the lowest of a window (#828)


def test_filed_reads_the_ticker_s_own_field_and_min_the_lowest_of_a_window():
    eps = {Source("sec-xbrl", "A.eps_diluted"): [1.0, -0.5, 2.0, 3.0]}
    assert read({"filed": {"field": "eps_diluted"}}, {"A": [1.0]}, series=eps) == 3.0
    lowest = {"min": {"of": {"filed": {"field": "eps_diluted"}}, "window": "k"}}
    assert read(lowest, {"A": [1.0]}, series=eps) == -0.5  # the last 3: -0.5, 2, 3
    assert read(lowest, {"A": [1.0]}, series=eps, parameters={**P, "k": 2}) == 2.0
    with pytest.raises(Short):  # B files nothing
        read({"filed": {"field": "eps_diluted"}}, {"A": [1.0], "B": [1.0]}, ticker="B", series=eps)


def test_max_reads_the_highest_of_a_window():
    highest = {"max": {"of": PRICE, "window": "k"}}
    spec.node(highest, P, "rule.score")
    assert read(highest, {"A": [10.0, 4.0, 8.0, 6.0]}) == 8.0  # the last 3: 4, 8, 6
    assert read(highest, {"A": [10.0, 4.0, 8.0, 6.0]}, parameters={**P, "k": 2}) == 8.0
    assert read(highest, {"A": [10.0, 4.0, 5.0, 6.0]}, parameters={**P, "k": 2}) == 6.0
    with pytest.raises(Short):
        read(highest, {"A": [1.0, 2.0]})


def test_filed_must_name_an_xbrl_field():
    with pytest.raises(spec.SpecError, match=r"^rule.score.filed.field: one of revenue, "):
        spec.node({"filed": {"field": "ebitda"}}, P, "rule.score")
    spec.node({"filed": {"field": "revenue_q"}}, P, "rule.score")  # a quarterly field (#565)


def test_the_filed_fields_of_a_rule_are_found_wherever_they_are():
    rule = {"score": {"filed": {"field": "revenue"}},
            "when": {"and": {"of": [{"gt": {"a": {"filed": {"field": "equity"}}, "b": PRICE}}]}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    assert spec.filed_fields(rule) == {"revenue", "equity"}
    assert spec.filed_fields({"score": PRICE}) == set()


def test_text_reads_a_measure_of_the_ticker_s_own_filings():
    similar = {Source("sec-text", "A.jaccard_full"): [0.9, 0.95, 0.6]}
    node = {"text": {"field": "jaccard_full"}}
    assert read(node, {"A": [1.0]}, series=similar) == 0.6  # the newest filing's
    assert read({"lag": {"of": node, "bars": "n"}}, {"A": [1.0]}, series=similar) == 0.95
    with pytest.raises(Short):  # B has no filings
        read(node, {"A": [1.0], "B": [1.0]}, ticker="B", series=similar)
    with pytest.raises(spec.SpecError, match=r"^rule.score.text.field: one of cosine_full, "):
        spec.node({"text": {"field": "sentiment"}}, P, "rule.score")
    tone = {"text": {"field": "tone_negative_share_risk"}}
    rule = {"score": {"rank": {"of": node}}, "when": {"gt": {"a": tone, "b": PRICE}}}
    assert spec.text_fields(rule) == {"jaccard_full", "tone_negative_share_risk"}


def test_a_forecast_window_of_two_more_than_its_inputs_is_enough():
    spec.node(_forecast(), {**FIT, "win": 3}, "rule.score")  # one x: 3 samples are enough


def test_volatility_reads_prices_of_one_but_not_of_zero():
    vol = {"volatility": {"of": PRICE, "window": "two"}}
    assert read(vol, {"A": [1.0, 2.0, 1.0]}) == pytest.approx(statistics.stdev([1.0, -0.5]))
    with pytest.raises(Short):
        read(vol, {"A": [1.0, 0.0, 1.0]})


def test_member_reads_the_ticker_s_own_membership():
    joined = {Source("index-history", "sp100.A"): [0.0, 1.0]}
    assert read({"member": {"index": "sp100"}}, {"A": [1.0]}, series=joined) == 1.0
    assert read({"member": {"index": "sp100"}}, {"A": [1.0]}, series=joined, back=1) == 0.0
    with pytest.raises(spec.SpecError, match=r"^rule.score.member.index: one of sp100$"):
        spec.node({"member": {"index": "dow"}}, P, "rule.score")
    rule = {"score": PRICE, "when": {"member": {"index": "sp100"}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    assert spec.indexes(rule) == {"sp100"} and spec.indexes({"score": PRICE}) == set()


def test_since_reads_days_from_a_spinco_event_causally():
    from open_familyoffice.data.filings.spinoffs import DISTRIBUTION, SPINCO
    from open_familyoffice.strategies import Data
    from open_familyoffice.units import Dataset, Registry, Ticker

    ages = {Source("since", "distribution.A"): [10.0, 45.0]}
    assert read({"since": {"event": "distribution"}}, {"A": [1.0]}, series=ages) == 45.0
    assert read({"since": {"event": "distribution"}}, {"A": [1.0]}, series=ages, back=1) == 10.0
    with pytest.raises(
        spec.SpecError, match=r"^rule.score.since.event: one of distribution, earnings, split$"
    ):
        spec.node({"since": {"event": "merger"}}, P, "rule.score")

    d0 = datetime(2025, 1, 10, tzinfo=UTC).timestamp()
    d1 = datetime(2025, 1, 20, tzinfo=UTC).timestamp()
    sp = Source("spinco-prices", "42")
    ev = Source("sec-edgar", "spin-offs")
    reg = Registry(
        datasets={
            "spinco-prices": Dataset(
                "spinco-prices", "S", "d", "p", "u", "free", ("daily",), "biased", "derived"
            )
        },
        tickers={
            "SPINCO-42": Ticker("SPINCO-42", "S", "equities", "NYSE", True, "USD", (sp,)),
            "OTHER": Ticker(
                "OTHER", "O", "equities", "NYSE", True, "USD", (Source("yahoo-finance", "O"),)
            ),
        },
        strategies={},
        portfolios={},
    )
    price_bars = [
        Bar("2025-01-05T00:00:00+00:00", {"Close": 10.0}),  # before any filing
        Bar("2025-01-10T00:00:00+00:00", {"Close": 10.5}),  # exact filing time (d0: 0d)
        Bar("2025-01-12T00:00:00+00:00", {"Volume": 5.0}),  # no Close: skipped
        Bar("2025-01-15T00:00:00+00:00", {"Close": 11.0}),  # after first filing (d0: +5d)
        Bar("2025-01-25T00:00:00+00:00", {"Close": 12.0}),  # after amendment (d1: +5d)
    ]
    event_bars = [
        Bar("2025-01-08T00:00:00+00:00", {SPINCO: 99.0, DISTRIBUTION: d0}),  # another spinco
        Bar("2025-01-09T00:00:00+00:00", {SPINCO: 42.0}),  # no distribution date yet
        Bar("2025-01-10T00:00:00+00:00", {SPINCO: 42.0, DISTRIBUTION: d0}),
        Bar("2025-01-20T00:00:00+00:00", {SPINCO: 42.0, DISTRIBUTION: d1}),
    ]
    data = Data(reg, {sp: price_bars, ev: event_bars})
    assert data.since("OTHER", "distribution") == []
    assert Data(reg, {sp: price_bars}).since("SPINCO-42", "distribution") == []
    got = data.since("SPINCO-42", "distribution")
    assert data.since("SPINCO-42", "distribution") == got  # second read hits the CIK index
    assert [(b.time, b.values["days"]) for b in got] == [
        ("2025-01-10T00:00:00+00:00", pytest.approx(0.0)),
        ("2025-01-15T00:00:00+00:00", pytest.approx(5.0)),
        ("2025-01-25T00:00:00+00:00", pytest.approx(5.0)),
    ]
    av = Source("spinco-prices-av", "42")  # a delisted spinco, from Alpha Vantage (#970)
    gone = Ticker("SPINCO-42", "S", "equities", "NYSE", True, "USD", (av,))
    delisted = Registry(datasets=reg.datasets, tickers={"SPINCO-42": gone}, strategies={},
                        portfolios={})  # fmt: skip
    found = Data(delisted, {av: price_bars, ev: event_bars})
    assert found.since("SPINCO-42", "distribution") == got


def test_since_earnings_counts_days_from_the_latest_release(monkeypatch):
    from open_familyoffice import strategies
    from open_familyoffice.strategies import Data
    from open_familyoffice.units import Dataset, Registry, Strategy, Ticker

    ds = {
        k: Dataset(k, k, "D", "p", "https://example.org/", "free", ("daily",), "free", "raw")
        for k in ("prices", "sec-edgar", "sec-xbrl")
    }
    own = (Source("prices", "A"), Source("sec-edgar", "1"), Source("sec-xbrl", "1"))
    reg = Registry(ds, {"A": Ticker("A", "A", "equities", "X", True, "USD", own)}, {}, {})
    price_bars = [
        Bar("2025-01-05T21:00:00+00:00", {"Close": 10.0}),  # before any release
        Bar("2025-01-10T21:00:00+00:00", {"Close": 10.5}),  # the first release's close
        Bar("2025-01-12T21:00:00+00:00", {"Volume": 5.0}),  # no Close: skipped
        Bar("2025-01-15T21:00:00+00:00", {"Close": 11.0}),  # 5 days after it
        Bar("2025-04-14T21:00:00+00:00", {"Close": 12.0}),  # 4 days after the second
    ]
    releases = [
        Bar("2025-01-10T21:00:00+00:00", {"value": 0.2}),
        Bar("2025-04-10T21:00:00+00:00", {"value": -0.1}),
    ]
    data = Data(reg, {Source("prices", "A"): price_bars})
    asked = []
    monkeypatch.setattr(Data, "earnings", lambda _, t, f: asked.append((t, f)) or releases)
    got = data.since("A", "earnings")
    assert asked == [("A", "change")]  # each release with a seasonal change, not only SUE
    assert [(b.time, b.values["days"]) for b in got] == [
        ("2025-01-10T21:00:00+00:00", pytest.approx(0.0)),
        ("2025-01-15T21:00:00+00:00", pytest.approx(5.0)),
        ("2025-04-14T21:00:00+00:00", pytest.approx(4.0)),
    ]
    monkeypatch.setattr(Data, "earnings", lambda *_: [])
    assert data.since("A", "earnings") == []

    # A rule that reads only since(earnings) still pulls the releases and the EPS filings.
    rule = spec.check({"score": {"since": {"event": "earnings"}},
                       "sizing": {"weights": "equal", "side": "long"}}, P)  # fmt: skip
    assert spec.events(rule) == {"earnings"} and spec.earnings_fields(rule) == set()
    s = Strategy("s", "S", "D", "daily", "live", ("A",), (), P, rule=rule)
    needed = strategies.filed(reg, s)
    assert Source("sec-edgar", "1") in needed and Source("sec-xbrl", "1.eps_diluted_q") in needed
    plain = Strategy("p", "P", "D", "daily", "live", ("A",), (), P,
                     rule=spec.check({"score": PRICE, "sizing": {"weights": "equal",
                                                             "side": "long"}}, P))  # fmt: skip
    assert Source("sec-edgar", "1") not in strategies.filed(reg, plain)


# Insider trades and windowed sum (#908; Lakonishok & Lee 2001 #910; Cohen et al. 2012 #911)


def test_insider_and_sum_compute_net_open_market_purchases_over_a_window():
    series = {
        Source("sec-insiders", "A.buys"): [0.0, 100.0, 0.0, 50.0],
        Source("sec-insiders", "A.sells"): [20.0, 10.0, 0.0, 30.0],
        Source("sec-insiders", "A.buy_value"): [0.0, 5000.0, 0.0, 2500.0],
        Source("sec-insiders", "A.sell_value"): [1000.0, 500.0, 0.0, 1500.0],
    }
    net_shares = {
        "sum": {
            "of": {
                "difference": {
                    "a": {"insider": {"field": "buys"}},
                    "b": {"insider": {"field": "sells"}},
                }
            },
            "window": "k",
        }
    }
    net_value = {
        "sum": {
            "of": {
                "difference": {
                    "a": {"insider": {"field": "buy_value"}},
                    "b": {"insider": {"field": "sell_value"}},
                }
            },
            "window": "k",
        }
    }
    # Last 3 days: (100 - 10) + (0 - 0) + (50 - 30) = 110 shares, $5,500 value.
    assert read(net_shares, {"A": [1.0]}, series=series) == 110.0
    assert read(net_value, {"A": [1.0]}, series=series) == 5500.0
    with pytest.raises(Short):  # B has no insider series
        read(net_shares, {"A": [1.0], "B": [1.0]}, ticker="B", series=series)
    with pytest.raises(spec.SpecError, match=r"^rule.score.insider.field: one of buys, sells, "):
        spec.node({"insider": {"field": "grants"}}, P, "rule.score")
    rule = {"score": net_shares, "when": {"gt": {"a": net_value, "b": {"value": {"name": "one"}}}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    assert spec.insider_fields(rule) == {"buys", "sells", "buy_value", "sell_value"}
    assert spec.insider_fields({"score": PRICE}) == set()


def test_data_insider_aligns_form4_bars_causally_onto_trading_days():
    from open_familyoffice.strategies import Data
    from open_familyoffice.units import Dataset, Registry, Ticker

    px = Source("yahoo-finance", "A")
    ins = Source("sec-insiders", "320193")
    reg = Registry(
        datasets={
            "yahoo-finance": Dataset(
                "yahoo-finance", "Y", "d", "p", "u", "free", ("daily",), "biased", "raw"
            ),
            "sec-insiders": Dataset(
                "sec-insiders", "I", "d", "p", "u", "free", ("daily",), "free", "raw"
            ),
        },
        tickers={
            "A": Ticker("A", "A", "equities", "NYSE", True, "USD", (px, ins)),
            "OTHER": Ticker("OTHER", "O", "equities", "NYSE", True, "USD", (px,)),
        },
        strategies={},
        portfolios={},
    )
    prices = [
        Bar("2025-01-06T05:00:00+00:00", {"Close": 10.0}),  # before first in-range filing
        Bar("2025-01-07T05:00:00+00:00", {"Volume": 5.0}),  # no Close: skipped
        Bar("2025-01-08T05:00:00+00:00", {"Close": 10.5}),  # matches 2025-01-08 filing
        Bar("2025-01-10T05:00:00+00:00", {"Close": 11.0}),  # quiet day -> 0.0
        Bar("2025-01-13T05:00:00+00:00", {"Close": 11.5}),  # folds 2025-01-11 & 2025-01-12
    ]
    filings = [
        Bar("2025-01-02T00:00:00+00:00", {"buys": 888.0}),  # before first close -> skipped
        Bar("2025-01-03T00:00:00+00:00", {"buys": 999.0}),  # second pre-history filing -> skipped
        Bar("2025-01-08T00:00:00+00:00", {"buys": 100.0, "sells": 25.0}),
        Bar("2025-01-11T00:00:00+00:00", {"buys": 40.0}),  # weekend; missing sells -> 0.0
        Bar("2025-01-12T00:00:00+00:00", {"buys": 60.0, "sells": 10.0}),
        Bar("2025-01-20T00:00:00+00:00", {"buys": 500.0}),  # after last close -> not read
    ]
    data = Data(reg, {px: prices, ins: filings})
    assert data.insider("OTHER", "buys") == []
    assert Data(reg, {px: prices}).insider("A", "buys") == []
    assert Data(reg, {px: [Bar("2025-01-06T05:00:00+00:00", {"Volume": 1.0})], ins: filings}
                ).insider("A", "buys") == []  # fmt: skip
    assert Data(reg, {px: prices, ins: filings[:2]}).insider("A", "buys") == []
    # Exact day0 boundary: a filing on day0 is kept, not skipped.
    on_day0 = Data(reg, {px: prices[:1], ins: [Bar("2025-01-06T00:00:00+00:00", {"buys": 7.0})]})
    assert [(b.time, b.values["value"]) for b in on_day0.insider("A", "buys")] == [
        ("2025-01-06T05:00:00+00:00", 7.0)
    ]
    assert [(b.time, b.values["value"]) for b in data.insider("A", "buys")] == [
        ("2025-01-08T05:00:00+00:00", 100.0),
        ("2025-01-10T05:00:00+00:00", 0.0),
        ("2025-01-13T05:00:00+00:00", 100.0),
    ]
    assert [(b.time, b.values["value"]) for b in data.insider("A", "sells")] == [
        ("2025-01-08T05:00:00+00:00", 25.0),
        ("2025-01-10T05:00:00+00:00", 0.0),
        ("2025-01-13T05:00:00+00:00", 10.0),
    ]


def test_unpriced_tickers_are_excluded_from_top_rank_and_forecast_sizing():
    # A has no closes yet, though it has the highest filing score; top: 1 takes B instead (#3016).
    series = {
        Source("sec-xbrl", "A.revenue"): [100.0],
        Source("sec-xbrl", "B.revenue"): [50.0],
        Source("sec-xbrl", "C.revenue"): [10.0],
    }
    top_rule = {
        "when": {"gt": {"a": {"filed": {"field": "revenue"}}, "b": {"value": {"name": "zero"}}}},
        "score": {"filed": {"field": "revenue"}},
        "sizing": {"weights": "equal", "side": "long", "top": "one"},
    }
    params = {**P, "zero": 0}
    spec.check(top_rule, params)
    targets = interpret(top_rule, ("A", "B", "C"), params)
    assert targets(Fake({"A": [], "B": [10.0], "C": [10.0]}, series), T0) == {"B": 1.0}

    # A bar with no Close field (for example, Volume only) is also treated as unpriced.
    no_close = Fake({"A": [], "B": [10.0], "C": [10.0]}, series)
    no_close.ticker = lambda t: (  # type: ignore[method-assign]
        [Bar(T0.isoformat(), {"Volume": 5.0})] if t == "A" else Fake.ticker(no_close, t)
    )
    assert targets(no_close, T0) == {"B": 1.0}

    # All tickers unpriced (empty active universe) returns empty targets.
    assert targets(Fake({"A": [], "B": [], "C": []}, series), T0) == {}

    # A priced ticker failing when or raising Short does not stop later tickers from being held.
    when_fail = {Source("sec-xbrl", "A.revenue"): [0.0], Source("sec-xbrl", "B.revenue"): [50.0]}
    assert targets(Fake({"A": [10.0], "B": [10.0], "C": []}, when_fail), T0) == {"B": 1.0}
    short_first = {Source("sec-xbrl", "B.revenue"): [50.0]}
    assert targets(Fake({"A": [10.0], "B": [10.0], "C": []}, short_first), T0) == {"B": 1.0}

    # Cross-section rank excludes unpriced A: B gets rank 1 and C gets rank 2 (not 2 and 3).
    rank_series = {
        Source("sec-xbrl", "A.revenue"): [1.0],
        Source("sec-xbrl", "B.revenue"): [10.0],
        Source("sec-xbrl", "C.revenue"): [20.0],
    }
    rank_rule = {
        "score": {"rank": {"of": {"filed": {"field": "revenue"}}}},
        "sizing": {"weights": "score", "side": "long"},
    }
    spec.check(rank_rule, params)
    ranked = interpret(rank_rule, ("A", "B", "C"), params)(
        Fake({"A": [], "B": [10.0], "C": [10.0]}, rank_series), T0
    )
    assert ranked == {"B": pytest.approx(1 / 3), "C": pytest.approx(2 / 3)}

    # Forecast sizing counts only priced slots: with A unpriced, B gets the full 1-slot unit.
    forecast_rule = {
        "score": {"return": {"of": PRICE, "window": "one"}},
        "sizing": {"weights": "forecast", "side": "long", "window": "w", "gross": "one"},
    }
    spec.check(forecast_rule, params)
    # B's returns are 0.20 and 0.01 (avg_abs = 0.105), so raw/avg_abs < 1 and unit = 1/slots.
    sized = interpret(forecast_rule, ("A", "B"), params)(
        Fake({"A": [], "B": [10.0, 12.0, 12.12]}), T0
    )
    assert sized == {"B": pytest.approx(0.01 / 0.105)}
