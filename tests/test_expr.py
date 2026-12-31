"""Closed rule expression compiler and JSON Schema (#643)."""

# Reads data: backtests/etf-momentum.json, registry/strategy.schema.json, units

import json

import jsonschema
import pytest
import yaml

from open_familyoffice import backtests, units
from open_familyoffice.fields import RegistryError
from open_familyoffice.rules import expr, spec

PARAMS = {
    "day": 20230103,
    "w": 20,
    "n": 1,
    "late": 150,
    "calm": 20,
    "ahead": 63,
    "step": 21,
    "win": 10,
    "days": 3,
    "cost": 0.08,
    "tg": 0.025,
    "bm_q": 0.8,
    "fifth": 0.2,
    "middle": 0.5,
    "many": 50,
    "few": 40,
}

# Every operator in spec.GRAMMAR tested in both expression form and canonical tree form.
OPERATOR_CASES = [
    ("exp(log_range)", {"exp": {"of": {"log_range": {}}}}),
    ("log_range", {"log_range": {}}),
    ("log_hold", {"log_hold": {}}),
    ("gap(days, n)", {"gap": {"hours": "days", "hold": "n"}}),
    ("overnight_news", {"overnight_news": {}}),
    (
        "panel_forecast(log_range, [overnight_news], day, n, step)",
        {
            "panel_forecast": {
                "y": {"log_range": {}},
                "x": [{"overnight_news": {}}],
                "from": "day",
                "least": "n",
                "step": "step",
            }
        },
    ),
    ("log(price)", {"log": {"of": {"price": {}}}}),
    (
        "comps(price, [price, lag(price, n)], n)",
        {
            "comps": {
                "of": {"price": {}},
                "by": [{"price": {}}, {"lag": {"of": {"price": {}}, "bars": "n"}}],
                "k": "n",
            }
        },
    ),
    (
        "comps(price, [price], n, member(sp100))",
        {
            "comps": {
                "of": {"price": {}},
                "by": [{"price": {}}],
                "k": "n",
                "among": {"member": {"index": "sp100"}},
            }
        },
    ),
    ("price", {"price": {}}),
    ("price()", {"price": {}}),
    ("price(weekdays)", {"price": {"days": "weekdays"}}),
    ("ticker(SLV)", {"ticker": {"id": "SLV"}}),
    ("series(fred.VIXCLS)", {"series": {"dataset": "fred", "symbol": "VIXCLS"}}),
    (
        "series(macro-calendar.fomc.ahead)",
        {"series": {"dataset": "macro-calendar", "symbol": "fomc.ahead"}},
    ),
    (
        "series(macro-calendar.fomc.ahead, value)",
        {"series": {"dataset": "macro-calendar", "symbol": "fomc.ahead", "field": "value"}},
    ),
    (
        "series(yahoo-finance.SPY, Close)",
        {"series": {"dataset": "yahoo-finance", "symbol": "SPY", "field": "Close"}},
    ),
    ("series(fred, VIXCLS)", {"series": {"dataset": "fred", "symbol": "VIXCLS"}}),
    (
        "series(fred, VIXCLS, value)",
        {"series": {"dataset": "fred", "symbol": "VIXCLS", "field": "value"}},
    ),
    ("clock(America/New_York)", {"clock": {"zone": "America/New_York"}}),
    ("month_end(weekdays)", {"month_end": {"days": "weekdays"}}),
    ("month_start(all)", {"month_start": {"days": "all"}}),
    (
        "month_end(weekdays) <= $days",
        {"le": {"a": {"month_end": {"days": "weekdays"}}, "b": {"value": {"name": "days"}}}},
    ),
    ("filed(revenue)", {"filed": {"field": "revenue"}}),
    ("insider(buys)", {"insider": {"field": "buys"}}),
    (
        "copied(skill, w, step, tg)",
        {"copied": {"pick": "skill", "least": "w", "hold": "step", "share": "tg"}},
    ),
    (
        "followed(hash, w, step, tg)",
        {"followed": {"pick": "hash", "least": "w", "hold": "step", "share": "tg"}},
    ),
    ("text(jaccard_full)", {"text": {"field": "jaccard_full"}}),
    ("emotion(fear)", {"emotion": {"name": "fear"}}),
    ("regime(markov)", {"regime": {"model": "markov"}}),
    ("calm(mixture)", {"calm": {"model": "mixture"}}),
    ("cup(plays)", {"cup": {"field": "plays"}}),
    ("views", {"views": {}}),
    ("traded", {"traded": {}}),
    ("mean(views(), w)", {"mean": {"of": {"views": {}}, "window": "w"}}),
    ("carry", {"carry": {}}),
    ("real_exchange_rate", {"real_exchange_rate": {}}),
    ("mean(carry(), w)", {"mean": {"of": {"carry": {}}, "window": "w"}}),
    ("earnings(sue)", {"earnings": {"field": "sue"}}),
    (
        "greenwald(epv, cost, n)",
        {"greenwald": {"field": "epv", "cost_of_capital": "cost", "years": "n"}},
    ),
    ("piotroski(score)", {"piotroski": {"field": "score"}}),
    (
        "piotroski(cheap, bm_q)",
        {"piotroski": {"field": "cheap", "bm_quantile": "bm_q"}},
    ),
    ("member(sp100)", {"member": {"index": "sp100"}}),
    ("since(distribution)", {"since": {"event": "distribution"}}),
    ("$calm", {"value": {"name": "calm"}}),
    ("value(calm)", {"value": {"name": "calm"}}),
    (
        "nav(gap)",
        {"nav": {"field": "gap"}},
    ),
    (
        "kin(price, [ticker(SPY)], many, few, n)",
        {
            "kin": {
                "of": {"price": {}},
                "to": [{"ticker": {"id": "SPY"}}],
                "samples": "many",
                "least": "few",
                "span": "n",
            }
        },
    ),
    (
        "within(price, price, n, fifth, middle, w)",
        {
            "within": {
                "of": {"price": {}},
                "by": {"price": {}},
                "least": "n",
                "open": "fifth",
                "close": "middle",
                "weeks": "w",
            }
        },
    ),
    (
        "offering(price, [ticker(SPY)], price, n, few, many, fifth, many, few, w, cost)",
        {
            "offering": {
                "of": {"price": {}},
                "to": [{"ticker": {"id": "SPY"}}],
                "where": {"price": {}},
                "wait": "n",
                "least": "few",
                "slots": "many",
                "share": "fifth",
                "samples": "many",
                "few": "few",
                "span": "w",
                "fee": "cost",
            }
        },
    ),
    (
        "listing(price, [ticker(IWM)], price, late, cost, many, fifth, many, few, w, cost)",
        {
            "listing": {
                "of": {"price": {}},
                "to": [{"ticker": {"id": "IWM"}}],
                "where": {"price": {}},
                "until": "late",
                "most": "cost",
                "slots": "many",
                "share": "fifth",
                "samples": "many",
                "few": "few",
                "span": "w",
                "fee": "cost",
            }
        },
    ),
    (
        "band(price, calm, n, w)",
        {"band": {"of": {"price": {}}, "open": "calm", "close": "n", "window": "w"}},
    ),
    ("period_first(price, n)", {"period_first": {"of": {"price": {}}, "months": "n"}}),
    ("period_min(price, n)", {"period_min": {"of": {"price": {}}, "months": "n"}}),
    ("lag(price, n)", {"lag": {"of": {"price": {}}, "bars": "n"}}),
    ("not price", {"not": {"of": {"price": {}}}}),
    ("not(price)", {"not": {"of": {"price": {}}}}),
    ("price and $calm", {"and": {"of": [{"price": {}}, {"value": {"name": "calm"}}]}}),
    (
        "and(price, $calm, member(sp100))",
        {
            "and": {
                "of": [{"price": {}}, {"value": {"name": "calm"}}, {"member": {"index": "sp100"}}]
            }
        },
    ),
    ("price or $calm", {"or": {"of": [{"price": {}}, {"value": {"name": "calm"}}]}}),
    ("or(price, $calm)", {"or": {"of": [{"price": {}}, {"value": {"name": "calm"}}]}}),
    ("rank(price)", {"rank": {"of": {"price": {}}}}),
    ("percentile(price)", {"percentile": {"of": {"price": {}}}}),
    ("return(price, w)", {"return": {"of": {"price": {}}, "window": "w"}}),
    ("mean(price, w)", {"mean": {"of": {"price": {}}, "window": "w"}}),
    ("median(price, w)", {"median": {"of": {"price": {}}, "window": "w"}}),
    ("min(price, w)", {"min": {"of": {"price": {}}, "window": "w"}}),
    ("max(price, w)", {"max": {"of": {"price": {}}, "window": "w"}}),
    ("sum(insider(buys), w)", {"sum": {"of": {"insider": {"field": "buys"}}, "window": "w"}}),
    ("zscore(price, w)", {"zscore": {"of": {"price": {}}, "window": "w"}}),
    ("volatility(price, w)", {"volatility": {"of": {"price": {}}, "window": "w"}}),
    ("skewness(price, w)", {"skewness": {"of": {"price": {}}, "window": "w"}}),
    ("downside(price, w)", {"downside": {"of": {"price": {}}, "window": "w"}}),
    ("efficiency(price, w)", {"efficiency": {"of": {"price": {}}, "window": "w"}}),
    ("ratio(price, $calm)", {"ratio": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    (
        "difference(insider(buys), insider(sells))",
        {"difference": {"a": {"insider": {"field": "buys"}}, "b": {"insider": {"field": "sells"}}}},
    ),
    ("gt(price, $calm)", {"gt": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    ("price > $calm", {"gt": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    ("lt(price, $calm)", {"lt": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    (
        "series(fred.VIXCLS) < $calm",
        {
            "lt": {
                "a": {"series": {"dataset": "fred", "symbol": "VIXCLS"}},
                "b": {"value": {"name": "calm"}},
            }
        },
    ),
    ("ge(price, $calm)", {"ge": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    ("price >= $calm", {"ge": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    ("le(price, $calm)", {"le": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    ("price <= $calm", {"le": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}}),
    (
        "crosses_above(price, $calm)",
        {"crosses_above": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}},
    ),
    (
        "crosses_below(price, $calm)",
        {"crosses_below": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}},
    ),
    (
        "before(macro-calendar, fomc.statement, w)",
        {"before": {"dataset": "macro-calendar", "symbol": "fomc.statement", "hours": "w"}},
    ),
    (
        "during(macro-calendar, release.50, w)",
        {"during": {"dataset": "macro-calendar", "symbol": "release.50", "hours": "w"}},
    ),
    (
        "after(macro-calendar, fomc.statement, w, statement)",
        {
            "after": {
                "dataset": "macro-calendar",
                "symbol": "fomc.statement",
                "hours": "w",
                "field": "statement",
            }
        },
    ),
    (
        "forecast(return(price, ahead), [series(fred.DGS1), series(fred.DGS2)], win, ahead, step)",
        {
            "forecast": {
                "y": {"return": {"of": {"price": {}}, "window": "ahead"}},
                "x": [
                    {"series": {"dataset": "fred", "symbol": "DGS1"}},
                    {"series": {"dataset": "fred", "symbol": "DGS2"}},
                ],
                "window": "win",
                "ahead": "ahead",
                "step": "step",
            }
        },
    ),
    (
        "narrative(value, tg, win)",
        {"narrative": {"field": "value", "terminal_growth": "tg", "forecast_years": "win"}},
    ),
    ("cot(legacy, comm_short)", {"cot": {"report": "legacy", "field": "comm_short"}}),
    ("volume(quote)", {"volume": {"units": "quote"}}),
]


@pytest.mark.parametrize(("text", "expected"), OPERATOR_CASES)
def test_every_operator_compiles_to_its_canonical_tree(text, expected):
    tree = expr.parse(text)
    assert tree == expected
    spec.node(tree, PARAMS, "test")


def test_every_grammar_operator_is_covered_by_expression_tests():
    covered = {next(iter(tree)) for _, tree in OPERATOR_CASES}
    assert covered == set(spec.GRAMMAR)


def test_precedence_parentheses_and_whitespace_compile_cleanly():
    text = "  (price > $calm or not series(fred.VIXCLS) < $calm) and member(sp100)  "
    expected = {
        "and": {
            "of": [
                {
                    "or": {
                        "of": [
                            {"gt": {"a": {"price": {}}, "b": {"value": {"name": "calm"}}}},
                            {
                                "not": {
                                    "of": {
                                        "lt": {
                                            "a": {
                                                "series": {"dataset": "fred", "symbol": "VIXCLS"}
                                            },
                                            "b": {"value": {"name": "calm"}},
                                        }
                                    }
                                }
                            },
                        ]
                    }
                },
                {"member": {"index": "sp100"}},
            ]
        }
    }
    assert expr.parse(text) == expected
    # Chained `and` / `or` flatten into one `of` list, and `not` binds tighter than `and`.
    assert expr.parse("not price and $calm and member(sp100)") == {
        "and": {
            "of": [
                {"not": {"of": {"price": {}}}},
                {"value": {"name": "calm"}},
                {"member": {"index": "sp100"}},
            ]
        }
    }
    assert expr.parse("price or $calm or member(sp100)") == {
        "or": {"of": [{"price": {}}, {"value": {"name": "calm"}}, {"member": {"index": "sp100"}}]}
    }


@pytest.mark.parametrize(
    ("bad", "match"),
    [
        ("", "unexpected end of expression"),
        ("   ", "unexpected end of expression"),
        ("foo(price)", "unknown operator 'foo'"),
        ("eval(price)", "unknown operator 'eval'"),
        ("123", "bare number '123' is not allowed"),
        ("price < 20", "bare number '20' is not allowed"),
        ("price < 20.5", "bare number '20.5' is not allowed"),
        ("return(price, 252)", "bare number '252' is not allowed"),
        ("(price < $calm", "unbalanced parentheses"),
        ("return(price, w", "unbalanced parentheses"),
        ("price < $calm)", r"unexpected trailing '\)'"),
        ("price $calm", "unexpected trailing 'calm'"),
        ("price < $calm < $n", "unexpected trailing '<'"),
        ("price @ $calm", "unexpected '@'"),
        ("$", r"unexpected '\$'"),
        ("$123", r"unexpected '\$'"),
        ("return", r"return: expected '\('"),
        ("and", r"and: expected '\('"),
        (")", r"unexpected '\)'"),
        ("return(price)", "return: missing argument window"),
        ("return(price w)", "return: expected ',' before window"),
        ("return(price, w, n)", "return: too many arguments"),
        ("return(price, $w)", "return.window: expected a param"),
        ("and(price, $calm", r"and: expected '\)'"),
        ("series(fred)", r"series: give dataset\.symbol"),
        ("series(.VIXCLS)", r"unexpected '\.'"),
        ("series(fred.)", "series: give both dataset and symbol"),
        ("series(fred, 123)", r"^series: bare number '123' is not allowed$"),
        ("series(a, b, c, d)", r"^series: too many arguments$"),
        ("series(fred.VIXCLS", r"series: expected '\)'"),
        ("forecast(price, price, win, ahead, step)", r"forecast\.x: expected '\['"),
        ("forecast(price, [price win, ahead, step)", r"forecast\.x: expected '\]'"),
        ("month_end()", "^month_end: missing argument days$"),
        ("month_end(3)", r"^month_end\.days: bare number '3' is not allowed$"),
        ("month_start(weekdays, all)", "^month_start: too many arguments$"),
    ],
)
def test_parser_refuses_bad_expressions(bad, match):
    with pytest.raises(spec.SpecError, match=match):
        expr.parse(bad)


def test_compile_rule_handles_trees_expressions_and_non_mappings():
    tree_rule = {
        "score": {"return": {"of": {"price": {}}, "window": "w"}},
        "when": {
            "lt": {
                "a": {"series": {"dataset": "fred", "symbol": "VIXCLS"}},
                "b": {"value": {"name": "calm"}},
            }
        },
        "sizing": {"weights": "equal", "side": "long"},
    }
    expr_rule = {
        "score": "return(price, w)",
        "when": "series(fred.VIXCLS) < $calm",
        "sizing": {"weights": "equal", "side": "long"},
    }
    compiled = expr.compile_rule(expr_rule)
    assert compiled == tree_rule
    assert expr.compile_rule(tree_rule) == tree_rule
    assert expr.compile_rule("not-a-mapping") == "not-a-mapping"
    assert spec.family(compiled) == spec.family(tree_rule)
    assert spec.trial(compiled, PARAMS) == spec.trial(tree_rule, PARAMS)


def test_etf_momentum_uses_expression_syntax_with_same_trial_and_backtest_hash():
    raw = yaml.safe_load((units.REGISTRY / "strategies" / "etf-momentum.yaml").read_text())
    assert raw["rule"]["score"] == "return(price, lookback)"
    reg = units.load()
    etf = reg.strategies["etf-momentum"]
    tree_rule = {
        "score": {"return": {"of": {"price": {}}, "window": "lookback"}},
        "sizing": {"weights": "equal", "side": "long", "top": "holdings"},
    }
    assert etf.rule == tree_rule
    assert spec.trial(etf.rule, etf.parameters) == spec.trial(tree_rule, etf.parameters)
    recorded = backtests.load(etf, registry=reg)
    assert recorded is not None and recorded.current


def test_loader_turns_expression_errors_into_registry_errors(tmp_path):
    from tests.test_units import _write

    _write(tmp_path, "datasets", "p", "name: P\ndescription: D\nprovider: P\nurl: https://p.org\n"
           "access: free\nsurvivorship: free\npublish: raw\nfrequencies: [daily]\n")  # fmt: skip
    _write(tmp_path, "tickers", "A", "name: A\nmarket: equities\nvenue: NYSE\nregulated: true\n"
           "currency: USD\nsources:\n  - dataset: p\n    symbol: A\n")  # fmt: skip
    _write(tmp_path, "strategies", "bad", "name: B\ndescription: D\nhorizon: daily\n"
           "status: prelive\ntickers: [A]\nrule:\n  score: price < 5\n"
           "  sizing: {weights: equal, side: long}\n")  # fmt: skip
    with pytest.raises(RegistryError, match="bare number '5' is not allowed"):
        units.load(tmp_path)


def test_strategy_json_schema_agrees_with_grammar_and_validates_all_strategies():
    disk = json.loads((units.REGISTRY / "strategy.schema.json").read_text(encoding="utf-8"))
    built = expr.schema()
    assert disk == built
    jsonschema.Draft202012Validator.check_schema(built)
    validator = jsonschema.Draft202012Validator(built)

    # Every operator in spec.GRAMMAR appears in $defs.node.oneOf, and no extra ones do.
    schema_ops = [next(iter(entry["properties"])) for entry in built["$defs"]["node"]["oneOf"]]
    assert schema_ops == list(spec.GRAMMAR)

    # Every registered strategy YAML validates against the schema (both tree and expression forms).
    # A YAML date is a string in JSON, as an editor's schema check reads it (#1342).
    for path in sorted((units.REGISTRY / "strategies").glob("*.yaml")):
        raw = json.loads(json.dumps(yaml.safe_load(path.read_text(encoding="utf-8")), default=str))
        validator.validate(raw)

    # Also validate compiled tree form of every strategy and reject bad operator/sizing.
    reg = units.load()
    for path in sorted((units.REGISTRY / "strategies").glob("*.yaml")):
        raw = json.loads(json.dumps(yaml.safe_load(path.read_text(encoding="utf-8")), default=str))
        if reg.strategies[path.stem].rule is not None:
            raw["rule"] = reg.strategies[path.stem].rule
            validator.validate(raw)

    bad = yaml.safe_load((units.REGISTRY / "strategies" / "etf-momentum.yaml").read_text())
    bad["rule"]["score"] = {"unknown_op": {}}
    with pytest.raises(jsonschema.ValidationError):
        validator.validate(bad)


def test_strategy_json_schema_checks_the_source_block():
    checker = jsonschema.FormatChecker()
    validator = jsonschema.Draft202012Validator(expr.schema(), format_checker=checker)
    base = {"name": "N", "description": "D", "horizon": "daily", "status": "prelive",
            "tickers": ["SPY"]}  # fmt: skip
    validator.validate(base | {"source": {"cite": "A (2015)", "published": 2015}})
    validator.validate(base | {"source": {"cite": "A (2015)", "sample_end": "2011-03-31"}})
    for bad in ({"cite": "A (2015)"}, {"published": 2015}, {"cite": "A", "published": "soon"},
                {"cite": "A", "published": 2015, "doi": "x"}):  # fmt: skip
        with pytest.raises(jsonschema.ValidationError):
            validator.validate(base | {"source": bad})


def test_strategy_json_schema_accepts_and_checks_wanted_entries():
    validator = jsonschema.Draft202012Validator(expr.schema())
    base = yaml.safe_load((units.REGISTRY / "strategies" / "etf-momentum.yaml").read_text())
    minimal = {
        "dataset": "polygon-us-etf-intraday",
        "provider": "Polygon.io",
        "access": "paid",
        "adds": "15+ years of intraday ETF bars",
        "expected": "Higher statistical power across regimes",
    }
    validator.validate({**base, "wanted": [minimal]})
    validator.validate({**base, "wanted": [{**minimal, "cost": "$29/month", "impact": "high"}]})

    for bad_entry in (
        {**minimal, "access": "secret"},
        {**minimal, "impact": "critical"},
        {**minimal, "extra": "nope"},
        {k: v for k, v in minimal.items() if k != "expected"},
    ):
        with pytest.raises(jsonschema.ValidationError):
            validator.validate({**base, "wanted": [bad_entry]})
