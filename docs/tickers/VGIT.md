---
ticker: VGIT
written: 2026-12-29T07:15:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  Vanguard Intermediate-Term Treasury ETF (VGIT) tracks 3- to 10-year U.S.
  Treasury securities at a 0.03% expense ratio with deep liquidity and 4.38%
  annual volatility. Over 17.1 years it compounded at 2.06% per year with a
  0.14 Sharpe ratio over three-month Treasury bills, weighed down by an
  unrecovered 16.05% drawdown from August 2020 to October 2022. Its negative
  correlation to SPY (-0.226) and sharp rallies in high-VIX regimes position it
  as an intermediate-duration safe-harbor sleeve rather than a standalone return
  engine.
sources:
  - https://investor.vanguard.com/investment-products/etfs/profile/vgit
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
---

# VGIT

## 1. What it is

Vanguard Intermediate-Term Treasury ETF (`VGIT`, CUSIP `92206C706`, ISIN `US92206C7065`) is a U.S.-listed fixed-income exchange-traded fund managed by The Vanguard Group, Inc. It launched on November 19, 2009 and tracks the Bloomberg U.S. Treasury 3-10 Year Bond Index. The portfolio holds nominal U.S. Treasury notes and bonds with remaining maturities between 3 and 10 years, with average effective duration near 4.8 years. The fund charges a 0.03% annual expense ratio and holds roughly $50.9 billion in total fund net assets ($42.5 billion in the ETF share class). Its 30-day SEC yield sits near 4.87%.

`VGIT` trades on `Nasdaq` in `USD` during regular U.S. equity market hours (09:30 to 16:00 Eastern Time). Over the 252 trading days through 2026-12-28, median daily dollar volume reached $214.1 million, closing at $57.16 on 2026-12-28. `registry/tickers/VGIT.yaml` records a 2 bps bid-ask spread from Vanguard's 30-day median bid-ask spread data (0.02%, checked 2026-12-29).

Under `open_familyoffice/tax.py` and `open_familyoffice/offshore_funds/__init__.py`, `VGIT` is a U.S. regulated investment company distributing monthly interest income. U.S. taxable investors owe ordinary federal income tax on distributions, while U.S. Treasury interest generally stays exempt from state and local income tax. For UK investors, HMRC's approved offshore reporting-fund list (`20261204_Master-Weblist.ods`, reference `V0020-0006`) grants `VGIT` reporting-fund status effective 2010-09-01. UK disposals therefore fall under capital gains tax rather than offshore income gains, while monthly distributions remain taxable as interest income.

## 2. Who runs it

The Vanguard Group, Inc. manages `VGIT` through its Fixed Income Group in Valley Forge, Pennsylvania. Joshua C. Barrickman, CFA, serves as portfolio manager for the ETF under Vanguard Scottsdale Funds, the registered investment company trust issuing the shares. Bloomberg Index Services Limited calculates and maintains the Bloomberg U.S. Treasury 3-10 Year Bond Index. Because `VGIT` is a passively managed index ETF, no operating corporate executive or Form 4 insider-trading record applies.

## 3. The data

`registry/tickers/VGIT.yaml` registers one source: `yahoo-finance` (`VGIT`, daily OHLCV and dividend-adjusted closes).

- **Price tape:** 4,299 daily bars from 2009-11-23 to 2026-12-28 (4,298 returns), with median spacing of 1.0 trading day. There are 0 gaps longer than 7 calendar days (longest 5 days during Hurricane Sandy from 2012-10-26 to 2012-10-31). Adjusted closes incorporate monthly Treasury interest distributions.
- **Known faults:** `VGIT` launched in November 2009, so our history misses the 2008 global financial crisis and earlier double-digit inflation regimes. Daily closing prices reflect secondary-market ETF trades rather than net asset value (NAV), creating minor closing-price bounce. `gdelt` has no news series for `VGIT`.
- **What our copy cannot show:** Daily ETF NAV premiums and discounts, exact effective duration and yield-to-maturity, Treasury auction tails, and intraday FOMC announcement ticks. Better sources to consider (`wanted:`) include daily Vanguard NAV and 30-day SEC yield feeds plus constant-maturity 5-year and 7-year Treasury yields (`DGS5`, `DGS7`).

