"""Tests of what a strategy adds to the live portfolio (#4437)."""

# Reads data: site

from __future__ import annotations

import math
import random
import statistics
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
from labinacan.site import build as site_build

from open_familyoffice.charts import strategy_map
from open_familyoffice.site import portfolio_fit as pf
from open_familyoffice.site import site, unit_index
from open_familyoffice.units import LIVE, PRELIVE
from tests.test_climb import TEMPLATES
from tests.test_units import root  # noqa: F401  (root is a fixture)

START = date(2020, 1, 1)


def _days(values: list[float], start: date = START) -> dict[date, float]:
    """A daily series from ``start``, one value a day."""
    return {start + timedelta(days=i): v for i, v in enumerate(values)}


def _noise(n: int, seed: int, mean: float = 0.0, sd: float = 0.01) -> list[float]:
    """Seeded normal returns."""
    rng = random.Random(seed)
    return [rng.gauss(mean, sd) for _ in range(n)]


def _portfolio(members: list[str], status: str = LIVE, sizes: dict[str, float] | None = None,
               pid: str = "pool") -> SimpleNamespace:  # fmt: skip
    """A portfolio with the fields that the module reads."""
    pool = SimpleNamespace(sizes=sizes) if sizes is not None else None
    return SimpleNamespace(id=pid, status=status, pool=pool,
                           holdings=[SimpleNamespace(strategy=m) for m in members])  # fmt: skip


def test_daily_excess_sums_a_days_periods_less_the_bills() -> None:
    series = [["2020-01-01T10:00:00+00:00", 0.02, 0.0], ["2020-01-01T15:00:00+00:00", 0.01, 0.0],
              ["2020-01-02T10:00:00+00:00", 0.03, 0.0]]  # fmt: skip
    got = pf.daily_excess(series, [0.001, 0.001])  # the third row has no bill: it counts as 0
    assert got == {date(2020, 1, 1): pytest.approx(0.028), date(2020, 1, 2): pytest.approx(0.03)}


def test_weekly_correlation_of_a_series_with_itself_is_one() -> None:
    a = _days(_noise(400, 1))
    assert pf.weekly_correlation(a, a) == pytest.approx(1.0)


def test_weekly_correlation_needs_enough_common_weeks() -> None:
    a = _days(_noise(400, 1))
    late = _days(_noise(400, 2), START + timedelta(days=400 - 7 * 40))  # about 40 common weeks
    assert pf.weekly_correlation(a, late) is None
    assert pf.weekly_correlation(a, _days(_noise(7 * pf.MIN_WEEKS, 3))) is not None


def test_weekly_correlation_of_a_flat_series_is_none() -> None:
    a = _days(_noise(400, 1))
    assert pf.weekly_correlation(a, _days([0.0] * 400)) is None
    assert pf.weekly_correlation(_days([0.0] * 400), a) is None


def test_yearly_volatility_counts_missing_days_as_zero() -> None:
    assert pf.yearly_volatility({START: 0.01}) is None
    assert pf.yearly_volatility(_days([0.0] * 10)) is None
    gappy = {START: 0.01, START + timedelta(days=2): -0.01}  # a day in between earns 0
    assert pf.yearly_volatility(gappy) == pytest.approx(0.01 * math.sqrt(pf.DAYS_A_YEAR))


def test_an_uncorrelated_earning_strategy_raises_the_sharpe_ratio() -> None:
    port = _days(_noise(2000, 1, mean=0.002))
    other = _days(_noise(2000, 2, mean=0.002))
    assert pf.marginal(port, other, 1.0) > 0.3  # two like independent series: about √2 times


def test_a_copy_of_the_portfolio_adds_nothing() -> None:
    port = _days(_noise(2000, 1, mean=0.0004))
    assert pf.marginal(port, port, 1.0) == pytest.approx(0.0, abs=1e-9)


def test_marginal_is_none_without_a_ratio() -> None:
    assert pf.marginal({START: 0.01}, {START: 0.01}, 1.0) is None
    flat = _days([0.0] * 10)
    assert pf.marginal(flat, flat, 1.0) is None  # no spread before or after
    assert pf.marginal(_days(_noise(10, 1)), _days(_noise(10, 1)), -1.0) is None  # none after


def test_marginal_reads_the_portfolios_calendar_only() -> None:
    port = _days(_noise(100, 1, mean=0.001))
    after = _days([1.0] * 10, START + timedelta(days=100))  # after the portfolio's last day
    assert pf.marginal(port, after, 1.0) == pytest.approx(0.0, abs=1e-12)


