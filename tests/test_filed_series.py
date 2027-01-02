"""The series that ``own.filed`` pulls for each input that reads a ticker's own source (#5079)."""

import pytest

from open_familyoffice.strategies import own
from open_familyoffice.units import Registry, Source, Strategy, Ticker

PRICE = {"price": {}}
OWN = {own.INDEX: "SYM", own.INSIDERS: "11", own.EDGAR: "22", own.XBRL: "33",
       "sec-13f-filers": "44"}  # fmt: skip


def _filed(*nodes):
    """What a rule that ranks by these nodes pulls, for one ticker with every source."""
    ticker = Ticker("A", "A", "equities", "X", True, "USD",
                    tuple(Source(d, s) for d, s in OWN.items()))  # fmt: skip
    rule = {"score": {"mean": list(nodes)}}
    unit = Strategy("s", "S", "d", "daily", "prelive", ("A",), (), {}, rule=rule)
    return own.filed(Registry({}, {"A": ticker}, {}, {}), unit)


@pytest.mark.parametrize(("node", "found"), [
    (PRICE, []),
    ({"member": {"index": "sp500"}}, [Source(own.INDEX, "sp500.SYM")]),
    ({"insider": {"field": "buys"}}, [Source(own.INSIDERS, "11")]),
    ({"copied": {}}, [Source(own.OWNERS, "11")]),
    ({"followed": {}}, [Source("sec-13f-filers", "44")]),
])  # fmt: skip
def test_each_input_pulls_its_own_series_and_no_other(node, found):
    assert _filed(node) == found


@pytest.mark.parametrize("node", [
    {"earnings": {"field": "surprise"}}, {"since": {"event": own.EARNINGS}}])  # fmt: skip
def test_earnings_and_the_days_since_them_pull_the_announcements(node):
    found = _filed(node)
    assert found[0] == Source(own.EDGAR, "22")
    assert [s.dataset for s in found[1:]] == [own.XBRL]


def test_two_inputs_pull_the_series_of_both():
    assert _filed({"member": {"index": "sp500"}}, {"insider": {"field": "buys"}}) == [
        Source(own.INDEX, "sp500.SYM"), Source(own.INSIDERS, "11")]  # fmt: skip


@pytest.mark.parametrize("field", ["revenue", "assets"])
def test_a_filed_field_pulls_the_assets_that_date_it_once(field):
    assert _filed({"filed": {"field": field}}) == [
        Source(own.XBRL, f"33.{f}") for f in sorted({"assets", field})]  # fmt: skip