## 4. How it behaves

From 2009-11-23 through 2026-12-28, `VGIT` compounded at 2.06% per year with 4.38% annual volatility, producing a Sharpe ratio over `DTB3` of 0.14 +/- 0.24. The largest peak-to-trough loss reached 16.05% from 2020-08-04 to 2022-10-20 during the Federal Reserve's aggressive tightening cycle. That drawdown remains unrecovered more than four years later, highlighting the duration risk inside intermediate Treasuries when yields reset from zero.

Daily returns show mild positive skewness of +0.10 and excess kurtosis of 5.52 (normal = 3). Lower and upper tail exponents stay nearly symmetric (Hill tail alpha 3.17 +/- 0.22 lower versus 3.01 +/- 0.21 upper). Raw autocorrelation is significantly negative at lag 1 (-0.042 against a 0.015 Bartlett SE), reflecting ETF closing-price bounce. Lags 5 (-0.010) and 21 (-0.004) sit near zero. Absolute-return autocorrelation stays strong at lags 1 (0.184), 5 (0.195), and 21 (0.141), pointing to persistent rate-volatility regimes.

Calendar means dip slightly on Mondays (-0.007% +/- 0.009%) and peak on Fridays (+0.019% +/- 0.010%). Monthly means are strongest in January (+0.033% +/- 0.014%), July (+0.025% +/- 0.013%), and May (+0.022% +/- 0.014%), and weakest in September (-0.017% +/- 0.014%) and December (-0.012% +/- 0.014%). Across `VIXCLS` and `T10Y2Y` market conditions, daily returns sit near flat in Condition 1 (+0.002%, 49.6% of days) and Condition 2 (+0.008%, 44.3% of days). They surge in Condition 3 (+0.158% +/- 0.072% per day, 0.8% of days) and Condition 4 (+0.047% +/- 0.026% per day, 5.3% of days). Those jumps capture flight-to-safety bids during equity stress.

Against benchmarks, `VGIT` correlates negatively with `SPY` (-0.226, Newey-West beta -0.06 +/- 0.01) and near zero with `BTC-USD` (-0.004). It correlates strongly with `AGG` (0.849, beta 0.79 +/- 0.07) and moderately with `GLD` (0.283, beta 0.07 +/- 0.01). The latest dependency-graph build records no usable causal edge for `VGIT`.

## 5. What drives it

