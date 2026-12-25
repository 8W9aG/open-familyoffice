"""The figures of a write-up's Result line, brought up to date from the record (#4252)."""

import math

import pytest

from open_familyoffice.site import result_line
from open_familyoffice.site.result_line import refresh, unread_ratios

RECORD = {
    "start": "2001-01-01T00:00:00+00:00",
    "end": "2003-01-01T00:00:00+00:00",
    "periods": 12345,
    "strategy, net": {"a year": -0.051, "sharpe": -0.114, "max drawdown": -0.3149},
    "buy and hold": {"a year": 0.0724, "sharpe": 0.4242, "max drawdown": -0.5051},
    "1/N": {"a year": 0.0612, "sharpe": 0.3131, "max drawdown": -0.4041},
    "metrics": {"dsr": 0.8765},
    "bills": [0.1, 0.1],
    "out of sample": {"after": {"sharpe": -0.777, "periods": 1750}},
}


@pytest.mark.parametrize(
    ("old", "new"),
    [
        (  # the usual form: every figure moves, and the words stay
            "Sharpe +0.73 against SPY's +0.10 from 1999 to 2026, with a drawdown of 9% "
            "against 8%; rejected.",
            "Sharpe -0.11 against SPY's +0.42 from 2001 to 2003, with a drawdown of 31% "
            "against 51%; rejected.",
        ),
        (  # against bills: their return is compounded from the record's bills
            "Sharpe +0.7 and +6.2% a year, against bills' +2.6% a year, from 1999 to 2026; x.",
            "Sharpe -0.1 and -5.1% a year, against bills' +10.0% a year, from 2001 to 2003; x.",
        ),
        (  # 1/N is the 1/N run, and the second name is then the benchmark
            "Sharpe +0.73 against 1/N's +0.10 and SPY's +0.20, with a drawdown of 9% against "
            "8% and 7%; x.",
            "Sharpe -0.11 against 1/N's +0.31 and SPY's +0.42, with a drawdown of 31% against "
            "40% and 51%; x.",
        ),
        (
            "Sharpe +0.73 against SPY's +0.10 and 1/N's +0.20; x.",
            "Sharpe -0.11 against SPY's +0.42 and 1/N's +0.31; x.",
        ),
        (  # the owner after the figure, which the return and the drawdown then share
            "Net Sharpe +0.73 vs. +0.10 for 1/N (1999–2026), +14.0% a year vs. +13.1%, "
            "max drawdown −33.9% vs. −38.1%, DSR 0.99; x.",
            "Net Sharpe −0.11 vs. +0.31 for 1/N (2001–2003), −5.1% a year vs. +6.1%, "
            "max drawdown −31.5% vs. −40.4%, DSR 0.88; x.",
        ),
        (  # the ratio's owner, not the return's, is the drawdown's
            "Sharpe +0.73 against 1/N's +0.10, +1% a year against SPY's +2%, with a drawdown "
            "of 9% against 8%; x.",
            "Sharpe -0.11 against 1/N's +0.31, -5% a year against SPY's +7%, with a drawdown "
            "of 31% against 40%; x.",
        ),
        (  # all of the unit's figures, then all of the benchmark's
            "Across 9,999 days (9,999 days), +1.00%/yr (Sharpe +0.020, DSR 0.540, max drawdown "
            "-36.6%) versus +9.51%/yr (Sharpe +0.392, max drawdown -95.4%) for buy-and-hold; x.",
            "Across 9,999 days (12,345 days), -5.10%/yr (Sharpe -0.114, DSR 0.876, max drawdown "
            "-31.5%) versus +7.24%/yr (Sharpe +0.424, max drawdown -50.5%) for buy-and-hold; x.",
        ),
        (  # a second figure with no "against" before it is not the benchmark's
            "Sharpe +0.73 in all, Sharpe +0.55 at first; x.",
            "Sharpe -0.11 in all, Sharpe +0.55 at first; x.",
        ),
        (  # the first figure already has its benchmark, so a later one is not the benchmark's
            "Sharpe +0.73 against SPY's +0.10, against a parent of Sharpe +0.55; x.",
            "Sharpe -0.11 against SPY's +0.42, against a parent of Sharpe +0.55; x.",
        ),
        (
            "Sharpe +0.73 with a 9% drawdown against 8%; x.",
            "Sharpe -0.11 with a 31% drawdown against 51%; x.",
        ),
        (
            "A 9.0% drawdown vs. a hold's 7.0% drawdown; x.",
            "A 31.5% drawdown vs. a hold's 50.5% drawdown; x.",
        ),
        (
            "The pair lost 4.0% a year over 77 days; x.",
            "The pair lost 5.1% a year over 12345 days; x.",
        ),
        (
            "Post-build Sharpe ratio of −1.44 over 1,749 periods after 2001-01-01; x.",
            "Post-build Sharpe ratio of −0.78 over 1,750 periods after 2001-01-01; x.",
        ),
    ],
)  # fmt: skip
def test_each_figure_takes_the_records_number(old, new):
    assert refresh(old, RECORD) == new
    assert refresh(new, RECORD) == new


