"""The ``band`` operator: a side opens at one line and closes at another."""

import math

import pytest
from test_spec import read

from open_familyoffice.rules import interpreter, spec
from open_familyoffice.rules.interpreter import Short

PRICE = {"price": {}}
P = {"open": 2, "close": 0.5, "hold": 4}
BAND = {"band": {"of": PRICE, "open": "open", "close": "close", "window": "hold"}}


def side(levels, back=0, **changed):
    return read(BAND, {"A": levels}, back=back, parameters={**P, **changed})


@pytest.mark.parametrize(
    ("levels", "expected"),
    [
        ([1.0, 1.0, 1.0, 2.5], 1.0),  # Past the opening line now.
        ([1.0, 1.0, 1.0, 2.0], 0.0),  # At the opening line is not past it.
        ([1.0, 1.0, 2.5, 0.6], 1.0),  # Opened before, and still above the closing line.
        ([1.0, 1.0, 2.5, 0.5], 0.0),  # At the closing line it closes.
        ([1.0, 2.5, 0.4, 1.0], 0.0),  # Closed, and not opened again.
        ([2.5, 1.0, 1.0, 1.0], 1.0),  # Opened at the oldest bar of the window.
        ([2.5, 1.0, 1.0, 1.0, 1.0], 0.0),  # Opened before the window: the time limit.
        ([1.0, 1.0, 2.5, -2.5], -1.0),  # A jump across both lines turns the side.
        ([1.0, 1.0, 2.5, -1.0], 0.0),  # A change of sign closes, and opens nothing.
    ],
)
def test_a_band_opens_at_one_line_and_closes_at_another(levels, expected):
    assert side(levels) == expected
    assert side([-x for x in levels]) == -expected  # the short side is the mirror image


def test_a_band_at_zero_holds_to_the_change_of_sign():
    assert side([1.0, 1.0, 2.5, 0.01], close=0) == 1.0
    assert side([1.0, 1.0, 2.5, 0.0], close=0) == 0.0


def test_a_band_reads_at_an_offset_and_is_short_only_when_it_needs_more_bars():
    assert side([2.5, 1.0, 0.1], back=1) == 1.0
    assert side([2.5, 1.0, 0.1]) == 0.0
    assert side([1.0, 2.5]) == 1.0  # the newest bar decides, so fewer bars than the window do
    with pytest.raises(Short):
        side([1.0, 1.0])


def test_a_band_matches_a_position_carried_forward():
    # A state carried from bar to bar is the definition, with a time limit since the last opening.
    levels = [3 * math.sin(i / 3) + math.sin(1.7 * i) for i in range(120)]
    held, age, seen = 0, 0, set()
    for i, x in enumerate(levels):
        age += 1
        if held * x <= P["close"] or age >= P["hold"]:
            held = 0
        if abs(x) > P["open"]:
            held, age = (1 if x > 0 else -1), 0
        if i >= P["hold"]:
            assert side(levels[: i + 1]) == held
            seen.add(held)
    assert seen == {-1, 0, 1}


@pytest.mark.parametrize(
    ("changed", "match"),
    [
        ({"close": 2}, r"^rule\.band: close must be at least 0 and below open$"),
        ({"close": -1}, r"^rule\.band: close must be at least 0 and below open$"),
        ({"open": math.inf}, r"^rule\.band: close must be at least 0 and below open$"),
        ({"hold": 0}, r"^rule\.band\.window: a whole number, at least 1$"),
        ({"hold": 2.5}, r"^rule\.band\.window: a whole number, at least 1$"),
    ],
)
def test_a_band_checks_its_numbers(changed, match):
    with pytest.raises(spec.SpecError, match=match):
        spec.node(BAND, {**P, **changed}, "rule")


def test_a_band_takes_its_smallest_numbers():
    spec.node(BAND, {**P, "close": 0, "hold": 1}, "rule")


def test_a_rule_holds_the_side_of_its_band():
    from test_spec import Fake

    rule = {"score": BAND, "sizing": {"weights": "equal", "side": "sign"}}
    spec.check(rule, P)
    targets = interpreter.interpret(rule, ("A", "B", "C"), P)
    prices = {"A": [2.5, 1.0], "B": [-2.5, -1.0], "C": [2.5, 0.1]}
    assert targets(Fake(prices), None) == {"A": 0.5, "B": -0.5}
