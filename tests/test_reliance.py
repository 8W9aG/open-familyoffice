"""The graph edges a strategy rests on, and how its verdict shows them (#430)."""

# Reads data: units

from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from open_familyoffice import units
from open_familyoffice.evaluation import verdict
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness import Settings, evaluate
from open_familyoffice.evaluation.source_dates import Source
from open_familyoffice.evaluation.stats.metrics import psr, sharpe_ratio
from open_familyoffice.fields import RegistryError
from open_familyoffice.graph import edges, graphs
from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.reliance import Reliance, parse
from open_familyoffice.phases import strategy_phases
from open_familyoffice.store.store import Store
from tests.test_harness import AT, FREE, _hold, _registry, _walk

HERE = Path("registry/strategies/s.yaml")
V1 = datetime(2022, 1, 1, tzinfo=UTC)
EDGE = (Reliance("macro", "fred/DGS10", "prices/AAA"),)
BUILD = date(2020, 1, 31)  # the build's date: the walks start on 2020-01-01


def _edge(**kw):
    base = {"source": "fred/DGS10", "target": "yahoo/SPY", "method": "granger", "lag": 1,
            "sign": -1, "size": -0.2, "error": 0.05, "p": 0.001, "q": 0.01,
            "frequency": "monthly", "start": "2000-01-01", "end": "2021-12-01", "stable": True,
            "held": True}  # fmt: skip
    return Edge(**(base | kw))


# Reading the registry's edges


def test_edges_are_read_in_order_with_an_optional_method():
    first = {"graph": "macro", "source": "a", "target": "b"}
    second = {"graph": "macro", "source": "c", "target": "d", "method": "pcmci"}
    got = parse(HERE, [first, second])
    assert got == (Reliance("macro", "a", "b"), Reliance("macro", "c", "d", "pcmci"))
    assert parse(HERE, []) == ()


@pytest.mark.parametrize("items", [
    "macro",  # not a list
    ["macro"],  # an entry that isn't a mapping
    [{"graph": "macro", "source": "a"}],  # no target
    [{"graph": "macro", "source": "a", "target": "b", "lag": "1"}],  # an unknown key
    [{"graph": "macro", "source": "a", "target": 3}],  # not text
])  # fmt: skip
def test_a_malformed_edges_list_is_refused(items):
    with pytest.raises(RegistryError, match=r"^registry/strategies/s.yaml: "):
        parse(HERE, items)


def test_an_unknown_method_is_refused():
    with pytest.raises(RegistryError, match="method 'guess' is not one of granger, pcmci"):
        parse(HERE, [{"graph": "macro", "source": "a", "target": "b", "method": "guess"}])


def test_each_registered_strategy_names_only_known_graphs():
    for strategy in units.load().strategies.values():
        assert all(r.graph in (graphs.NAME, graphs.MACRO.name) for r in strategy.edges), strategy.id


# The verdict's report


def _reader(versions):
    return lambda name, when: versions.get(name, (None, []))


def test_a_usable_edge_passes_with_its_kind():
    read = _reader({"macro": (V1, [_edge()])})
    (got,) = edges.check((Reliance("macro", "fred/DGS10", "yahoo/SPY"),), read, AT)
    assert got.name == "edges" and got.passed
    assert got.reason == ("a warning that doesn't change the verdict (#430): fred/DGS10 -> "
                          "yahoo/SPY in macro: predictive (granger), usable")  # fmt: skip


def test_an_unusable_missing_or_unbuilt_edge_fails_and_says_why():
    read = _reader({"macro": (V1, [_edge(held=False), _edge(method="pcmci", q=0.5)])})
    relied = (Reliance("macro", "fred/DGS10", "yahoo/SPY", "granger"),
              Reliance("macro", "fred/DGS10", "yahoo/QQQ"),
              Reliance("rates", "fred/DGS10", "yahoo/SPY"))  # fmt: skip
    (got,) = edges.check(relied, read, AT)
    assert not got.passed
    assert "yahoo/SPY in macro: predictive (granger), no longer usable" in got.reason
    assert "yahoo/QQQ in macro: not an edge of the version of 2022-01-01" in got.reason
    assert "in rates: no version of the graph as of then" in got.reason


