# On the Importance of Measuring Payout Yield: Implications for Empirical Asset Pricing

**Citation.** Jacob Boudoukh (IDC Herzliya and NBER), Roni Michaely (Cornell University), Matthew Richardson (New York University and NBER), and Michael R. Roberts (University of Pennsylvania). "On the Importance of Measuring Payout Yield: Implications for Empirical Asset Pricing". *Journal of Finance* 62(2), April 2007, pp. 877–915. [doi.org/10.1111/j.1540-6261.2007.01226.x](https://doi.org/10.1111/j.1540-6261.2007.01226.x).

**Status.** **Used.** Motivates `stx-payout-deleveraging-yield` and the capital-return analysis in `docs/tickers/STX.md`.

**Read.** Read on 2026-12-23 from the published abstract, NBER working-paper metadata, and secondary empirical summaries. The publisher gates the final journal PDF, so sub-period tables were not inspected verbatim.

## Summary

**Claim.** Replacing dividend yield with total payout yield or net payout yield restores both time-series return predictability and cross-sectional explanatory power for stock returns.

**Method.**

- **Sample.** U.S. common stocks from CRSP and Compustat, covering both aggregate market series and cross-sectional portfolios.
- **Signals.** Dividend yield compared against total payout yield (dividends plus share repurchases) and net payout yield (dividends plus repurchases minus equity issuance).
- **Evaluation.** Predictive regressions for excess market returns and cross-sectional asset pricing tests with a high-minus-low payout yield factor.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Aggregate return predictability | Restored with total and net payout yield | Unverified exact R-squared from gated PDF |
| Cross-sectional pricing | High-minus-low payout yield is a priced factor | Captures return spread missed by dividend yield alone |
| Structural shift | Repurchases replaced dividends after 1980 | Ignoring buybacks creates measurement error |

## Where the claims go beyond the evidence

- **Debt-funded payouts:** Measuring equity payouts alone omits balance-sheet leverage when a firm borrows to fund dividends and share repurchases.
- **Single-name cyclicality:** A cyclical hardware firm can suspend buybacks or cut debt during downturns, making trailing payout yield noisy at cycle turning points.
- **Tax and domicile rules:** Irish-domiciled firms such as `STX` face specific dividend withholding and capital-return rules that differ from purely domestic U.S. issuers.

## Use in this repo

- **Capital-return lens:** `STX` has historically combined a high cash dividend with large share repurchases and debt management, driving negative book equity in several periods.
- **Testable strategy:** We test a combined cash-flow, dividend, and balance-sheet deleveraging rule on `STX` in `stx-payout-deleveraging-yield`.
