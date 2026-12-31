# The Alchemy of Multibagger Stocks

## Citation

Anna Yartseva, Birmingham City University. CAFE Working Paper 33, 2025. [The Alchemy of Multibagger Stocks](https://www.open-access.bcu.ac.uk/16180/).

## Status

**planned**. #5062 would test incremental value beyond size, value and profitability.

## Read

An AI assistant read the repository abstract and submitted PDF sample construction and regression discussion on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Small, profitable value firms with high free cash flow yields stand out among past winners.

**Method.** Yartseva estimates a dynamic panel using winners from major US exchanges. She removes temporary winners and firms with incomplete fundamentals.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Selection from 1 January 2009 to 1 January 2024 | At least tenfold gains retained at the endpoint |
| Panel history from January 2000 to January 2024 | 464 firms |
| Additional associations | Investment relative to earnings growth, reversals and the rate environment |

## Where the claims go beyond the evidence

**Future selection.** A historical buyer could not know which firms would retain tenfold gains. Even a forecast for a later panel year can inherit this selection.

## Use in this repo

**Connection.** `registry/datasets/sec-xbrl.yaml` can supply cash flows and investment at filing dates. The panel result cannot establish a screen against ordinary firms.

**Test.** Include contemporaneous losers and delisted firms. Rank free cash flow yield within size, value and profitability groups. Compare net forward returns to those groups without using future membership.
