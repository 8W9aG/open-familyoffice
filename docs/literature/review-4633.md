# House Prices, Money, Credit, and the Macroeconomy

## Citation

Charles Goodhart and Boris Hofmann. ECB Working Paper 888, April 2008. Oxford Review of Economic Policy 24(1), 180–205. [House Prices, Money, Credit, and the Macroeconomy](https://www.ecb.europa.eu/pub/pdf/scpwps/ecbwp888.pdf).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the ECB PDF abstract, data definitions, panel results and boom analysis. It did not digitize the impulse plots on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** House prices, credit and monetary conditions influence one another. Credit effects strengthen during housing booms.

**Method.** A fixed effects panel vector autoregression relates real output, prices, short rates, house prices, money and credit. The authors compare impulse responses across periods.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| 17 industrial economies | Data from 1970 Q1 to 2006 Q4, ending 31 December 2006 |
| Table 1 estimation period | 1973–2006. The later comparison begins in 1985 |
| Higher interest rate shock | House prices fall in the pooled responses |
| Positive credit shock | House prices rise, with larger responses during booms |

## Where the claims go beyond the evidence

**Asset mismatch.** Residential prices do not measure listed property shares. The pooled responses give no separate UK coefficient for two-year mortgage pricing. April 2008 does not establish publication on 1 April.

## Use in this repo

**Connection.** `registry/strategies/iukp-uk-mortgage-rate-easing.md` trades UK property equity. Leverage, rent growth and share discounts can dominate household financing conditions.

**Test.** Use `IUMBV34` at its actual release date. Compare subsequent IUKP returns with a UK equity benchmark across credit regimes. Separate quarterly observation dates from publication dates.
