# Semiconductor peer earnings diffusion after Micron results

Built for the `SNDK` deep dive to test Cohen and Frazzini's (2008, #2320) economic-links return diffusion across semiconductor peers after Micron (`MU`) earnings releases.

## In brief

- **Claim:** Positive excess returns on `MU` earnings releases diffuse slowly into semiconductor peers including `SNDK`.
- **Rule:** Daily, hold nine registered semiconductor peers inverse-volatility weighted (25% cap) for 35 calendar days after each `MU` 8-K Item 2.02 release when `MU`'s 5-day return beats `SPY` by more than 2%. Otherwise hold bills.
- **Result:** Net Sharpe −0.35 vs. +0.70 for 1/N (1993–2026), max drawdown −77.1%, DSR 0.02; rejected.

## The claim and mechanism

`MU` correlates 0.778 with `SNDK` and files quarterly Item 2.02 results five to seven weeks before `SNDK` (`docs/tickers/SNDK.md`). If memory and semiconductor demand news diffuses slowly (Cohen & Frazzini, 2008), holding semiconductor peers after strong `MU` earnings reactions should capture delayed drift while sitting in bills otherwise.

## The sources

- Cohen, L., and Frazzini, A. (2008). Economic links and predictable returns. *Journal of Finance* 63(4), 1977–2011 (`docs/literature/economic-links-predictable-returns.md`).

## The result

The numbers in this section are from the first run. The note of 2027-01-02 below has the current ones.

`scripts/backtest.py sndk-mu-earnings-diffusion` ran from 1993-02-09 to 2026-12-21 (8,525 periods) with one trial.

**Verdict label: rejected.** Net annualized return was +3.5% (Sharpe +0.18, Sortino +0.25, volatility 6.0%, max drawdown −31.4%, DSR 0.85) against +23.0% a year (Sharpe +0.70, max drawdown −77.9%) for 1/N buy-and-hold.

**What the result means.** While volatility and drawdown dropped sharply, stepping into bills outside the 35-day post-`MU` window gave up most secular semiconductor compounding and failed DSR (0.85 vs. 0.95) and excess return after costs.

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the `MU` releases in EDGAR's list of recent filings: 37, from December 2017. Now it holds 92, from September 2004, so the rule trades from 2004. The run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone make the change.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods in the market | 306 of 8,525 | 795 of 8,525 |
| Return a year, net | +3.50% | −1.18% |
| Volatility | 6.0% | 9.2% |
| Sharpe ratio, net | +0.174 | −0.348 |
| Maximum drawdown | −31.5% | −77.1% |
| Deflated Sharpe ratio | 0.844 | 0.022 |

The earlier result looked better only because the rule sat in bills in years whose releases were missing. With them, the peers lose money after costs in the 35 days after a strong `MU` release. So the test gives no support for slow diffusion from `MU` to its peers, and the maximum drawdown check now fails too.
