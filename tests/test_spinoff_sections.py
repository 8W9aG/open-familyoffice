"""Form 10 section parsing for spin-off incentive plans and pro forma debt (#881), offline."""

import subprocess
import sys
from pathlib import Path

import pytest

from open_familyoffice.data.filings import spinoff_sections
from open_familyoffice.data.filings.spinoff_sections import (
    DEBT_TO_ASSETS,
    DEBT_TO_EQUITY,
    INCENTIVE_SHARE,
    PRO_FORMA_DEBT,
)

# Real excerpts from Sandisk's final Form 10-12B/A (2025-01-27, EX-99.1).
SANDISK_FINAL = (
    "TABLE OF CONTENTS CAPITALIZATION 79 UNAUDITED PRO FORMA CONDENSED COMBINED FINANCIAL "
    "INFORMATION 80 DESCRIPTION OF CERTAIN INDEBTEDNESS 193 DESCRIPTION OF CAPITAL STOCK 194 "
    "See “Capitalization,” “Unaudited Pro Forma Condensed Combined Financial Information” and "
    "“ Description of Certain Indebtedness ” on page 192. "
    "Upon completion of the distribution, we expect that we will have an aggregate of "
    "approximately 144 million shares of our common stock issued and outstanding based upon "
    "approximately 346 million shares of WDC common stock outstanding as of September 27, 2024. "
    "CAPITALIZATION The following table sets forth our cash and cash equivalents and "
    "capitalization as of September 27, 2024, on a historical and a pro forma basis to give "
    "effect to the spin-off and related transactions as if they had occurred on that date. "
    "The following table should be read in conjunction with “Unaudited Pro Forma Condensed "
    "Combined Financial Information” included elsewhere in this information statement. "
    "As of September 27, 2024 Historical Pro Forma (In millions) "
    "Assets Cash and cash equivalents (1) $ 322 $ 1,339 "
    "Liabilities Notes due to Parent (1) 296 — Long-term debt (1) — 1,943 "
    "Stockholders’ equity Common stock, $0.01 par value — 1 Additional paid-in-capital — 11,691 "
    "Parent company net investment 12,369 — Accumulated other comprehensive loss (243 ) (248 ) "
    "Total capitalization $ 12,422 $ 13,387 "
    "UNAUDITED PRO FORMA CONDENSED COMBINED BALANCE SHEET As of September 27, 2024 (in millions) "
    "Historical Adjustments Pro Forma ASSETS Cash $ 322 $ 1,017 A $ 1,339 "
    "Total assets $ 13,890 $ 1,022 $ 235 $ 24 $ 15,171 LIABILITIES AND EQUITY "
    "Current portion of long term debt — 20 A 20 Long-term debt — 1,923 A 1,923 "
    "Total liabilities 1,764 1,647 271 45 3,727 "
    "Total Shareholder’s equity 12,126 (625 ) (36 ) (21 ) 11,444 "
    "Total Liabilities and Equity $ 13,890 $ 1,022 $ 235 $ 24 $ 15,171 "
    "See accompanying notes to unaudited pro forma condensed combined financial information. "
    "Spinco 2025 Long-Term Incentive Plan In connection with the spin-off, we expect that our "
    "board will adopt, and WDC as our sole stockholder will approve, our 2025 Long-Term "
    "Incentive Plan (the “2025 LTIP”) to become effective in connection with the spin-off. "
    "Aggregate Share Limit The maximum number of shares of our common stock that may be issued "
    "or transferred pursuant to awards under the 2025 LTIP, effective as of spin-off, shall not "
    "exceed, in the aggregate, 12% of the total shares outstanding on the distribution date "
    "(the “Share Reserve”), subject to adjustment as set forth in the 2025 LTIP. "
    "Minimum vesting awards will not exceed 5% of the aggregate share limit. "
    "2025 Employee Stock Purchase Plan Effective as of the spin-off, a total of 3% of the total "
    "shares outstanding on the distribution date will be available for issuance under the ESPP. "
    "DESCRIPTION OF CERTAIN INDEBTEDNESS Spinco has engaged a group of banks to syndicate a "
    "senior secured credit facility comprising a term loan B facility in the principal amount "
    "of $2,000 million (the “Term Loan Facility”) and a revolving credit facility in the "
    "principal amount of $1,500 million (the “Revolving Credit Facility”). The definitive "
    "documentation for the Facilities will be executed and the term loan B facility funded in "
    "full substantially concurrently with the consummation of the separation. "
    "DESCRIPTION OF CAPITAL STOCK Immediately following the spin-off we expect 144 million shares."
)

