"""The measured cost of a roll of each Cboe options index (#3925). The quotes are made up."""

import json
import math
import sys
from datetime import date

import pytest

from scripts import option_index_costs as oic

DAY = date(2024, 1, 19)
NEAR, FAR, WEEKLY = "2024-02-16", "2024-04-19", "2024-02-09"


def option(strike, kind, mid, delta, expiry=NEAR, half=0.05):
    return oic.Option(expiry, strike, kind, mid - half, mid + half, delta)


CHAIN = [
    option(100.0, "c", 2.0, 0.5), option(100.0, "p", 2.0, -0.5),
    option(102.0, "c", 1.0, 0.3), option(103.0, "c", 0.8, 0.2), option(97.0, "p", 0.8, -0.2),
    option(105.0, "c", 0.4, 0.1), option(95.0, "p", 0.4, -0.1),
    option(107.0, "c", 0.2, 0.05), option(93.0, "p", 0.2, -0.05),
    option(110.0, "c", 0.1, 0.02),
    option(95.0, "p", 1.5, -0.2, FAR, half=0.2),
    option(100.0, "c", 1.0, 0.5, WEEKLY),
]  # fmt: skip
LEG = 0.05 + 0.0065  # half the spread, and USD 0.65 on 100 units


def test_each_index_s_legs_are_found_and_costed():
    got = oic.costs(CHAIN, DAY)
    for name in ("BXM", "BXMD", "PUT", "PPUT"):
        assert got[name] == pytest.approx((LEG / 100, 1.0)), name
    assert got["CLL"] == pytest.approx(((LEG + (0.2 + 0.0065) / 3) / 100, 1.0))
    # BFLY: wings of 5 less a premium of 3.2, and ten times that in bills.
    assert got["BFLY"] == pytest.approx((4 * LEG / 100, 10 * 1.8 / 100))
    # CNDR: wings of 4 less a premium of 1.2.
    assert got["CNDR"] == pytest.approx((4 * LEG / 100, 10 * 2.8 / 100))


def test_a_chain_with_wrong_deltas_gives_no_index_that_chooses_by_delta():
    wrong = [oic.Option(o.expiry, o.strike, o.kind, o.bid, o.ask, o.delta / 10) for o in CHAIN]
    assert set(oic.costs(wrong, DAY)) == {"BXM", "PUT", "PPUT", "BFLY", "CLL"}


def test_a_chain_with_no_month_or_no_quarter():
    assert oic.costs([o for o in CHAIN if o.expiry == FAR], DAY) == {}
    assert "CLL" not in oic.costs([o for o in CHAIN if o.expiry != FAR], DAY)


def test_a_crossed_or_empty_quote_is_left_out():
    bad = [oic.Option(NEAR, 1.0, "c", 2.0, 1.0, 0.9), oic.Option(NEAR, 2.0, "c", 0.0, 1.0, 0.9)]
    assert oic.expiry_rows(bad, DAY, oic.MONTH) == []


def test_a_delta_of_0_is_missing():
    rows = [option(100.0, "c", 1.0, 0.0), option(110.0, "c", 1.0, 0.4)]
    assert oic.nearest(rows, "c", 0.05, delta=True).strike == 110.0
    assert oic.nearest(rows, "c", 100.0).strike == 100.0


def test_a_condor_that_cannot_be_built_or_cannot_lose_has_no_cost():
    call, put = option(100.0, "c", 2.0, 0.5), option(100.0, "p", 2.0, -0.5)
    wing = option(105.0, "c", 0.1, 0.1), option(95.0, "p", 0.1, -0.1)
    assert oic.condor((call, put), (call, wing[1])) is None
    assert oic.condor((call, put), (wing[0], put)) is None
    rich = option(100.0, "c", 9.0, 0.5)
    assert oic.condor((rich, put), wing) is None


def test_the_cost_is_the_whole_cost_over_the_whole_capital():
    assert oic.bps([(0.001, 1.0), (0.003, 3.0)]) == pytest.approx(10.0)
    assert math.isnan(oic.bps([]))


def test_the_script_prints_a_line_for_each_index(tmp_path, monkeypatch, capsys):
    rows = [[o.expiry, o.strike, o.kind, o.bid, o.ask, o.delta] for o in CHAIN]
    (tmp_path / "2024-01-19.json").write_text(json.dumps({"day": "2024-01-19", "rows": rows}))
    monkeypatch.setattr(sys, "argv", ["option_index_costs.py", str(tmp_path)])
    oic.main()
    lines = capsys.readouterr().out.splitlines()
    assert [line.split(":")[0] for line in lines] == [
        "BFLY", "BXM", "BXMD", "CLL", "CNDR", "PPUT", "PUT"]  # fmt: skip
    assert lines[1] == "BXM: 1 rolls, 5.65 bp a roll; 2008-2012 nan, 2013-2019 nan, 2020-2026 5.65"
