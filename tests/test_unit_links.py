"""The checks of the links between units, on registries built in memory."""

import pytest

from open_familyoffice import unit_links
from open_familyoffice.units import Registry, RegistryError, Strategy


def test_a_strategy_that_reads_an_unregistered_ticker_is_refused_by_name():
    """The error names the unit's kind, its id, the link and the missing ticker."""
    s = Strategy("s", "S", "D", "daily", "prelive", (), (), reads=("NOPE",))
    with pytest.raises(
        RegistryError, match=r"^strategies/s: read ticker 'NOPE' is not in the registry"
    ):
        unit_links.strategies(Registry({}, {}, {"s": s}, {}))