- **Level, slope, and curvature dynamics.** [Common Factors Affecting Bond Returns](../literature/common-factors-bond-returns.md) shows that three yield-curve factors explain roughly 97% to 98% of Treasury return variance. Sitting in the 3- to 10-year belly, `VGIT` captures core level and curvature moves without the extreme convexity swings of 20-year bonds (`TLT`).
- **Yield-curve slope and term premiums.** [Yield Spreads and Interest Rate Movements: A Bird's Eye View](../literature/yield-spreads-interest-rate-movements.md) and [The Information in Long-Maturity Forward Rates](../literature/fama-bliss-forward-rates.md) reject the strict expectations hypothesis. Steep yield curves historically precede falling intermediate yields and positive excess returns over bills, whereas inverted curves erode carry ([Bond Risk Premia](../literature/bond-risk-premia.md)).
- **Treasury supply and preferred habitats.** [Bond Supply and Excess Bond Returns](../literature/bond-supply-excess-bond-returns.md) demonstrates that increases in maturity-weighted Treasury debt lift term spreads and duration risk premiums as risk-averse arbitrageurs absorb issuance. Heavy post-2020 fiscal supply and quantitative tightening directly shaped `VGIT`'s prolonged drawdown.
- **Convenience yield, flights to safety, and FOMC guidance.** [The Aggregate Demand for Treasury Debt](../literature/aggregate-demand-treasury-debt.md) and [Flights to Safety](../literature/flights-to-safety.md) explain `VGIT`'s negative equity beta and sharp Condition 3 rallies. [Do Actions Speak Louder Than Words?](../literature/monetary-policy-actions-statements.md) shows that intermediate yields react more to FOMC forward-guidance surprises than to already-priced policy rate moves.

## 6. What the project knows

`VGIT` is newly onboarded in this PR. No prior strategy, portfolio, or draw in the repository references `VGIT`.

## 7. This quarter

### The quarter's news

Two Federal Open Market Committee (FOMC) policy meetings and elevated autumn inflation prints drove `VGIT` during Q4 2026. Event-session returns below come from `scripts/ticker_news.py VGIT`:

| Session | Event and timing | VGIT return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-28 | FOMC holds federal funds target range at 3.75% to 4.00% on a 10-2 vote (14:00 ET, intraday) | -0.14% | -0.48% |
| 2026-12-09 | FOMC votes 12-0 to raise target range 25 bps to 4.00% to 4.25% with hawkish 2027 dot plot (14:00 ET, intraday) | +0.26% | +0.21% |

Consistent with [Do Actions Speak Louder Than Words?](../literature/monetary-policy-actions-statements.md), intermediate and 10-year Treasury yields repriced higher ahead of December. Sticky inflation pushed 10-year yields above 5.0% in mid-November. Once the anticipated 25-bps hike landed on December 9, 10-year yields fell roughly 9 to 13 bps in a relief rally. That move lifted `VGIT` by +0.26% on the session (+0.21% over `SPY`).

For `gdelt` sentiment: Not applicable (`gdelt` has no series for `VGIT`).

### Ahead

- **Q1 2027 FOMC meetings:** Late-January and mid-March 2027 FOMC decisions will test persistent core inflation. Markets will watch whether policy moves toward the 4.6% year-end 2027 median projection.
- **Monthly index rebalances:** Bloomberg rebalances the U.S. Treasury 3-10 Year Bond Index at each month-end. The index removes notes below 3 years to maturity and adds newly auctioned 10-year notes.
- **Monthly interest distributions:** `VGIT` pays Treasury interest monthly, with coupon income reflecting near-4.87% yields as lower-coupon legacy notes mature out of the index.

## 8. Ideas

- **Standalone `VGIT` trend and curve-gated timing:** [Yield Spreads and Interest Rate Movements: A Bird's Eye View](../literature/yield-spreads-interest-rate-movements.md) and [Common Factors Affecting Bond Returns](../literature/common-factors-bond-returns.md) motivate curve-gated duration timing. Hold `VGIT` only when trend or `T10Y2Y` slope is positive. Refutation test: standalone `VGIT` timing fails to beat `DTB3` or clear the deflated Sharpe ratio gate (`data_through: 2026-12-28`).
- **Equity-stress flight-to-safety gate (`VIXCLS`):** Condition 3 (+0.158%/d) and Condition 4 (+0.047%/d) show `VGIT` rallies during equity panics ([Flights to Safety](../literature/flights-to-safety.md)). Refutation test: holding `VGIT` only when `VIXCLS` exceeds 20 fails to clear the deflated Sharpe gate net of spreads (`data_through: 2026-12-28`).
- **Safe-harbor dual-momentum switches (`SPY`, `QQQ`, `GLD`, `NVDA`, `SMH`):** Negative `SPY` correlation (-0.226) and 4.38% volatility position `VGIT` as an intermediate-duration risk-off sanctuary paired with equities or gold. Refutation test: monthly dual-momentum switches pairing `VGIT` with `SPY`, `QQQ`, `GLD`, `NVDA`, or `SMH` fail to beat static 1/N or fail the deflated Sharpe gate (`data_through: 2026-12-28`).
- **Treasury curve duration rotation (`VGIT` vs `TLT` and `VGIT` vs `VGSH`):** [Bond Supply and Excess Bond Returns](../literature/bond-supply-excess-bond-returns.md) and [Common Factors Affecting Bond Returns](../literature/common-factors-bond-returns.md) motivate curve rotation. Switch between the 3- to 10-year belly (`VGIT`), the short end (`VGSH`), and the 20-year long end (`TLT`). Refutation test: curve-rotation switches fail to cut `TLT`'s drawdown or fail the deflated Sharpe gate (`data_through: 2026-12-28`).
