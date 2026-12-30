"""Parallel warming of Monte Carlo and tearsheet site caches (site_cache/warm.py, #5013)."""

# Reads data: site, open_familyoffice

from __future__ import annotations

import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

from labinacan.site import build as site_build

from open_familyoffice import backtests
from open_familyoffice.charts import monte_carlo
from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation
from open_familyoffice.site import site, tearsheet
from open_familyoffice.site_cache import caches as site_caches
from open_familyoffice.site_cache import memo as site_memo
from open_familyoffice.site_cache import warm as site_warm
from open_familyoffice.store.store import Store
from open_familyoffice.units import load
from tests.test_backtests_site import _portfolio_record
from tests.test_tearsheet import TEMPLATES
from tests.test_units import STRATEGY, _write, root  # noqa: F401  (pytest fixture)


def _returns_series(n: int = 36, scale: float = 1.0) -> list[tuple[str, float, float]]:
    """Build ``n`` monthly (time, return, benchmark) rows scaled by ``scale``."""
    t0 = datetime(2023, 1, 2, tzinfo=UTC)
    return [
        (
            (t0 + timedelta(days=30 * i)).isoformat(),
            (0.02 if i % 2 == 0 else -0.01) * scale,
            0.005,
        )
        for i in range(n)
    ]


def _write_strategy_backtest(folder: Path, registry, strategy_id: str, scale: float) -> None:
    """Write a valid recorded strategy backtest JSON under ``folder``."""
    unit = registry.strategies[strategy_id]
    series = _returns_series(36, scale)
    record = {
        "strategy": strategy_id,
        "fingerprint": backtests.fingerprint(unit),
        "context": backtests.context_fingerprint(registry, unit),
        "run": "2026-06-01T00:00:00+00:00",
        "start": series[0][0],
        "end": series[-1][0],
        "periods": len(series),
        "verdict": "candidate",
        "checks": [{"name": "sample", "passed": True, "reason": "ok"}],
        "metrics": {"sharpe": 1.0, "dsr": 0.9},
        "strategy, net": {
            "total": 0.2,
            "a year": 0.06,
            "volatility": 0.1,
            "sharpe": 0.6,
            "max drawdown": 0.05,
        },
        "buy and hold": {
            "total": 0.15,
            "a year": 0.05,
            "volatility": 0.1,
            "sharpe": 0.5,
            "max drawdown": 0.06,
        },
        "series": [list(row) for row in series],
        "bills": [0.0001] * len(series),
        "trades": [[0, len(series) - 1]],
    }
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{strategy_id}.json").write_text(json.dumps(record), encoding="utf-8")


def _make_store_eval(
    kind: str, unit_id: str, scale: float, members: dict[str, list[float]] | None = None
) -> Evaluation:
    """Build a Store Evaluation with enough returns and optional portfolio members."""
    series = _returns_series(36, scale)
    metrics = {"sharpe": Estimate(1.0, 0.2)}
    if members:
        metrics["contribution pair return"] = Estimate(0.01, None)
    return Evaluation(
        at=datetime(2026, 6, 1, tzinfo=UTC).isoformat(),
        unit=unit_id,
        kind=kind,
        start=series[0][0],
        end=series[-1][0],
        verdict="candidate",
        checks=[Check("sample", True, "ok")],
        metrics=metrics,
        trials=1,
        series=series,
        bills=[0.0001] * len(series),
        members=members or {},
        weights={"pair": 0.5} if members else {},
        trades=[(0, len(series) - 1)],
    )


def test_limit_threads_sets_all_blas_variables(monkeypatch):
    seen: list[int] = []
    monkeypatch.setattr(site_warm, "threadpool_limits", lambda *, limits: seen.append(limits))
    for name in site_warm.THREAD_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    site_warm._limit_threads()
    for name in site_warm.THREAD_VARIABLES:
        assert os.environ[name] == "1"
    assert seen == [1]


