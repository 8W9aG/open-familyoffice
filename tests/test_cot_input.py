"""The ``cot(report, field)`` rule input: each ticker's own point-in-time CFTC COT report."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies
from open_familyoffice.data.macro import cot
from open_familyoffice.evaluation.harness import Settings, evaluate, strategy_policy
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, clock_of, interpret, value
from open_familyoffice.store.store import KNOWN
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker
from tests.test_harness import FREE

DAY = timedelta(days=1)
T0 = datetime(2024, 1, 1, tzinfo=UTC)
AT = datetime(2025, 6, 1, tzinfo=UTC)
PX = {t: Source("prices", t) for t in ("ZS", "GC", "ES", "SPY")}
COT_ZS = Source(cot.DATASET, "legacy.ZS")
COT_GC = Source(cot.DATASET, "legacy.GC")
COT_DISAGG_ZS = Source(cot.DATASET, "disagg.ZS")
COT_TFF_ES = Source(cot.DATASET, "tff.ES")


def _registry() -> Registry:
    """Two commodity futures, one financial future, and one stock outside ``cot.MARKETS``."""
    datasets = {
        d: Dataset(d, d, "D", "p", "https://example.org/", "free", ("daily",), "free", "raw")
        for d in ("prices", cot.DATASET)
    }
    tickers = {
        "ZS": Ticker("ZS", "Soybeans", "futures", "CBOT", True, "USD", (PX["ZS"],)),
        "GC": Ticker("GC", "Gold", "futures", "COMEX", True, "USD", (PX["GC"],)),
        "ES": Ticker("ES", "S&P 500", "futures", "CME", True, "USD", (PX["ES"],)),
        "SPY": Ticker("SPY", "SPY", "equities", "NYSE", True, "USD", (PX["SPY"],)),
    }
    return Registry(datasets, tickers, {}, {})


def _strategy(rule, tickers=("ZS", "GC", "SPY"), params=None) -> Strategy:
    """A daily strategy on ``tickers`` with ``rule``."""
    return Strategy("c", "C", "d", "daily", "prelive", tickers, (), params or {}, rule=rule)


def _closes(n: int = 12, tickers=("ZS", "GC", "SPY")) -> dict[Source, list[dict]]:
    """Daily closes from T0 for ``tickers``, each visible an hour after its timestamp."""
    return {
        PX[t]: [
            {
                "time": (T0 + i * DAY).isoformat(),
                "seen_at": (T0 + i * DAY + timedelta(hours=1)).isoformat(),
                "values": {"Close": 100.0 + i * (1.0 if t == "ZS" else 0.5)},
            }
            for i in range(n)
        ]
        for t in tickers
    }


def _cot_bar(day: int, short: float, long: float, oi: float, known_day: int | None = None) -> dict:
    """One legacy COT bar released at ``T0 + day`` (and visible at ``known_day`` or ``day``)."""
    at = T0 + day * DAY
    seen = T0 + (day if known_day is None else known_day) * DAY
    return {
        "time": at.isoformat(),
        "seen_at": AT.isoformat(),
        "values": {
            "comm_short": short,
            "comm_long": long,
            "comm_net": long - short,
            "open_interest": oi,
            KNOWN: seen.timestamp(),
        },
    }


# Grammar, validation, and JSON Schema


def test_cot_parses_validates_and_matches_schema():
    node = expr.parse("cot(legacy, comm_short)")
    assert node == {"cot": {"report": "legacy", "field": "comm_short"}}
    spec.node(node, {}, "rule.score")
    spec.node(expr.parse("cot(disagg, prod_net)"), {}, "rule.score")
    spec.node(expr.parse("cot(tff, lev_net)"), {}, "rule.score")

    with pytest.raises(
        spec.SpecError, match=r"^rule\.score\.cot\.report: one of legacy, disagg, tff$"
    ):
        spec.node({"cot": {"report": "bad", "field": "open_interest"}}, {}, "rule.score")
    legacy_fields = ", ".join(cot.fields_of("legacy"))
    with pytest.raises(spec.SpecError, match=rf"^rule\.score\.cot\.field: one of {legacy_fields}$"):
        spec.node({"cot": {"report": "legacy", "field": "prod_net"}}, {}, "rule.score")
    with pytest.raises(spec.SpecError, match=r"^rule\.score\.cot\.field: one of "):
        spec.node({"cot": {"report": "tff", "field": "comm_net"}}, {}, "rule.score")
    with pytest.raises(spec.SpecError, match=r"^cot: expected '\('$"):
        expr.parse("cot")

    [entry] = [e for e in expr.schema()["$defs"]["node"]["oneOf"] if "cot" in e["properties"]]
    props = entry["properties"]["cot"]["properties"]
    assert props["report"] == {"type": "string", "enum": ["legacy", "disagg", "tff"]}
    assert props["field"] == {"type": "string", "enum": cot.all_fields()}
    assert entry["properties"]["cot"]["required"] == ["report", "field"]


def test_cot_helpers_list_fields_reports_and_sources():
    assert cot.fields_of("legacy") == (
        "open_interest",
        "noncomm_long",
        "noncomm_short",
        "noncomm_spread",
        "comm_long",
        "comm_short",
        "nonrept_long",
        "nonrept_short",
        "noncomm_net",
        "comm_net",
    )
    assert set(cot.all_fields()) == {f for r in cot.REPORTS for f in cot.fields_of(r)}
    assert cot.all_fields() == sorted(cot.all_fields())
    assert cot.field_error("legacy", "comm_net", "w") is None
    assert cot.field_error("nope", "comm_net", "w") == "w.cot.report: one of legacy, disagg, tff"

    rule = {
        "score": {
            "difference": {
                "a": expr.parse("cot(legacy, comm_short)"),
                "b": {"value": {"name": "z"}},
            }
        },
        "when": {"and": {"of": [expr.parse("cot(disagg, prod_net)"), {"price": {}}]}},
    }
    assert cot.reports_in(rule) == {"legacy", "disagg"}
    assert cot.reports_in({"cot": "not-a-mapping"}) == set()
    assert cot.reports_in("scalar") == set()

    found = cot.sources(["ZS", "ES", "SPY"], ["legacy", "disagg", "tff"])
    assert found == [COT_ZS, COT_DISAGG_ZS, Source(cot.DATASET, "legacy.ES"), COT_TFF_ES]


def test_filed_and_bars_of_cover_cot_sources():
    reg = _registry()
    rule = expr.compile_rule(
        {
            "score": "cot(legacy, comm_short)",
            "when": "cot(disagg, prod_net) > $zero",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    s = _strategy(rule, tickers=("ZS", "ES", "SPY"), params={"zero": 0})
    # Sorted reports: disagg before legacy, per ticker, skipping unsupported pairs and SPY.
    assert strategies.filed(reg, s) == [COT_DISAGG_ZS, COT_ZS, Source(cot.DATASET, "legacy.ES")]
    plain_rule = expr.compile_rule(
        {"score": "price", "sizing": {"weights": "equal", "side": "long"}}
    )
    assert strategies.filed(reg, _strategy(plain_rule)) == []
    assert strategies.bars_of(COT_ZS, "hourly") == "daily"

    # Combining views + carry + cot keeps earlier series (kills ``=`` vs ``+=`` mutants),
    # and sec-text alone (no sec-xbrl) still resolves through its own TEXT source.
    from open_familyoffice.costs.pairs import Rates

    r_base, r_quote = Source("fred", "B"), Source("fred", "Q")
    t_text = Source("sec-text", "0001")
    extra_reg = Registry(
        {
            **reg.datasets,
            "fred": reg.datasets["prices"],
            "sec-text": reg.datasets["prices"],
        },
        {
            **reg.tickers,
            "ZS": Ticker(
                "ZS",
                "Soybeans",
                "futures",
                "CBOT",
                True,
                "USD",
                (PX["ZS"], t_text),
                wikipedia="Soybean",
                rates=Rates("RB", "RQ"),
            ),
            "RB": Ticker("RB", "RB", "bonds", "FRED", False, "USD", (r_base,), tradable=False),
            "RQ": Ticker("RQ", "RQ", "bonds", "FRED", False, "USD", (r_quote,), tradable=False),
        },
        {},
        {},
    )
    combo = expr.compile_rule(
        {
            "score": "difference(views, carry)",
            "when": "text(jaccard_full) > $zero and cot(legacy, comm_net) > $zero",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    assert strategies.filed(extra_reg, _strategy(combo, tickers=("ZS",), params={"zero": 0})) == [
        t_text,
        Source("wikipedia-pageviews", "Soybean"),
        r_base,
        r_quote,
        COT_ZS,
    ]
    with pytest.raises(spec.SpecError, match=r"^rule\.score\.greenwald"):
        spec.node(
            {"greenwald": {"field": "epv", "cost_of_capital": "k", "years": "y"}},
            {"k": 0.0, "y": 5},
            "rule.score",
        )
    with pytest.raises(spec.SpecError, match=r"^rule\.score\.narrative"):
        spec.node(
            {"narrative": {"field": "value", "terminal_growth": "g", "forecast_years": "y"}},
            {"g": 0.02, "y": 0},
            "rule.score",
        )
    with pytest.raises(spec.SpecError, match=r"^rule\.score\.piotroski"):
        spec.node(
            {"piotroski": {"field": "score", "bm_quantile": "q"}},
            {"q": 0.0},
            "rule.score",
        )


# Clocks, point-in-time reads, and cross-sectional sizing


def test_cot_uses_series_clock_and_aligns_point_in_time():
    node = expr.parse("cot(legacy, comm_net)")
    assert clock_of(node, {}) == "series"
    assert clock_of(expr.parse("mean(cot(legacy, comm_net), w)"), {}) == "series"
    assert clock_of(expr.parse("ratio(price, cot(legacy, open_interest))"), {}) == "bars"

    records = {
        **_closes(10, tickers=("ZS", "SPY")),
        COT_ZS: [
            _cot_bar(0, short=60.0, long=20.0, oi=100.0),  # net -40, oi 100
            _cot_bar(3, short=80.0, long=20.0, oi=200.0),  # net -60, oi 200
            _cot_bar(6, short=50.0, long=30.0, oi=400.0),  # net -20, oi 400
            _cot_bar(15, short=10.0, long=90.0, oi=500.0),  # future: after NOW
        ],
    }
    now = T0 + 10 * DAY
    rule = expr.compile_rule(
        {
            "score": "mean(cot(legacy, comm_net), w)",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    s = _strategy(rule, tickers=("ZS", "SPY"), params={"w": 2, "one": 1})
    seen: dict[str, object] = {}

    def probe(data, at):
        ctx_zs = Context(data, ("ZS", "SPY"), {"w": 2, "one": 1}, "ZS", at)
        # Pure-COT mean over 2 weekly reports sees the last 2 visible reports: (-60 + -20) / 2.
        seen["mean_2"] = value(expr.parse("mean(cot(legacy, comm_net), w)"), ctx_zs)
        seen["lag_1"] = value(expr.parse("lag(cot(legacy, comm_net), one)"), ctx_zs)
        # Mixed bar+COT ratio aligns to the report visible at each daily bar.
        # Bar 9 (day 9): close 109, oi 400. Bar 4 (day 4, back=5): close 104, oi 200.
        # Bar 1 (day 1, back=8): close 101, oi 100.
        mixed = expr.parse("ratio(price, cot(legacy, open_interest))")
        seen["mixed_0"] = value(mixed, ctx_zs, 0)
        seen["mixed_5"] = value(mixed, ctx_zs, 5)
        seen["mixed_8"] = value(mixed, ctx_zs, 8)
        # Series-only subtree inside a bar-clocked parent switches to OWN with asof at back.
        # Back 0 (day 10): lag 1 is day 3 (oi=200). Back 5 (day 4): lag 1 is day 0 (oi=100).
        nested = expr.parse("ratio(price, lag(cot(legacy, open_interest), one))")
        seen["nested_0"] = value(nested, ctx_zs, 0)
        seen["nested_5"] = value(nested, ctx_zs, 5)
        # At back=8 (day 1): only 1 report is visible, so lag 1 raises Short.
        try:
            value(nested, ctx_zs, 8)
            seen["nested_short"] = False
        except Short:
            seen["nested_short"] = True
        # Ticker with no COT report raises Short.
        ctx_spy = Context(data, ("ZS", "SPY"), {"w": 2}, "SPY", at)
        try:
            value(node, ctx_spy)
            seen["spy_short"] = False
        except Short:
            seen["spy_short"] = True
        return {}

    strategy_policy(_registry(), s, records, probe)(now, {})
    assert seen["mean_2"] == pytest.approx(-40.0)
    assert seen["lag_1"] == pytest.approx(-60.0)
    assert seen["mixed_0"] == pytest.approx(109.0 / 400.0)
    assert seen["mixed_5"] == pytest.approx(104.0 / 200.0)
    assert seen["mixed_8"] == pytest.approx(101.0 / 100.0)
    assert seen["nested_0"] == pytest.approx(109.0 / 200.0)
    assert seen["nested_5"] == pytest.approx(104.0 / 100.0)
    assert seen["nested_short"] is True
    assert seen["spy_short"] is True


def test_cross_sectional_cot_strategy_ranks_futures_and_skips_uncovered_ticker():
    score = (
        "mean(ratio(difference(cot(legacy, comm_short), cot(legacy, comm_long)),"
        " cot(legacy, open_interest)), w)"
    )
    rule = expr.compile_rule(
        {
            "score": score,
            "sizing": {"weights": "equal", "side": "long_short", "top": "legs"},
        }
    )
    s = _strategy(rule, tickers=("ZS", "GC", "SPY"), params={"w": 2, "legs": 1})
    records = {
        **_closes(12, tickers=("ZS", "GC", "SPY")),
        COT_ZS: [
            _cot_bar(0, short=80.0, long=20.0, oi=100.0),  # HP = +0.60
            _cot_bar(3, short=70.0, long=30.0, oi=100.0),  # HP = +0.40 -> mean +0.50
        ],
        COT_GC: [
            _cot_bar(0, short=30.0, long=70.0, oi=100.0),  # HP = -0.40
            _cot_bar(3, short=40.0, long=60.0, oi=100.0),  # HP = -0.20 -> mean -0.30
        ],
    }
    targets = interpret(s.rule, s.tickers, s.parameters)
    policy = strategy_policy(_registry(), s, records, targets)
    # Before 2 reports are visible (day 2), no ticker has 2 reports -> empty book.
    assert policy(T0 + 2 * DAY, {}) == {}
    # After 2 reports (day 5): ZS (+0.50) long +0.5, GC (-0.30) short -0.5, SPY skipped.
    assert policy(T0 + 5 * DAY, {}) == {"ZS": pytest.approx(0.5), "GC": pytest.approx(-0.5)}

    ev = evaluate(_registry(), records, s, targets, AT, Settings(venue=FREE))
    assert ev.series
