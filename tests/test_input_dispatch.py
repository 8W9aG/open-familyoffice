"""``interpreter_context.Context.input`` gives each input to its reader (#3385).

Each reader has its own tests. These check only that ``input`` passes the reading and the
node's fields to the right reader. They also check that it returns the values and their count.
"""

from datetime import UTC, datetime

import pytest

from open_familyoffice import regimes, strategies
from open_familyoffice.costs import fxcarry
from open_familyoffice.data.macro.cot import DATASET as COT
from open_familyoffice.grammar import copy_reads, filer_reads, fund_reads, traded
from open_familyoffice.overnight import reads as nights
from open_familyoffice.rules import dcf, dcf_reads, greenwald, piotroski, piotroski_reads
from open_familyoffice.rules.interpreter_context import Context
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies import own
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

NOW = datetime(2025, 1, 3, tzinfo=UTC)
PX = Source("prices", "A")


def _registry():
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", "sec-xbrl", COT)}  # fmt: skip
    sources = (PX, Source("sec-xbrl", "100"))
    return Registry(datasets, {"A": Ticker("A", "A", "equities", "NYSE", True, "USD", sources)},
                    {}, {})  # fmt: skip


def _ctx(series=None):
    data = strategies.Data(_registry(), series or {PX: []})
    return Context(data, ("A",), {}, "A", NOW)


@pytest.mark.parametrize(("op", "module", "name", "args"), [
    ("greenwald", greenwald, "read", {"field": "floor"}),
    ("narrative", dcf_reads, "read", {"field": "value"}),
    ("copied", copy_reads, "on_bars", {"pick": "skill"}),
    ("followed", filer_reads, "on_bars", {"pick": "hash"}),
    ("piotroski", piotroski_reads, "read", {"field": "score"}),
])  # fmt: skip
def test_each_reader_gets_the_reading_and_the_node_s_fields(monkeypatch, op, module, name, args):
    seen = []
    monkeypatch.setattr(module, name, lambda ctx, a: seen.append((ctx, a)) or [1.0, 2.0])
    ctx = _ctx()
    assert ctx.input(op, args) == ([1.0, 2.0], 2)
    assert seen == [(ctx, args)]


@pytest.mark.parametrize(("op", "owner", "name"), [
    ("views", Context, "views"), ("carry", fxcarry, "on_bars"), ("traded", traded, "on_bars"),
])  # fmt: skip
def test_an_input_with_no_fields_gets_only_the_reading(monkeypatch, op, owner, name):
    seen = []
    monkeypatch.setattr(owner, name, lambda ctx: seen.append(ctx) or [1.0, 2.0])
    ctx = _ctx()
    assert ctx.input(op, {}) == ([1.0, 2.0], 2)
    assert len(seen) == 1
    assert seen[0] is ctx


@pytest.mark.parametrize("op", ["regime", "calm"])
def test_the_market_s_condition_is_read_with_its_model(monkeypatch, op):
    seen = []
    monkeypatch.setattr(regimes.reads, "on_bars",
                        lambda ctx, o, model: seen.append((ctx, o, model)) or [0.5])  # fmt: skip
    ctx = _ctx()
    assert ctx.input(op, {"model": "m"}) == ([0.5], 1)
    assert seen == [(ctx, op, "m")]


def test_a_fund_s_net_asset_value_is_read_with_its_field(monkeypatch):
    seen = []
    monkeypatch.setattr(fund_reads, "on_bars",
                        lambda ctx, field: seen.append((ctx, field)) or [0.1])  # fmt: skip
    ctx = _ctx()
    assert ctx.input("nav", {"field": "gap"}) == ([0.1], 1)
    assert seen == [(ctx, "gap")]


def test_an_overnight_input_gets_its_name_and_fields(monkeypatch):
    seen = []
    monkeypatch.setattr(nights, "read", lambda ctx, op, a: seen.append((ctx, op, a)) or [1.0])
    ctx = _ctx()
    assert ctx.input("gap", {"hours": "h"}) == ([1.0], 1)
    assert seen == [(ctx, "gap", {"hours": "h"})]


def test_cot_reads_the_ticker_s_own_report_as_a_series():
    bars = [Bar("2025-01-01T00:00:00+00:00", {"net": 3.0}),
            Bar("2025-01-02T00:00:00+00:00", {"net": 4.0})]  # fmt: skip
    ctx = _ctx({PX: [], Source(COT, "legacy.A"): bars})
    assert ctx.input("cot", {"report": "legacy", "field": "net"}) == ([3.0, 4.0], 2)


def _filed(score):
    rule = {"score": score, "sizing": {"weights": "equal", "side": "long"}}
    unit = Strategy("s", "s", "d", "weekly", "prelive", ("A",), (), {"k": 0.1, "y": 5}, rule=rule)
    return set(own.filed(_registry(), unit))


@pytest.mark.parametrize(("score", "module"), [
    ({"greenwald": {"field": "floor", "cost_of_capital": "k", "years": "y"}}, greenwald),
    ({"piotroski": {"field": "score"}}, piotroski),
])  # fmt: skip
def test_a_rule_reads_the_xbrl_fields_of_its_model(score, module):
    assert {Source("sec-xbrl", f"100.{f}") for f in module.XBRL_FIELDS} <= _filed(score)


@pytest.mark.parametrize(("op", "model"), [("greenwald", greenwald), ("piotroski", piotroski)])
def test_a_rule_with_two_models_reads_the_fields_of_both(op, model):
    other = {"greenwald": {"field": "floor", "cost_of_capital": "k", "years": "y"},
             "piotroski": {"field": "score"}}[op]  # fmt: skip
    story = {"field": "value", "terminal_growth": "k", "forecast_years": "y"}
    found = {s.symbol for s in _filed({"difference": {"a": {op: other},
                                                     "b": {"narrative": story}}})
             if s.dataset == "sec-xbrl"}  # fmt: skip
    assert found == {f"100.{f}" for f in {*model.XBRL_FIELDS, *dcf.XBRL_FIELDS}}


def test_a_rule_with_filed_and_text_reads_both():
    found = _filed({"difference": {"a": {"filed": {"field": "revenue"}},
                                   "b": {"text": {"field": "jaccard_full"}}}})  # fmt: skip
    assert {Source("sec-xbrl", "100.revenue"), Source("sec-text", "100")} <= found
