# The Cross Section of Expected REIT Returns

## Citation

A. C. W. Chui, S. Titman and K. C. J. Wei. Real Estate Economics 31(3), 451–479, September 2003. [The Cross Section of Expected REIT Returns](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/1540-6229.00073).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the Wiley PDF data, construction rules, tables and interaction regressions on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Momentum became the strongest predictor after a change in the REIT market.

**Method.** Each month the authors rank six-month total returns and value weight the top and bottom thirds. They skip a month and hold six months.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| US market observations | August 1984 through December 2000. First ranking in January 1985 |
| Table 4, January 1990 through December 2000 | Monthly winner minus loser spreads of 0.466%, 1.370% and 1.061% for small, medium and large trusts |
| Before 1990 | Size, turnover, analyst coverage and momentum predict returns |
| After 1990 | Momentum dominates. Larger and more liquid trusts show stronger momentum |

## Where the claims go beyond the evidence

**Execution.** The authors substitute market returns for missing observations. Raw spreads omit implementation costs. Firm rankings do not isolate variation within property types. The paper reports months rather than exact trading days.

## Use in this repo

**Connection.** `registry/strategies/uk-reits-strongest-squeeze-exit-vol-target.md` uses the best prior year. The study uses a different horizon and diversified US groups.

**Test.** Compare within-type and between-type rankings using historical property classifications. Use `registry/datasets/yahoo-finance.yaml` for prices where available. Include delisted trusts and charge trading costs.