# Sandisk's initial Form 10-12B (2024-11-23): debt filled, LTIP share reserve blank [●].
SANDISK_INITIAL = (
    SANDISK_FINAL.replace("1,943", "1,963")
    .replace("13,387", "13,048")
    .replace("11,444", "11,085")
    .replace("15,171", "14,832")
    .replace(
        "shall not exceed, in the aggregate, 12% of the total shares outstanding on the "
        "distribution date (the “Share Reserve”)",
        "is [●]",
    )
)

# Real excerpts from Hewlett Packard Enterprise's final Form 10-12B/A (2015-10-07, EX-99.1).
HPE_FINAL = (
    "TABLE OF CONTENTS CAPITALIZATION 40 UNAUDITED PRO FORMA COMBINED FINANCIAL STATEMENTS 41 "
    "HEWLETT PACKARD ENTERPRISE COMPANY 2015 STOCK INCENTIVE PLAN 156 "
    "DESCRIPTION OF MATERIAL INDEBTEDNESS 185 DESCRIPTION OF HEWLETT PACKARD ENTERPRISE’S "
    "CAPITAL STOCK 188 "
    "Based on HP Co. common shares outstanding as of September 30, 2015, we expect that we will "
    "have an aggregate of approximately 1.878 billion shares of our common stock issued and "
    "outstanding. "
    "CAPITALIZATION The following table presents our historical cash and capitalization at "
    "July 31, 2015 and our pro forma cash and capitalization at that date. You can find an "
    "explanation under “Unaudited Pro Forma Combined Financial Statements.” "
    "As of July 31, 2015 Historical Pro Forma (Unaudited) In millions "
    "Cash and cash equivalents $ 2,774 $ 11,500 Liabilities: "
    "Notes payable and short-term borrowings $ 752 $ 752 Long-term debt 493 15,093 "
    "Total debt $ 1,245 $ 15,845 Equity: Common stock ($0.01 par value) $ — $ 18 "
    "Total equity $ 40,726 $ 32,718 Total capitalization $ 41,971 $ 48,563 "
    "Unaudited Pro Forma Condensed Combined Balance Sheet As of July 31, 2015 Historical "
    "Pro Forma Adjustments Notes Pro Forma In millions ASSETS "
    "Cash and cash equivalents $ 2,774 $ 8,726 (a) $ 11,500 "
    "Total assets $ 68,308 $ 11,084 $ 79,392 LIABILITIES AND EQUITY "
    "Notes payable and short-term borrowings $ 752 $ — $ 752 "
    "Long-term debt 493 14,600 (a) 15,093 Total equity 40,726 (8,008 ) 32,718 "
    "Total liabilities and equity $ 68,308 $ 11,084 $ 79,392 "
    "The accompanying notes are an integral part of these Unaudited Pro Forma Combined Financial. "
    "See “Hewlett Packard Enterprise Company 2015 Stock Incentive Plan—Post-Separation Grants.” "
    "HEWLETT PACKARD ENTERPRISE COMPANY 2015 STOCK INCENTIVE PLAN Hewlett Packard Enterprise has "
    "adopted the Hewlett Packard Enterprise Company 2015 Stock Incentive Plan (the “Plan”). "
    "The following is a summary of the principal terms of the Plan, which is qualified in its "
    "entirety by reference to the full text of the Plan filed as an exhibit. "
    "Number of Authorized Shares The total number of shares of Hewlett Packard Enterprise common "
    "stock authorized and available for issuance under the Plan is 260,000,000. The maximum "
    "number of awards that may be granted in any one fiscal year may not exceed 6,000,000 shares. "
    "HEWLETT PACKARD ENTERPRISE COMPANY SEVERANCE AND LONG-TERM INCENTIVE CHANGE IN CONTROL PLAN "
    "DESCRIPTION OF MATERIAL INDEBTEDNESS Indebtedness in Connection with the Separation "
    "Hewlett Packard Enterprise anticipates issuing senior notes prior to the distribution date "
    "such that $16 billion in total debt is outstanding as of the distribution date. To accomplish "
    "this, we commenced an offering of $14.6 billion aggregate principal amount of senior notes "
    "intended to finance a distribution to HP Co. in connection with the separation. "
    "DESCRIPTION OF HEWLETT PACKARD ENTERPRISE’S CAPITAL STOCK General authorized shares."
)

