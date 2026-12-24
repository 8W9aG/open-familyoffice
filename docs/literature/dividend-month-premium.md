# The Dividend Month Premium

**Citation.** Samuel M. Hartzmark (University of Chicago) and David H. Solomon (University of Southern California). "The Dividend Month Premium." *Journal of Financial Economics*, Vol. 109, No. 3, September 2013, pp. 640–660. DOI: [10.1016/j.jfineco.2013.02.015](https://doi.org/10.1016/j.jfineco.2013.02.015).

**Status.** **used** — motivates calendar and short-horizon mean-reversion tests on `SCHD` and informs [docs/tickers/SCHD.md](../tickers/SCHD.md).

**Read.** Read on 2026-12-24 via web search of the RePEc abstract, EconBiz record, and Alpha Architect empirical summary. The full journal PDF and tables remain unread. Numbers below come from the abstract and secondary summary and carry that caveat.

## Summary

- **Claim.** Dividend-paying stocks earn large positive abnormal returns during calendar months when their payout schedule predicts a dividend. Transitory price pressure from dividend-seeking buyers ahead of ex-dividend dates drives the effect, not higher systematic risk.
- **Method.** Using CRSP US stock data from 1927 to 2011, the authors classify firms each month by prior payout cadence. They form value-weighted and equal-weighted portfolios of predicted dividend payers. They then measure abnormal returns against non-payers, against non-dividend months of the same firms, and against standard factor models.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Predicted dividend-month return vs. all firms | US CRSP stocks, 1927–2011 | ~53 bps/month abnormal return | Secondary summary |
| Predicted dividend-month return vs. non-dividend months | Same dividend-paying firms, 1927–2011 | ~37 bps/month abnormal return | Secondary summary |
| Post-ex-dividend dynamics | Event-window tests | Pre-ex-dividend price run-up followed by post-event return reversal | Published abstract |
| Risk vs. price pressure | Value- and equal-weighted portfolios | Present in large liquid firms with lower volatility than value. Systematic risk does not explain the return | Published abstract |

## Where the claims go beyond the evidence

- **Single-stock vs. ETF aggregation.** An ETF like `SCHD` holds roughly 100 stocks with ex-dividend dates across all twelve months. The ETF itself distributes quarterly, so ETF arbitrage may dampen single-stock pressure.
- **Turnover and tax drag.** Rotating into dividend payers every month creates high turnover and short-term tax drag. Those costs erode a 37–53 bps gross monthly spread.
- **Post-publication crowding.** The sample ends in 2011, the exact year `SCHD` launched. Modern ETF arbitrage and publication awareness may have compressed the pre-ex-dividend run-up.
- **Exact table figures unread.** Without the full PDF, exact t-statistics and post-2000 subsample alphas remain unverified.

## Use in this repo

- **Tests quarterly distribution and short-horizon reversal on `SCHD`.** `SCHD` pays quarterly in March, June, September, and December and reconstitutes every March. We test whether `SCHD`'s quarterly seasonality or short-horizon dip-buying survives transaction costs and taxes.
- **Warns against high-turnover dividend capture.** Combined with `open_familyoffice/costs/dividend_tax.py`, this paper sets a clear falsification bar. Any short-horizon `SCHD` rule must clear spreads, dividend withholding, and tax drag out of sample.