def test_live_needs_exactly_one_live_portfolio() -> None:
    one = _portfolio(["a"])
    reg = SimpleNamespace(portfolios={"pool": one, "old": _portfolio(["a"], PRELIVE, pid="old")})
    assert pf.live(reg) is one
    assert pf.live(SimpleNamespace(portfolios={})) is None
    two = {"pool": one, "other": _portfolio(["a"], pid="other")}
    assert pf.live(SimpleNamespace(portfolios=two)) is None


def test_risk_per_member_reads_a_pools_sizes() -> None:
    pool = _portfolio(["a", "b", "c"], sizes={"a": 0.5, "b": 0.1, "c": 1.0})
    vols = {"a": 0.04, "b": 0.3, "c": 0.01}  # risks 0.02, 0.03, 0.01
    assert pf.risk_per_member(pool, vols, 0.05) == pytest.approx(0.02)


def test_risk_per_member_without_sizes_splits_the_portfolios_volatility() -> None:
    plain = _portfolio(["a", "b", "c", "d"])
    assert pf.risk_per_member(plain, {"a": 0.1}, 0.04) == pytest.approx(0.02)
    unsized = _portfolio(["a", "b", "c", "d"], sizes={"x": 1.0})  # sizes for no member here
    assert pf.risk_per_member(unsized, {"a": 0.1}, 0.04) == pytest.approx(0.02)


def test_size_of_a_member_is_its_own_and_of_another_equal_risk() -> None:
    pool = _portfolio(["a"], sizes={"a": 0.7})
    assert pf.size_of("a", pool, 0.5, 0.02) == 0.7
    assert pf.size_of("b", pool, 0.1, 0.02) == pytest.approx(0.2)
    assert pf.size_of("b", pool, None, 0.02) is None
    assert pf.size_of("b", _portfolio(["a"]), 0.1, 0.02) == pytest.approx(0.2)
    bare = SimpleNamespace(id="bare", holdings=[SimpleNamespace(strategy="a")])  # no pool field
    assert pf.size_of("b", bare, 0.1, 0.02) == pytest.approx(0.2)
    assert pf.risk_per_member(bare, {"a": 0.1}, 0.04) == pytest.approx(0.04)


def test_without_takes_a_members_part_out() -> None:
    got = pf.without({START: 0.05, START + timedelta(days=1): 0.02}, {START: 0.1}, 0.5)
    assert got == {START: pytest.approx(0.0), START + timedelta(days=1): pytest.approx(0.02)}


def test_fit_of_a_member_compares_it_with_the_rest() -> None:
    a = _days(_noise(1000, 1, mean=0.002))
    b = _days(_noise(1000, 2, mean=0.002))
    port = {d: a[d] + b[d] for d in a}
    pool = _portfolio(["a", "b"], sizes={"a": 1.0, "b": 1.0})
    got = pf.fit("a", a, pool, pf.Base(port), 0.02)
    assert got.member and got.portfolio == "pool"
    assert got.correlation == pytest.approx(pf.weekly_correlation(a, b))  # the rest is b
    assert got.marginal < 0  # taking out an earning, independent member lowers the ratio
    assert got.marginal == pytest.approx(pf.marginal(port, a, -1.0))  # its own size, taken out


def test_fit_of_another_strategy_adds_it() -> None:
    port = _days(_noise(1000, 1, mean=0.002))
    other = _days(_noise(1000, 3, mean=0.002))
    got = pf.fit("x", other, _portfolio(["a"]), pf.Base(port), 0.01)
    assert not got.member
    assert got.marginal is not None and got.marginal > 0
    assert got.correlation == pytest.approx(pf.weekly_correlation(other, port))


def test_fit_with_no_volatility_has_no_marginal() -> None:
    port = _days(_noise(1000, 1))
    got = pf.fit("x", {START: 0.01}, _portfolio(["a"]), pf.Base(port), 0.01)
    assert got.marginal is None and got.correlation is None


def _record(days: dict[date, float]) -> SimpleNamespace:
    """A recorded backtest with ``series`` and ``bills``, as ``backtests.Recorded`` gives."""
    series = [(f"{d.isoformat()}T00:00:00+00:00", v, 0.0) for d, v in sorted(days.items())]
    return SimpleNamespace(series=series, bills=[0.0] * len(series))


def _registry(portfolio: Any, ids: list[str]) -> SimpleNamespace:
    """A registry with the portfolio and the strategies, by id."""
    return SimpleNamespace(portfolios={portfolio.id: portfolio},
                           strategies={i: SimpleNamespace(id=i) for i in ids})  # fmt: skip


