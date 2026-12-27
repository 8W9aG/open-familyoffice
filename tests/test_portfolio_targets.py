"""A live portfolio's combined targets (#1262, #4522)."""

import pytest

from open_familyoffice import tick
from open_familyoffice.paper_trading import portfolio_targets
from open_familyoffice.store.store import Store
from open_familyoffice.units import load
from tests.test_tick import T0, Fetchers, _status, code, root  # noqa: F401 (root is a fixture)
from tests.test_units import _write


def test_a_windowed_weighting_reads_the_closes_of_the_decision_s_bars(root, tmp_path, monkeypatch):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", "name: M\ndescription: D\nstatus: live\n"
           "weighting: inverse_volatility\nwindow: 5\nstrategies:\n"
           "  - strategy: hold-a\n  - strategy: pair\n")  # fmt: skip
    registry, store, seen = load(root), Store(tmp_path), []

    def closes(*args):
        seen.append(args)
        return {"AAA": [1.0], "BBB": [2.0]}

    def weights(p, shares, read):
        assert read == {"AAA": [1.0], "BBB": [2.0]}
        return {"hold-a": 0.75, "pair": 0.25}

    def regime(*args):
        seen.append(args)  # no regime: the weighting above gives the weights

    monkeypatch.setattr(portfolio_targets.regime_paper, "decide", regime)
    monkeypatch.setattr(portfolio_targets, "portfolio_closes", closes)
    monkeypatch.setattr(portfolio_targets, "holding_weights", weights)
    rules = code({"hold-a": {"AAA": 1.0}, "pair": {"BBB": 1.0}})
    assert tick.run(registry, store, T0, Fetchers(), rules).actions["portfolios/mix"] == "acted"
    (reg, stored, tickers, at, bars), asked = seen
    assert asked == (registry, store, registry.portfolios["mix"], at)
    assert reg is registry and stored is store and bars == "daily"
    assert set(tickers) == {"AAA", "BBB"} and at.isoformat() == "2026-01-05T00:00:00+00:00"
    (entry,) = store.ledger("portfolios", "mix")
    assert entry["targets"] == {"AAA": pytest.approx(0.75), "BBB": pytest.approx(0.25)}
    # macOS finds a file by its name in any case, so read the folder's own name.
    assert sorted(p.name for p in (tmp_path / "ledgers").iterdir()) == ["portfolios", "strategies"]