def test_a_figure_that_rounds_to_the_record_keeps_its_text():
    record = RECORD | {"strategy, net": {"sharpe": 0.125, "a year": -0.0004, "max drawdown": -0.5}}
    for line in ("Sharpe +0.12; x.", "Sharpe +0.13; x.", "+0.0% a year; x.", "−0.0% a year; x."):
        assert refresh(line, record) == line
    assert refresh("Sharpe +0.14; x.", record) == "Sharpe +0.12; x."


def test_an_unsigned_figure_stays_unsigned_and_commas_stay():
    record = RECORD | {"strategy, net": {"sharpe": 1234.5, "a year": 12.5}}
    assert (
        refresh("Sharpe 1.0 and 1,000% a year; x.", record) == "Sharpe 1234.5 and 1,250% a year; x."
    )


@pytest.mark.parametrize("owner", ["the parent's", "the baseline's"])
def test_another_units_figures_stay_and_are_reported(owner):
    line = f"Sharpe -0.11 against {owner} +0.99, with a drawdown of 31% against 9%; x."
    assert refresh(line, RECORD) == line
    assert unread_ratios(line, RECORD) == ["+0.99"]


def test_a_second_benchmark_that_the_record_does_not_name_stays_and_is_reported():
    line = "Sharpe -0.11 against SPY's +0.42 and QQQ's +0.99; x."
    assert refresh(line, RECORD) == line
    assert unread_ratios(line, RECORD) == ["+0.99"]


def test_without_a_1_over_n_run_the_benchmark_is_the_equal_weights():
    record = {k: v for k, v in RECORD.items() if k != "1/N"}
    line = "Sharpe -0.11 against {} +0.10; x."
    for owner in ("1/N's", "the equal-weight book's"):
        assert refresh(line.format(owner), record) == line.format(owner).replace("+0.10", "+0.42")


def test_unread_ratios_lists_what_no_pattern_reads():
    line = "Sharpe -0.11 from 2001 to 2003, and +1.96 since, p = 0.03, +4.55% then; x."
    assert unread_ratios(line, RECORD) == ["+1.96"]
    assert unread_ratios("Sharpe -0.11 against SPY's +0.42; x.", RECORD) == []


@pytest.mark.parametrize("value", [math.nan, None])
def test_a_ratio_that_the_record_has_no_number_for_stays_and_is_reported(value):
    record = RECORD | {"strategy, net": {"sharpe": value}}
    line = "Sharpe +0.73, +3.3% a year; x."
    assert refresh(line, record) == line
    assert unread_ratios(line, record) == ["+0.73"]


def test_a_record_with_only_a_few_keys_changes_nothing():
    line = ("Sharpe +0.73 and +1.0% a year, against bills' +2.0% a year, from 1999 to 2026, "
            "DSR 0.5 over 77 days; x.")  # fmt: skip
    for record in ({}, {"bills": [], "out of sample": None}, {"out of sample": {"after": None}}):
        assert refresh(line, record) == line


TEXT = (
    "# S\n\nSharpe +0.73; x.\n\n## In brief\n\n- **Claim:** a.\n- **Rule:** b.\n"
    "- **Result:** Sharpe +0.73; x.\n\n## Body\n\nSharpe +0.73; x. São Paulo.\n"
)


@pytest.fixture
def note(tmp_path):
    path = tmp_path / "registry" / "strategies" / "s.md"
    path.parent.mkdir(parents=True)
    path.write_text(TEXT, encoding="utf-8")
    return path


def test_refresh_unit_changes_only_the_result_line(note, tmp_path):
    assert result_line.refresh_unit("strategies", "s", RECORD, tmp_path / "backtests") is True
    want = TEXT.replace("- **Result:** Sharpe +0.73", "- **Result:** Sharpe -0.11")
    assert note.read_text(encoding="utf-8") == want
    assert result_line.refresh_unit("strategies", "s", RECORD, tmp_path / "backtests") is False


@pytest.mark.parametrize("text", ["# S\n\nA thesis.\n", TEXT.replace("- **Rule:** b.\n", "")])
def test_refresh_unit_leaves_a_draft_with_no_whole_summary(note, tmp_path, text):
    note.write_text(text, encoding="utf-8")
    assert result_line.refresh_unit("strategies", "s", RECORD, tmp_path / "backtests") is False
    assert note.read_text(encoding="utf-8") == text


def test_refresh_unit_of_a_unit_with_no_writeup_does_nothing(tmp_path):
    assert result_line.refresh_unit("portfolios", "none", RECORD, tmp_path / "backtests") is False
    assert list(tmp_path.iterdir()) == []
