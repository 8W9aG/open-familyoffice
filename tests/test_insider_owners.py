"""Each insider's own Form 4 trades in an issuer (#3385)."""

from datetime import UTC, datetime

import pytest

from open_familyoffice.data.filings import insiders
from open_familyoffice.data.markets import insider_owners as io_
from open_familyoffice.storage.insider_trades import Filing, Trade
from open_familyoffice.store.store import KNOWN

OFFICER, DIRECTOR, TEN = insiders.OFFICER, insiders.DIRECTOR, insiders.TEN_PERCENT


def _trade(code, shares, price, after=0.0, day="2025-08-11"):
    return Trade(code, day, shares, price, after, True, "Common Stock")


def _filing(accession, owners, *trades, filed="2025-08-12", form="4", known=1.0):
    """A filing with ``owners``: each CIK's roles."""
    roles = tuple(owners.values())
    large = any(TEN in r for r in roles)
    return Filing(accession, filed, known, form, tuple(owners), large, {}, trades, roles)


def _fields(owner, known=1.0, **values):
    return dict.fromkeys(io_.FIELDS, 0.0) | {io_.OWNER: float(owner), KNOWN: known} | values


def test_each_owner_s_day_sums_its_trades_and_keeps_each_role():
    got = io_.bars([
        _filing("a1", {9: (OFFICER,), 2: (TEN,)}, _trade("S", 100.0, 10.0)),  # two joint owners
        _filing("a2", {3: (DIRECTOR, TEN)}, _trade("P", 20.0, 5.0)),
        _filing("a3", {3: (OFFICER,)}, _trade("P", 10.0, 6.0), known=2.0),  # summed
        _filing("a4", {4: (DIRECTOR,)}),  # no trade: no bar
        _filing("a5", {5: (DIRECTOR,)}, _trade("P", 0.0, 6.0)),  # nor for no shares
        _filing("a6", {6: ()}, _trade("P", 0.5, 2.0), filed="2025-08-11"),
    ])  # fmt: skip
    assert [(b.time, b.values) for b in got] == [
        ("2025-08-11T00:00:00+00:00", _fields(6, buys=0.5, buy_value=1.0)),
        ("2025-08-12T00:00:00+00:00", _fields(2, sells=100.0, sell_value=1000.0, ten_percent=1.0)),
        ("2025-08-12T00:00:00.000001+00:00",
         _fields(3, 2.0, buys=30.0, buy_value=160.0, officer=1.0, director=1.0, ten_percent=1.0)),
        ("2025-08-12T00:00:00.000002+00:00",
         _fields(9, sells=100.0, sell_value=1000.0, officer=1.0)),
    ]  # fmt: skip


def test_the_known_time_is_that_of_the_day_s_last_filing_in_any_order():
    late, early = (_filing(a, {3: ()}, _trade("P", n, 6.0), known=n)
                   for a, n in (("a", 5.0), ("b", 2.0)))  # fmt: skip
    [bar] = io_.bars([late, early])
    assert bar.values[KNOWN] == 5.0


def test_a_4_a_that_restates_a_trade_keeps_its_bar_with_no_shares():
    sale = _trade("S", 1.6e6, 16.12, 8e6, "2015-03-12")  # Lumos, 2015
    first = _filing("a", {7: (TEN,)}, sale, filed="2015-03-16")
    again = _filing("b", {7: (TEN,)}, sale, filed="2015-06-16", form="4/A")
    other = _filing("c", {8: ()}, _trade("P", 5.0, 15.0, 5.0, "2015-06-15"), filed="2015-06-16")
    got = io_.bars([first, again, other])
    assert [(b.time[:10], b.values[io_.OWNER], b.values["sells"], b.values["buys"])
            for b in got] == [("2015-03-16", 7.0, 1.6e6, 0.0), ("2015-06-16", 7.0, 0.0, 0.0),
                              ("2015-06-16", 8.0, 0.0, 5.0)]  # fmt: skip
    assert [io_.traded(b.values) for b in got] == [True, False, True]
    assert got[1].values[TEN] == 1.0 and got[1].values["sell_value"] == 0.0
    # The same when the first report is read only to find repeats, with no bar of its own.
    assert io_.bars([again, other], [first]) == got[1:]
    # A filing in both lists gives its bar once, with its trade.
    assert io_.bars([first], [first]) == got[:1]


def test_a_joint_owner_who_also_files_alone_has_the_trade_once_and_the_others_keep_it():
    sale = _trade("S", 100.0, 10.0, 900.0)
    joint = _filing("a", {1: (TEN,), 2: ()}, sale)
    alone = _filing("b", {2: ()}, sale, filed="2025-08-13")
    # Ten owners fit on one form. So the group's second form is the first report of its owners.
    second = _filing("c", {3: ()}, sale, filed="2025-08-13")
    got = {(b.time[:10], b.values[io_.OWNER]): b.values["sells"]
           for b in io_.bars([joint, alone, second])}  # fmt: skip
    assert got == {("2025-08-12", 1.0): 100.0, ("2025-08-12", 2.0): 100.0,
                   ("2025-08-13", 2.0): 0.0, ("2025-08-13", 3.0): 100.0}  # fmt: skip


def test_an_owner_named_twice_in_a_filing_has_its_trades_once():
    twice = _filing("a", {1: (OFFICER,)}, _trade("P", 5.0, 2.0))._replace(
        owners=(1, 1), roles=((OFFICER,), (DIRECTOR,)))  # fmt: skip
    [bar] = io_.bars([twice])
    assert bar.values == _fields(1, buys=5.0, buy_value=10.0, officer=1.0, director=1.0)


def test_the_cash_out_of_a_takeover_is_not_a_sale():
    [bar] = io_.bars([_filing("a", {1: ()}, _trade("S", 5.0, 2.0))], closings=["2025-08-11"])
    assert not io_.traded(bar.values)


def test_a_fraction_of_a_share_is_a_trade():
    assert io_.traded(_fields(1, buys=0.5))
    assert io_.traded(_fields(1, sells=0.5))
    assert not io_.traded(_fields(1, buy_value=9.0))


def test_the_fetch_reads_the_issuer_s_filings_from_a_week_before_the_last(monkeypatch, tmp_path):
    asked = []
    known = datetime(2025, 8, 13, tzinfo=UTC).timestamp()
    filing = _filing("a", {1: ()}, _trade("P", 5.0, 2.0), known=known)

    def read(*args):
        asked.append(args)
        return insiders.Found([filing], [], [])

    monkeypatch.setattr(insiders, "read", read)
    get = b"".join
    got = io_.fetch("320193", "daily", "2025-07-10T00:00:00+00:00", get, tmp_path)
    assert got == io_.bars([filing]) and got
    assert asked == [("320193", "2025-07-10T00:00:00+00:00", get, tmp_path)]


def test_the_symbol_is_a_cik():
    with pytest.raises(ValueError, match="not a CIK"):
        io_.fetch("AAPL", "daily", None, lambda _: b"")


def test_a_day_adds_the_sum_of_each_filing_so_that_its_last_digit_stays():
    first = _filing("a", {1: ()}, _trade("P", 0.1, 1.0))
    second = _filing("b", {1: ()}, _trade("P", 0.2, 1.0, 1.0), _trade("P", 0.3, 1.0, 2.0))
    [bar] = io_.bars([first, second])
    assert bar.values["buys"] == 0.1 + (0.2 + 0.3) != 0.1 + 0.2 + 0.3
