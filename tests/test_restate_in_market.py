"""scripts/restate_in_market.py: in-market figures restated from a record's own run (#4221)."""

# Reads data: open_familyoffice

from __future__ import annotations

import json
import sys
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import restate_in_market as rs  # noqa: E402
import run_market  # noqa: E402
from backtest import record  # noqa: E402
from portfolio_record import portfolio_record  # noqa: E402
from test_simulated import AT, _fixture  # noqa: E402

from open_familyoffice import backtests, portfolios  # noqa: E402
from open_familyoffice.costs.costs import CostModel  # noqa: E402
from open_familyoffice.evaluation import in_market as im  # noqa: E402
from open_familyoffice.evaluation.harness import Settings, evaluated  # noqa: E402
from open_familyoffice.phases import simulated  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402


def _fee(price, quantity, _m) -> float:
    """0.1% of a fill's value, from a module-level function, so the settings pickle."""
    return 0.001 * price * quantity


FEE = CostModel("test", _fee, "https://example.org/", "2026-01-01", "direct")


def _every_third(_data, now):
    """Hold AAA for one day in three, so each spell has an exit."""
    return {"AAA": 0.6} if now.day % 3 == 0 else {}


@pytest.fixture
def kept(tmp_path):
    """Records with the new figures, their caches, and the texts with the figures before #4221."""
    reg, strat, folio, records = _fixture()
    base, root = tmp_path / "backtests", tmp_path / "cache"
    (base / "portfolios").mkdir(parents=True)
    settings, texts = Settings(FEE), {}
    sim, e = evaluated(reg, records, strat, _every_third, AT, settings)
    p_sim, pe = portfolios.evaluated_portfolio(reg, records, folio, {"s": _every_third}, AT,
                                               settings)  # fmt: skip
    for kind, unit, found, new in (
        ("strategies", "s", sim, record(strat, e.to_dict(), AT, reg)),
        ("portfolios", "p", p_sim, portfolio_record(reg, folio, pe, AT)),
    ):
        simulated.keep(found, reg, settings, root)
        texts[unit] = backtests.dumps(new)
        run, bench = found.run, found.benchmarks[0]
        exposures = [sum(h.values()) for h in run.held]
        old = im.in_market(run.returns, bench.returns, exposures, run.bills)
        null = {k: v for k, v in found.reports.items() if k.startswith("exposure null")}
        pool = im.pool_candidate(True, old | null)
        before = json.loads(texts[unit])
        before["metrics"] |= {k: old[k].value for k in before["metrics"] if k in old}
        before["checks"] = [rs._as_dict(pool) if c["name"] == im.POOL_CHECK else c
                            for c in before["checks"]]  # fmt: skip
        if im.SECTION in before:
            before[im.SECTION] = rs.in_market_recorded(old | null, (pool,))
        path = rs.folder(kind, base) / f"{unit}.json"
        path.write_text(text := backtests.dumps(before))
        assert simulated.bind(kind, unit, AT, text, root) and text != texts[unit]
    return base, root, texts


def test_a_record_gets_the_figures_that_a_full_run_gives_now(kept):
    base, root, texts = kept
    for kind, unit in (("strategies", "s"), ("portfolios", "p")):
        path = rs.folder(kind, base) / f"{unit}.json"
        before = path.read_text()
        dry = rs.restate(kind, unit, base, root, write=False)
        assert dry.status == rs.RESTATED and path.read_text() == before
        found = rs.restate(kind, unit, base, root)
        assert found == dry and found.returns[1] < found.returns[0]
        assert path.read_text() == texts[unit]
        assert simulated.bound(kind, unit, AT, texts[unit], root)
        again = rs.restate(kind, unit, base, root)
        assert again.status == rs.SAME and again.line() == f"{unit}: same"


def test_a_record_that_has_no_null_gets_none(kept):
    base, root, _ = kept
    path = base / "s.json"

    def bare(r):
        """The record without a null in its metrics and its section."""
        for key in (rs.NULL_PCT, rs.NULL_P):
            del r["metrics"][key]
        r["in_market"] = {k: v for k, v in r["in_market"].items() if not k.startswith("null")}

    _edit(path, bare)
    assert rs.restate("strategies", "s", base, root).status == rs.RESTATED
    new = json.loads(path.read_text())
    assert rs.NULL_P not in new["metrics"] and "null_p_value" not in new["in_market"]


