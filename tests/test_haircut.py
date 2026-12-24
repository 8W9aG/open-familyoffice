"""The haircut Sharpe ratio and the adjusted p-values (#94), against Harvey and Liu (2015)."""

import math
import re

import pytest

from open_familyoffice.evaluation.stats.haircut import (
    Haircut,
    _beta,
    _beta_fraction,
    bhy,
    bonferroni,
    haircut,
    holm,
    hurdle,
    t_quantile,
    t_tail,
)

SIX = [0.005, 0.009, 0.0128, 0.0135, 0.045, 0.06]  # the paper's toy example
MONTHLY = 0.10 / math.sqrt(12)  # 10% a year


def test_the_six_p_values():
    assert bonferroni(SIX) == pytest.approx([0.03, 0.054, 0.0768, 0.081, 0.27, 0.36])
    assert holm(SIX) == pytest.approx([0.03, 0.045, 0.0512, 0.0512, 0.09, 0.09])
    assert bhy(SIX) == pytest.approx([0.0496, 0.0496, 0.0496, 0.0496, 0.06, 0.06], abs=5e-5)


def test_the_adjustments_keep_the_order_given_and_cap_at_one():
    shuffled = [SIX[4], SIX[0], SIX[5], SIX[2], SIX[1], SIX[3]]
    assert holm(shuffled)[1] == pytest.approx(0.03) and holm(shuffled)[2] == pytest.approx(0.09)
    assert bhy(shuffled)[2] == 0.06 and bhy(shuffled)[1] == pytest.approx(0.0496, abs=5e-5)
    assert bonferroni([0.5, 0.6]) == [1.0, 1.0] and holm([0.6, 0.7]) == [1.0, 1.0]
    assert bhy([0.3]) == [0.3] and holm([0.3]) == [0.3] and bonferroni([0.3]) == [0.3]


@pytest.mark.parametrize(("p", "message"), [([], "no p-value to adjust"),
                                            ([0.5, 1.5], "a p-value is outside [0, 1]"),
                                            ([-0.1], "a p-value is outside [0, 1]")])  # fmt: skip
def test_bad_p_values_are_refused(p, message):
    for adjust in (bonferroni, holm, bhy):
        with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
            adjust(p)


# Reference values from SciPy 1.18.1: stats.t, stats.norm and stats.beta. CI doesn't install
# SciPy, so the tests keep its values here.
TAILS = [  # t, df, the two-sided t tail, the two-sided Normal tail
    (2.0, 5, 0.10193947882985835, 0.04550026389635839),
    (0.5, 119, 0.6179984086983166, 0.6170750774519738),
    (3.3, 30, 0.002499307439798054, 0.0009668482847675549),
    (10.0, 4, 0.000562003622715991, 1.523970604832094e-23),
    (0.0, 7, 1.0, 1.0),
]
QUANTILES = [  # two-sided p, df, the t quantile, the Normal quantile
    (0.05, 10, 2.2281388519862753, 1.9599639845400545),
    (0.001, 3, 12.923978636687481, 3.2905267314918945),
    (0.5, 119, 0.6765569983143938, 0.6744897501960817),
    (0.9, 2, 0.14213381090374025, 0.12566134685507402),
]


@pytest.mark.parametrize(("t", "df", "tail", "normal"), TAILS)
def test_the_t_tail_matches_scipy(t, df, tail, normal):
    assert t_tail(t, df) == pytest.approx(tail, rel=1e-10)
    assert t_tail(-t, df) == pytest.approx(t_tail(t, df))
    assert t_tail(t, None) == pytest.approx(normal, rel=1e-10)


@pytest.mark.parametrize(("p", "df", "quantile", "normal"), QUANTILES)
def test_the_t_quantile_inverts_the_tail(p, df, quantile, normal):
    assert t_quantile(p, df) == pytest.approx(quantile, rel=1e-9)
    assert t_quantile(p, None) == pytest.approx(normal, rel=1e-9)


def test_the_beta_function_at_its_ends():
    assert _beta(2, 3, 0.0) == 0.0 and _beta(2, 3, 1.0) == 1.0
    assert _beta(2, 3, 0.4) == pytest.approx(0.5248, rel=1e-12)  # SciPy's stats.beta.cdf
    assert _beta(2, 3, 0.9) == pytest.approx(0.9963, rel=1e-12)