# Real excerpts from GE Vernova (2024): Statement of Financial Position, no indebtedness section.
GE_VERNOVA = (
    "Immediately following the Spin-Off, we estimate that approximately 272,083,576 shares of our "
    "common stock will be issued and outstanding. "
    "CAPITALIZATION The following table sets forth our Cash and capitalization as of December 31, "
    "2023 on a historical and pro forma basis giving effect to the spin-off transactions. "
    "As of December 31, 2023 ( $ in millions ) Historical Pro Forma "
    "Assets Cash $ 1,551 $ 3,597 Liabilities Total debt(a) 129 129 "
    "Stockholders’ equity Total equity 8,380 8,968 Total capitalization $ 8,509 $ 9,097 "
    "Unaudited Pro Forma Condensed Combined Statement of Financial Position "
    "As of December 31, 2023 ( $ in millions ) Historical Adjustments Pro Forma "
    "Cash $ 1,551 $ 2,046 (a ), (b) $ 3,597 Total assets $ 46,121 $ 1,073 $ 47,194 "
    "Total liabilities 37,741 485 38,226 Total equity 8,380 588 8,968 "
    "See accompanying notes to unaudited pro forma financial statements. "
    "GE Vernova Inc. 2024 Long-Term Incentive Plan It is anticipated that prior to the "
    "distribution, GE Vernova will adopt the GE Vernova Inc. 2024 Long-Term Incentive Plan "
    "(the “GE Vernova LTIP”), with terms substantially as set forth below. Share Reserve . "
    "The aggregate number of shares of our common stock issuable under the GE Vernova LTIP will "
    "be equal to 9% of our common stock, on a fully diluted basis as of the Distribution Date, "
    "outstanding as of the Spin-Off. Employee Stock Purchase Plan 2% authorized for issuance."
)

# Real excerpts from Solventum (2024): absolute plan share reserve and high separation debt.
SOLVENTUM = (
    "Upon completion of the distribution, Solventum expects that it will have an aggregate of "
    "approximately 172,709,175 shares of common stock issued and outstanding. "
    "CAPITALIZATION The following sets forth the capitalization of Solventum as of December 31, "
    "2023, on a historical and pro forma basis to give effect to the separation and distribution. "
    "As of December 31, 2023 (dollar amounts in millions) Historical Pro Forma "
    "Assets Cash $ 194 $ 600 Liabilities Total debt $ — $ 8,303 "
    "Shareholders’ equity Total shareholders’ equity $ 11,666 $ 3,409 "
    "Total Capitalization $ 11,666 $ 11,712 "
    "UNAUDITED PRO FORMA CONDENSED COMBINED BALANCE SHEET As of December 31, 2023 "
    "(Dollars in millions) Historical Adjustments Pro Forma "
    "Cash $ 194 $ 406 (a) $ 600 Total assets $ 13,943 $ 314 $ 120 $ 14,377 "
    "Long-term debt — 8,303 (a) 8,303 Total equity 11,666 (8,257) — 3,409 "
    "See accompanying notes to unaudited pro forma condensed combined financial information. "
    "Solventum 2024 Long-Term Incentive Plan Solventum intends to adopt the Solventum 2024 "
    "Long-Term Incentive Plan (the “Solventum 2024 LTIP”) prior to completion of the separation. "
    "This section describes the material terms of the Solventum 2024 LTIP and its equity grants. "
    "Authorized Shares. The Solventum 2024 LTIP will authorize the issuance of a number of shares "
    "of Solventum common stock equal to the sum of 13,000,000 and the number of shares that may "
    "be issuable upon exercise, vesting or settlement of Adjusted Awards. "
    "Solventum Executive Severance Plan describes severance benefits. "
    "DESCRIPTION OF MATERIAL INDEBTEDNESS The material agreements described below are filed as "
    "exhibits to the registration statement on Form 10. As a result of these transactions, "
    "Solventum anticipates having approximately $8.4 billion of outstanding indebtedness upon "
    "completion of the distribution, and does not expect to draw on its $2.0 billion revolver. "
    "SECURITY OWNERSHIP OF CERTAIN BENEFICIAL OWNERS AND MANAGEMENT"
)