def _edit(path: Path, change) -> None:
    """Change a record's file in place."""
    found = json.loads(path.read_text())
    change(found)
    path.write_text(backtests.dumps(found))


def test_a_record_of_another_run_is_refused(kept):
    base, root, _ = kept
    path = base / "s.json"
    good = path.read_text()
    _edit(path, lambda r: r["series"][3].__setitem__(1, 0.5))
    found = rs.restate("strategies", "s", base, root)
    assert found.status == rs.REFUSED and "returns aren't the record's" in found.line()
    for change in (
        lambda r: r["metrics"].__setitem__(im.IN_PSR, 0.123),
        lambda r: r["metrics"].pop(im.IN_PSR),
        lambda r: r["in_market"].__setitem__("sharpe", [0.5, None]),
        lambda r: r["in_market"].__setitem__("sharpe", [0.5]),
    ):
        path.write_text(good)
        _edit(path, change)
        edited = path.read_text()
        found = rs.restate("strategies", "s", base, root)
        assert found.status == rs.REFUSED and "in-market figures" in found.reason
        assert path.read_text() == edited


def test_the_null_and_the_oracle_stay_as_the_record_has_them(kept):
    base, root, _ = kept
    path = base / "s.json"

    def change(r):
        """Another null and a missed oracle, which the cached run doesn't have."""
        r["metrics"]["exposure null p-value"] = 0.5
        r["in_market"]["null_p_value"] = 0.5
        next(c for c in r["checks"] if c["name"] == rs.ORACLE)["passed"] = False

    _edit(path, change)
    assert rs.restate("strategies", "s", base, root).status == rs.RESTATED
    new = json.loads(path.read_text())
    assert new["metrics"]["exposure null p-value"] == new["in_market"]["null_p_value"] == 0.5
    (pool,) = [c for c in new["checks"] if c["name"] == im.POOL_CHECK]
    assert pool["reason"] == "planted look-ahead oracle was not caught"
    # The record was edited after its run, so it isn't bound to the cached run.
    assert not simulated.bound("strategies", "s", AT, path.read_text(), root)


def test_a_record_without_a_run_or_figures_is_left(kept, tmp_path):
    base, root, _ = kept
    found = rs.restate("strategies", "s", base, tmp_path / "empty")
    assert found.status == rs.REFUSED and found.reason.startswith("no cached simulation")
    path = base / "s.json"

    def bare(r):
        """No in-market figures and no pool check, as an old record."""
        r["metrics"] = {k: v for k, v in r["metrics"].items() if k not in rs.FIGURES}
        r["checks"] = [c for c in r["checks"] if c["name"] != im.POOL_CHECK]

    _edit(path, bare)
    text = path.read_text()
    found = rs.restate("strategies", "s", base, root)
    assert found.line() == "s: same, no in-market figures" and path.read_text() == text


def test_a_record_with_no_exit_and_no_null_needs_no_cached_run(kept, tmp_path):
    base, _, _ = kept
    path = base / "s.json"
    n = len(json.loads(path.read_text())["series"])
    _edit(path, lambda r: [r["metrics"].pop(k) for k in (rs.NULL_PCT, rs.NULL_P)])
    _edit(path, lambda r: r.__setitem__("exposures", [0.0, *[0.6] * (n - 1)]))
    assert rs.restate("strategies", "s", base, tmp_path).line() == "s: same, no exits"
    _edit(path, lambda r: r.__setitem__("exposures", [*[0.6] * (n - 1), 0.0]))
    assert rs.restate("strategies", "s", base, tmp_path).status == rs.REFUSED


