"""Tests for the census of strategy families (scripts/strategy_families.py, #2760)."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "strategy_families.py"


def _module():
    spec = importlib.util.spec_from_file_location("strategy_families", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sf = _module()


def _rule(score, sizing=None, when=None, scale=None):
    rule = {"score": score, "sizing": sizing or {"weights": "equal", "side": "long"}}
    if when is not None:
        rule["when"] = when
    if scale is not None:
        rule["scale"] = scale
    return rule


PRICE = {"price": {}}
SPREAD = {"ratio": {"a": PRICE, "b": {"ticker": {"id": "SLV"}}}}


def test_every_present_block_exists():
    sf.check_present(sf.FAMILIES)


def test_check_present_refuses_an_unknown_block():
    bad = [{"family": "x", "present": [("operator", "kalman")]}]
    with pytest.raises(ValueError, match="no operator 'kalman'"):
        sf.check_present(bad)


def test_operators_reads_children_and_lists():
    node = {"and": {"of": [{"gt": {"a": PRICE, "b": {"value": {"name": "z"}}}}, SPREAD]}}
    assert sf.operators(node, set()) == {"and", "gt", "price", "value", "ratio", "ticker"}
    assert sf.operators(None, set()) == set()


def test_families_of_code_and_basic_rules():
    assert sf.families(None, 1) == set()
    assert sf.families(_rule({"return": {"of": PRICE, "window": "n"}}), 1) == set()


def test_families_finds_a_spread_or_a_band():
    assert sf.families(_rule(SPREAD), 2) == {"stat_arb"}
    band = {"band": {"of": PRICE, "open": "o", "close": "c", "window": "w"}}
    assert sf.families(_rule(band), 1) == {"stat_arb"}
    # A ratio of the ticker to a series is no spread between two tickers.
    lone = {"ratio": {"a": PRICE, "b": {"series": {"dataset": "fred", "symbol": "X"}}}}
    assert sf.families(_rule(lone), 1) == set()


def test_families_finds_a_cross_section():
    assert sf.families(_rule({"rank": {"of": PRICE}}), 2) == {"factor"}
    top = {"weights": "equal", "side": "long", "top": "k"}
    assert sf.families(_rule(PRICE, top), sf.MANY) == {"factor"}
    assert sf.families(_rule(PRICE, top), sf.MANY - 1) == set()


def test_families_finds_volatility_in_inputs_and_sizing():
    assert sf.families(_rule({"log_range": {}}), 1) == {"volatility"}
    target = {"weights": "equal", "side": "long", "target_variance": "v", "window": "w"}
    assert sf.families(_rule(PRICE, target), 1) == {"volatility"}
    inverse = {"weights": "inverse_volatility", "side": "long", "window": "w"}
    assert sf.families(_rule(PRICE, inverse), 1) == {"volatility"}


def test_families_finds_forecasts_regimes_and_control():
    forecast = {"forecast": {"y": PRICE, "x": [PRICE], "window": "w", "ahead": "a", "step": "s"}}
    assert sf.families(_rule(forecast), 1) == {"ml"}
    assert sf.families(_rule(PRICE, scale={"calm": {"model": "markov"}}), 1) == {"regime"}
    assert sf.families(_rule(PRICE, when={"regime": {"model": "markov"}}), 1) == {"regime"}
    kelly = {"weights": "equal", "side": "long", "kelly": "k", "window": "w"}
    assert sf.families(_rule(PRICE, kelly), 1) == {"control"}
    assert sf.families(_rule(PRICE, {"weights": "forecast", "side": "long"}), 1) == {"control"}


def _strategy(id_, rule=None, parameters=None, tickers=("A",)):
    return SimpleNamespace(id=id_, rule=rule, parameters=parameters or {}, tickers=tickers,
                           passive=None)  # fmt: skip


def _backtest(verdict, dsr=0.5, trials=1, before=None, after=None, periods=100):
    out = {
        "verdict": verdict,
        "periods": periods,
        "metrics": {"dsr": dsr},
        "checks": [
            {
                "name": "deflated Sharpe ratio",
                "passed": True,
                "reason": f"DSR {dsr} against the level 0.95, over {trials} trial(s)",
            }
        ],
    }
    if before is not None:
        out["out of sample"] = {
            "before": {"periods": 50, "sharpe": before},
            "after": {"periods": 50, "sharpe": after},
        }
    return out


def test_record_reads_a_backtest(tmp_path):
    path = tmp_path / "a.json"
    assert sf.record(_strategy("a"), path) is None
    path.write_text(json.dumps(_backtest("candidate", 0.7, 3, 0.5, 0.2)))
    row = sf.record(_strategy("a", _rule(SPREAD), {"n": 1, "m": 2}), path)
    assert row == {
        "id": "a",
        "code": False,
        "families": ["stat_arb"],
        "parameters": 2,
        "verdict": "candidate",
        "dsr": 0.7,
        "trials": 3,
        "periods": 100,
        "sharpe_before": 0.5,
        "sharpe_after": 0.2,
        "periods_before": 50,
        "periods_after": 50,
    }


def test_record_without_a_split_or_a_dsr_check(tmp_path):
    path = tmp_path / "a.json"
    data = _backtest("rejected")
    data["checks"] = []
    path.write_text(json.dumps(data))
    row = sf.record(_strategy("a"), path)
    assert row["trials"] is None
    assert row["sharpe_before"] is None and row["periods_before"] == 0


def test_verdicts_counts_every_verdict():
    rows = [{"verdict": "rejected"}, {"verdict": "rejected"}, {"verdict": "paper trade"}]
    assert sf.verdicts(rows) == {"rejected": 2, "candidate": 0, "paper trade": 1}


def _row(
    families=(),
    code=False,
    parameters=1,
    verdict="rejected",
    dsr=0.5,
    trials=1,
    before=None,
    after=None,
    periods=60,
):
    return {
        "families": list(families),
        "code": code,
        "parameters": parameters,
        "verdict": verdict,
        "dsr": dsr,
        "trials": trials,
        "periods": periods,
        "sharpe_before": before,
        "sharpe_after": after,
        "periods_before": periods if before is not None else 0,
        "periods_after": periods if after is not None else 0,
    }


def test_census_has_a_line_for_each_family_and_group():
    rows = [_row(["stat_arb"], verdict="paper trade"), _row(), _row(code=True, parameters=5)]
    lines = {line["family"]: line for line in sf.census(rows)}
    assert "portfolio" not in lines
    assert lines["stat_arb"]["units"] == 1 and lines["stat_arb"]["paper trade"] == 1
    assert lines["basic"]["units"] == 1
    assert lines["code"]["median_parameters"] == 5
    assert lines["all"]["units"] == 3


def test_portfolios_counts_by_weighting(tmp_path):
    for name, verdict in (("p", "candidate"), ("q", "rejected"), ("gone", "rejected")):
        (tmp_path / f"{name}.json").write_text(json.dumps({"verdict": verdict}))
    registry = SimpleNamespace(
        portfolios={"p": SimpleNamespace(weighting="hrp"), "q": SimpleNamespace(weighting=None)}
    )
    assert sf.portfolios(registry, tmp_path) == [
        {
            "experiment": "portfolios",
            "weighting": "fixed",
            "units": 1,
            "rejected": 1,
            "candidate": 0,
            "paper trade": 0,
        },
        {
            "experiment": "portfolios",
            "weighting": "hrp",
            "units": 1,
            "rejected": 0,
            "candidate": 1,
            "paper trade": 0,
        },
    ]


def test_parameters_groups_and_tests():
    rows = []
    for n, (least, _) in enumerate(sf.BINS):
        for k in range(4):
            rows.append(
                _row(
                    parameters=least,
                    dsr=0.9 - 0.2 * n + 0.01 * k,
                    trials=1 + k + n,
                    before=1.0,
                    after=0.5 + 0.1 * k - 0.01 * n,
                    verdict="paper trade" if n == 0 and k == 0 else "rejected",
                )
            )
    rows.append(_row(code=True, parameters=0))  # code is not a rule
    rows.append(_row(parameters=1, dsr=None, before=1.0, after=None))  # no DSR, no split
    lines = sf.parameters(rows)
    first, test = lines[0], lines[-1]
    assert len(lines) == len(sf.BINS) + 1
    assert first["units"] == 5 and first["split_units"] == 4 and first["paper trade"] == 1
    assert first["median_dsr"] == pytest.approx(0.915)
    assert first["median_change"] == pytest.approx(-0.35)
    assert test["paper_trade_few"] == 1 and test["units_few"] == 9
    assert test["paper_trade_many"] == 0 and test["units_many"] == 8
    assert test["split_units"] == 16 and test["dsr_units"] == 16
    assert test["spearman_dsr"] < -0.8 and test["spearman_trials"] > 0.5
    assert -1.0 <= test["partial_dsr"] <= 1.0


def test_partial_rank_removes_a_shared_control():
    control = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    x = [1.0, 2.0, 4.0, 3.0, 5.0, 6.0]
    y = [1.0, 2.0, 3.0, 4.0, 6.0, 5.0]
    assert sf.spearmanr(x, y)[0] > 0.8  # both follow the control
    assert abs(sf.partial_rank(x, y, [control])) < 0.1  # and little else
    assert sf.partial_rank(x, x, [[1.0, 0.0, 1.0, 0.0, 1.0, 0.0]]) == pytest.approx(1.0)


def test_audit_is_in_rank_order_and_names_each_block():
    lines = sf.audit()
    assert [line["rank"] for line in lines] == list(range(1, len(sf.FAMILIES) + 1))
    assert "operator band" in lines[0]["present"]
    assert all(line["experiment"] == "audit" for line in lines)


def test_run_and_main_write_the_results(tmp_path, monkeypatch):
    (tmp_path / "portfolios").mkdir()
    (tmp_path / "a.json").write_text(json.dumps(_backtest("rejected", before=0.4, after=0.1)))
    registry = SimpleNamespace(
        strategies={"a": _strategy("a", _rule(SPREAD), {"n": 1}), "b": _strategy("b")},
        portfolios={},
    )
    monkeypatch.setattr(sf, "BACKTESTS", tmp_path)
    monkeypatch.setattr(sf, "PAPER", tmp_path / "paper")
    monkeypatch.setattr(sf.units, "load", lambda: registry)
    monkeypatch.setattr(sf, "parameters", lambda rows: [{"experiment": "parameters"}])
    sf.main()
    lines = [json.loads(x) for x in (tmp_path / "paper" / "results.jsonl").read_text().splitlines()]
    census = {x["family"]: x for x in lines if x["experiment"] == "census"}
    assert census["all"]["units"] == 1 and census["stat_arb"]["units"] == 1
    assert lines[-1] == {"experiment": "parameters"}