def test_fits_reads_every_recorded_strategy(monkeypatch: pytest.MonkeyPatch) -> None:
    a, b = _days(_noise(800, 1, 0.002)), _days(_noise(800, 2, 0.002))
    c = _days(_noise(800, 3, 0.002))
    pool = _portfolio(["a", "b"], sizes={"a": 1.0, "b": 1.0})
    records = {"a": _record(a), "b": _record(b), "c": _record(c), "empty": _record({})}
    seen: list[Path] = []

    def portfolio_record(unit: Any, registry: Any, folder: Path) -> Any:
        seen.append(folder)
        return _record({d: a[d] + b[d] for d in a})

    monkeypatch.setattr(pf, "load_portfolio", portfolio_record)
    monkeypatch.setattr(pf, "load", lambda unit, folder: records.get(unit.id))
    got = pf.fits(_registry(pool, ["a", "b", "c", "empty", "none"]), Path("bt"))
    assert seen == [Path("bt") / "portfolios"]
    assert set(got) == {"a", "b", "c"}  # no series and no record are left out
    assert got["a"].member and not got["c"].member
    assert got["c"].marginal is not None and got["c"].marginal > 0
    risk = statistics.median([pf.yearly_volatility(a), pf.yearly_volatility(b)])  # sizes of 1
    want = pf.Base({d: a[d] + b[d] for d in a}).marginal(c, risk / pf.yearly_volatility(c))
    assert got["c"].marginal == pytest.approx(want)


def test_fits_without_sizes_splits_the_portfolios_risk(monkeypatch: pytest.MonkeyPatch) -> None:
    a, b = _days(_noise(800, 1, 0.002)), _days(_noise(800, 2, 0.002))
    c = _days(_noise(800, 3, 0.002))
    port = {d: 0.5 * a[d] + 0.5 * b[d] for d in a}
    records = {"a": _record(a), "b": _record(b), "c": _record(c)}
    monkeypatch.setattr(pf, "load_portfolio", lambda unit, registry, folder: _record(port))
    monkeypatch.setattr(pf, "load", lambda unit, folder: records.get(unit.id))
    got = pf.fits(_registry(_portfolio(["a", "b"]), ["a", "b", "c"]), Path("bt"))
    risk = pf.yearly_volatility(port) / math.sqrt(2)
    want = pf.Base(port).marginal(c, risk / pf.yearly_volatility(c))
    assert got["c"].marginal == pytest.approx(want)


def test_fits_is_empty_with_no_live_portfolio_or_record(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pf, "load", lambda unit, folder: _record(_days(_noise(100, 1))))
    assert pf.fits(_registry(_portfolio(["a"], PRELIVE), ["a"]), Path("bt")) == {}
    monkeypatch.setattr(pf, "load_portfolio", lambda unit, registry, folder: None)
    assert pf.fits(_registry(_portfolio(["a"]), ["a"]), Path("bt")) == {}
    monkeypatch.setattr(pf, "load_portfolio", lambda unit, registry, folder: _record({}))
    assert pf.fits(_registry(_portfolio(["a"]), ["a"]), Path("bt")) == {}


def test_ranked_keeps_outside_kept_strategies_largest_first() -> None:
    def f(marginal: float | None, member: bool = False) -> pf.Fit:
        return pf.Fit("pool", 0.1, marginal, member)

    found = {"low": f(0.01), "high": f(0.05), "tie-b": f(0.03), "tie-a": f(0.03),
             "member": f(0.2, member=True), "rejected": f(0.3), "none": f(None)}  # fmt: skip
    verdicts = {s: "candidate" for s in found} | {"rejected": "rejected", "high": "paper trade"}
    got = [s for s, _ in pf.ranked(found, verdicts)]
    assert got == ["high", "tie-a", "tie-b", "low"]
    assert [s for s, _ in pf.ranked(found, verdicts, count=2)] == ["high", "tie-a"]


def test_the_pages_show_each_strategys_figures(root, tmp_path, monkeypatch):  # noqa: F811
    member, outside = pf.Fit("mix", 0.12, -0.05, True), pf.Fit("mix", None, 0.04, False)
    monkeypatch.setattr(
        pf, "fits", lambda registry, folder, days: {"pair": member, "hold-a": outside}
    )
    monkeypatch.setattr(pf, "ranked", lambda found, verdicts: [("hold-a", found["hold-a"])])
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(
        site.units_section(root, None, backtests=tmp_path / "none"),))  # fmt: skip
    pair = (out / "strategies" / "pair.html").read_text()
    assert "With the live portfolio" in pair and "A member of" in pair
    assert "rest of the portfolio is +0.12" in pair and "Taking it out" in pair
    assert "by -0.05" in pair
    hold = (out / "strategies" / "hold-a.html").read_text()
    assert "unknown (fewer than 52 common weeks)" in hold
    assert "Added at equal risk, it changes the portfolio's Sharpe ratio by +0.04" in hold
    index = (out / "strategies" / "index.html").read_text()
    assert "What each strategy adds to the live portfolio" in index and "+0.040" in index
    for other in (unit_index.BEST, unit_index.NEWEST):  # the index's other pages have no table
        assert "What each strategy adds" not in (out / "strategies" / f"{other}.html").read_text()


