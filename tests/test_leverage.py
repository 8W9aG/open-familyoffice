"""Declared strategy gross caps, margin financing, and reporting (#962)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml

from open_familyoffice import backtests, strategies, units
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation import harness
from open_familyoffice.evaluation.harness import Settings, evaluate


def _write_registry(root: Path, strategy_extra: dict | None = None) -> Path:
    for kind in units.KINDS:
        (root / kind).mkdir(parents=True, exist_ok=True)
    (root / "datasets" / "yahoo-finance.yaml").write_text(
        yaml.safe_dump(
            {
                "name": "Yahoo Finance",
                "description": "Prices",
                "provider": "Yahoo",
                "url": "https://finance.yahoo.com/",
                "access": "free",
                "frequencies": ["daily"],
                "survivorship": "biased",
                "publish": "derived",
            }
        ),
        encoding="utf-8",
    )
    (root / "tickers" / "SPY.yaml").write_text(
        yaml.safe_dump(
            {
                "name": "SPDR S&P 500",
                "market": "equities",
                "venue": "NYSE Arca",
                "regulated": True,
                "currency": "USD",
                "sources": [{"dataset": "yahoo-finance", "symbol": "SPY"}],
            }
        ),
        encoding="utf-8",
    )
    strat = {
        "name": "Levered SPY",
        "description": "Holds SPY at a declared gross cap.",
        "horizon": "daily",
        "status": "prelive",
        "tickers": ["SPY"],
        **(strategy_extra or {}),
    }
    (root / "strategies" / "lev-spy.yaml").write_text(yaml.safe_dump(strat), encoding="utf-8")
    return root


def _rule_extra(gross: float, leverage: float | None = None) -> dict:
    extra: dict = {
        "parameters": {"gross": gross},
        "rule": {
            "score": {"price": {}},
            "sizing": {"weights": "equal", "side": "long", "gross": "gross"},
        },
    }
    if leverage is not None:
        extra["leverage"] = leverage
    return extra


def test_leverage_declaration_bounds_and_gross_agreement(tmp_path: Path):
    # Default gross cap stays 1.0 when omitted, and exact bounds 1 and 10 load cleanly.
    reg_default = units.load(_write_registry(tmp_path / "default"))
    assert reg_default.strategies["lev-spy"].leverage == 1.0

    reg_15 = units.load(_write_registry(tmp_path / "one_five", _rule_extra(1.5, 1.5)))
    assert reg_15.strategies["lev-spy"].leverage == 1.5

    reg_max = units.load(_write_registry(tmp_path / "max_lev", _rule_extra(10.0, 10.0)))
    assert reg_max.strategies["lev-spy"].leverage == units.MAX_LEVERAGE

    # Fingerprints stay unchanged for gross cap 1 and change when gross cap exceeds 1.
    s_default = units.load(_write_registry(tmp_path / "fp1", _rule_extra(1.0))).strategies[
        "lev-spy"
    ]
    s_explicit_one = units.load(
        _write_registry(tmp_path / "fp1b", _rule_extra(1.0, 1.0))
    ).strategies["lev-spy"]
    assert backtests.fingerprint(s_default) == backtests.fingerprint(s_explicit_one)
    s_15 = reg_15.strategies["lev-spy"]
    expected_fp = hashlib.sha256(
        json.dumps(
            {
                "datasets": [],
                "horizon": "daily",
                "leverage": 1.5,
                "parameters": {"gross": 1.5},
                "rule": s_15.rule,
                "tickers": ["SPY"],
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()
    assert backtests.fingerprint(s_15) == expected_fp
    assert backtests.fingerprint(s_15) != backtests.fingerprint(s_default)


@pytest.mark.parametrize(
    ("extra", "match"),
    [
        ({"leverage": 0.5}, r"leverage must be a number in \[1, 10\]"),
        ({"leverage": 10.5}, r"leverage must be a number in \[1, 10\]"),
        ({"leverage": True}, r"leverage must be a number in \[1, 10\]"),
        ({"leverage": "2"}, r"leverage must be a number in \[1, 10\]"),
        (_rule_extra(1.5), r"rule\.sizing\.gross exceeds leverage 1"),
        (_rule_extra(2.0, 1.5), r"rule\.sizing\.gross exceeds leverage 1\.5"),
    ],
)
def test_bad_leverage_or_gross_above_leverage_is_refused(tmp_path: Path, extra: dict, match: str):
    with pytest.raises(units.RegistryError, match=match):
        units.load(_write_registry(tmp_path / "bad", extra))


def test_checked_enforces_declared_leverage_and_defaults_to_one(tmp_path: Path):
    s_default = units.load(_write_registry(tmp_path / "d")).strategies["lev-spy"]
    assert strategies.checked(s_default, {"SPY": 1.0}) == {"SPY": 1.0}
    with pytest.raises(strategies.StrategyError, match=r"^lev-spy: the shares sum to more than 1$"):
        strategies.checked(s_default, {"SPY": 1.05})

    s_lev = units.load(_write_registry(tmp_path / "l", {"leverage": 1.5})).strategies["lev-spy"]
    assert strategies.checked(s_lev, {"SPY": 1.5}) == {"SPY": 1.5}
    with pytest.raises(
        strategies.StrategyError, match=r"^lev-spy: the shares sum to more than 1\.5$"
    ):
        strategies.checked(s_lev, {"SPY": 1.55})


def test_levered_evaluation_runs_pays_margin_spread_and_reports_leverage(tmp_path: Path):
    reg_lev = units.load(_write_registry(tmp_path / "lev", _rule_extra(1.5, 1.5)))
    reg_unlev = units.load(_write_registry(tmp_path / "unlev", _rule_extra(1.0)))
    start = datetime(2025, 1, 2, 21, tzinfo=UTC)
    days = [start + timedelta(days=i) for i in range(40)]
    spy_src = units.Source("yahoo-finance", "SPY")
    price = 100.0
    spy_lines = []
    bill_lines = []
    for i, day in enumerate(days):
        price *= 1.002 if i % 2 == 0 else 0.9995
        spy_lines.append(
            {"time": day.isoformat(), "values": {"Close": price}, "seen_at": day.isoformat()}
        )
        bill_lines.append(
            {"time": day.isoformat(), "values": {"value": 4.0}, "seen_at": day.isoformat()}
        )
    recs = {spy_src: spy_lines, cash.RISK_FREE: bill_lines}
    venue = replace(
        VENUES["ibkr-us-stocks"],
        fee=lambda *_a: 0.0,
        margin_spread=0.015,
        borrow_fee=0.0,
    )
    settings = Settings(venue, "uk", capital=100_000.0, seed=0)

    s_lev = reg_lev.strategies["lev-spy"]
    ev_lev = evaluate(reg_lev, recs, s_lev, strategies.targets_for(s_lev), days[-1], settings)
    assert ev_lev.metrics["financing"].value > 0
    assert ev_lev.metrics["max gross exposure"].value == pytest.approx(1.5)
    lev_checks = [c for c in ev_lev.checks if c.name == "leverage"]
    assert len(lev_checks) == 1 and lev_checks[0].passed
    assert "gross cap 1.5x" in lev_checks[0].reason
    assert "1.50% margin spread" in lev_checks[0].reason
    # 0.5 borrowed share over 39 days at 1.5% margin spread: exact financing check.
    expected_fin = 39 * (0.5 * 0.015 / 365)
    assert ev_lev.metrics["financing"].value == pytest.approx(expected_fin, rel=0.05)

    # Unlevered strategy pays no margin financing and carries no gross-cap warning check.
    s_unlev = reg_unlev.strategies["lev-spy"]
    ev_unlev = evaluate(
        reg_unlev, recs, s_unlev, strategies.targets_for(s_unlev), days[-1], settings
    )
    assert ev_unlev.metrics["financing"].value == 0.0
    assert not any(c.name == "leverage" for c in ev_unlev.checks)
    assert harness.CAPITAL == 100_000.0