def test_warm_skips_when_caches_off_or_single_worker_or_below_threshold(root, tmp_path):  # noqa: F811
    reg = load(root)
    bt = tmp_path / "backtests"
    _write_strategy_backtest(bt, reg, "pair", 1.0)
    # Inactive caches: nothing warmed.
    assert site_warm.warm(reg, None, bt, workers=2, min_misses=1) == 0
    with site_caches.on(tmp_path / "cache"):
        # Single worker: nothing warmed.
        assert site_warm.warm(reg, None, bt, workers=1, min_misses=1) == 0
        # Default MIN_MISSES is 4; only 1 strategy has a backtest, so below threshold.
        assert site_warm.MIN_MISSES == 4
        assert site_warm.warm(reg, None, bt, workers=2) == 0


def test_warm_populates_both_caches_and_matches_serial_build(root, tmp_path, monkeypatch):  # noqa: F811
    for i in range(4):
        _write(root, "strategies", f"extra-{i}", STRATEGY.format(tickers="AAA"))
    reg = load(root)
    bt = tmp_path / "backtests"
    _write_strategy_backtest(bt, reg, "pair", 1.0)
    _write_strategy_backtest(bt, reg, "hold-a", 1.0)  # identical series: tests deduplication
    for i in range(4):
        _write_strategy_backtest(bt, reg, f"extra-{i}", 1.0 + 0.1 * (i + 1))
    _portfolio_record(root, tmp_path)

    # Serial reference build with no caches.
    serial_out = tmp_path / "serial"
    site_build.build(
        serial_out, templates=TEMPLATES, sections=(site.units_section(root, backtests=bt),)
    )

    # Parallel warmed build with empty caches.
    cache_dir = tmp_path / "cache"
    with site_caches.on(cache_dir):
        warmed = site_warm.warm(reg, None, bt, workers=2, min_misses=2)
        # 5 distinct strategies (hold-a deduplicates with pair) + 1 portfolio = 6 tasks.
        assert warmed == 6
        # Both Monte Carlo JSONs and tearsheet.part SQLite memo entries were written.
        assert len(list((cache_dir / monte_carlo.FOLDER).glob("*.json"))) == 6
        pair_kept = backtests.load(reg.strategies["pair"], bt, reg)
        pair_args = site_warm._part_args(None, pair_kept, None)
        assert pair_args is not None
        assert site_memo.has(tearsheet.part, site_memo.key(pair_args, {}))
        # Second warm hits every cache and does zero work.
        assert site_warm.warm(reg, None, bt, workers=2, min_misses=1) == 0
        # Rendering now hits both caches without recomputing monte_carlo or tearsheet.part.
        monkeypatch.setattr(
            monte_carlo, "monte_carlo", lambda *_a, **_kw: (_ for _ in ()).throw(AssertionError())
        )
        monkeypatch.setattr(
            tearsheet.part,
            "__wrapped__",
            lambda *_a, **_kw: (_ for _ in ()).throw(AssertionError()),
        )
        parallel_out = tmp_path / "parallel"
        site_build.build(
            parallel_out, templates=TEMPLATES, sections=(site.units_section(root, backtests=bt),)
        )

    for rel in ("strategies/pair.html", "strategies/extra-0.html", "portfolios/mix.html"):
        assert (parallel_out / rel).read_text() == (serial_out / rel).read_text()


def test_warm_handles_store_evaluations_and_partial_cache_modes(root, tmp_path):  # noqa: F811
    reg = load(root)
    bt = tmp_path / "backtests"
    store_dir = tmp_path / "store"
    s = Store(store_dir)
    s.evaluate(_make_store_eval("strategies", "pair", 1.1))
    s.evaluate(_make_store_eval("strategies", "hold-a", 1.2))
    s.evaluate(_make_store_eval("portfolios", "mix", 1.3, members={"pair": [0.01] * 36}))

    # Monte Carlo cache only (memo off): writes JSONs, returns (None, None) from workers.
    mc_only = tmp_path / "mc-only"
    with monte_carlo.disk_cache(mc_only):
        assert site_warm.warm(reg, store_dir, bt, workers=2, min_misses=2) == 3
        assert len(list(mc_only.glob("*.json"))) == 3

    # Memo cache only (Monte Carlo cache off): populates SQLite memo.
    memo_only = tmp_path / "memo-only"
    with site_memo.active(memo_only):
        assert site_warm.warm(reg, store_dir, bt, workers=2, min_misses=2) == 3
        assert site_warm.warm(reg, store_dir, bt, workers=2, min_misses=1) == 0


