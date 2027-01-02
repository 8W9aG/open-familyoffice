# Micron directional post-earnings drift

## In brief

- **Claim:** Holding `MU` for 45 days after earnings only on positive 3-day momentum captures post-earnings drift.
- **Rule:** Hold `MU` daily within 1,080 hours of an 8-K Item 2.02 filing when 3-day return is positive, else bills.
- **Result:** Sharpe -0.19 against `MU`'s +0.48 from 1984 to 2026, with a drawdown of 89.8% against 98.2%; rejected.

## Thesis

- **Claim:** Holding `MU` only inside the 45-day window after Form 8-K Item 2.02 earnings releases when short-term momentum (`return(price, 3) > 0`) confirms positive market reception captures post-earnings drift while sidestepping peak-cycle earnings inversions.
- **Mechanism:** Bernard and Thomas (1989) document post-earnings announcement drift over the quarter following an earnings surprise. Because `MU` often drops on record earnings when forward ASP growth slows (e.g., −6.22% on 2026-12-18), gating entry on positive short-term price reaction filters cyclical inversions.
- **Sources:** Bernard and Thomas (1989), *Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?* (`docs/literature/post-earnings-drift.md`, sample end 1986, published 1989), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Daily rebalance on `MU`. Hold `MU` 100% long when within 1,080 hours (45 calendar days) of a `sec-edgar/723125` 8-K Item 2.02 filing and `return(price, 3) > 0`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to capture positive drift with minimal drawdown. Refuted if high daily turnover and sitting in bills outside earnings windows produce low Sharpe and fail DSR.

## Result

The numbers in this section are from the first run. The note of 2027-01-02 below has the current ones.

- **Outcome (`rejected`, DSR 0.563):** Over 1984-06-08 to 2026-12-22 (10,718 bars, only 585 in market), the rule returned **+3.1%/yr** net of costs and before UK tax at 11.0% volatility (**Sharpe +0.02**, max drawdown **−40.5%**) against `MU`'s +15.7%/yr (Sharpe +0.48, max drawdown −98.2%).
- **Thesis evaluation:** Refuted. Sitting in bills 94.5% of the time plus daily 3-day momentum whipsaws inside the 45-day window erased equity compounding and failed DSR (0.563 vs. 0.95).
- **Proxy limits:** `alpha-vantage-earnings` consensus EPS for `MU` is empty locally (`wanted`).

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings: 37 for `MU`, from December 2017. Now it holds 92, from September 2004. So before December 2017 the rule had only held bills, and it now trades from 2004. The run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone make the change.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods in the market | 585 of 10,718 | 1,462 of 10,718 |
| Return a year, net | +2.90% | −1.52% |
| Volatility | 11.0% | 17.3% |
| Sharpe ratio, net | +0.010 | −0.193 |
| Sharpe ratio of `MU` held | +0.475 | +0.475 |
| Maximum drawdown | −42.2% | −89.8% |
| Deflated Sharpe ratio | 0.526 | 0.104 |

The earlier result looked better only because the rule sat in bills in years whose releases were missing. With them, the rule loses money, and the maximum drawdown check now fails too. Item 2.02 began in August 2004, so the rule still holds bills before that.