def test_exhibit_5_bonferroni():
    """SR 0.912 a year, 120 months, 100 tests, the t distribution: p 0.465, HSR 0.232."""
    sr = 0.912 / math.sqrt(12)
    h = haircut(sr, 120, [1.0] * 99, "bonferroni", df=119)
    assert h.adjusted == pytest.approx(0.465, abs=0.002)
    assert h.sharpe * math.sqrt(12) == pytest.approx(0.232, abs=0.002)
    assert h.haircut == pytest.approx(1 - h.sharpe / sr)
    assert h.sharpe == t_quantile(h.adjusted, 119) / math.sqrt(120)  # through the t, not Normal
    assert h.p_value == pytest.approx(0.004661947553839986, rel=1e-10)  # SciPy's stats.t.sf


def test_a_haircut_with_no_other_test_is_none():
    h = haircut(0.2, 120, [], "holm")
    assert h == Haircut(h.p_value, h.p_value, pytest.approx(0.2), pytest.approx(0.0, abs=1e-12))


def test_exhibit_4_single_and_bonferroni_hurdles():
    """240 months, 10% volatility, 300 tests, the Normal: 0.365% and 0.702% a month."""
    assert hurdle(MONTHLY, 240, [], "bonferroni") * 100 == pytest.approx(0.365, abs=5e-4)
    assert hurdle(MONTHLY, 240, [1.0] * 299, "bonferroni") * 100 == pytest.approx(0.702, abs=5e-4)
    # The hurdle is where the adjusted p-value reaches alpha.
    h = hurdle(MONTHLY, 240, [1.0] * 9, "holm", alpha=0.1)
    assert holm([t_tail(h / MONTHLY * math.sqrt(240), None)] + [1.0] * 9)[0] == pytest.approx(
        0.1, rel=1e-6
    )


def test_a_hurdle_above_one_standard_deviation_is_found():
    assert hurdle(0.01, 4, [1.0] * 999, "bonferroni") > 0.01
    # Four standard deviations: the bracket must keep doubling, past 2.
    assert hurdle(1.0, 1, [1.0] * 999, "bonferroni") == pytest.approx(t_quantile(0.00005, None))


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"sd": 0.0}, "volatility 0.0 is not above 0"),
    ({"alpha": 0.0}, "alpha 0.0 is not in (0, 1)"),
    ({"alpha": 1.0}, "alpha 1.0 is not in (0, 1)"),
    ({"method": "sidak"}, "method 'sidak' is not one of bonferroni, holm, bhy"),
])  # fmt: skip
def test_the_hurdle_refuses_bad_settings(kwargs, message):
    settings = {"sd": 0.01, "periods": 120, "others": [], "method": "holm", **kwargs}
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        hurdle(**settings)


@pytest.mark.parametrize(("sr", "method", "message"), [
    (0.0, "holm", "Sharpe ratio 0.0 is not above 0: there is nothing to haircut"),
    (0.1, "sidak", "method 'sidak' is not one of bonferroni, holm, bhy"),
])  # fmt: skip
def test_the_haircut_refuses_bad_settings(sr, method, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        haircut(sr, 120, [], method)


def test_the_continued_fraction_stops_at_its_step_limit():
    settled = _beta_fraction(2, 3, 0.4)
    start = 1 / (1 - 5 * 0.4 / 3)  # the fraction's first term, before any step
    assert _beta_fraction(2, 3, 0.4, steps=0) == pytest.approx(start)
    assert _beta_fraction(2, 3, 0.4, steps=1) != pytest.approx(start)
    assert _beta_fraction(2, 3, 0.4, steps=1) != settled
    assert _beta_fraction(2, 3, 0.4, steps=50) == settled


def test_the_hurdle_uses_the_t_distribution_when_asked():
    h = hurdle(MONTHLY, 12, [], "bonferroni", df=11)
    assert h / MONTHLY * math.sqrt(12) == pytest.approx(t_quantile(0.05, 11), rel=1e-9)


def test_a_hurdle_that_nothing_passes_is_refused(monkeypatch):
    from open_familyoffice.evaluation.stats import haircut as module

    monkeypatch.setitem(module.ADJUST, "holm", lambda p: [1.0] * len(p))
    with pytest.raises(ValueError, match="^no mean return passes"):
        hurdle(0.01, 120, [], "holm")
