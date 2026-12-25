"""Monte Carlo wealth fan chart, max-drawdown histogram, and Politis-White block rule (#1350)."""

# Reads data: site

from __future__ import annotations

import json
import re
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest
from labinacan.site import build as site_build
from markupsafe import Markup

from open_familyoffice import backtests
from open_familyoffice.charts import monte_carlo as mc_charts
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.stats import bootstrap
from open_familyoffice.evaluation.stats.metrics import max_drawdown
from open_familyoffice.site import site
from open_familyoffice.site.tearsheet import equity, underwater_chart
from open_familyoffice.store.store import Store
from tests.test_backtests_site import _portfolio_record
from tests.test_tearsheet import TEMPLATES, _monthly_times, _record, _series
from tests.test_units import root  # noqa: F401  (pytest fixture)


def equity_chart(*args, **kwargs):
    """The equity chart's SVG alone, without the data for the site's script (#2758)."""
    return equity(*args, **kwargs)[0]


def test_politis_white_block_handles_short_constant_white_noise_and_autocorrelated():
    assert bootstrap.politis_white_block([]) == 1
    assert bootstrap.politis_white_block([0.01]) == 1
    assert bootstrap.politis_white_block([0.01, -0.02]) == 1
    assert bootstrap.politis_white_block([0.01] * 40) == 1
    # Strongly alternating returns yield negative spectral density g0 <= 0 -> block 1.
    assert bootstrap.politis_white_block([0.05, -0.05] * 40) == 1
    # Short series with m_max < K_N: both low and high lag-1 autocorrelation.
    assert bootstrap.politis_white_block([0.01, -0.01, 0.02, -0.015]) == 1
    assert bootstrap.politis_white_block([0.01, 0.02, -0.01, -0.02]) >= 1
    assert bootstrap._bandwidth(np.array([1.0, 0.9, 0.0, 0.0]), 5, 0.5) == 2
    # Independent draws give block 1.
    rng = np.random.default_rng(42)
    iid = rng.normal(0.0, 0.01, size=400).tolist()
    assert bootstrap.politis_white_block(iid) == 1
    # Persistent AR(1) series (phi = 0.85) selects the exact Politis-White circular block length.
    ar = [0.0]
    for shock in rng.normal(0.0, 0.01, size=400):
        ar.append(0.85 * ar[-1] + float(shock))
    assert bootstrap.politis_white_block(ar) == 18
    # Monotone ramp keeps autocorrelation above threshold across all lags (loop else branch).
    ramp = [0.0001 * i for i in range(120)]
    block_ramp = bootstrap.politis_white_block(ramp)
    assert block_ramp > 1 and block_ramp <= 40


def test_monte_carlo_matches_manual_circular_draws_and_chunk_invariance():
    returns = [0.10, -0.20, 0.05, -0.10, 0.08, -0.15]
    bench = [0.02, -0.05, 0.03, -0.02, 0.01, -0.03]
    starts = np.random.default_rng(0).integers(0, len(returns), size=(12, 3), dtype=np.int32)
    dds, ends, b_ends = [], [], []
    for row in starts:
        idx = [(int(s) + k) % len(returns) for s in row for k in range(2)][: len(returns)]
        r_path = [returns[i] for i in idx]
        b_path = [bench[i] for i in idx]
        dds.append(max_drawdown(r_path))
        w, bw = 1.0, 1.0
        for r, b in zip(r_path, b_path, strict=True):
            w *= 1.0 + r
            bw *= 1.0 + b
        ends.append(w)
        b_ends.append(bw)
    got = bootstrap.monte_carlo(returns, bench, block=2, reps=12, seed=0, ruin=0.25, chunk=100)
    chunked = bootstrap.monte_carlo(returns, bench, block=2, reps=12, seed=0, ruin=0.25, chunk=5)
    assert got == chunked
    assert got.xs == (0, 1, 2, 3, 4, 5, 6)
    assert got.median_drawdown == pytest.approx(float(np.quantile(dds, 0.5)))
    assert got.worst_drawdown == pytest.approx(float(np.quantile(dds, 0.95)))
    assert got.below_start == pytest.approx(sum(w < 1.0 for w in ends) / len(ends))
    assert got.below_benchmark == pytest.approx(
        sum(w < bw for w, bw in zip(ends, b_ends, strict=True)) / len(ends)
    )
    assert got.ruin == pytest.approx(sum(d > 0.25 for d in dds) / len(dds))
    assert got.ruin_level == 0.25
    assert got.reps == 12 and got.block == 2 and got.seed == 0
    assert sum(got.dd_counts) == 12 and len(got.dd_edges) == len(got.dd_counts) + 1