def test_warm_skips_short_series_and_handles_dynamic_portfolio_weights(root, tmp_path):  # noqa: F811
    reg = load(root)
    bt = tmp_path / "backtests"
    store_dir = tmp_path / "store"
    s = Store(store_dir)
    short = Evaluation(
        at=datetime(2026, 6, 1, tzinfo=UTC).isoformat(),
        unit="pair",
        kind="strategies",
        start="2026-01-01T00:00:00+00:00",
        end="2026-01-02T00:00:00+00:00",
        verdict="rejected",
        checks=[],
        metrics={},
        trials=1,
        series=[
            ("2026-01-01T00:00:00+00:00", 0.01, 0.0),
            ("2026-01-02T00:00:00+00:00", 0.01, 0.0),
        ],
    )
    s.evaluate(short)
    with site_caches.on(tmp_path / "cache"):
        assert site_warm.warm(reg, store_dir, bt, workers=2, min_misses=1) == 0

    class _Holding:
        strategy = "pair"
        weight = 1.0

    class _DynPortfolio:
        weighting = "hrp"
        holdings = (_Holding(),)

    class _EqualPortfolio:
        weighting = "equal"
        holdings = (_Holding(),)

    assert site_warm._weights("portfolios", _DynPortfolio()) == {"pair": None}
    assert site_warm._weights("portfolios", _EqualPortfolio()) == {"pair": 1.0}
    assert all(
        v is not None for v in site_warm._weights("portfolios", reg.portfolios["mix"]).values()
    )
    assert site_warm._weights("strategies", reg.strategies["pair"]) is None
    assert site_warm._compute(site_warm._Task(None, None)) is None

    # _part_args extracts contribution shares only for metrics present on record.
    ev = _make_store_eval(
        "portfolios", "mix", 1.0, members={"pair": [0.01] * 36, "hold-a": [0.01] * 36}
    )
    args = site_warm._part_args(ev, None, {"pair": 0.5, "hold-a": 0.5})
    assert args is not None and args[7] == {"pair": 0.01}


def test_compute_directly_writes_monte_carlo_json_and_pickles_part(tmp_path):
    import pickle

    series = _returns_series(24, 1.0)
    rets = tuple(r[1] for r in series)
    bench = tuple(r[2] for r in series)
    mc_path = monte_carlo.cache_path(rets, bench, tmp_path / "mc")
    args = (tearsheet.RECORDED_TITLE, series, (), [0.0001] * len(series), {}, None, {}, {}, [])
    key = site_memo.key(args, {})

    got = site_warm._compute(site_warm._Task((key, args), (mc_path, rets, bench)))
    assert got is not None and got[0] == key
    assert mc_path.is_file()
    built = pickle.loads(got[1])  # noqa: S301  (bytes pickled by _compute above)
    assert isinstance(built, tearsheet.Part) and built.start == series[0][0]


def test_warm_passes_requested_worker_count_to_pool(root, tmp_path, monkeypatch):  # noqa: F811
    from concurrent.futures import Future

    reg = load(root)
    bt = tmp_path / "backtests"
    _write_strategy_backtest(bt, reg, "pair", 1.0)
    _write_strategy_backtest(bt, reg, "hold-a", 1.2)
    seen: list[int | None] = []

    class _FakePool:
        def __init__(self, *, max_workers, mp_context, initializer):
            seen.append(max_workers)

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def submit(self, fn, task):
            fut: Future = Future()
            fut.set_result(fn(task))
            return fut

    monkeypatch.setattr(site_warm, "ProcessPoolExecutor", _FakePool)
    with site_caches.on(tmp_path / "cache"):
        assert site_warm.warm(reg, None, bt, workers=3, min_misses=2) == 2
    assert seen == [3]