def test_a_record_with_one_idle_period_gets_the_shifted_null(tmp_path):
    reg, strat, _, records = _fixture()
    base, root, settings = tmp_path / "backtests", tmp_path / "cache", Settings(FEE)
    base.mkdir()
    first = datetime.fromisoformat(records[Source("prices", "AAA")][0]["time"])

    def sized(_data, now):
        """Hold AAA in every period after the first, with a share that varies."""
        return {"AAA": 0.2 + 0.1 * (now.day % 7)} if now > first else {}

    sim, e = evaluated(reg, records, strat, sized, AT, settings)
    simulated.keep(sim, reg, settings, root)
    good = record(strat, e.to_dict(), AT, reg)
    held = good["exposures"]
    assert held[0] == 0 and min(held[1:]) > 0  # no exit, and two placements only
    path = base / "s.json"
    path.write_text(backtests.dumps(good))

    # The null of the two placements, as the record held it before #4251.
    def placed(r):
        """The null's best value, which either placement could give."""
        r["metrics"] |= {rs.NULL_PCT: 1.0, rs.NULL_P: 0.001}
        r["in_market"] |= {"null_percentile": 1.0, "null_p_value": 0.001}

    _edit(path, placed)
    found = rs.restate("strategies", "s", base, root)
    p_value = good["metrics"][rs.NULL_P]
    assert found.status == rs.RESTATED and found.null == (0.001, p_value) and p_value > 0.001
    assert f"null p 0.001 -> {p_value:.3f}" in found.line()
    assert path.read_text() == backtests.dumps(good)
    # The next run finds nothing to change.
    assert rs.restate("strategies", "s", base, root).line() == "s: same"
    # A record that has no null keeps none.
    _edit(path, lambda r: [r["metrics"].pop(k) for k in (rs.NULL_PCT, rs.NULL_P)])
    rs.restate("strategies", "s", base, root)
    assert rs.NULL_P not in json.loads(path.read_text())["metrics"]


def _refuse(_run):
    """Ticker returns that must not be read."""
    raise AssertionError


def test_the_null_is_drawn_again_only_where_it_shifts_something():
    def run(exposures):
        """A run of AAA with these exposures."""
        return SimpleNamespace(returns=[0.005, 0.018, -0.014, 0.016], bills=(),
                               held=[{"AAA": e} if e else {} for e in exposures])  # fmt: skip

    bench = SimpleNamespace(returns=[0.01, 0.03, -0.02, 0.02], held=[{"AAA": 1.0}] * 4)
    varies = run([0.5, 0.6, 0.7, 0.8])
    drawn = {s: rs._null(varies, bench, s, _refuse) for s in range(8)}
    assert all(set(d) == {rs.NULL_PCT, rs.NULL_P} for d in drawn.values())
    assert len({d[rs.NULL_PCT].value for d in drawn.values()}) > 1  # the seed counts
    cash = SimpleNamespace(returns=bench.returns, held=[{}] * 4)
    assert rs._null(varies, cash, 0, _refuse) is None  # it needs buy and hold's returns
    assert rs._null(run([0.0, 1.0, 0.0, 0.0]), bench, 0, _refuse) is None  # enough placements
    # The weights shift against the tickers' returns, or the record is refused.
    sides = run([1.0, 1.0, -1.0, 1.0])
    assert rs._null(sides, bench, 0, lambda _r: "why") == "why"
    tx = {"AAA": bench.returns}
    assert set(rs._null(sides, cash, 0, lambda _r: tx)) == {rs.NULL_PCT, rs.NULL_P}
    assert rs._null(run([1.0] * 4), bench, 0, lambda _r: tx) == {}  # no null applies


def _long_short(_data, now):
    """Long AAA and short SPY, or the other way round, a week at a time."""
    side = 0.5 if now.toordinal() // 7 % 2 else -0.5
    return {"AAA": side, "SPY": -side}


def _stored(records, folder):
    """The records in a local store, as a backtest's pull leaves them."""
    store = Store(folder)
    for source, lines in records.items():
        path = store.root / store._series(source)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(line) + "\n" for line in lines))


