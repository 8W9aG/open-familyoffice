---
ticker: VGSH
written: 2026-12-28T12:25:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Vanguard Short-Term Treasury ETF (VGSH) tracks 1- to 3-year U.S. Treasury
  securities at a 0.03% expense ratio with deep liquidity and 1.39% annual
  volatility. Over 17.1 years it compounded at 1.40% per year with a -0.10
  Sharpe ratio over three-month Treasury bills, reflecting the high convenience
  yield on short Treasuries and the 2021 to 2022 rate shock. Its negative
  correlation to SPY (-0.166) and positive returns in high-VIX regimes position
  it as a crisis parking asset rather than a standalone return engine.
sources:
  - https://investor.vanguard.com/investment-products/etfs/profile/vgsh
  - https://www.gov.uk/government/publications/offshore-funds-list-of-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
---

# VGSH

## 1. What it is

Vanguard Short-Term Treasury ETF (`VGSH`, ISIN `US92206C1027`) is a U.S.-listed fixed-income exchange-traded fund managed by The Vanguard Group, Inc. It tracks the Bloomberg U.S. Treasury 1-3 Year Bond Index, holding roughly 91 to 94 nominal U.S. Treasury notes and bonds with maturities between 1 and 3 years. Average effective duration sits near 1.8 to 1.9 years. The fund charges a 0.03% annual expense ratio and manages roughly $36.4 billion to $41.2 billion in net assets.

`VGSH` trades on `Nasdaq` in `USD` during regular U.S. equity market hours (09:30 to 16:00 Eastern Time). Over the 252 trading days through 2026-12-24, median daily volume was 3,571,200 shares ($208.27 million). `registry/tickers/VGSH.yaml` records a 2 bps bid-ask spread from Vanguard product data (checked 2026-12-28).

Under `open_familyoffice/tax.py` and `open_familyoffice/offshore_funds/__init__.py`, `VGSH` is a U.S. regulated investment company distributing monthly interest income. U.S. taxable investors owe ordinary federal income tax on distributions, though U.S. Treasury interest is generally exempt from state and local income tax. For UK investors, HMRC's approved offshore reporting-fund list (`20261204_Master-Weblist.ods`, reference `V0020-0007`) grants `VGSH` reporting-fund status effective 2010-09-01. UK disposals therefore fall under capital gains tax rather than offshore income gains, while interest distributions remain taxable as interest income.

## 2. Who runs it

The Vanguard Group, Inc. manages `VGSH` through its Fixed Income Group in Valley Forge, Pennsylvania. Vanguard Scottsdale Funds is the registered investment company trust that issues the ETF shares. Bloomberg Index Services Limited calculates and maintains the benchmark Bloomberg U.S. Treasury 1-3 Year Bond Index. Because `VGSH` is a passively managed index ETF, no operating corporate executive or Form 4 insider-trading record applies.

## 3. The data

`registry/tickers/VGSH.yaml` registers one source: `yahoo-finance` (`VGSH`, daily OHLCV and dividend-adjusted closes).

- **Price tape:** 4,298 daily bars from 2009-11-23 to 2026-12-24 (4,297 returns), with median spacing of 1.0 trading day. There are 0 gaps longer than 7 calendar days (longest 5 days during Hurricane Sandy from 2012-10-26 to 2012-10-31). Adjusted closes incorporate monthly interest distributions.
- **Known faults:** `VGSH` launched in November 2009, so the history misses the 2008 global financial crisis and earlier double-digit inflation regimes. Daily closing prices reflect ETF secondary-market trades rather than net asset value (NAV), creating minor premium/discount bounce. `gdelt` has no news series for `VGSH`.
- **What our copy cannot show:** Daily ETF NAV premiums and discounts, exact portfolio duration and yield-to-maturity, Treasury repo specialness, and intraday FOMC announcement ticks. Better sources to consider (`wanted:`) include daily Vanguard NAV and 30-day SEC yield feeds plus constant-maturity 2-year Treasury yields (`DGS2`).

## 4. How it behaves

From 2009-11-23 through 2026-12-24, `VGSH` compounded at 1.40% per year with 1.39% annual volatility, producing a Sharpe ratio over `DTB3` of -0.10 +/- 0.24. The largest peak-to-trough loss was 5.70% from 2021-04-20 to 2022-10-20 during the Federal Reserve's rapid tightening cycle, taking 573 trading days to recover. On 2026-12-24, `VGSH` closed at $57.49, just 0.50% below its 2026-12-15 adjusted all-time high of $57.78. It gained 0.85% in Q4 2026 and 1.30% for 2026 year to date.

Daily returns show positive skewness of +0.54 and kurtosis of 11.95 (normal = 3), reflecting sharp flight-to-safety rallies during equity panics. Lower and upper tail exponents match closely (Hill tail alpha 2.48 +/- 0.17 lower versus 2.55 +/- 0.17 upper). Raw autocorrelation is significantly negative at lag 1 (-0.078 against a 0.015 Bartlett SE), reflecting ETF closing-price bounce. Lags 5 (+0.021) and 21 (+0.006) sit near zero. Absolute-return autocorrelation is strong at lags 1 (0.278), 5 (0.213), and 21 (0.165), showing persistent interest-rate volatility regimes.

Calendar means are negative on Mondays (-0.005%) and highest on Thursdays (+0.011%) and Wednesdays (+0.010%). Monthly means are positive in 11 of 12 months (strongest in January at +0.010% and slightly negative only in September at -0.002%). Across `VIXCLS` and `T10Y2Y` market conditions, returns stay flat in Condition 1 (+0.001% per day, 49.6% of days). They peak in Condition 3 (+0.059% per day, 0.8% of days) and Condition 4 (+0.011% per day, 5.3% of days).