def test_monte_carlo_invariants_zero_variance_positive_ordering_and_seed():
    # Zero-variance series gives one path across every band.
    flat = bootstrap.monte_carlo([0.01] * 20, [0.005] * 20, reps=50, seed=0)
    assert flat.block == 1
    assert flat.p05 == flat.p25 == flat.p50 == flat.p75 == flat.p95 == flat.actual
    assert flat.below_start == 0.0 and flat.below_benchmark == 0.0
    assert flat.median_drawdown == 0.0 and flat.worst_drawdown == 0.0 and flat.ruin == 0.0
    assert flat.final_percentile == 50.0 and flat.drawdown_percentile == 50.0
    assert flat.dd_edges == (0.0, 0.01) and flat.dd_counts == (50,)

    # All-positive returns never end below start and have zero drawdown.
    pos = bootstrap.monte_carlo([0.005, 0.01, 0.02, 0.001, 0.015] * 6, [0.03] * 30, reps=80, seed=1)
    assert pos.below_start == 0.0 and pos.below_benchmark == 1.0
    assert pos.median_drawdown == 0.0 and pos.worst_drawdown == 0.0 and pos.ruin == 0.0

    # Mixed series: bands are ordered 5 <= 25 <= 50 <= 75 <= 95 at every period, and seed works.
    rng = np.random.default_rng(7)
    r = rng.normal(0.001, 0.02, size=80).tolist()
    b = rng.normal(0.0005, 0.015, size=80).tolist()
    a = bootstrap.monte_carlo(r, b, reps=200, seed=3)
    same = bootstrap.monte_carlo(r, b, reps=200, seed=3)
    other = bootstrap.monte_carlo(r, b, reps=200, seed=4)
    assert a == same and a != other
    for i in range(len(a.xs)):
        assert a.p05[i] <= a.p25[i] <= a.p50[i] <= a.p75[i] <= a.p95[i]
    # Thinning keeps at most max_points + 1 points and preserves endpoints 0 and n.
    thinned = bootstrap.monte_carlo(r, b, reps=40, seed=0, max_points=10)
    assert len(thinned.xs) <= 11 and thinned.xs[0] == 0 and thinned.xs[-1] == len(r)
    assert thinned.actual[-1] == pytest.approx(thinned.actual_final)


def test_monte_carlo_validates_inputs():
    # Minimal valid boundary settings succeed cleanly.
    tiny = bootstrap.monte_carlo(
        [0.01, -0.02], [0.0, 0.0], block=1, reps=2, seed=0, max_points=2, bins=1, chunk=1
    )
    assert tiny.reps == 2 and tiny.block == 1
    with pytest.raises(ValueError, match="differ in length"):
        bootstrap.monte_carlo([0.01, 0.02], [0.01])
    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.monte_carlo([0.01], [0.01])
    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], block=0)
    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], block=3)
    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], reps=1)
    with pytest.raises(ValueError, match="ruin"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], ruin=0.0)
    with pytest.raises(ValueError, match="ruin"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], ruin=1.0)
    with pytest.raises(ValueError, match="invalid chart settings"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], max_points=1)
    with pytest.raises(ValueError, match="invalid chart settings"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], bins=0)
    with pytest.raises(ValueError, match="invalid chart settings"):
        bootstrap.monte_carlo([0.01, -0.02], [0.0, 0.0], chunk=0)


