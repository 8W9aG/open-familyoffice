"""The survivorship check: a changing universe (#1058) or a chosen list of stocks (#3682) warns."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import survivorship, units
from open_familyoffice.evaluation import WARNING
from open_familyoffice.survivorship import check, gaps, of, picked, stock
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2010, 1, 1, tzinfo=UTC)
AT = datetime(2026, 1, 1, tzinfo=UTC)
MEMBER = {"gt": {"a": {"member": {"index": "sp100"}}, "b": {"value": {"name": "zero"}}}}


def _dataset(name, bias):
    return Dataset(name, name, "D", "p", "https://example.org/", "free", ("daily",), bias,
                   "derived")  # fmt: skip


def _registry(n=3, bias="biased"):
    sets = {"prices": _dataset("prices", bias), "index-history": _dataset("index-history", "free")}
    tickers = {f"T{i}": Ticker(f"T{i}", "T", "equities", "X", True, "USD",
                               (Source("prices", f"T{i}"), Source("index-history", f"T{i}")))
               for i in range(n)}  # fmt: skip
    return Registry(sets, tickers, {}, {})


def _line(day, values):
    t = T0 + timedelta(days=day)
    return {"time": t.isoformat(), "seen_at": (t + timedelta(hours=1)).isoformat(),
            "values": values}  # fmt: skip


def _days(*days):
    return [(T0 + timedelta(days=d)).isoformat() for d in days]


def test_only_member_and_since_change_a_universe():
    assert survivorship.changing({"and": {"of": [{"price": {}}, MEMBER]}})
    assert survivorship.changing({"le": {"a": {"since": {"event": "distribution"}}, "b": {}}})
    assert not survivorship.changing({"le": {"a": {"since": {"event": "earnings"}}, "b": {}}})
    assert not survivorship.changing({"rank": {"of": {"price": {}}}})
    assert not survivorship.changing(None)


def test_a_fixed_universe_on_biased_data_passes_and_says_why():
    c = check(_registry(), ["T0", "T1"], moves=False)
    assert c.passed and c.reason == (
        "not applicable (#1058): it reads prices, which drop delisted assets, but it names a "
        "fixed set of tickers, so no asset leaves its universe"
    )


def test_a_changing_universe_on_biased_data_warns_with_its_gap():
    c = check(_registry(), ["T0"], moves=True, gap="the gap.")
    assert c.passed is False and c.reason == (
        f"{WARNING} (#231, #1058): it chooses from a universe that changes over time and reads "
        "prices, which drop delisted assets: the gap."
    )
    assert check(_registry(), ["T0"], moves=True).reason.endswith("drop delisted assets")


@pytest.mark.parametrize("moves", [True, False])
def test_data_that_keep_delisted_assets_pass_either_way(moves):
    c = check(_registry(bias="free"), ["T0"], moves=moves)
    assert c.passed and c.reason == f"{WARNING} (#231): its data keep delisted assets"


def _records(members, prices):
    """Each ticker's membership changes and the first day of its prices."""
    out = {}
    for t, changes in members.items():
        out[Source("index-history", f"sp100.{t}")] = [_line(d, {"member": v}) for d, v in changes]
    for t, first in prices.items():
        out[Source("prices", t)] = [_line(d, {"Close": 1.0}) for d in (first, first + 1)]
    return out


def test_the_gap_is_the_members_with_prices_at_the_thinnest_time(monkeypatch):
    monkeypatch.setitem(survivorship.COMPANIES, "sp100", 3)
    # T0 is a member throughout. T1 joins on day 10. T2 is a member, but priced from day 20.
    records = _records({"T0": [(0, 1.0)], "T1": [(0, 0.0), (10, 1.0)], "T2": [(0, 1.0)]},
                       {"T0": 0, "T1": 0, "T2": 20})  # fmt: skip
    reg = _registry()
    out = gaps(reg, records, ["T0", "T1", "T2"], [MEMBER], _days(5, 15, 25), AT)
    assert out == ("on 2010-01-06 only 1 of the S&P 100's about 3 members have prices here, "
                   "so at least 2 are missing, such as delisted members.")  # fmt: skip
    # From day 20 every member has a price: no gap.
    assert gaps(reg, records, ["T0", "T1", "T2"], [MEMBER], _days(25), AT) == ""
    # The day a member joins or its prices start counts it.
    assert gaps(reg, records, ["T0", "T1", "T2"], [MEMBER], _days(20), AT) == ""


def test_the_gap_reads_only_what_was_known_at_the_evaluation(monkeypatch):
    monkeypatch.setitem(survivorship.COMPANIES, "sp100", 1)
    records = _records({"T0": [(0, 1.0), (1, 0.0)]}, {"T0": 0})  # T0 leaves on day 1
    before = T0 + timedelta(days=1, minutes=30)  # before the leaving was seen
    assert gaps(_registry(1), records, ["T0"], [MEMBER], _days(2), before) == ""
    assert "only 0 of" in gaps(_registry(1), records, ["T0"], [MEMBER], _days(2), AT)


def test_a_rule_with_no_index_and_a_ticker_with_no_membership_have_no_gap(monkeypatch):
    reg = _registry(1)
    since = {"since": {"event": "distribution"}}
    assert gaps(reg, {}, ["T0"], [since, None], _days(0), AT) == ""
    monkeypatch.setitem(survivorship.COMPANIES, "sp100", 2)
    reg.tickers["B"] = Ticker("B", "B", "equities", "X", True, "USD", (Source("prices", "B"),))
    records = _records({"T0": [(0, 1.0)]}, {"T0": 0, "B": 0})
    out = gaps(reg, records, ["T0", "B"], [MEMBER], _days(1), AT)
    assert out.startswith("on 2010-01-02 only 1 of")  # B has no membership, so it never counts