# Real excerpts from WK Kellogg (2023): Total indebtedness, no adopted spinco LTIP yet.
WK_KELLOGG = (
    "We will have outstanding an aggregate of approximately 85,595,123 shares of our common "
    "stock (based on 342,380,495 shares of Kellogg ParentCo common stock outstanding). "
    "CAPITALIZATION The following table sets forth our cash and cash equivalents and "
    "capitalization as of July 1, 2023 on an actual and pro forma basis for the spin-off. "
    "As of July 1, 2023 ($ in millions, unaudited) Actual Pro Forma "
    "Cash and cash equivalents (1) $ 2 $ 95 Indebtedness: Term Loan (2) $ — 495 "
    "Total indebtedness $ — $ 495 Equity: Total equity $ 650 $ 385 "
    "Total capitalization $ 650 $ 880 "
    "Unaudited pro forma combined balance sheet – as of July 1, 2023 (millions) "
    "Historical Transaction Accounting Adjustments Note 1 Pro Forma "
    "Cash and cash equivalents $ 2 $ 93 (a), (b) $ 95 Total assets $ 1,371 $ 395 $ 1,766 "
    "Current maturities of long-term debt $ — $ 9 (b ) $ 9 Long-term debt — 486 (b) 486 "
    "Total equity $ 650 $ (265 ) $ 385 Total liabilities and equity $ 1,371 $ 395 $ 1,766 "
    "See accompanying notes to unaudited pro forma combined financial statements "
    "DESCRIPTION OF MATERIAL INDEBTEDNESS In connection with the Spin-Off, we expect to enter "
    "into a Credit Agreement consisting of a $500 million term loan, $250 million delayed draw "
    "term loan and $350 million multicurrency revolving credit facility to fund the separation "
    "and pay a cash dividend to Kellogg ParentCo at closing. "
    "WHERE YOU CAN FIND MORE INFORMATION"
)


@pytest.mark.parametrize(
    ("filing", "expected"),
    [
        (
            SANDISK_FINAL,
            {
                INCENTIVE_SHARE: 0.12,
                PRO_FORMA_DEBT: 1_943_000_000.0,
                DEBT_TO_EQUITY: 1943.0 / 11444.0,
                DEBT_TO_ASSETS: 1943.0 / 15171.0,
            },
        ),
        (
            SANDISK_INITIAL,
            {
                PRO_FORMA_DEBT: 1_963_000_000.0,
                DEBT_TO_EQUITY: 1963.0 / 11085.0,
                DEBT_TO_ASSETS: 1963.0 / 14832.0,
            },
        ),
        (
            HPE_FINAL,
            {
                INCENTIVE_SHARE: 260_000_000.0 / 1_878_000_000.0,
                PRO_FORMA_DEBT: 15_845_000_000.0,
                DEBT_TO_EQUITY: 15845.0 / 32718.0,
                DEBT_TO_ASSETS: 15845.0 / 79392.0,
            },
        ),
        (
            GE_VERNOVA,
            {
                INCENTIVE_SHARE: 0.09,
                PRO_FORMA_DEBT: 129_000_000.0,
                DEBT_TO_EQUITY: 129.0 / 8968.0,
                DEBT_TO_ASSETS: 129.0 / 47194.0,
            },
        ),
        (
            SOLVENTUM,
            {
                INCENTIVE_SHARE: 13_000_000.0 / 172_709_175.0,
                PRO_FORMA_DEBT: 8_303_000_000.0,
                DEBT_TO_EQUITY: 8303.0 / 3409.0,
                DEBT_TO_ASSETS: 8303.0 / 14377.0,
            },
        ),
        (
            WK_KELLOGG,
            {
                PRO_FORMA_DEBT: 495_000_000.0,
                DEBT_TO_EQUITY: 495.0 / 385.0,
                DEBT_TO_ASSETS: 495.0 / 1766.0,
            },
        ),
    ],
)
def test_extract_on_real_spin_off_excerpts(filing, expected):
    got = spinoff_sections.extract(filing)
    assert set(got) == set(expected)
    assert got == pytest.approx(expected)


