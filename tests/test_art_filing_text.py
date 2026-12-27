"""What the Masterworks filings' wording gives, field by field (#1710)."""

import pytest

from open_familyoffice.art import filing_text as ft

COVER = "MASTERWORKS 013, LLC $20.00 per Class A ordinary share $1,518,000 Maximum Offering Amount "


def test_a_circular_gives_the_price_the_amount_and_the_cost():
    words = COVER + "We acquired the Painting on May 1 at an auction for $1,380,000 in cash."
    assert ft.circular(words) == {"offer_price": 20.0, "raised": 1_518_000.0,
                                  "artwork_cost": 1_380_000.0}  # fmt: skip


@pytest.mark.parametrize(
    "words",
    [
        "has agreed to purchase the Painting for HK$18,325,000 or US$1,380,000 at the rate",
        "agreed to purchase the Painting at a price of HK$14,050,000, or $1,380,000 at the rate",
        "the purchase price of approximately $1,380,000",
        "Masterworks will purchase the Artwork from a gallery for $ 1,380,000",
        "$1,380,000 of the proceeds of this Offering will be used to fund the acquisition of it",
    ],
)
def test_the_cost_has_several_wordings(words):
    assert ft.circular(COVER + words)["artwork_cost"] == 1_380_000.0


@pytest.mark.parametrize(("cost", "kept"), [
    (1_062_600, True), (1_062_599, False), (1_518_000, True), (1_518_001, False)])  # fmt: skip
def test_a_cost_outside_its_share_of_the_amount_is_another_number(cost, kept):
    words = COVER + f"purchase price of ${cost:,}"
    assert ("artwork_cost" in ft.circular(words)) is kept


def test_a_wrong_amount_does_not_hide_a_later_right_one():
    words = COVER + "purchase price of $9,000 for the frame and a purchase price of $1,400,000"
    assert ft.circular(words)["artwork_cost"] == 1_400_000.0


def test_a_supplement_states_no_terms():
    assert ft.circular("Supplement No. 1. The offering closed.") == {}
    assert ft.circular("$20.00 per Class A share") == {}
    assert ft.circular("$1,000 Maximum Offering Amount") == {}
    # The cover alone states the terms: a price deep in the text is something else.
    assert ft.circular("x" * ft.HEAD + COVER) == {}


def test_a_vault_circular_gives_each_series_its_terms():
    words = (
        "$20.00 per Class A share Series 390 Uses Amount Approximate Percentage of Gross "
        "Proceeds Acquisition of Artwork (2) $ $925,000 90.07 % Expense Allocation Payment "
        "(1) $ $102,000 9.93 % Total Proceeds $ $1,027,000 100 % Series 400 Uses Amount "
        "Acquisition of the Artwork $ 2,414,000 90.04 % Expense Allocation Payment "
        "$ 267,000 9.96 % Total Proceeds $ 2,681,000 100 %"
    )
    assert ft.series_terms(words) == {
        390: {"offer_price": 20.0, "raised": 1_027_000.0, "artwork_cost": 925_000.0},
        400: {"offer_price": 20.0, "raised": 2_681_000.0, "artwork_cost": 2_414_000.0},
    }
    assert ft.series_terms(words.replace("per Class A share", "")) == {}


def _table(cost, expense, total):
    return ft.series_terms(
        f"$20.00 per Class A share Series 7 Uses Amount Approximate Percentage Acquisition of "
        f"Artwork (1) $ {cost} 90.09 % Expense Allocation Payment (2) $ {expense} 9.91 % Total "
        f"Proceeds $ {total} 100 %")[7]  # fmt: skip


