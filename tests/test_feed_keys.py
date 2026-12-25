"""The keys that a replay adds to a strategy's params hide no parameter of a spec (#3483)."""

# Reads data: units

import pytest

from open_familyoffice import units
from open_familyoffice.contract_replay import feeds


@pytest.mark.parametrize("key", [feeds.SIGNALS, feeds.SETTLED])
def test_no_strategy_has_a_parameter_named_as_a_feed(key):
    assert [s.id for s in units.load().strategies.values() if key in s.parameters] == []