def test_sections_isolates_expected_form_10_sections_and_skips_toc_and_quotes():
    parts = spinoff_sections.sections(SANDISK_FINAL)
    assert set(parts) == {"capitalization", "pro_forma", "indebtedness", "incentive_plan"}
    assert parts["capitalization"].startswith("CAPITALIZATION The following")
    assert parts["pro_forma"].startswith("UNAUDITED PRO FORMA CONDENSED COMBINED BALANCE SHEET")
    assert parts["indebtedness"].startswith("DESCRIPTION OF CERTAIN INDEBTEDNESS Spinco")
    assert parts["incentive_plan"].startswith("2025 Long-Term Incentive Plan")
    assert "Employee Stock Purchase Plan" not in parts["incentive_plan"]
    assert "indebtedness" not in spinoff_sections.sections(GE_VERNOVA)
    assert "incentive_plan" not in spinoff_sections.sections(WK_KELLOGG)


def test_indebtedness_fallback_reads_stated_total_and_funded_debt_ignoring_revolvers():
    filler = " ".join(["terms"] * 45)
    # Total debt stated as "$X billion in total debt" (HPE style).
    hpe_indebt = (
        f"DESCRIPTION OF MATERIAL INDEBTEDNESS {filler} We expect $16 billion in total debt "
        f"outstanding upon separation. DESCRIPTION OF CAPITAL STOCK"
    )
    assert spinoff_sections.extract(hpe_indebt) == {PRO_FORMA_DEBT: 16_000_000_000.0}

    # Total debt stated with "total indebtedness of" phrasing.
    total_of = (
        f"DESCRIPTION OF MATERIAL INDEBTEDNESS {filler} Spinco will carry total indebtedness of "
        f"approximately $8.4 billion at closing. SECURITY OWNERSHIP"
    )
    assert spinoff_sections.extract(total_of) == {PRO_FORMA_DEBT: 8_400_000_000.0}

    # Term loan facility principal (Sandisk style), ignoring revolver.
    term_loan = (
        f"DESCRIPTION OF CERTAIN INDEBTEDNESS {filler} A revolving credit facility of $1,500 "
        f"million and a term loan B facility in the principal amount of $2,000 million will close "
        f"at distribution. DESCRIPTION OF CAPITAL STOCK"
    )
    assert spinoff_sections.extract(term_loan) == {PRO_FORMA_DEBT: 2_000_000_000.0}

    # Senior notes / term loan phrasing (WK Kellogg / HPE style), ignoring delayed draw.
    notes = (
        f"DESCRIPTION OF MATERIAL INDEBTEDNESS {filler} Spinco expects a $250 million delayed "
        f"draw term loan, a $350 million revolving credit facility, and $1.25 billion aggregate "
        f"principal amount of senior notes. WHERE YOU CAN FIND MORE INFORMATION"
    )
    assert spinoff_sections.extract(notes) == {PRO_FORMA_DEBT: 1_250_000_000.0}

    # Undrawn revolver alone yields no pro forma debt.
    revolver_only = (
        f"DESCRIPTION OF MATERIAL INDEBTEDNESS {filler} Spinco entered into a $750 million "
        f"revolving credit facility expected to remain undrawn at closing. SECURITY OWNERSHIP"
    )
    assert spinoff_sections.extract(revolver_only) == {}


