# Price Reactions to Dividend Initiations and Omissions

**Citation.** Roni Michaely (Cornell University), Richard H. Thaler (Cornell University and NBER), and Kent L. Womack (Dartmouth College). "Price Reactions to Dividend Initiations and Omissions: Overreaction or Drift?" *The Journal of Finance*, Vol. 50, No. 2, June 1995, pp. 573–608. DOI: [10.1111/j.1540-6261.1995.tb04796.x](https://doi.org/10.1111/j.1540-6261.1995.tb04796.x). NBER Working Paper 4778.

**Status.** **used** — explains dividend-trap and omission-drift risk in raw-yield ETFs, closes `#1370`, and supports [docs/tickers/SPYD.md](../tickers/SPYD.md) and `SPYD` versus `SCHD` comparisons.

**Read.** Read on 2026-12-27 via web search of the published abstract, RePEc entry, and NBER working paper summary. The full journal PDF, event-study tables, and appendices remain unread. Numbers below come from the published abstract and secondary summaries and carry that caveat.

## Summary

- **Claim.** Markets underreact to both dividend initiations and dividend omissions. Prices drift in the announcement direction for up to 12 months. Negative drift after omissions exceeds positive drift after initiations.
- **Method.** The authors run an event study on NYSE and AMEX stocks. They select firms that initiate a cash dividend after two dividend-free years or omit a regular dividend. They measure 3-day announcement returns and 12-month post-announcement buy-and-hold abnormal returns. They also test volume, institutional ownership changes, and a long-short calendar-time trading strategy across 25 years.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Short-run announcement return | 3-day window around event | Approximately −7.0% for omissions versus +3.4% for initiations | Secondary summary |
| Yield-adjusted asymmetry | Controlling for dividend yield size | Short-run asymmetry narrows once the authors adjust for the larger yield change of omissions | Secondary summary |
| 12-month post-event drift | Buy-and-hold abnormal return after announcement month | Approximately −11.0% after omissions and +7.5% after initiations | Secondary summary |
| Long-short trading rule | Long initiations, short omissions, 25-year sample | Positive abnormal returns in 22 of 25 years | Secondary summary |
| Clientele turnover | Volume and institutional holdings around event | Only small, temporary volume spikes and no major shift in institutional ownership | Published abstract |

## Where the claims go beyond the evidence

- **Single-stock sample from 1964–1988.** The sample covers an era before modern share repurchases largely replaced cash dividends as the marginal payout channel and before passive dividend ETFs existed.
- **Transaction costs and shorting limits.** Shorting financially distressed firms right after a dividend omission incurs high borrow fees and wide bid-ask spreads that erode paper long-short profits.
- **Factor controls.** Post-1995 asset-pricing tests show that part of long-horizon event drift overlaps with value, momentum, and profitability factors.
- **Unverified table precision.** Without the full PDF, exact sample counts, t-statistics, and subsample decay after 1988 remain unchecked.

## Use in this repo

- **Explains the raw-yield trap in `SPYD`.** `SPYD` selects the 80 highest-yielding S&P 500 stocks by indicated annual dividend yield with no profitability or payout-safety filter. A stock whose price drops ahead of a dividend cut spikes in trailing yield and enters `SPYD` at rebalance. That exposes the fund to the negative omission drift this paper documents.
- **Motivates quality and momentum filters.** Pairing `SPYD` with quality-screened `SCHD` or applying trend and credit-spread filters tests whether avoiding distressed high-yield regimes improves risk-adjusted returns.
- **Closes `#1370`.** Resolves the open literature issue referenced in [docs/tickers/SPYD.md](../tickers/SPYD.md) section 5.