def test_ordinal_and_default_cache_and_disk_cache(monkeypatch, tmp_path):
    assert [mc_charts.ordinal(v) for v in (0, 1, 2, 3, 4, 11, 12, 13, 21, 81.4, 100)] == [
        "0th",
        "1st",
        "2nd",
        "3rd",
        "4th",
        "11th",
        "12th",
        "13th",
        "21st",
        "81st",
        "100th",
    ]
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg"))
    assert mc_charts.default_cache() == tmp_path / "xdg" / "open-familyoffice" / "monte-carlo"
    monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
    monkeypatch.setattr(mc_charts.Path, "home", lambda: tmp_path / "home")
    assert (
        mc_charts.default_cache()
        == tmp_path / "home" / ".cache" / "open-familyoffice" / "monte-carlo"
    )
    # Context manager sets and restores active cache even on exception.
    assert mc_charts._ACTIVE_CACHE[0] is None
    with mc_charts.disk_cache(tmp_path / "mc") as active:
        assert active == tmp_path / "mc" and mc_charts._ACTIVE_CACHE[0] == tmp_path / "mc"
    assert mc_charts._ACTIVE_CACHE[0] is None
    with mc_charts.disk_cache() as default_active:
        assert default_active == mc_charts.default_cache()
    assert mc_charts._ACTIVE_CACHE[0] is None


def test_cached_monte_carlo_hits_misses_and_invalidates(monkeypatch, tmp_path):
    r = [0.01, -0.02, 0.03, -0.01, 0.02, 0.01]
    b = [0.005, -0.01, 0.01, 0.0, 0.005, 0.002]
    uncached = mc_charts.cached_monte_carlo(r, b, cache_dir=None, reps=30, seed=0)
    assert list(tmp_path.iterdir()) == []

    # Integer and float series with identical values produce the same float64 cache key.
    assert mc_charts._cache_key([0, 1], [0, 0], 10, 0, 0.5) == mc_charts._cache_key(
        [0.0, 1.0], [0.0, 0.0], 10, 0, 0.5
    )

    nested = tmp_path / "nested" / "mc"
    first = mc_charts.cached_monte_carlo(r, b, cache_dir=nested, reps=30, seed=0)
    assert first == uncached
    files = list(nested.glob("*.json"))
    assert len(files) == 1
    assert json.loads(files[0].read_text(encoding="utf-8"))["reps"] == 30

    # Second call with identical inputs hits disk without recomputing.
    monkeypatch.setattr(
        mc_charts, "monte_carlo", lambda *_a, **_kw: pytest.fail("cache miss on identical inputs")
    )
    second = mc_charts.cached_monte_carlo(r, b, cache_dir=nested, reps=30, seed=0)
    assert second == first


