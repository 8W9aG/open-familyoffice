# The Dividend Disconnect

**Citation.** Samuel M. Hartzmark (University of Chicago Booth School of Business) and David H. Solomon (Boston College Carroll School of Management). "The Dividend Disconnect." *The Journal of Finance*, Vol. 74, No. 5, October 2019, pp. 2153–2199. DOI: [10.1111/jofi.12785](https://doi.org/10.1111/jofi.12785).

**Status.** **used** — motivates `SCHD` rate-regime and defensive rotation strategies and [docs/tickers/SCHD.md](../tickers/SCHD.md).

**Read.** Read on 2026-12-24 via web search of the published abstract, RePEc entry, and institutional summaries (CFA Institute, Alpha Architect, NBER/UWO working-paper coverage). The full journal PDF, tables, and online appendix remain unread. Numbers below come from the published abstract and secondary summaries and carry that caveat.

## Summary

- **Claim.** Investors evaluate dividends and capital gains as separate attributes rather than as components of total return. This "free dividends fallacy" distorts trading, reinvestment, and aggregate demand for dividend-paying stocks when interest rates fall.
- **Method.** The authors examine US discount brokerage records from January 1991 to November 1996. They also study Thomson Reuters institutional and mutual-fund holdings over 1980 to 2015. They test whether the disposition effect tracks price changes or total returns. They also test dividend reinvestment and how dividend demand varies with interest rates and market returns.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Disposition effect basis | US retail brokerage, 1991–1996 | ~7.5% higher probability to sell price winners over losers. Weak sensitivity to dividend-driven total-return gains | Secondary summary |
| Dividend reinvestment | US retail (1991–1996) & mutual funds (1980–2015) | Investors rarely reinvest dividends into the paying stock, treating payouts as cash income | Published abstract |
| Rate-regime demand | US equities, time-series demand tests | Demand for dividend payers rises during low interest rates and weak market returns | Secondary summary |
| Analyst price forecasts | Sell-side target prices | Analysts show optimistic bias on dividend payers by underweighting mechanical ex-dividend price drops | Secondary summary |

## Where the claims go beyond the evidence

- **Retail sample age.** The individual-investor brokerage dataset covers 1991 to 1996, before zero-commission trading, automatic ETF dividend reinvestment plans, and modern dividend ETFs like `SCHD`.
- **Aggregate demand proxies.** Measuring behavioral "search for yield" in aggregate time series overlaps with rational duration, inflation, and sector exposures in high-dividend equities.
- **Trading costs and taxes.** The paper documents behavioral demand and valuation shifts rather than net-of-cost, after-tax trading rules for taxable investors.
- **Unverified table precision.** Without the full PDF, exact t-statistics and subsample robustness across post-2011 ETF markets remain unchecked.

## Use in this repo

- **Matches existing tax and cost modeling.** The repo models dividend withholding and UK/US tax explicitly in `open_familyoffice/costs/dividend_tax.py` and `open_familyoffice/offshore_funds/__init__.py`. For `SCHD`, a UK taxable investor faces offshore income tax on gains in addition to dividend tax, making total-return discipline essential.
- **Direct test on `SCHD`.** The paper predicts that demand for dividend equities rises when Treasury yields fall and equity markets weaken, and reverses when yields climb. We test this directly against `TLT`, `IEF`, `SPY`, `QQQ`, and `fred.DGS10` in the `SCHD` strategy suite.
- **Complements payout-yield literature.** While [payout-yield-asset-pricing.md](payout-yield-asset-pricing.md) studies corporate payout yield as a fundamental factor, this paper explains regime-dependent ETF flows tied to rates and sentiment.
