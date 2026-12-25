"""The measures and the study of the paper on the fund-copy family (#3391)."""

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fund_copy_measures as fm  # noqa: E402
import fund_copy_study as fs  # noqa: E402

from open_familyoffice import strategies  # noqa: E402
from open_familyoffice.data.markets.filers.holdings import DATASET, FILER, SIGN  # noqa: E402
from open_familyoffice.grammar import filer_reads  # noqa: E402
from open_familyoffice.rules.interpreter import Context  # noqa: E402
from open_familyoffice.store.store import KNOWN, Bar  # noqa: E402
from open_familyoffice.units import Dataset, Registry, Source, Ticker  # noqa: E402

STAMPS = [float(i) for i in range(8)]
UP = [10.0 + i for i in range(8)]
DOWN = [20.0 - i for i in range(8)]
# Filer 9 opens A at bar 1 and closes B at bar 2: both right. Filer 10 does the reverse.
# At bar 5, 9 opens A and 10 closes it. Filer 11's events at bar 5 cancel. One event comes
# before A's first bar, and one after its last: both are left out.
A_EVENTS = [(-1.0, 12, 1.0), (1.0, 9, 1.0), (1.0, 10, -1.0), (5.0, 9, 1.0), (5.0, 10, -1.0),
            (5.0, 11, -1.0), (5.0, 11, 1.0), (9.0, 9, 1.0)]  # fmt: skip
B_EVENTS = [(1.5, 9, -1.0), (1.5, 10, 1.0)]
STOCKS = {"A": (STAMPS, UP, A_EVENTS), "B": (STAMPS, DOWN, B_EVENTS)}


def test_events_pool_each_filer_s_record_across_stocks():
    found = fm.events(STOCKS, hold=2, least=2, share=0.5)
    assert [(e.ticker, e.bar, e.filer, e.sign) for e in found] == [
        ("A", 1, 9, 1.0), ("A", 1, 10, -1.0), ("B", 2, 9, -1.0), ("B", 2, 10, 1.0),
        ("A", 5, 9, 1.0), ("A", 5, 10, -1.0)]  # fmt: skip
    first, nine, ten = found[0], found[4], found[5]
    assert (first.n, first.t, first.skilled, first.hashed) == (0, 0.0, False, False)
    assert nine.n == ten.n == 2 and nine.t > 0 > ten.t
    assert (nine.skilled, nine.hashed, ten.skilled, ten.hashed) == (True, False, False, True)
    # With a hold of 4, no outcome has ended by bar 5: nobody is eligible.
    assert not any(e.skilled or e.hashed for e in fm.events(STOCKS, 4, 2, 0.5))
    assert fm.events({"C": ([], [], [])}, 2, 2, 0.5) == []


def _bar(known, filer, sign, n):
    at = datetime.fromtimestamp(known, UTC) - timedelta(hours=12) + n * timedelta(microseconds=1)
    return Bar(at.isoformat(), {FILER: float(filer), SIGN: sign, KNOWN: known})


def test_events_agree_with_the_rule_s_input():
    day = 86400.0
    stamps = [i * day for i in range(8)]
    prices = {t: [Bar(datetime.fromtimestamp(s, UTC).isoformat(), {"Close": c})
                  for s, c in zip(stamps, closes, strict=True)]
              for t, closes in (("A", UP), ("B", DOWN))}  # fmt: skip
    events = {t: [_bar(k * day, f, s, i) for i, (k, f, s) in enumerate(e) if k >= 0]
              for t, e in (("A", A_EVENTS), ("B", B_EVENTS))}  # fmt: skip
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", DATASET)}  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "NYSE", True, "USD",
                         (Source("prices", t), Source(DATASET, t))) for t in "AB"}  # fmt: skip
    series = {Source("prices", t): prices[t] for t in "AB"}
    series |= {Source(DATASET, t): events[t] for t in "AB"}
    data = strategies.Data(Registry(datasets, tickers, {}, {}), series)
    found = fm.events({t: (stamps, c, sorted((b.values[KNOWN], int(b.values[FILER]),
                                              b.values[SIGN]) for b in events[t]))
                       for t, c in (("A", UP), ("B", DOWN))}, 2, 2, 0.5)  # fmt: skip
    args = {"pick": "skill", "least": "least", "hold": "hold", "share": "share"}
    for pick, which in (("skill", "skilled"), ("hash", "hashed")):
        for t in "AB":
            ctx = Context(data, ("A", "B"), {"least": 2, "hold": 2, "share": 0.5}, t,
                          datetime.fromtimestamp(7 * day, UTC))  # fmt: skip
            got = filer_reads.on_bars(ctx, args | {"pick": pick})
            want = [0.0] * 8
            for e in found:
                if e.ticker == t and getattr(e, which):
                    want[e.bar] += e.sign
            assert got == want


