"""A live portfolio's combined targets (#1262, #4522)."""

import pytest

from open_familyoffice import tick
from open_familyoffice.paper_trading import portfolio_targets
from open_familyoffice.store.store import Store
from open_familyoffice.switching.paper import Decision
from open_familyoffice.units import load
from tests.test_tick import T0, Fetchers, _status, code, root  # noqa: F401 (root is a fixture)
from tests.test_units import _write

MIX = ("name: M\ndescription: D\nstatus: live\n{}strategies:\n"
       "  - strategy: hold-a\n  - strategy: pair\n")  # fmt: skip
RULES = code({"hold-a": {"AAA": 1.0}, "pair": {"BBB": 1.0}})


def test_a_regime_gives_the_weights_and_its_line_goes_in_the_ledger(root, tmp_path, monkeypatch):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", MIX.format(""))
    found = Decision({"hold-a": 0.9, "pair": 0.1}, {"on": 1.0})
    monkeypatch.setattr(portfolio_targets.regime_paper, "decide", lambda *_a: found)
    store = Store(tmp_path)
    tick.run(load(root), store, T0, Fetchers(), RULES)
    (entry,) = store.ledger("portfolios", "mix")
    assert entry["targets"] == {"AAA": pytest.approx(0.9), "BBB": pytest.approx(0.1)}
    assert entry["regime"] == {"on": 1.0}


def test_the_fills_are_of_the_bars_closed_at_the_tick(root, tmp_path, monkeypatch):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", MIX.format(""))
    asked = []
    for name, module in (("strategy", tick), ("portfolio", portfolio_targets)):

        def fills(*args, _real=module.fills, _name=name, **named):
            asked.append((_name, named))
            return _real(*args, **named)

        monkeypatch.setattr(module, "fills", fills)
    tick.run(load(root), Store(tmp_path), T0, Fetchers(), RULES)
    one = ("strategy", {"now": T0})
    assert asked == [one, one, ("portfolio", {"now": T0, "fallback": True})]


def test_a_windowed_weighting_reads_the_closes_of_the_decision_s_bars(root, tmp_path, monkeypatch):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", MIX.format("weighting: inverse_volatility\nwindow: 5\n"))
    registry, store, seen = load(root), Store(tmp_path), []

    def closes(*args):
        seen.append(args)
        return {"AAA": [1.0], "BBB": [2.0]}

    def weights(p, shares, read):
        assert shares == {"hold-a": {"AAA": 1.0}, "pair": {"BBB": 1.0}}
        assert read == {"AAA": [1.0], "BBB": [2.0]}
        return {"hold-a": 0.75, "pair": 0.25}

    def regime(*args):
        seen.append(args)  # no regime: the weighting above gives the weights

    monkeypatch.setattr(portfolio_targets.regime_paper, "decide", regime)
    monkeypatch.setattr(portfolio_targets, "portfolio_closes", closes)
    monkeypatch.setattr(portfolio_targets, "holding_weights", weights)
    assert tick.run(registry, store, T0, Fetchers(), RULES).actions["portfolios/mix"] == "acted"
    (reg, stored, tickers, at, bars), asked = seen
    assert asked == (registry, store, registry.portfolios["mix"], at)
    assert reg is registry and stored is store and bars == "daily"
    assert set(tickers) == {"AAA", "BBB"} and at.isoformat() == "2026-01-05T00:00:00+00:00"
    (entry,) = store.ledger("portfolios", "mix")
    assert entry["targets"] == {"AAA": pytest.approx(0.75), "BBB": pytest.approx(0.25)}
    # macOS finds a file by its name in any case, so read the folder's own name.
    assert sorted(p.name for p in (tmp_path / "ledgers").iterdir()) == ["portfolios", "strategies"]
