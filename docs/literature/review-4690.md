# The Volatility Effect: Lower Risk Without Lower Return

## Citation

David C. Blitz and Pim van Vliet, Robeco. ERIM report ERS-2007-044-F&A, July 2007, April manuscript. Journal of Portfolio Management 34(1), 102–113. [The Volatility Effect: Lower Risk Without Lower Return](https://www.efalken.com/LowVolClassics/BlitzvanVliet2007.pdf).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the primary manuscript, including methods, decile results and interpretation. It also checked the [public Quantpedia rule](https://quantpedia.com/strategies/low-volatility-factor-effect-in-stocks). It did not see subscriber material on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Stocks with lower historical volatility had better risk adjusted performance across several regions.

**Method.** At each month end the authors rank stocks by three years of weekly volatility. They form equally weighted deciles and compare size, value and momentum controls.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Global stocks, 1986–2006 | Monthly rebalancing without trading costs |
| Lowest volatility decile | Beta 0.56 and annual alpha 4.0% |
| Highest volatility decile | Beta 1.58 and annual alpha −8.0% |
| Low minus high | Annual alpha spread 12 percentage points |

## Where the claims go beyond the evidence

**Implementation.** Two thirds of the alpha spread comes from the short side. Lower stated turnover does not supply realized trading costs. Defensive sectors and rate sensitivity can affect the long portfolio.

## Use in this repo

**Connection.** `registry/strategies/splv-schd-lowvol-dividend-duel.yaml` references the effect. SPLV and USMV have product rules and fees that differ from a global decile sort.

**Test.** Compare both funds against a beta-matched broad index after inception with `registry/datasets/yahoo-finance.yaml`. Control for sector weights and Treasury returns. Record traded weight and costs separately.
