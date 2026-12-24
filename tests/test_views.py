"""The ``views`` input: a ticker's own Wikipedia article's daily page views (#1334)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies, tick, tick_reads
from open_familyoffice.data.macro import wikipedia
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker, load
from tests.test_tick import Fetchers
from tests.test_units import _write, root  # noqa: F401  (a fixture)

VIEWS = {"views": {}}
PX = {t: Source("prices", t) for t in ("A", "B", "C")}
WIKI = {"A": Source(wikipedia.DATASET, "A_Inc."), "B": Source(wikipedia.DATASET, "B_Inc.")}
DAY = timedelta(days=1)
# The draw's measure of abnormal attention: the short mean of views over the long mean.
ATTENTION = "ratio(mean(views, short), mean(views, long))"


def _registry():
    """Three stocks: A and B name an article, and C names none."""
    datasets = {
        "prices": Dataset(
            "prices", "P", "d", "p", "u", "free", ("daily", "hourly"), "biased", "raw"
        ),  # fmt: skip
        wikipedia.DATASET: Dataset(
            wikipedia.DATASET, "W", "d", "p", "u", "free", ("daily",), "free", "derived"
        ),  # fmt: skip
    }
    articles = {"A": "A_Inc.", "B": "B_Inc.", "C": None}
    tickers = {
        t: Ticker(t, t, "equities", "NYSE", True, "USD", (PX[t],), wikipedia=a)
        for t, a in articles.items()
    }
    return Registry(datasets, tickers, {}, {})


def _closes(first, count):
    """Daily closes at the start of each UTC day from ``first``."""
    return [Bar((first + i * DAY).isoformat(), {"Close": 10.0 + i}) for i in range(count)]


def _views(first, values):
    """Each day's views from ``first``, as the fetcher gives them: a bar at the day's end."""
    return [Bar((first + (i + 1) * DAY).isoformat(), {wikipedia.VIEWS: v})
            for i, v in enumerate(values)]  # fmt: skip


START = datetime(2025, 1, 4, tzinfo=UTC)  # the first day of views
FIRST_CLOSE = datetime(2025, 1, 5, tzinfo=UTC)
NOW = datetime(2025, 1, 11, tzinfo=UTC)  # the start of the bar after the last close


def _data(releases=None):
    """A's closes from 5 to 11 January, and its views of 4 to 10 January, each the day's date."""
    series = {PX["A"]: _closes(FIRST_CLOSE, 7), WIKI["A"]: _views(START, list(range(4, 11)))}
    return strategies.Data(_registry(), series, releases)


# The expression and the grammar


def test_views_parses_bare_or_called_and_the_draw_s_expression_compiles():
    assert expr.parse("views") == VIEWS
    assert expr.parse("views()") == VIEWS
    assert expr.parse(ATTENTION) == {"ratio": {
        "a": {"mean": {"of": VIEWS, "window": "short"}},
        "b": {"mean": {"of": VIEWS, "window": "long"}},
    }}  # fmt: skip
    assert expr.parse("views > $calm") == {"gt": {"a": VIEWS, "b": {"value": {"name": "calm"}}}}
    with pytest.raises(spec.SpecError, match=r"^views: unbalanced parentheses$"):
        expr.parse("views(field)")
    # An operator with a required field still needs its call.
    with pytest.raises(spec.SpecError, match=r"^return: expected '\('$"):
        expr.parse("return")


def test_views_takes_no_field_and_the_schema_allows_it_with_none():
    spec.node(VIEWS, {}, "rule.score")
    spec.node({"views": None}, {}, "rule.score")
    with pytest.raises(spec.SpecError, match=r"^rule.score.views: unknown field field$"):
        spec.node({"views": {"field": "views"}}, {}, "rule.score")
    [entry] = [e for e in expr.schema()["$defs"]["node"]["oneOf"] if "views" in e["properties"]]
    assert entry["properties"]["views"]["anyOf"][1] == {"type": "null"}


def test_uses_finds_an_operator_anywhere_in_a_rule():
    rule = spec.check(expr.compile_rule({
        "score": ATTENTION, "when": "price > $calm", "sizing": {"weights": "equal", "side": "long"},
    }), {"short": 5, "long": 252, "calm": 1})  # fmt: skip
    assert spec.uses(rule, "views")
    assert spec.uses({"of": [{"price": {}}, {"lag": {"of": VIEWS}}]}, "views")
    assert not spec.uses({"score": {"price": {}}, "sizing": {"weights": "equal"}}, "views")
    assert not spec.uses(None, "views")


# Reading the views


def test_views_are_known_a_day_after_their_day_ends_when_no_release_is_known():
    ctx = Context(_data(), ("A",), {}, "A", NOW)
    # At the bar of day d, the views of day d - 2 are the last public ones. At the newest
    # bar, read at NOW, the views of 9 January are public, but not those of 10 January.
    assert [value(VIEWS, ctx, back) for back in range(6)] == [9.0, 8.0, 7.0, 6.0, 5.0, 4.0]
    with pytest.raises(Short):  # on 5 January, no day's views are public yet
        value(VIEWS, ctx, 6)
    # With no time of reading, every view that data holds is visible at the newest bar.
    assert value(VIEWS, Context(_data(), ("A",), {}, "A"), 0) == 10.0


def test_views_use_each_day_s_known_release_when_the_reader_has_one():
    # Each day's views were seen as the day ended: a day earlier than the fallback.
    data = _data(lambda src: {datetime.fromisoformat(b.time).timestamp():
                              datetime.fromisoformat(b.time).timestamp()
                              for b in _data().series[src]})  # fmt: skip
    ctx = Context(data, ("A",), {}, "A", NOW)
    assert [value(VIEWS, ctx, back) for back in range(3)] == [10.0, 9.0, 8.0]


def test_a_ticker_with_no_article_has_no_views_and_is_not_held():
    data = _data()
    assert data.article("A") == "A_Inc." and data.article("C") is None
    series = {**data.series, PX["C"]: _closes(FIRST_CLOSE, 7)}
    ctx = Context(strategies.Data(_registry(), series), ("A", "C"), {}, "C", NOW)
    with pytest.raises(Short):
        value(VIEWS, ctx, 0)
    rule = spec.check({"score": VIEWS, "sizing": {"weights": "equal", "side": "long"}}, {})
    assert interpret(rule, ("A", "C"), {})(strategies.Data(_registry(), series), NOW) == {
        "A": 1.0}  # fmt: skip


def test_the_draw_s_rule_ranks_stocks_on_abnormal_attention():
    parameters = {"short": 2, "long": 4, "top": 1}
    rule = spec.check(expr.compile_rule({
        "score": ATTENTION, "sizing": {"weights": "equal", "side": "long", "top": "top"},
    }), parameters)  # fmt: skip
    series = {
        **{PX[t]: _closes(FIRST_CLOSE, 7) for t in ("A", "B", "C")},
        # A's views jump in its last two public days. B's hold steady at a higher level.
        WIKI["A"]: _views(START, [10.0, 10.0, 10.0, 10.0, 30.0, 30.0, 999.0]),
        WIKI["B"]: _views(START, [50.0] * 7),
    }
    data = strategies.Data(_registry(), series)
    ctx = Context(data, ("A", "B", "C"), parameters, "A", NOW)
    # The 4 public days to 9 January are 10, 10, 30 and 30. The 999 of 10 January is not public.
    assert value(rule["score"], ctx, 0) == pytest.approx(30.0 / 20.0)
    assert interpret(rule, ("A", "B", "C"), parameters)(data, NOW) == {"A": 1.0}
    two = {**parameters, "top": 2}
    assert interpret(rule, ("A", "B", "C"), two)(data, NOW) == {"A": 0.5, "B": 0.5}


# The pull plan


def _strategy(rule, horizon="daily"):
    """A strategy on A, B and C with ``rule``."""
    return Strategy("v", "V", "d", horizon, "prelive", ("A", "B", "C"), (), {}, rule=rule)


def test_a_rule_that_reads_views_pulls_each_ticker_s_article():
    reg = _registry()
    reads_views = _strategy({"score": VIEWS, "sizing": {"weights": "equal", "side": "long"}})
    assert strategies.filed(reg, reads_views) == [WIKI["A"], WIKI["B"]]
    assert strategies.reads(reg, reads_views) == [PX["A"], PX["B"], PX["C"], WIKI["A"], WIKI["B"]]
    prices_only = replace(reads_views, rule={"score": {"price": {}}, "sizing": {}})
    assert strategies.filed(reg, prices_only) == []
    assert strategies.filed(reg, replace(reads_views, rule=None)) == []


def test_views_add_to_a_rule_s_other_own_series_and_keep_them():
    reg = _registry()
    index, edgar = Source("index-history", "A"), Source("sec-edgar", "1")
    xbrl, insiders = Source("sec-xbrl", "1"), Source("sec-insiders", "1")
    own = (PX["A"], index, insiders, edgar, xbrl)
    reg.tickers["A"] = replace(reg.tickers["A"], sources=own)
    rule = {"score": {"and": {"of": [VIEWS, {"member": {"index": "sp100"}},
                                     {"insider": {"field": "buys"}},
                                     {"earnings": {"field": "sue"}}]}}, "sizing": {}}  # fmt: skip
    assert strategies.filed(reg, _strategy(rule)) == [
        Source("index-history", "sp100.A"), insiders, WIKI["A"], WIKI["B"], edgar,
        Source("sec-xbrl", "1.eps_diluted_q"),
    ]  # fmt: skip


def test_a_series_value_is_read_at_a_bar_of_its_own_time():
    # With no release known, a series' value is public at its own time, with no delay.
    fred = Source("fred", "X")
    series = {PX["A"]: _closes(FIRST_CLOSE, 3),
              fred: [Bar((FIRST_CLOSE + i * DAY).isoformat(), {"value": float(i)})
                     for i in range(3)]}  # fmt: skip
    ctx = Context(strategies.Data(_registry(), series), ("A",), {}, "A", NOW)
    node = {"series": {"dataset": "fred", "symbol": "X"}}
    assert [value(node, ctx, back) for back in range(3)] == [2.0, 1.0, 0.0]
    # A series-only node below the bars reads the values public at the bar's time (asof).
    lagged = {"difference": {"a": {"price": {}}, "b": {"lag": {"of": node, "bars": "zero"}}}}
    ctx = Context(strategies.Data(_registry(), series), ("A",), {"zero": 0}, "A", NOW)
    assert value(lagged, ctx, 1) == 11.0 - 1.0


def test_views_are_daily_bars_for_an_hourly_strategy_too(tmp_path):
    reg = _registry()
    hourly = _strategy({"score": VIEWS, "sizing": {}}, "hourly")
    assert strategies.bars_of(WIKI["A"], "hourly") == "daily"
    assert strategies.bars_of(PX["A"], "hourly") == "hourly"
    assert strategies.bars_of(PX["A"], "weekly") == "daily"
    store = Store(tmp_path)
    store.record(WIKI["A"], _views(START, [7.0]), NOW)
    store.record(PX["A"], _closes(FIRST_CLOSE, 1), NOW)  # a daily close
    found = strategies.records(reg, store, [hourly])
    assert [r["values"] for r in found[WIKI["A"]]] == [{wikipedia.VIEWS: 7.0}]
    assert found[PX["A"]] == []  # the hourly strategy reads hourly prices, and none is stored
    # A daily strategy reads the same lines of views, and the daily close.
    daily = strategies.records(reg, store, [replace(hourly, horizon="daily")])
    assert daily[WIKI["A"]] == found[WIKI["A"]]
    assert [r["values"] for r in daily[PX["A"]]] == [{"Close": 10.0}]


# The live tick


WIKI_DATASET = ("name: Wikipedia page views\ndescription: D\nprovider: Wikimedia\n"
                "url: https://wikimedia.org\naccess: free\nsurvivorship: free\npublish: derived\n"
                "frequencies: [daily]\n")  # fmt: skip
STOCK = ("name: {t}\nmarket: equities\nvenue: NYSE\nregulated: true\ncurrency: USD\n"
         "sources:\n  - dataset: prices\n    symbol: {t}\nwikipedia: {t}_Inc.\n")  # fmt: skip


def _live(root, horizon="daily"):  # noqa: F811
    """A live strategy that holds the stock of AAA and BBB with the most views."""
    _write(root, "datasets", wikipedia.DATASET, WIKI_DATASET)
    for t in ("AAA", "BBB"):
        _write(root, "tickers", t, STOCK.format(t=t))
    _write(root, "strategies", "hold-a", f"name: H\ndescription: D\nstatus: live\n"
           f"horizon: {horizon}\ntickers: [AAA, BBB]\nparameters: {{one: 1}}\n"
           "rule:\n  score: views\n  sizing: {weights: equal, side: long, top: one}\n")  # fmt: skip
    _write(root, "strategies", "pair", "name: P\ndescription: D\nstatus: retired\n"
           "horizon: daily\ntickers: [AAA, BBB]\n")  # fmt: skip
    _write(root, "portfolios", "mix", "name: M\ndescription: D\nstatus: retired\n"
           "strategies:\n  - strategy: hold-a\n")  # fmt: skip
    return load(root)


def test_the_tick_pulls_each_held_ticker_s_article_daily(root):  # noqa: F811
    reg = _live(root, "hourly")
    article = Source(wikipedia.DATASET, "AAA_Inc.")
    assert strategies.filed(reg, reg.strategies["hold-a"]) == [
        article, Source(wikipedia.DATASET, "BBB_Inc.")]  # fmt: skip
    wanted = tick.needs(reg, [])
    assert wanted[article, "daily"] == "daily"
    assert (article, "hourly") not in wanted


def test_the_tick_acts_on_the_views_known_at_its_decision(root, tmp_path, monkeypatch):  # noqa: F811
    reg, store = _live(root), Store(tmp_path)
    prior = datetime(2026, 1, 4, 22, tzinfo=UTC)
    for t in ("AAA", "BBB"):
        store.record(Source("prices", t), [Bar("2026-01-04T00:00:00+00:00", {"Close": 9.0})],
                     prior)  # fmt: skip
    days = datetime(2026, 1, 1, tzinfo=UTC)
    # AAA's views of 4 January leap, but they are public only a day after it ends.
    views = {"AAA_Inc.": [10.0, 10.0, 10.0, 1000.0], "BBB_Inc.": [50.0] * 4}

    def fetch(symbol, horizon, last):
        return _views(days, views[symbol])

    fetchers = {**Fetchers(), wikipedia.DATASET: fetch}
    report = tick.run(reg, store, datetime(2026, 1, 5, 10, 7, tzinfo=UTC), fetchers)
    assert report.pulls[f"{wikipedia.DATASET}/AAA_Inc."] == "ok"
    assert report.actions["strategies/hold-a"] == "acted"
    # The decision is at the start of 5 January, when 3 January's views are the newest public.
    assert store.ledger("strategies", "hold-a")[0]["targets"] == {"BBB": 1.0}
    at = datetime(2026, 1, 5, tzinfo=UTC)
    data = tick_reads.data_at(reg, store, reg.strategies["hold-a"], at)
    assert data.now == at  # the live rule leaves out an ended ticker, as a backtest does (#1393)
    asked = []
    monkeypatch.setattr(tick_reads.vintages, "released",
                        lambda _r, _d, _t, estimated: asked.append(estimated) or {})  # fmt: skip
    data.releases(Source("fred", "X"))  # FRED's first releases are estimated (#1133)
    data.releases(Source("prices", "AAA"))
    assert asked == [True, False]
    monkeypatch.undo()
    ctx = Context(data, ("AAA", "BBB"), {}, "AAA", at)
    assert value(VIEWS, ctx, 0) == 10.0
    later = tick_reads.data_at(reg, store, reg.strategies["hold-a"], at + DAY)
    assert value(VIEWS, Context(later, ("AAA", "BBB"), {}, "AAA", at + DAY), 0) == 1000.0