def test_with_no_method_the_usable_edge_then_the_strongest_is_shown():
    weak, strong = _edge(q=0.04, method="pcmci"), _edge(q=0.001)
    read = _reader({"macro": (V1, [weak, strong, _edge(q=0.0001, stable=False)])})
    (got,) = edges.check((Reliance("macro", "fred/DGS10", "yahoo/SPY"),), read, AT)
    assert got.passed and "(granger), usable" in got.reason  # q 0.001 beats 0.04
    both = _reader({"macro": (V1, [_edge(q=0.2, held=False), _edge(q=0.3, held=False,
                                                                   method="pcmci")])})  # fmt: skip
    (got,) = edges.check((Reliance("macro", "fred/DGS10", "yahoo/SPY"),), both, AT)
    assert "(granger), no longer usable" in got.reason  # neither usable: the lower q


def test_no_edges_or_no_reader_gives_no_check():
    assert edges.check((), _reader({}), AT) == ()
    assert edges.check((Reliance("macro", "a", "b"),), None, AT) == ()


def test_the_evaluation_reads_the_graph_as_of_its_time_from_the_store(tmp_path):
    store = Store(tmp_path)
    store.save_graph("macro", V1, [_edge(target="prices/AAA")])
    store.save_graph("macro", datetime(2023, 1, 1, tzinfo=UTC), [])  # after AT: not seen
    reg, s = _registry(["AAA"])
    s = replace(s, edges=EDGE, source=Source("the build", published=date(2019, 12, 31)))
    records = {units.Source("prices", "AAA"): _walk(60, seed=1)}
    e = evaluate(reg, records, s, _hold, AT, Settings(FREE, graphs=store.graph))
    (got,) = [c for c in e.checks if c.name == "edges"]
    assert got.passed and "predictive (granger), usable" in got.reason
    plain = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    assert not [c for c in plain.checks if c.name == "edges"]


def test_a_strategy_file_with_edges_loads_them():
    edge = {"graph": "macro", "source": "a", "target": "b"}
    data = {"name": "S", "description": "D", "horizon": "daily", "status": "prelive",
            "tickers": ["AAA"], "edges": [edge],
            "source": {"cite": "the build", "published": "2020-01-01"}}  # fmt: skip
    assert units._strategy(HERE, data).edges == (Reliance("macro", "a", "b"),)
    with pytest.raises(RegistryError, match="edges need a source whose date is the graph build"):
        units._strategy(HERE, {k: v for k, v in data.items() if k != "source"})


# The verdict on the window after the build (#2744)


def _edged(n=200):
    reg, s = _registry(["AAA"])
    records = {units.Source("prices", "AAA"): _walk(n, seed=3, pattern=0.004)}
    return reg, records, s, replace(s, edges=EDGE, source=Source("the build", published=BUILD))