def test_fan_chart_and_drawdown_histogram_svgs_align_with_time_axis():
    times = _monthly_times(1994, 2, 33 * 12 - 1)
    returns = [0.015 if i % 2 == 0 else -0.008 for i in range(len(times))]
    bench = [0.004] * len(times)
    mc = bootstrap.monte_carlo(returns, bench, reps=100, seed=0)

    fan = mc_charts.fan_chart(mc, times)
    hist = mc_charts.drawdown_histogram(mc)
    assert isinstance(fan, Markup) and fan.startswith("<svg")
    assert isinstance(hist, Markup) and hist.startswith("<svg")
    assert '<path class="fc1" fill-opacity="0.14"' in fan
    assert '<path class="fc1" fill-opacity="0.28"' in fan
    assert 'class="line sneutral thin"' in fan and 'class="line sc1 dashed"' in fan
    assert 'class="curve"' in fan and "Bootstrapped wealth paths" in fan
    assert '<circle class="ink" cx="25.0" cy="82.0" r="5"/>' in fan
    assert '<circle class="fc1"' in fan and ">Resampled median</text>" in fan
    assert '<circle class="fband"' in fan and ">25-75% and 5-95% bands</text>" in fan
    assert '<circle class="fneutral"' in fan and ">Buy-and-hold median</text>" in fan
    assert "From 1994 to 2026: Monte Carlo wealth fan chart over 100 resampled paths" in fan
    assert f"Final wealth 5-95% band: {mc.p05[-1]:.2f} to {mc.p95[-1]:.2f}; " in fan
    assert f"25-75% band: {mc.p25[-1]:.2f} to {mc.p75[-1]:.2f}; median {mc.p50[-1]:.2f}." in fan
    assert "sits at the " in fan and "percentile of 100 resampled paths." in fan

    # Fan chart x-axis labels match equity_chart and underwater_chart pixel-for-pixel.
    label_re = re.compile(
        r'<text x="([0-9.]+)" y="([0-9.]+)" class="small" text-anchor="middle">([^<]+)</text>'
    )
    eq_labels = label_re.findall(equity_chart("Growth", returns, bench, times=times))
    uw_labels = label_re.findall(underwater_chart(returns, times=times))
    fan_labels = label_re.findall(fan)
    assert [(x, lbl) for x, _, lbl in fan_labels] == [(x, lbl) for x, _, lbl in eq_labels]
    assert [(x, lbl) for x, _, lbl in fan_labels] == [(x, lbl) for x, _, lbl in uw_labels]
    assert {y for _, y, _ in fan_labels} == {"333.0"}  # fan panel bottom 318 + 15

    # Histogram shows bars, both vertical markers, legend labels, and percentage x-axis labels.
    assert '<rect class="fbar"' in hist and ">Resampled paths</text>" in hist
    assert 'class="line sc2 dashed"' in hist and 'class="curve"' in hist
    assert "Max drawdown across resampled paths" in hist and "Maximum drawdown" in hist
    assert f"Backtest ({mc.actual_drawdown:.1%})" in hist
    assert f"95th percentile ({mc.worst_drawdown:.1%})" in hist
    assert "Histogram of maximum drawdown over 100 resampled paths" in hist
    # Large-drawdown series formats x-axis ticks as whole percentages with class="small".
    big_mc = bootstrap.monte_carlo([0.05, -0.15, 0.02, -0.12] * 10, [0.01] * 40, reps=50, seed=0)
    big_hist = mc_charts.drawdown_histogram(big_mc)
    assert 'class="small" text-anchor="middle">0%</text>' in big_hist
    assert '<path class="grid" d="M60.0 98.0L60.0 248.0"/>' in big_hist
    assert '<path class="grid" d="M60.0 248.0L720.0 248.0"/>' in big_hist
    x_max = max(big_mc.dd_edges[-1], big_mc.actual_drawdown, big_mc.worst_drawdown, 0.01) * 105.0
    expected_95_x = 60.0 + (big_mc.worst_drawdown * 100.0 / x_max) * 660.0
    assert f'<path class="line sc2 dashed" d="M{expected_95_x:.1f} 98.0' in big_hist
    expected_w = max((big_mc.dd_edges[1] - big_mc.dd_edges[0]) * 100.0 / x_max * 660.0 - 1.0, 1.0)
    assert f'width="{expected_w:.1f}"' in big_hist
    # Only non-empty bins (including count == 1) draw bars; empty bins draw none.
    from dataclasses import replace

    sparse = replace(big_mc, dd_edges=(0.0, 0.1, 0.2, 0.3), dd_counts=(0, 1, 49))
    assert mc_charts.drawdown_histogram(sparse).count('<rect class="fbar"') == 2

    # Zero-drawdown and empty-times edge cases render cleanly with decimal percentage ticks.
    flat_mc = bootstrap.monte_carlo([0.0] * 10, [0.0] * 10, reps=20, seed=0)
    flat_fan = mc_charts.fan_chart(flat_mc)
    flat_hist = mc_charts.drawdown_histogram(flat_mc)
    assert "<title>Monte Carlo wealth fan chart" in flat_fan
    assert 'class="small" text-anchor="middle">0.0%</text>' in flat_hist
    assert '<rect class="fbar"' in flat_hist


def test_tiles_show_each_figure_with_its_note():
    mc = mc_charts.MonteCarlo(**{
        **dict.fromkeys(mc_charts.MonteCarlo.__dataclass_fields__),
        "reps": 1000, "block": 3, "seed": 7,
        "p05": (1.0, 0.5), "p50": (1.0, 1.25), "p95": (1.0, 2.0),
        "below_start": 0.1, "below_benchmark": 0.2,
        "median_drawdown": -0.3, "worst_drawdown": -0.4, "ruin": 0.05,
    })  # fmt: skip
    meta = "1,000 paths, block 3, seed 7"
    assert [(t.label, t.value, t.note) for t in mc_charts.tiles(mc)] == [
        ("Median final wealth", "1.25×", f"5-95%: 0.50× to 2.00× · {meta}"),
        ("End below start", "10.0%", meta),
        ("End below benchmark", "20.0%", meta),
        ("Median max drawdown", "-30.0%", f"95th pct: -40.0% · {meta}"),
        ("Ruin (>50% drawdown)", "5.0%", meta),
    ]


