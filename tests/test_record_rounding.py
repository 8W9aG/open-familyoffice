"""A record's floats are rounded, so two machines write the same record (#3211)."""

import json
import math

from open_familyoffice import backtests
from open_familyoffice.site.labels import SIGNIFICANT, rounded


def test_rounded_drops_a_machines_last_digits():
    """Two values that differ in the 17th digit round to one value."""
    assert SIGNIFICANT == 12
    assert rounded(-0.29503133172550405) == rounded(-0.2950313317255041) == -0.295031331726
    assert rounded(1.23456789012345e-300) == 1.23456789012e-300  # significant, not decimal


def test_rounded_keeps_the_shape_and_the_other_values():
    """Dicts, lists and tuples keep their keys and order; bools, ints and strings stay."""
    value = {"b": [1.0000000000001, True, 3, "x", None], "a": (0.5, {"c": 2.00000000000001})}
    assert rounded(value) == {"b": [1.0, True, 3, "x", None], "a": [0.5, {"c": 2.0}]}
    assert list(rounded(value)) == ["b", "a"]
    assert rounded(True) is True and rounded(7) == 7 and isinstance(rounded(7), int)


def test_rounded_leaves_values_that_are_not_finite():
    """NaN and the infinities stay as they are."""
    assert math.isnan(rounded(math.nan))
    assert rounded(math.inf) == math.inf and rounded(-math.inf) == -math.inf


def test_rounded_is_idempotent():
    """A rounded value rounds to itself, so a record rewritten from its file doesn't change."""
    for x in (0.1 + 0.2, -0.29503133172550405, 1 / 3, 123456.789012345678, 2e-17):
        assert rounded(rounded(x)) == rounded(x)


def test_dumps_rounds_the_head_but_not_the_series():
    """The metrics are rounded; the series, bills and members keep their own rounding."""
    record = {
        "strategy": "pair",
        "metrics": {"sharpe": -0.29503133172550405, "bets": 12},
        backtests.NET: {"total": 0.1 + 0.2},
        backtests.BILLS: [0.1234567],
        backtests.MEMBERS: {"pair": [0.1234567]},
        backtests.SERIES: [["2026-11-02T05:00:00+00:00", 0.1234567, -0.0000001]],
    }
    text = backtests.dumps(record)
    back = json.loads(text)
    assert back["metrics"] == {"sharpe": -0.295031331726, "bets": 12}
    assert back[backtests.NET] == {"total": 0.3}
    assert back[backtests.SERIES] == record[backtests.SERIES]
    assert back[backtests.BILLS] == [0.1234567] and back[backtests.MEMBERS] == {"pair": [0.1234567]}
    assert backtests.dumps(back) == text  # a second write gives the same bytes