def test_a_strategy_on_edges_is_judged_after_the_build_only():
    reg, records, plain, edged = _edged()
    e = evaluate(reg, records, edged, _hold, AT, Settings(FREE))
    whole = evaluate(reg, records, plain, _hold, AT, Settings(FREE))
    after = [r for t, r, _ in e.series if datetime.fromisoformat(t).date() > BUILD]
    assert e.series == whole.series  # the whole span stays as the report
    # The record starts where its series does, or the store can't load it again (#2789).
    assert e.start == whole.start == e.series[0][0]
    assert Evaluation.from_dict(e.to_dict()).series == e.series
    assert e.metrics["psr"].value == pytest.approx(psr(after))
    assert e.metrics["psr"].value != pytest.approx(whole.metrics["psr"].value)

    # The check's Sharpe gap is over the window too (#2948). The rule holds AAA every other
    # day, so its Sharpe ratio differs from buy and hold's. No bills and no tax here.
    def odd(_data, now):
        return {"AAA": float(now.day % 2)}

    timed = evaluate(reg, records, edged, odd, AT, Settings(FREE))
    whole_timed = evaluate(reg, records, plain, odd, AT, Settings(FREE))
    pairs = [(r, b) for t, r, b in timed.series if datetime.fromisoformat(t).date() > BUILD]
    gap = sharpe_ratio([r for r, _ in pairs]) - sharpe_ratio([b for _, b in pairs])
    assert timed.metrics["sharpe gap after tax"].value == pytest.approx(gap)
    assert gap != pytest.approx(whole_timed.metrics["sharpe gap after tax"].value)
    (window,) = [c for c in e.checks if c.name == edges.WINDOW]
    assert window.passed
    assert f"only the {len(after):,} periods after the graph's build of 2020-01-31" in window.reason
    assert f"of {len(e.series):,}" in window.reason
    assert window.reason.endswith(": the build saw every day before it (#2744)")
    assert not [c for c in whole.checks if c.name == edges.WINDOW]


def test_a_short_window_sets_stepms_block_and_lags_from_its_own_periods(monkeypatch):
    # StepM's block and lags are at most the window's periods, not the whole run's (#2744).
    reg, records, _plain, edged = _edged(34)
    cases = []
    monkeypatch.setattr(strategy_phases, "Case", lambda *a, **k: cases.append(verdict.Case(*a, **k))
                        or cases[-1])  # fmt: skip
    e = evaluate(reg, records, edged, _hold, AT, Settings(FREE))
    after = [t for t, *_ in e.series if datetime.fromisoformat(t).date() > BUILD]
    assert len(after) == 3 < len(e.series)
    assert (cases[0].block, cases[0].lags) == (3, 2)


def test_the_family_is_cut_to_the_window_too():
    reg, records, _plain, edged = _edged()
    seen = []

    def family(times, returns, bills):
        seen.append((tuple(times), len(returns), len(bills)))
        return [list(returns)], 0.1

    e = evaluate(reg, records, edged, _hold, AT, Settings(FREE), family)
    ((times, n, _bills),) = seen
    first = next(t for t, *_ in e.series if datetime.fromisoformat(t).date() > BUILD)
    assert times[0] == first and times[-1] == e.series[-1][0] and n == len(times)
    assert e.trials == 2
    # A family of rows on the whole run's times is cut, or StepM would refuse its lengths.
    rows = [[r for _, r, _ in e.series]]
    assert evaluate(reg, records, edged, _hold, AT, Settings(FREE), (rows, 0.1)).trials == 2


def test_a_window_with_under_2_periods_or_no_source_is_refused():
    times = ["2020-01-30", "2020-01-31", "2020-02-01"]
    with pytest.raises(ValueError, match="^under 2 periods end after the build of 2020-01-31"):
        edges.judged(EDGE, Source("the build", published=BUILD), times)
    with pytest.raises(ValueError, match="needs a source with the build's date$"):
        edges.judged(EDGE, None, times)
    assert edges.judged((), None, times) == (0, ())
    later = [*times, "2020-02-02"]
    first, (check,) = edges.judged(EDGE, Source("b", published=date(2020, 1, 31)), later)
    assert first == 2 and "only the 2 periods" in check.reason and "of 4" in check.reason


def test_an_edge_that_the_hours_of_the_closes_can_make_says_so():
    late = Edge("yahoo-finance/FCX", "yahoo-finance/HG=F", "granger", 1, 1, 0.5, 0.1, 1e-5,
                  1e-4, "daily", "2000-01-03", "2019-12-31", True, True)  # fmt: skip
    (got,) = edges.check((Reliance("macro", late.source, late.target),),
                         _reader({"macro": (V1, [late])}), AT)  # fmt: skip
    assert not got.passed
    assert "(granger), made by the hours of the closes (#3882)" in got.reason
