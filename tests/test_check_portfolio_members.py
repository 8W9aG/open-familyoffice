"""``scripts/check_portfolio_members.py``: a sleeve against its strategy's own record (#4880)."""

# Reads data: backtests, scripts/portfolio_members.yaml, units

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_portfolio_members as check  # noqa: E402

from open_familyoffice import units  # noqa: E402

BILL = 0.0001
ALLOWED = check.listed()


def _days(returns, first=1):
    return {f"2024-01-{first + i:02d}": (r, BILL) for i, r in enumerate(returns)}


def _write(folder, name, times, returns, members=None):
    kept = {"series": [[t, r, 0.0] for t, r in zip(times, returns, strict=True)],
            "bills": [BILL] * len(times)}  # fmt: skip
    path = folder / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(kept | ({"members": members} if members else {})), encoding="utf-8")


@pytest.mark.parametrize("portfolio", sorted(units.load().portfolios))
def test_every_sleeve_agrees_with_its_strategy_s_own_record_or_is_listed(portfolio):
    assert check.problems(portfolio, check.gaps(portfolio), ALLOWED) == []


def test_every_listed_sleeve_has_a_registered_portfolio_and_a_reason():
    assert {p for p, _ in ALLOWED} <= set(units.load().portfolios)
    assert all(entry["reason"].strip() for entry in ALLOWED.values())


def test_a_day_compounds_its_periods_and_a_record_may_have_no_bills():
    times = ["2024-01-01T15:00:00+00:00", "2024-01-01T16:00:00+00:00", "2024-01-02T15:00:00+00:00"]
    days = check.by_day(times, [0.1, 0.1, -0.5], [0.01, 0.01, 0.0])
    assert days["2024-01-01"] == pytest.approx((0.21, 0.0201))
    assert days["2024-01-02"] == pytest.approx((-0.5, 0.0))
    assert check.by_day(times[:1], [0.1], [])["2024-01-01"] == pytest.approx((0.1, 0.0))


def test_a_sleeve_in_bills_while_its_strategy_is_invested_is_opposite_each_day():
    """A series that is missing from the portfolio's store gives a sleeve of bills (#3527)."""
    own = _days([0.01, -0.02, 0.01, 0.03])
    assert check.gap(_days([BILL] * 4), own) == check.Gap(4, 4, 4)
    assert check.gap(own, _days([BILL] * 4)) == check.Gap(4, 4, 4)  # and the reverse


def test_a_rule_that_trades_a_day_apart_differs_but_is_not_opposite():
    own = _days([BILL, 0.01, 0.02, BILL, BILL])
    late = _days([BILL, BILL, 0.02, 0.01, BILL])
    assert check.gap(late, own) == check.Gap(5, 2, 0)


def test_two_books_that_are_both_invested_differ_but_are_not_opposite():
    """The corrected filings gave pead-sp100-sue other companies, not other days (#4857)."""
    assert check.gap(_days([0.01, 0.02]), _days([0.02, 0.01])) == check.Gap(2, 2, 0)


def test_only_the_shared_days_count_and_a_small_difference_does_not():
    assert check.gap(_days([0.01, 0.02]), _days([0.02, 0.05], first=2)) == check.Gap(1, 0, 0)
    assert check.gap(_days([0.0101]), _days([0.01])) == check.Gap(1, 0, 0)


@pytest.mark.parametrize(("gap", "over"), [
    (check.Gap(100, 5, 3), False), (check.Gap(100, 6, 0), True), (check.Gap(100, 4, 4), True),
])  # fmt: skip
def test_a_sleeve_is_over_when_either_measure_is_above_its_limit(gap, over):
    assert gap.over() is over


def test_a_listed_sleeve_fails_over_its_own_limits_and_when_it_needs_no_entry():
    allowed = {("p", "a"): {"opposite": 10, "differing": 0.2, "reason": "r"}}

    def lines(gap, listed=allowed):
        return check.problems("p", {"a": gap}, listed)

    bad = check.Gap(100, 15, 8)
    assert lines(bad) == []
    assert "Rerun the one that is stale" in lines(bad, {})[0]
    assert "over its limits" in lines(check.Gap(100, 21, 8))[0]
    assert "over its limits" in lines(check.Gap(100, 15, 11))[0]
    assert "remove its entry" in lines(check.Gap(100, 1, 0))[0]
    assert lines(check.Gap(100, 1, 0), {}) == []
    assert check.problems("p", {}, allowed) == [
        f"p/a: listed in scripts/{check.LISTED.name}, but not held"
    ]
    assert check.problems("other", {}, allowed) == []


def test_the_gaps_come_from_the_two_committed_records(tmp_path):
    hours = [f"2024-01-0{d}T{h}:00:00+00:00" for d in (1, 2) for h in (15, 16)]
    _write(tmp_path, "s", ["2024-01-01T00:00:00+00:00", "2024-01-02T00:00:00+00:00"], [0.21, 0.0])
    _write(tmp_path / "portfolios", "p", hours, [0.0] * 4, {"s": [0.1, 0.1, 0.3, 0.0]})
    assert check.gaps("p", tmp_path) == {"s": check.Gap(2, 1, 0)}


def test_the_command_fails_on_a_problem_and_names_it(monkeypatch, capsys):
    monkeypatch.setattr(check, "listed", dict)
    monkeypatch.setattr(check, "gaps", lambda p: {"s": check.Gap(10, 10 if p == "bad" else 0, 0)})
    assert check.main(["good"]) == 0
    assert "each sleeve of 1 portfolio(s) agrees" in capsys.readouterr().out
    assert check.main(["good", "bad"]) == 1
    assert capsys.readouterr().out.startswith("bad/s: 10 of 10 days differ")


def test_the_command_reads_every_portfolio_by_default(monkeypatch):
    seen = []
    monkeypatch.setattr(check, "listed", dict)
    monkeypatch.setattr(check, "gaps", lambda p: seen.append(p) or {})
    assert check.main([]) == 0
    assert seen == sorted(units.load().portfolios)