def test_table_parsing_scales_blanks_negative_equity_and_pro_forma_fallback():
    filler = " ".join(["summary"] * 45)
    # Thousands scale, debt only in Pro Forma BS (short + long summed), negative equity omitted.
    bs_only = (
        f"UNAUDITED PRO FORMA COMBINED BALANCE SHEET As of March 31, 2024 (in thousands) "
        f"Historical Adjustments Pro Forma {filler} "
        f"Total assets $ 50,000 $ 10,000 $ 60,000 "
        f"Short-term debt 1,000 500 1,500 Long-term debt — 28,500 28,500 "
        f"Total equity $ 5,000 $ (7,000) $ (2,000) "
        f"See accompanying notes"
    )
    got = spinoff_sections.extract(bs_only)
    assert got == pytest.approx({PRO_FORMA_DEBT: 30_000_000.0, DEBT_TO_ASSETS: 0.5})
    assert DEBT_TO_EQUITY not in got

    # Blank pro forma placeholder [●] rejects that row while still scanning later rows.
    blank_then_filled = (
        f"CAPITALIZATION The following table sets forth our capitalization (in millions) "
        f"Historical Adjustments Pro Forma {filler} Total debt $ 500 $ 100 $ [●] "
        f"Summary Total debt $ 500 $ 800 Total equity $ 1,000 $ 2,000"
    )
    assert spinoff_sections.extract(blank_then_filled) == pytest.approx(
        {PRO_FORMA_DEBT: 800_000_000.0, DEBT_TO_EQUITY: 0.4}
    )

    # Capitalization-only filing with Total capitalization and no Total equity derives equity.
    cap_only = (
        f"CAPITALIZATION The following table sets forth our capitalization (in millions) "
        f"Historical Pro Forma {filler} Long-term debt — 1,943 "
        f"Total capitalization $ 12,422 $ 13,387"
    )
    assert spinoff_sections.extract(cap_only) == pytest.approx(
        {PRO_FORMA_DEBT: 1_943_000_000.0, DEBT_TO_EQUITY: 1943.0 / 11444.0}
    )

    # Keep blank-fallback test as well (only one blank row falls back to Indebtedness).
    blank_fallback = (
        f"CAPITALIZATION The following table sets forth our capitalization (in millions) "
        f"Historical Adjustments Pro Forma {filler} Total debt $ 500 $ 100 $ [●] "
        f"Total equity $ 1,000 $ 2,000 UNAUDITED PRO FORMA "
        f"DESCRIPTION OF MATERIAL INDEBTEDNESS {filler} We expect $750 million term loan at "
        f"distribution. SECURITY OWNERSHIP"
    )
    assert spinoff_sections.extract(blank_fallback) == pytest.approx(
        {PRO_FORMA_DEBT: 750_000_000.0, DEBT_TO_EQUITY: 0.375}
    )

    # Unscaled table with equity = 1 and assets = 1 verifies strict > 0 bounds.
    unit_denoms = (
        f"UNAUDITED PRO FORMA COMBINED BALANCE SHEET As of June 30, 2024 Historical Pro Forma "
        f"{filler} Total debt $ 2 $ 2 Total equity $ 2 $ 1 Total assets $ 3 $ 1"
    )
    assert spinoff_sections.debt_metrics(spinoff_sections.sections(unit_denoms)) == pytest.approx(
        {PRO_FORMA_DEBT: 2.0, DEBT_TO_EQUITY: 2.0, DEBT_TO_ASSETS: 2.0}
    )

    # Unscaled table (no scale header) and Total capitalization <= debt yields no debt-to-equity.
    unscaled = (
        f"CAPITALIZATION The following table sets forth capitalization Historical Pro Forma "
        f"{filler} Long-term debt — 400 Total capitalization $ 300 $ 400"
    )
    assert spinoff_sections.extract(unscaled) == {PRO_FORMA_DEBT: 400.0}

    # Zero debt (em-dash in Pro Forma column) and zero assets omits debt-to-assets.
    zero_debt = (
        f"UNAUDITED PRO FORMA COMBINED BALANCE SHEET As of June 30, 2024 (in billions) "
        f"Historical Pro Forma {filler} Total debt $ 2 $ — Total equity $ 5 $ 10 "
        f"Total assets $ 10 $ —"
    )
    assert spinoff_sections.extract(zero_debt) == {PRO_FORMA_DEBT: 0.0, DEBT_TO_EQUITY: 0.0}

    # Zero long-term debt row (no Total debt row) still records pro forma debt = 0.0.
    zero_long = (
        f"CAPITALIZATION The following table sets forth capitalization (in millions) "
        f"Historical Pro Forma {filler} Long-term debt $ 500 $ — Total equity $ 100 $ 200"
    )
    assert spinoff_sections.extract(zero_long) == {PRO_FORMA_DEBT: 0.0, DEBT_TO_EQUITY: 0.0}

    # Single-column row and negative debt row are ignored.
    bad_rows = (
        f"CAPITALIZATION The following table sets forth capitalization (in millions) "
        f"Historical Pro Forma {filler} Total debt $ (50) $ (10) Long-term debt $ 100 "
        f"Total equity $ 500 $ 500"
    )
    assert spinoff_sections.extract(bad_rows) == {}

    # Row at the very end of the section with no trailing text still parses cleanly.
    at_end = (
        f"CAPITALIZATION The following table sets forth capitalization (in millions) "
        f"Historical Pro Forma {filler} Total debt $ 10 $ 25"
    )
    assert spinoff_sections.extract(at_end) == {PRO_FORMA_DEBT: 25_000_000.0}