def test_held_counts_the_stocks_whose_net_is_above_zero_over_the_window():
    dates = {"A": ["d0", "d1", "d2", "d3"], "B": ["d0", "d1", "d2", "d3"]}
    nets = {"A": {0: 1.0, 2: -1.0}, "B": {1: 2.0}}
    # Window 2: A is held on d0 and d1; B on d1 and d2.
    assert fm.held(nets, dates, 2) == {"mean": 1.0, "zero": 0.25, "first": "d0"}
    assert fm.held(nets, dates, 2, since="d2") == {"mean": 0.5, "zero": 0.5, "first": "d2"}
    assert fm.held(nets, dates, 2, since="d9") == {"mean": None, "zero": None, "first": None}
    assert fm.held({}, dates, 2)["first"] is None


def test_since_grows_the_unit_and_its_benchmark_from_a_date():
    series = [
        ["2020-01-01T00", 0.5, 0.1],
        ["2020-01-02T00", 0.1, 0.0],
        ["2020-01-03T00", -0.5, 0.2],
    ]
    got = fm.since(series, "2020-01-02", per_year=2.0)
    assert got["days"] == 2
    assert got["unit"] == pytest.approx(0.55) and got["benchmark"] == pytest.approx(1.2)
    assert got["unit a year"] == pytest.approx(-0.45) and got["benchmark a year"] == pytest.approx(
        0.2
    )


def _row(ticker, bar, filer, net, n, skilled=False, hashed=False):
    return {"ticker": ticker, "bar": bar, "date": f"2020-0{bar + 1}-01",
            "month": f"2020-0{bar + 1}", "filer": filer, "net": net, "n": n, "t": 0.0,
            "skilled": skilled, "hashed": hashed,
            **{k: 0.01 * bar for k in fs.KEYS}, **{k: 0.001 * bar for k in fs.EXCESS}}  # fmt: skip


def test_the_study_s_rows_nets_and_lines():
    closes = {"A": (["2020-01-01", "2020-01-02", "2020-01-03"], [10.0, 11.0, 12.1]),
              "B": (["2020-01-01", "2020-01-02", "2020-01-03"], [10.0, 10.0, 10.0])}  # fmt: skip
    rows = fs.rows_of([fm.Event("A", 0, 9, 1.0, 3, 1.5, True, False)], closes)
    assert rows[0]["r5"] is None and rows[0]["date"] == "2020-01-01"
    assert rows[0]["month"] == "2020-01" and rows[0]["skilled"]
    with pytest.raises(KeyError):
        fs.rows_of([fm.Event("Z", 0, 9, 1.0, 3, 1.5, True, False)], closes)
    found = [
        _row("A", 0, 9, 1.0, 5, skilled=True),
        _row("A", 0, 10, -1.0, 5, hashed=True),
        _row("B", 1, 9, 1.0, 1, skilled=True),
        _row("B", 1, 11, 1.0, 9, hashed=True),
    ]
    assert fs._nets(found, "skilled") == {"A": {0: 1.0}, "B": {1: 1.0}}
    assert fs._nets(found, "hashed") == {"A": {0: -1.0}, "B": {1: 1.0}}
    p = {"least": 5, "hold": 63, "share": 0.2, "window": 2}
    lines = fs.experiments(found, {"A": ["d0", "d1"], "B": ["d0", "d1"]}, p, "d0")
    sample = lines[0]
    assert (sample["events"], sample["opened"], sample["closed"]) == (4, 3, 1)
    assert (sample["eligible events"], sample["eligible opened"]) == (3, 2)
    assert (sample["eligible filers"], sample["filers"], sample["stocks"]) == (3, 3, 2)
    assert (sample["skilled opened"], sample["hashed opened"]) == (2, 1)
    assert (sample["first"], sample["last"]) == ("2020-01-01", "2020-02-01")
    assert [line["experiment"] for line in lines[1:]] == ["persistence"] * 2 + ["follow"] * 4 + [
        "held"] * 2  # fmt: skip
    assert lines[1]["outcome"] == "signed excess, 63 bars"
    follows = {line["group"]: line for line in lines[3:7]}
    assert follows["all opened"]["x5"]["purchases"] == 3
    assert follows["eligible"]["x5"]["purchases"] == 2
    assert follows["skilled"]["x5"]["purchases"] == 2
    assert follows["hashed"]["x5"]["purchases"] == 1
    # d0: A only; d1: A and B.
    assert lines[7] == {
        "experiment": "held",
        "group": "skilled",
        "mean": 1.5,
        "zero": 0.0,
        "first": "d0",
    }