def test_times_before_the_first_members_table_are_unknown_not_missing(monkeypatch):
    monkeypatch.setitem(survivorship.COMPANIES, "sp100", 1)
    joins = _records({"T0": [(10, 1.0)]}, {"T0": 0})
    assert gaps(_registry(1), joins, ["T0"], [MEMBER], _days(5, 10), AT) == ""
    assert gaps(_registry(1), {}, ["T0"], [MEMBER], _days(5), AT) == ""  # no table at all
    leaves = _records({"T0": [(10, 0.0)]}, {"T0": 0})
    assert gaps(_registry(1), leaves, ["T0"], [MEMBER], _days(5, 15), AT).startswith(
        "on 2010-01-16 only 0 of"
    )  # day 5 is before the first table, so day 15 is the worst


# A chosen list of single stocks (#3682)

CHOSEN = (
    "single stocks ({}), and its rule doesn't read which stocks were in the universe at the "
    "time. The list was chosen after the run's start on 2010-01-06, so it can favour stocks "
    "that did well since"
)


def _stocks(n, bias="biased"):
    """A registry of n companies' stocks, T0 on, and a fund, FUND, on the same prices."""
    reg = _registry(n, bias)
    reg.datasets["sec-xbrl"] = _dataset("sec-xbrl", "free")
    for t, info in list(reg.tickers.items()):
        reg.tickers[t] = replace(info, sources=(*info.sources, Source("sec-xbrl", "1")))
    reg.tickers["FUND"] = Ticker("FUND", "F", "equities", "X", True, "USD",
                                 (Source("prices", "FUND"),))  # fmt: skip
    return reg


def _strategy(tickers, when=None):
    rule = {"score": {"price": {}}, **({"when": when} if when else {})}
    return Strategy("s", "S", "D", "daily", "prelive", tuple(tickers), (), rule=rule)


def _of(reg, *strategies, records=None):
    tickers = sorted({t for s in strategies for t in s.tickers})
    return of(reg, records or {}, tickers, strategies, _days(5, 15), AT)


@pytest.mark.parametrize("bias", ["biased", "free"])
def test_a_list_of_stocks_warns_whether_or_not_its_data_keep_delisted_ones(bias):
    c = _of(_stocks(2, bias), _strategy(["T0", "T1", "FUND"]))
    assert (c.name, c.passed) == ("survivorship", False)
    assert c.reason == f"{WARNING} (#3682): it names 2 " + CHOSEN.format("T0, T1")


def test_one_stock_with_no_rule_warns_too():
    c = _of(_stocks(1), replace(_strategy(["T0"]), rule=None))
    assert not c.passed and "it names 1 single stock (T0), and" in c.reason


@pytest.mark.parametrize(("n", "shown"), [
    (5, "T0, T1, T2, T3, T4"), (6, "T0, T1, T2, T3, T4, ..."),
])  # fmt: skip
def test_the_warning_names_five_stocks_at_most(n, shown):
    c = _of(_stocks(n), _strategy([f"T{i}" for i in range(n)]))
    assert f"it names {n} single stocks ({shown}), and" in c.reason


def test_a_list_of_funds_is_not_applicable():
    c = _of(_stocks(1), _strategy(["FUND"]))
    assert c.passed and c.reason.startswith("not applicable (#1058): it reads prices")


def test_a_rule_that_reads_membership_chose_no_list(monkeypatch):
    monkeypatch.setitem(survivorship.COMPANIES, "sp100", 1)
    records = _records({"T0": [(0, 1.0)]}, {"T0": 0})
    for bias, passed in (("biased", False), ("free", True)):
        reg = _stocks(1, bias)
        c = _of(reg, _strategy(["T0"], MEMBER), records=records)
        assert c.passed is passed and "#3682" not in c.reason
    since = {"since": {"event": "distribution"}}
    assert picked(reg, [_strategy(["T0"], since)]) == []


def test_a_portfolio_is_checked_holding_by_holding(monkeypatch):
    monkeypatch.setitem(survivorship.COMPANIES, "sp100", 2)
    reg = _stocks(3)
    ruled, named = _strategy(["T0"], MEMBER), _strategy(["T2", "T1", "FUND"])
    assert picked(reg, [ruled, named, named]) == ["T1", "T2"]  # T0 comes from its rule
    c = _of(reg, ruled, named)  # no known members table, so no gap
    both = f"{WARNING} (#231, #1058): it chooses from a universe that changes over time and reads "
    also = " Also (#3682), it names 2 " + CHOSEN.format("T1, T2")
    assert not c.passed
    assert c.reason == both + "prices, which drop delisted assets." + also
    records = _records({"T0": [(0, 1.0)]}, {"T0": 0})
    c = _of(reg, ruled, named, records=records)
    assert c.reason.endswith("at least 1 are missing, such as delisted members." + also)


def test_each_registered_equity_is_a_company_or_a_fund():
    reg = units.load()
    others = [i.name for t, i in reg.tickers.items()
              if i.market == "equities" and i.tradable and not stock(reg, t)]  # fmt: skip
    assert others and [n for n in others if not {"ETF", "Trust", "Fund"} & set(n.split())] == []
    assert stock(reg, "AAPL") and not stock(reg, "SPY")