def test_a_long_run_of_digits_is_read_once():
    # A read from each digit would take minutes, over the test's time limit.
    for run in ("1" * 200_000, "1," * 100_000, "1,," * 70_000):
        assert spinoff_sections.incentive_share("", run) is None
    plan = "1,250,000 shares of our common stock are reserved for issuance"
    words = "We will have outstanding 10,000,000 shares of common stock"
    assert spinoff_sections.incentive_share(words, plan) == 0.125


def test_incentive_share_variants_and_bounds():
    filler = " ".join(["plan"] * 45)
    # Pattern 3: "<N> shares of common stock reserved for issuance" + "will have outstanding".
    doc = (
        f"We will have outstanding approximately 200 million shares of our common stock. "
        f"2026 Equity Incentive Plan The board will adopt this plan with principal terms below. "
        f"{filler} 15 million shares of our common stock will be reserved for issuance under it. "
        f"DIRECTOR COMPENSATION"
    )
    assert spinoff_sections.extract(doc) == pytest.approx({INCENTIVE_SHARE: 0.075})

    # Direct percentage out of bounds (0% or 100%) is rejected.
    for pct in ("0%", "100%"):
        bad_pct = (
            f"2026 Stock Incentive Plan The board will adopt this plan with principal terms. "
            f"{filler} Shares issuable shall not exceed {pct} of our common stock. "
            f"DIRECTOR COMPENSATION"
        )
        assert spinoff_sections.extract(bad_pct) == {}

    # Reserved shares >= expected outstanding, zero outstanding, or missing outstanding -> None.
    too_many = (
        f"We expect that approximately 10 million shares of our common stock will be outstanding. "
        f"2026 Stock Incentive Plan The board will adopt this plan with principal terms. "
        f"{filler} 10 million shares of our common stock reserved for issuance. "
        f"DIRECTOR COMPENSATION"
    )
    assert spinoff_sections.extract(too_many) == {}

    zero_out = too_many.replace("10 million shares of our common stock will be",
                                "0 shares of our common stock will be")  # fmt: skip
    assert spinoff_sections._outstanding_shares(zero_out) is None
    assert spinoff_sections.extract(zero_out) == {}

    zero_reserved = too_many.replace("10 million shares of our common stock reserved",
                                     "0 shares of our common stock reserved")  # fmt: skip
    assert spinoff_sections.extract(zero_reserved) == {}

    no_out = (
        f"2026 Stock Incentive Plan The board will adopt this plan with principal terms. "
        f"{filler} 15 million shares of our common stock reserved for issuance. "
        f"DIRECTOR COMPENSATION"
    )
    assert spinoff_sections.extract(no_out) == {}

    # Empty text and non-spin-off text return empty results.
    assert spinoff_sections.extract("") == {}
    assert spinoff_sections.incentive_share("", "No share reserve stated.") is None
    assert spinoff_sections.debt_metrics({}) == {}


@pytest.mark.parametrize(
    "snippet",
    [
        "from open_familyoffice import units; assert units.load().strategies",
        "from open_familyoffice.data.filings import spinoffs; assert spinoffs.PRO_FORMA_DEBT",
        "from open_familyoffice.data.filings import filings; assert filings.section",
        "from open_familyoffice.data.filings import spinoff_sections as s; "
        "assert s.sections('') == {}",
    ],
)
def test_fresh_interpreter_imports_without_cycle(snippet: str) -> None:
    # mutmut's trampolines triple call depth in expr._Parser on deeply nested rules (#1986).
    prefix = (
        "import sys; sys.setrecursionlimit(4000); "
        if Path(__file__).parents[1].name == "mutants"
        else ""
    )
    result = subprocess.run(
        [sys.executable, "-c", prefix + snippet], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_gdelt_backfill_cli_loads_registry_in_fresh_interpreter(tmp_path: Path) -> None:
    cli = Path(sys.executable).parent / "open-familyoffice"
    result = subprocess.run(
        [
            str(cli),
            "gdelt-backfill",
            "--store",
            str(tmp_path),
            "--start",
            "2026-12-01",
            "--end",
            "2026-12-01",
            "--ticker",
            "NOT_A_REAL_TICKER",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2, result.stderr
    assert "no GDELT names for NOT_A_REAL_TICKER" in result.stderr
