"""Tests of the experiments and the figures of the open-sized news paper (#2092)."""

# Reads data: backtests, papers/news-volatility-open-to-open

from __future__ import annotations

import math
import random
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import newsvol_experiments as nx  # noqa: E402
import newsvol_figures as nf  # noqa: E402

from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.costs.matching import Trade  # noqa: E402
from open_familyoffice.evaluation.runs import Run  # noqa: E402
from open_familyoffice.evaluation.stats.metrics import eta  # noqa: E402
from open_familyoffice.site.labels import periods_a_year, rho_of  # noqa: E402

TIMES = ("2024-12-30T14:30:00+00:00", "2024-12-31T14:30:00+00:00", "2025-01-02T14:30:00+00:00")


def _run(returns: tuple[float, ...], held: tuple[dict[str, float], ...]) -> Run:
    """A run of three days with two fills."""
    trades = (Trade("A", date(2024, 12, 30), 10.0, 20.0, 1.0),
              Trade("A", date(2024, 12, 31), -5.0, 20.0, 1.0))  # fmt: skip
    return Run(TIMES, returns, 0.1, 2.0, trades, False, held, (0.0, 0.0, 0.0), 0.5)


A = _run((0.01, -0.02, 0.01), ({"A": 0.5}, {"A": 0.5, "B": 0.25}, {"A": 0.25}))
B = _run((0.02, -0.02, 0.03), ({"A": 0.5}, {"A": 0.25, "B": 0.5}, {"A": 0.5, "C": 0.25}))


def test_measures_are_over_the_bills_and_the_drawdown_is_negative() -> None:
    """With bills equal to the mean return, the Sharpe and Sortino ratios are 0."""
    got = nx.measures([0.10, -0.50, 0.40, 0.0], [0.0] * 4)
    assert got["total"] == pytest.approx(1.1 * 0.5 * 1.4 - 1)
    assert got["a year"] == pytest.approx((1 + got["total"]) ** 63 - 1)
    assert got["max drawdown"] == pytest.approx(-0.5)
    flat = nx.measures([0.01, -0.01, 0.01, -0.01], [0.001] * 4)
    assert flat["sharpe"] < 0 and flat["sortino"] < 0
    assert flat["volatility"] == pytest.approx(math.sqrt(4e-4 / 3 * 252))


def test_paired_finds_a_constant_gain() -> None:
    """A book that earns 1 bp more each day, with small noise, has a gain near 1 bp."""
    rng = random.Random(1)
    a = [rng.gauss(0, 0.01) for _ in range(200)]
    b = [x + 1e-4 + rng.gauss(0, 1e-5) for x in a]
    got = nx.paired(a, b, [0.0] * 200, reps=200, test_reps=19)
    assert got["mean bp"] == pytest.approx(1.0, abs=0.05)
    assert got["t"] == pytest.approx(got["mean bp"] / got["se bp"])
    assert got["sharpe"] > 0
    low, high = got["sharpe interval"]
    assert 0 < low < got["sharpe"] < high
    assert 0 < got["sharpe p"] <= 0.1
    assert got["max drawdown"] > 0  # the better book falls less
    assert got["correlation"] > 0.99
    # The order of the books sets the sign.
    back = nx.paired(b, a, [0.0] * 200, reps=200, test_reps=19)
    assert back["sharpe"] == pytest.approx(-got["sharpe"])


def test_breakeven_is_where_the_line_reaches_zero() -> None:
    """A mean gain of 2 bp that falls by 1 bp at a cost of 10 bp ends at 20 bp."""
    rng = random.Random(3)
    free = [2e-4 + rng.gauss(0, 1e-4) for _ in range(300)]
    mean = sum(free) / 300
    got = nx.breakeven(free, [x - mean / 2 for x in free], 10, reps=200)
    assert got["cost bp"] == pytest.approx(20)
    assert got["interval"][0] < 20 < got["interval"][1] < 25
    # With no extra trades, the difference never falls, so no cost ends the gain.
    assert nx.breakeven(free, [x + 1e-5 for x in free], 10, reps=50)["interval"][1] == math.inf


def test_falls_counts_a_loss_on_the_first_day() -> None:
    """The peak starts at the wealth of 1, so a first loss is a drawdown."""
    assert nx._falls(nx.np.array([[-0.1, 0.05]]))[0] == pytest.approx(-0.1)


def test_book_gap_sums_every_ticker_of_either_book() -> None:
    """The gaps are 0, then 0.25 + 0.25, then 0.25 + 0.25."""
    got = nx.book_gap(A, B)
    assert got["mean gap"] == pytest.approx(1 / 3)
    assert got["gross, baseline"] == pytest.approx(0.5)
    assert got["gross, news"] == pytest.approx(2 / 3)


def test_monthly_sums_and_yearly_means_split_at_the_new_year() -> None:
    """The daily differences are 100, 0 and 200 bp."""
    assert nx.monthly(TIMES, A.returns, B.returns) == [
        ["2024-12", pytest.approx(100)], ["2025-01", pytest.approx(300)]]  # fmt: skip
    assert nx.yearly(TIMES, A.returns, B.returns) == [
        ["2024", 2, pytest.approx(50)], ["2025", 1, pytest.approx(200)]]  # fmt: skip


def test_remembered_asks_the_rule_once_a_time_and_gives_a_copy() -> None:
    """A caller that changes the shares doesn't change the next answer."""
    asked: list[datetime] = []

    def rule(_data: Any, now: datetime) -> dict[str, float]:
        """Record the time, and hold A."""
        asked.append(now)
        return {"A": 1.0}

    read, now = nx.remembered(rule), datetime(2025, 1, 2, tzinfo=UTC)
    read(None, now)["A"] = 0.0
    assert read(None, now) == {"A": 1.0}
    assert asked == [now]


