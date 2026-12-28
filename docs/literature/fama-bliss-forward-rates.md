# The Information in Long-Maturity Forward Rates

## Citation

Eugene F. Fama (University of Chicago) and Robert R. Bliss (University of Chicago). "The Information in Long-Maturity Forward Rates." *The American Economic Review*, Vol. 77, No. 4, pp. 680-692, September 1987. Stable URL: <https://www.jstor.org/stable/1814539>. No public replication code accompanies the original article.

## Status

**used** — Shows how time-varying term premiums and mean-reverting interest rates govern excess returns in the 1- to 5-year Treasury maturities held by `VGSH` (`docs/tickers/VGSH.md`).

## Read

Read on 2026-12-28 from published bibliographic records and academic summaries of the *American Economic Review* article. We did not read the full PDF tables verbatim.

## Summary

- **Claim:** Forward-spot spreads forecast 1-year excess returns on 2- to 5-year U.S. Treasuries, while their ability to forecast future spot-rate changes rises with horizon.
- **Method:** Time-series regressions using CRSP U.S. Treasury zero-coupon yield curves for maturities from 1 to 5 years. The authors regress 1-year bond excess returns and future spot-rate changes on forward-spot spreads across horizons from 1 to 4 years.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| 1-year and 2-year spot-rate change regressions | R-squared near zero (often below 1%), rejecting the strict expectations hypothesis at short horizons |
| 3-year and 4-year horizon spot-rate regressions | R-squared rises markedly (roughly 7% to 19% across specifications) as slow mean reversion emerges |
| Excess bond return regressions | Forward-spot spreads predict 1-year excess returns on 2- to 5-year Treasuries due to time-varying term premiums |
| Interest-rate dynamics | Short-term interest rates follow a slow mean-reverting process rather than a pure random walk |

## Where the claims go beyond the evidence

- **Post-war U.S. sample only.** The 1964 to 1985 Treasury sample spans a single inflationary cycle and its Volcker disinflation.
- **Zero-coupon curve interpolation.** Synthetic zero-coupon yields can introduce measurement noise across coupon-bearing Treasury notes.
- **Gross returns without trading costs.** The excess-return regressions ignore bid-ask spreads, roll costs, and fund expenses.

## Use in this repo

- **Directly covers `VGSH`'s maturity bucket.** `VGSH` tracks 1- to 3-year U.S. Treasuries (`docs/tickers/VGSH.md`), where time-varying term premiums and roll-down drive returns relative to `DTB3` bills.
- **Complements multi-maturity factor models.** Pairs with [Bond Risk Premia](bond-risk-premia.md) and [Carry](carry.md) to explain why steep yield curves reward extending from bills into short notes while inverted curves punish it.
- **Motivates curve-gated strategies.** Suggests testing `T10Y2Y` yield-curve gates and short-versus-long Treasury duels (`VGSH` vs `TLT`) in the `vgsh-*` strategy suite.
