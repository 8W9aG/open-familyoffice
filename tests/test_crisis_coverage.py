"""Which crisis windows a run covers, so a calm sample says so (#557)."""

from datetime import UTC, date, datetime, timedelta

from open_familyoffice.evaluation.stats import stress


def _months(first, last):
    """An ISO 8601 time at each month's start from ``first`` to ``last``."""
    out, d = [], first
    while d <= last:
        out.append(datetime(d.year, d.month, 1, tzinfo=UTC).isoformat())
        d = (d.replace(day=1) + timedelta(days=32)).replace(day=1)
    return tuple(out)


def test_a_run_over_2008_covers_that_window_and_names_the_ones_it_misses():
    check = stress.coverage(_months(date(2007, 1, 1), date(2010, 12, 1)))
    assert check.name == "crisis windows"
    assert check.passed
    expected = "it covers the financial crisis, but not LTCM and Russia, the Covid crash"
    assert check.reason == f"a warning that doesn't change the verdict (#557): {expected}"


def test_a_calm_run_covers_none_and_says_its_downside_numbers_saw_no_crisis():
    check = stress.coverage(_months(date(2010, 1, 1), date(2019, 12, 1)))
    assert not check.passed
    assert check.reason.endswith("it covers none of the crisis windows (LTCM and Russia, the "
                                 "financial crisis, the Covid crash), so its Sortino ratio, "
                                 "CVaR and drawdown come from a sample with no crisis")  # fmt: skip


def test_a_run_over_every_window_names_them_all_and_the_edges_count():
    check = stress.coverage(_months(date(1997, 1, 1), date(2021, 1, 1)))
    assert check.passed and check.reason.endswith(
        "it covers LTCM and Russia, the financial crisis, the Covid crash"
    )
    edge = stress.coverage(("2020-04-30T20:00:00+00:00",))  # the Covid window's last day
    assert edge.passed and "the Covid crash" in edge.reason
    after = stress.coverage(("2020-05-01T00:00:00+00:00",))
    assert not after.passed
