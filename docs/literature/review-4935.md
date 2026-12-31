# On the Link Between the US Economic Policy Uncertainty and Exchange Rates

## Citation

Yosuke Kido. Economics Letters 144, 49–52, 2016. [On the Link Between the US Economic Policy Uncertainty and Exchange Rates](https://www.sciencedirect.com/science/article/pii/S016517651630132X).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the publisher’s abstract, introduction and accessible methods and results excerpts. It lacked the full tables on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Policy uncertainty moves with yen strength and weakness in higher yielding currencies.

**Method.** Kido fits bivariate dynamic conditional correlation GARCH models to monthly US uncertainty and real effective exchange rate returns.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| January 2000 to December 2014 | Dollar, euro, yen and four high yield currencies |
| Yen versus US uncertainty | Positive correlation. Negative for high yield currencies |
| Two recession episodes | Stronger relationships |

## Where the claims go beyond the evidence

**Timing.** Conditional correlation gives no next-month spot prediction. The excerpts do not establish the four additional series or joint controls for volatility, global stocks and rate differences.

## Use in this repo

**Connection.** `registry/strategies/jpy-cad-policy-uncertainty.md` uses a bilateral trade. An effective currency basket cannot establish a Canadian dollar result.

**Test.** Lag `registry/tickers/USEPUINDXD.yaml` to its publication date. Compare next-month yen versus Canadian dollar returns after carry and spreads. Add VIX and global equity controls before assessing incremental value.