Against benchmarks, `VGSH` correlates negatively with `SPY` (-0.166, Newey-West beta -0.01 +/- 0.00) and near zero with `BTC-USD` (-0.015). It correlates positively with `AGG` (0.668, beta 0.20 +/- 0.02) and `GLD` (0.257, beta 0.02 +/- 0.00). The latest dependency-graph build records no usable causal edge for `VGSH`.

## 5. What drives it

- **Forward-rate term premiums and curve roll-down.** [The Information in Long-Maturity Forward Rates](../literature/fama-bliss-forward-rates.md) shows that forward-spot spreads predict 1-year excess returns on 2- to 5-year Treasuries through time-varying term premiums. Steep curves reward extending from bills into `VGSH`, while inverted curves erode excess carry ([Bond Risk Premia](../literature/bond-risk-premia.md), [Carry](../literature/carry.md)).
- **Treasury convenience yield.** [The Aggregate Demand for Treasury Debt](../literature/aggregate-demand-treasury-debt.md) documents roughly 73 basis points per year in safety and liquidity convenience yield (46 bps liquidity, 26 bps safety). Because 1- to 3-year notes sit near the money-like front end, investors accept low standalone excess return over `DTB3` in exchange for crisis liquidity.
- **FOMC path factor ("words" over "actions").** [Do Actions Speak Louder Than Words?](../literature/monetary-policy-actions-statements.md) separates FOMC surprises into a target factor and a path factor. Two-year yields and `VGSH` respond far more to forward-guidance revisions about future policy than to already-priced rate moves.
- **Inflation and zero-lower-bound regimes.** [Best Strategies for Inflationary Times](../literature/best-strategies-inflationary-times.md) and [Zero Lower Bound Yields](../literature/zero-lower-bound-yields.md) show that inflation shocks hurt even short-duration Treasuries. The 2021 to 2022 cycle proved this in nominal and real terms.

## 6. What the project knows

`VGSH` is newly onboarded in this PR. No prior strategy, portfolio, or draw in the repository references `VGSH`.

## 7. This quarter

### The quarter's news

Two scheduled Federal Open Market Committee (FOMC) decisions and rising front-end inflation expectations shaped `VGSH` in Q4 2026. Event-session returns below come from `scripts/ticker_news.py VGSH`:

| Session | Event and timing | VGSH return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-28 | FOMC holds federal funds target range steady at 3.75% to 4.00% amid sticky CPI prints (14:00 ET, intraday) | +0.03% | -0.31% |
| 2026-12-09 | FOMC votes 12-0 to raise target range 25 bps to 4.00% to 4.25% with hawkish 2027 projections (14:00 ET, intraday) | +0.07% | +0.02% |

Consistent with [Do Actions Speak Louder Than Words?](../literature/monetary-policy-actions-statements.md), 2-year Treasury yields repriced higher in November (from near 4.45% toward 4.85%) ahead of the December hike. Once the widely anticipated 25-bps increase arrived on December 9, `VGSH` edged higher (+0.07%). It hit an adjusted high of $57.78 on December 15 and closed at $57.49 on December 24.

For `gdelt` sentiment: Not applicable (`gdelt` has no series for `VGSH`).

### Ahead

- **FOMC meetings in Q1 2027:** The late-January and mid-March 2027 FOMC meetings will test sticky inflation. Markets will watch whether policy rises above the 4.00% to 4.25% range.
- **Monthly index rebalances:** Bloomberg rebalances the U.S. Treasury 1-3 Year Bond Index at each month-end, rolling notes that drop below 1 year to maturity out of `VGSH` and adding newly issued 3-year notes.
- **Monthly interest distributions:** `VGSH` distributes Treasury interest early each month, with payouts reflecting higher 4.85% front-end yields as older coupons roll off.

## 8. Ideas

- **Standalone `VGSH` trend and curve-gated timing:** [The Information in Long-Maturity Forward Rates](../literature/fama-bliss-forward-rates.md) suggests holding 1- to 3-year notes over bills when `T10Y2Y` slope is positive. Refutation test: standalone `VGSH` timing fails to clear the deflated Sharpe ratio gate over 2009-2026 (`data_through: 2026-12-24`).
- **Equity-stress flight-to-safety gate (`VIXCLS`):** Condition 3 (+0.059%/d) and Condition 4 (+0.011%/d) show `VGSH` rallies during equity turbulence ([The Aggregate Demand for Treasury Debt](../literature/aggregate-demand-treasury-debt.md)). Refutation test: holding `VGSH` only when `VIXCLS` exceeds 20 fails to beat `DTB3` net of spreads (`data_through: 2026-12-24`).
- **Safe-harbor dual-momentum switches (`SPY`, `QQQ`, `GLD`, `NVDA`, `SMH`):** Negative equity correlation (-0.166 with `SPY`) and 1.39% volatility position `VGSH` as a liquid risk-off sanctuary paired with high-beta equities or gold. Refutation test: monthly dual-momentum switches pairing `VGSH` with `SPY`, `QQQ`, `GLD`, `NVDA`, or `SMH` fail to beat static 1/N or fail the deflated Sharpe gate (`data_through: 2026-12-24`).
- **Treasury duration rotation (`VGSH` vs `TLT`):** [Do Actions Speak Louder Than Words?](../literature/monetary-policy-actions-statements.md) and [The Information in Long-Maturity Forward Rates](../literature/fama-bliss-forward-rates.md) motivate switching between short notes (`VGSH`) and long bonds (`TLT`). Refutation test: `VGSH`-`TLT` dual momentum fails to cut `TLT`'s drawdown or clear the deflated Sharpe gate (`data_through: 2026-12-24`).