@pytest.mark.parametrize(("cost", "expense", "total", "raised", "paid"), [
    ("550,000", "61 ,000", "611 ,000", 611_000, 550_000),  # a space in an amount
    ("1,326,190.69", "145,809.31", "1,472,000", 1_472_000, 1_326_190.69),
    ("2,000,000", "220,000", "2,220,0000", 2_220_000, 2_000_000),  # a digit too many
    ("569,80 3", "62,697", "632,500", 632_500, 569_803),  # a cut cost
    ("700,000", "300,000", "2,000,000", 1_000_000, 700_000),
    ("700,000", "9", "1,000,000", 1_000_000, 700_000),  # at each end of the share, no change
    ("1,000,000", "9", "1,000,000", 1_000_000, 1_000_000),
])  # fmt: skip
def test_the_expense_shows_which_amount_of_a_table_is_wrong(cost, expense, total, raised, paid):
    found = _table(cost, expense, total)
    assert (found["raised"], found["artwork_cost"]) == (raised, paid)


COVER_PAGE = "FORM 1-U Series 300 Series 443 (Title of each class) Item 9.1. Other Events "


def test_a_sale_belongs_to_the_series_that_the_body_names_first():
    words = COVER_PAGE + (
        "Series 443, a series of Masterworks Vault 5, agreed to sell the Artwork for $2,000,000. "
        "Each share gets a distribution in the amount of approximately $25.50 and holders have a "
        "net annualized return of approximately 35.18%. Series 300 is not affected.")  # fmt: skip
    assert ft.subject(words) == 443
    assert ft.report(words, 443) == {"distribution": 25.5, "sale_price": 2_000_000.0,
                                     "net_return": pytest.approx(0.3518)}  # fmt: skip
    assert ft.report(words, 300) == {}
    assert ft.report(words) == ft.report(words, 443)  # a company of its own names no series


def test_a_sale_with_only_the_payment_gives_only_the_payment():
    words = "Item 9.1. a distribution in the amount of $26.67"
    assert ft.report(words) == {"distribution": 26.67}
    loss = words + " and a net annualized return of -4.5%"
    assert ft.report(loss)["net_return"] == pytest.approx(-0.045)
    fine = ft.report(words + " and a net annualized return of 12.345678%")
    assert fine["net_return"] == 0.123457  # to six places


def test_no_subject_without_a_heading_or_a_series():
    assert ft.subject("Series 300") is None
    assert ft.subject("Item 9.1. Series 300 and Series 301") == 300
    assert ft.subject("Series 300 Item 9.1. the officers") is None


def test_a_vault_report_lists_each_series_value():
    words = ("Series 300 Item 9.1. Series Estimated NAV Per Share Series 300 $21.10 "
             "Series 301 $ 8.05")  # fmt: skip
    assert ft.listed(words) == {300: 21.1, 301: 8.05}
    assert ft.report(words, 301) == {"nav": 8.05}
    assert ft.report(words, 302) == {}
    assert ft.listed("Series 300 $21.10") == {}


def test_a_company_states_its_last_value_and_its_roll_up():
    words = ("Estimated NAV Per Share as of March 31, 2025 was $22.10. Estimated NAV Per Share as "
             "of June 30, 2025 is $23.40.")  # fmt: skip
    assert ft.report(words) == {"nav": 23.4}
    assert ft.report("the “Roll Up” of the companies " + words) == {"rolled_up": 1.0}
    assert ft.report("The officers changed.") == {}


def test_a_series_with_an_amount_of_zero_does_not_hide_the_others():
    row = "Series {} Uses Amount Acquisition of Artwork ${} Expense ${} Total Proceeds ${} "
    words = "$20.00 per Class A share " + row.format(1, "0", "0", "0") + row.format(2, "0", 5, 5)
    words += row.format(3, 5, 5, "0") + row.format(4, "900", "100", "1,000")
    assert ft.series_terms(words) == {
        4: {"offer_price": 20.0, "raised": 1000.0, "artwork_cost": 900.0}
    }


def test_a_malformed_number_gives_no_field():
    assert ft.report("Estimated NAV Per Share is $, ") == {}
    paid = "distribution in the amount of $5 net annualized return of 1.2.3%"
    assert ft.report(paid) == {"distribution": 5.0}
    assert ft.listed("Series Estimated NAV Per Share Series " + "9" * 5000 + " $21.00") == {}