def test_a_long_short_record_gets_the_weight_null_from_the_local_store(tmp_path):
    reg, strat, folio, records = _fixture()
    base, root, stores = (tmp_path / x for x in ("backtests", "cache", "stores"))
    (base / "portfolios").mkdir(parents=True)
    settings = Settings(FEE)
    sim, e = evaluated(reg, records, strat, _long_short, AT, settings)
    p_sim, pe = portfolios.evaluated_portfolio(reg, records, folio, {"s": _long_short}, AT,
                                               settings)  # fmt: skip
    texts = {}
    for kind, unit, found, new in (
        ("strategies", "s", sim, record(strat, e.to_dict(), AT, reg)),
        ("portfolios", "p", p_sim, portfolio_record(reg, folio, pe, AT)),
    ):
        simulated.keep(found, reg, settings, root)
        texts[unit] = backtests.dumps(new)
        path = rs.folder(kind, base) / f"{unit}.json"
        path.write_text(texts[unit])

        def narrow(r):
            """The null of the gross exposure, as the record held it before #4282."""
            r["metrics"] |= {rs.NULL_PCT: 1.0, rs.NULL_P: 0.001}
            if im.SECTION in r:
                r[im.SECTION] |= {"null_percentile": 1.0, "null_p_value": 0.001}

        _edit(path, narrow)
        refused = rs.restate(kind, unit, base, root, stores=stores, reg=reg)
        assert refused.line().startswith(f"{unit}: refused, no local store")
    _stored(records, stores / "shared")  # both read the shared store
    for kind, unit in (("strategies", "s"), ("portfolios", "p")):
        found = rs.restate(kind, unit, base, root, stores=stores, reg=reg)
        assert found.status == rs.RESTATED and found.null[0] == 0.001 < found.null[1]
        assert (rs.folder(kind, base) / f"{unit}.json").read_text() == texts[unit]


def test_a_store_that_does_not_give_the_run_is_refused(tmp_path):
    reg, strat, _, records = _fixture()
    sim, _ = evaluated(reg, records, strat, _long_short, AT, Settings(FEE))
    run, spy = sim.run, Source("prices", "SPY")

    def why(lines):
        """What the store with these lines gives."""
        folder = tmp_path / f"{len(list(tmp_path.iterdir()))}"
        _stored(lines, folder / "s")
        return run_market.ticker_excess("strategies", "s", run, AT, Settings(FEE), reg, folder)

    good = why(records)
    assert set(good) == {"AAA", "SPY"} and len(good["AAA"]) == len(run.returns)
    revised = [dict(x) for x in records[spy]]
    revised[40]["values"] = {k: v * 1.01 for k, v in revised[40]["values"].items()}
    assert "a gap of" in why({**records, spy: revised})
    assert "starts after the run" in why({k: v[60:] for k, v in records.items()})
    assert "a gap of" in why({k: v for k, v in records.items() if k != spy})  # no bars of it
    assert "gives no market: ValueError" in why({spy: []})
    # A run that held a ticker its spec doesn't name any more.
    held = replace(run, held=({"GONE": 1.0}, *run.held[1:]))
    _stored(records, tmp_path / "gone" / "s")
    got = run_market.ticker_excess("strategies", "s", held, AT, Settings(FEE), reg,
                                   tmp_path / "gone")  # fmt: skip
    assert got == "the local store has no GONE"
    # A period after a ruin has no return to explain.
    lost = replace(run, returns=(*run.returns[:50], *[0.0] * (len(run.returns) - 50)))
    args = ("strategies", "s")
    _stored(records, tmp_path / "ruin" / "s")
    for ruined, ok in ((None, False), (run.times[50], True)):
        got = run_market.ticker_excess(*args, replace(lost, ruined=ruined), AT, Settings(FEE),
                                       reg, tmp_path / "ruin")  # fmt: skip
        assert isinstance(got, dict) is ok


def test_an_outcome_s_line_names_the_pool_check():
    line = rs.Outcome("x", rs.RESTATED, "", (True, False), (0.0003, 0.00028)).line()
    assert line == "x: restated, in-market return 3 -> 2.8 bps, pool True -> False"
    assert rs._both({"checks": []}) is None
    gone = rs.Outcome("x", rs.RESTATED, null=(0.001, None)).line()
    assert gone == "x: restated, null p 0.001 -> none"