def test_tiles_and_section_precedence_and_cache(tmp_path):
    r = [0.05, -0.03, 0.04, 0.06, -0.02, 0.05]
    b = [0.01, -0.01, 0.005, 0.01, -0.005, 0.005]
    mc = bootstrap.monte_carlo(r, b, reps=50, seed=0)
    stats = mc_charts.tiles(mc)
    assert [s.label for s in stats] == [
        "Median final wealth",
        "End below start",
        "End below benchmark",
        "Median max drawdown",
        "Ruin (>50% drawdown)",
    ]
    meta = f"50 paths, block {mc.block}, seed 0"
    assert all(meta in s.note for s in stats)
    assert stats[0].value == f"{mc.p50[-1]:.2f}×" and f"{mc.p50[-1]:.2f}" != f"{mc.p50[-2]:.2f}"
    assert "5-95%:" in stats[0].note
    assert stats[3].note == f"95th pct: {mc.worst_drawdown:.1%} · {meta}"

    assert mc_charts.section(None, None) is None
    short_eval = Evaluation(
        "strategies", "s", "2026-03-01T00:00:00+00:00", "2026-01-01T00:00:00+00:00",
        "2026-01-02T00:00:00+00:00", 1, {}, (), "rejected", tuple(_series([0.01, -0.01])),
    )  # fmt: skip
    assert mc_charts.section(short_eval, None) is None
    kept = backtests.Recorded({backtests.SERIES: backtests.compact(_series(r, b))}, True)
    from_kept = mc_charts.section(short_eval, kept, cache_dir=tmp_path)
    assert from_kept is not None and from_kept.reps == bootstrap.REPS and from_kept.seed == 0
    assert isinstance(from_kept.block, int) and from_kept.block >= 1
    assert "In 2026: Monte Carlo wealth fan chart" in from_kept.fan
    assert len(list(tmp_path.glob("*.json"))) == 1
    # Volume record with >= MIN_RETURNS takes precedence over repo record.
    vol_series = _series([0.05, 0.05, 0.05, 0.05], [0.0, 0.0, 0.0, 0.0])
    from_vol = mc_charts.section(_record(vol_series), kept)
    assert from_vol is not None and from_vol.tiles[1].value == "0.0%"
    assert "In 2026: Monte Carlo wealth fan chart" in from_vol.fan


def test_strategy_and_portfolio_pages_render_monte_carlo_section(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    t0 = datetime(2024, 1, 2, tzinfo=UTC)
    series = [
        ((t0 + timedelta(days=30 * i)).isoformat(), 0.02 if i % 2 == 0 else -0.01, 0.005)
        for i in range(18)
    ]
    store.evaluate(_record(series))
    _portfolio_record(root, tmp_path)
    out = tmp_path / "dist"
    with mc_charts.disk_cache(tmp_path / "mc-cache"):
        section = site.units_section(root, tmp_path / "store", tmp_path / "backtests")
        site_build.build(out, templates=TEMPLATES, sections=(section,))
    assert len(list((tmp_path / "mc-cache").glob("*.json"))) >= 2

    for rel in ("strategies/pair.html", "portfolios/mix.html"):
        page = (out / rel).read_text(encoding="utf-8")
        assert ">Monte Carlo</h2>" in page
        assert page.index(">The backtest</h2>") < page.index(">Monte Carlo</h2>")
        assert "Bootstrapped wealth paths" in page
        assert "Max drawdown across resampled paths" in page
        assert "Politis &amp; White&#39;s rule" in page or "Politis &amp; White's rule" in page
        assert "Median final wealth" in page and "Ruin (&gt;50% drawdown)" in page
        assert "Resampling the past keeps its regimes and loses any trend in them." in page
        assert "The deflated Sharpe ratio (DSR) is still the test of that." in page