@pytest.mark.parametrize(
    ("stage", "spread", "fee", "margin"),
    [("free", False, 0.0, 0.0), ("flat 10", False, 2.0, 0.0), ("spread", True, 0.0, 0.0),
     ("commission", True, 1.0, 0.0), ("net", True, 1.0, 0.015)],
)  # fmt: skip
def test_setup_adds_one_cost_at_a_time(stage: str, spread: bool, fee: float, margin: float) -> None:
    """A fill of 100 shares at 20 pays IBKR's 1.00 minimum, or 2.00 at a flat 10 bp."""
    from dataclasses import make_dataclass

    market = make_dataclass("M", ["spreads"])({"A": {"2025-01": 0.001}})
    got, venue = nx.setup(stage, market, VENUES["ibkr-us-stocks"])
    assert bool(got.spreads["A"]) is spread
    assert venue.fee(20.0, 100.0, False) == pytest.approx(fee)
    assert venue.margin_spread == margin


def test_row_gives_the_costs_as_shares_of_the_capital_and_of_the_value_traded() -> None:
    """The run paid 2 on 300 traded, with a capital of 1,000."""
    got = nx.row("x", "net", 1000.0, A)
    assert got["costs"] == pytest.approx(0.002)
    assert got["financing"] == pytest.approx(0.0005)
    assert got["mean fill"] == pytest.approx(150)
    assert got["cost bp of value traded"] == pytest.approx(2 / 300 * 1e4)
    assert got["mean gross"] == pytest.approx(0.5)
    assert (got["start"], got["end"], got["fills"]) == ("2024-12-30", "2025-01-02", 2)


def test_compare_pairs_each_baseline_run_with_the_news_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each stage gives four rows, and the news run alone gives none."""
    monkeypatch.setattr(nx, "paired", lambda a, b, bills: {"mean bp": sum(b) - sum(a)})
    runs = {(nx.BASELINE, "net", 1.0): A, (nx.NEWS, "net", 1.0): B}
    rows = nx.compare(runs)
    assert [r["experiment"] for r in rows] == ["paired", "books", "monthly", "yearly"]
    assert rows[0]["mean bp"] == pytest.approx(0.03)
    assert all(r["stage"] == "net" and r["capital"] == 1.0 for r in rows)
    baseline, news = nx.PAIRS["hold"]
    rows = nx.compare({(baseline, "net", 1.0): A, (news, "net", 1.0): B, **runs}, baseline, news)
    assert len(rows) == 4 and rows[0]["mean bp"] == pytest.approx(0.03)


def test_across_pairs_each_strategy_with_its_twin_of_the_other_target(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The baselines are compared, and so are the strategies with the news count."""
    monkeypatch.setattr(nx, "paired", lambda a, b, bills: {"mean bp": sum(b) - sum(a)})
    (old, old_news), (new, new_news) = nx.PAIRS["range"], nx.PAIRS["hold"]
    runs = {(old, "net", 1.0): A, (new, "net", 1.0): B, (old_news, "net", 1.0): B,
            (new_news, "net", 1.0): A}  # fmt: skip
    rows = nx.across(runs, "net", 1.0)
    assert [r["role"] for r in rows] == ["baseline", "news"]
    assert rows[0]["mean bp"] == pytest.approx(0.03) and rows[1]["mean bp"] == pytest.approx(-0.03)
    assert all(r["experiment"] == "target" and r["stage"] == "net" for r in rows)


def test_crossing_is_on_the_line_between_the_two_points() -> None:
    """From 0.3 at 10 to -0.1 at 20, the line crosses zero at 17.5."""
    assert nf.crossing([(0, 0.5), (10, 0.3), (20, -0.1)]) == pytest.approx(17.5)
    with pytest.raises(ValueError, match="does not reach zero"):
        nf.crossing([(0, 0.5), (10, 0.3)])


def test_the_papers_net_rows_are_the_recorded_backtests() -> None:
    """The second paper's rerun describes the four runs in ``backtests/``.

    Both papers are frozen. Their results files describe records with three leaked prices on
    2026-12-08 (#2842). The rerun replaces those records, and the addenda say so.
    """
    import json

    lines = [json.loads(line) for line in nx.RERUN.read_text().splitlines()]
    for name in (*nx.PAIRS["range"], *nx.PAIRS["hold"]):
        saved = json.loads((ROOT / "backtests" / f"{name}.json").read_text())
        row = next(r for r in lines if r["experiment"] == "run" and r["name"] == name
                   and r["stage"] == "net" and r["capital"] == nf.CAPITAL)  # fmt: skip
        assert row["periods"] == saved["periods"]
        # The paper's Sharpe ratio is scaled by √q, as the first paper's is. A record from
        # protocol 9 is scaled by Lo's η(q) at its ρ̂₁ (#2745): undo that.
        per_year = periods_a_year(saved["periods"], saved["start"], saved["end"])
        root_q = saved["strategy, net"]["sharpe"] * math.sqrt(per_year)
        root_q /= eta(per_year, rho_of(saved["metrics"]))
        # The record's periods a year come from its calendar span: 251.2 for a span that ends
        # on a Monday (#3118). The row counts 252. Protocol 15 (#3492) also adds square-root
        # price impact (Y = 0.5), which lowers net Sharpe by ~1.1% against the frozen Y = 0 rerun.
        assert row["sharpe"] == pytest.approx(root_q, rel=2e-2)
        assert row["max drawdown"] == pytest.approx(
            saved["strategy, net"]["max drawdown"], abs=1e-3
        )
        assert row["costs"] == pytest.approx(saved["metrics"]["costs"], abs=1e-3)