def test_a_page_with_no_figures_has_no_section(root, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setattr(pf, "fits", lambda registry, folder, days: {
        "pair": pf.Fit("mix", 0.1, None, False)})  # fmt: skip
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(
        site.units_section(root, None, backtests=tmp_path / "none"),))  # fmt: skip
    assert "With the live portfolio" not in (out / "strategies" / "hold-a.html").read_text()
    pair = (out / "strategies" / "pair.html").read_text()
    assert "can't be computed" in pair
    assert "What each strategy adds" not in (out / "strategies" / "index.html").read_text()


def test_base_correlation_matches_the_weekly_correlation_on_its_calendar() -> None:
    port, other = _days(_noise(500, 1)), _days(_noise(500, 2))
    assert pf.Base(port).correlation(other) == pytest.approx(pf.weekly_correlation(other, port))


def test_base_correlation_needs_enough_weeks_and_a_spread() -> None:
    base = pf.Base(_days(_noise(500, 1)))
    assert base.correlation(_days(_noise(7 * 40, 2))) is None  # about 40 common weeks
    assert base.correlation(_days(_noise(7 * pf.MIN_WEEKS, 2))) is not None
    assert base.correlation(_days([0.0] * 500)) is None
    assert pf.Base(_days([0.0] * 500)).correlation(_days(_noise(500, 2))) is None


def test_base_leaves_out_days_outside_its_calendar() -> None:
    base = pf.Base(_days([0.01, -0.01, 0.02]))
    values, present = base.on_calendar({START - timedelta(days=1): 9.0, START: 0.5,
                                        START + timedelta(days=5): 9.0})  # fmt: skip
    assert values.tolist() == [0.5, 0.0, 0.0] and present.tolist() == [True, False, False]


def test_an_empty_base_has_no_calendar() -> None:
    base = pf.Base({})
    assert len(base.values) == 0 and base.marginal({START: 0.1}, 1.0) is None
    assert base.correlation({START: 0.1}) is None


def test_yearly_sharpe_uses_the_sample_deviation() -> None:
    values = pf.np.array([0.01, 0.02, 0.06])
    want = 0.03 / statistics.stdev([0.01, 0.02, 0.06]) * math.sqrt(pf.DAYS_A_YEAR)
    assert pf._yearly_sharpe(values) == pytest.approx(want)


def test_base_correlation_skips_the_weeks_that_the_portfolio_has_no_day_in() -> None:
    port = _days(_noise(7 * 60, 1)) | _days(_noise(7 * 60, 2), START + timedelta(days=7 * 80))
    other = _days(_noise(7 * 140, 3))  # every day, the gap of 20 weeks included
    assert pf.Base(port).correlation(other) == pytest.approx(pf.weekly_correlation(other, port))


def test_the_weekly_matrix_has_each_week_once_and_nan_where_a_strategy_has_none() -> None:
    monday = date(2020, 1, 6)
    a = {monday: 0.01, monday + timedelta(days=6): 0.02, monday + timedelta(days=14): 0.05}
    b = {monday + timedelta(days=7): 0.03}
    found = pf.weekly_matrix({"a": a, "b": b, "c": {}})
    nan = math.nan
    want = [[0.03, nan, 0.05], [nan, 0.03, nan], [nan, nan, nan]]  # the oldest week first
    assert found == pytest.approx(np.array(want), nan_ok=True)
    assert pf.weekly_matrix({}).shape == (0, 0)


def test_the_section_draws_the_map_from_the_records_it_read(
    root: Path,  # noqa: F811
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The figures and the map share one read of the records (#4987)."""
    read = {"flip": _days([0.01, 0.02])}
    asked: dict[str, Any] = {}
    monkeypatch.setattr(pf, "strategy_days", lambda registry, folder: read)
    monkeypatch.setattr(pf, "fits", lambda registry, folder, days: asked.update(fits=days) or {})
    monkeypatch.setattr(strategy_map, "chart", lambda *args: asked.update(chart=args) or "map")
    written: dict[str, Any] = {}
    site.units_section(root, None, tmp_path / "backtests")(
        lambda rel, template, **context: written.setdefault(rel, context)
    )
    rows, tickers, ids, returns = asked["chart"]
    assert asked["fits"] is read and ids == ["flip"] and returns.shape == (1, 1)
    assert {type(r) for r in rows} == {unit_index.Row} and "AAA" in tickers
    assert written["index.html"]["mapped"] == "map"
