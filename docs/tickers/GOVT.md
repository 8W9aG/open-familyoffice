---
ticker: GOVT
written: 2026-12-28T22:40:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  GOVT is the iShares U.S. Treasury Bond ETF, tracking 1- to 30-year nominal U.S. Treasury
  securities for 5 bps a year on Cboe BZX. Its 14.8-year tape delivers +1.14% a year at
  4.77% volatility (Sharpe -0.11 over DTB3), with an unrecovered 19.07% drawdown from August
  2020 and a -0.177 correlation to SPY. Its value is not standalone return but crisis
  convexity, as high-VIX steep-curve days average +0.184% a day.
sources:
  - https://www.ishares.com/us/products/239464/ishares-us-treasury-bond-etf
  - https://www.blackrock.com/prospectus
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://www.treasurydirect.gov/auctions/announcements-data-results/
---

## 1. What it is

`GOVT` is the iShares U.S. Treasury Bond ETF, launched by BlackRock on 2012-02-14 (first `yahoo-finance` bar 2012-02-24). It tracks the ICE U.S. Treasury Core Bond Index, which holds fixed-rate nominal U.S. Treasury notes and bonds with remaining maturities from 1 to 30 years. The index excludes Treasury bills under one year, inflation-linked TIPS, floating-rate notes, and strips. Effective duration sits near 5.4 to 5.5 years, placing `GOVT` between short-term `VGSH` (1 to 3 years) and long-term `TLT` (20+ years).

The fund charges a unitary expense ratio of 0.05% a year. Shares list on Cboe BZX (ISIN `US46429B2676`, CUSIP `46429B267`) during regular U.S. equity hours (09:30 to 16:00 ET). Liquidity is deep: trailing 252-day median daily dollar volume is $190.06M, and iShares reports a 30-day median bid-ask spread of 0.05% (5 bps in `registry/tickers/GOVT.yaml`).

Under `open_familyoffice/tax.py` and `open_familyoffice/offshore_funds/__init__.py`, `GOVT` is a U.S.-domiciled ETF that does not appear on HMRC's 2026-12-04 approved reporting-fund list. UK taxable holders therefore pay marginal income tax on disposal gains as offshore income gains under SI 2009/3001, without the capital-gains allowance. U.S. taxable holders pay federal ordinary income tax on monthly Treasury distributions, which are generally exempt from state and local income tax.

## 2. Who runs it

BlackRock Fund Advisors (BFA) manages `GOVT` under a unitary advisory fee structure, while ICE Data Indices, LLC maintains the ICE U.S. Treasury Core Bond Index. Per the current iShares statutory prospectus, three portfolio managers share day-to-day responsibility for the fund:

- **James Mauro** manages `GOVT` since its 2012 launch and oversees iShares fixed-income index portfolios at BlackRock.
- **Jonathan Graves** joined the `GOVT` portfolio-management roster in 2025.
- **Marcus Tom** joined the `GOVT` portfolio-management roster in 2025, following Karen Uyehara's transition off the roster in mid-2025.

Because `GOVT` is a passive index ETF, management skill does not seek alpha. Its job is tight index tracking and low-cost rebalancing across monthly Treasury refunding cycles.

## 3. The data

Our store holds daily `yahoo-finance` bars (`registry/tickers/GOVT.yaml`) from 2012-02-24 through 2026-12-28 (3,732 bars, 3,731 returns, zero gaps over 7 days). The longest gap is 5 calendar days during Hurricane Sandy (2012-10-26 to 2012-10-31). Adjusted closes reinvest monthly coupon distributions on ex-dividend dates.

- **No survivorship bias in the ETF series itself**, as `GOVT` traded continuously since launch. However, its 2012 inception omits the 1970s stagflation, the 1980s disinflation, and the 2008 global financial crisis.
- **Point-in-time limits.** Daily closes reflect Cboe BZX 16:00 ET trades rather than 15:00 ET bond-market closes, creating occasional NAV-to-price tracking noise on volatile FOMC days.
- **What our copy cannot show.** We lack intraday bars, daily effective duration, option-adjusted yield-to-maturity, monthly index-extension schedules, and primary-dealer auction bid-to-cover ratios. Future strategies that time duration directly would want FRED par-yield curves (`DGS2`, `DGS10`, `DGS30`) and live Treasury ETF flow data.

## 4. How it behaves

Over its 14.8-year history (2012-02-24 to 2026-12-28), `GOVT` returned 1.14% a year with 4.77% annual volatility, producing a Sharpe ratio over `DTB3` of -0.11 +/- 0.26. The series reflects two opposite rate regimes: eight years of falling yields through August 2020, followed by the 2021 to 2023 inflation shock. `GOVT` peaked at an adjusted close of $23.86 on 2020-08-04 and fell 19.07% to its 2023-10-19 trough. It remains 7.57% below peak at $22.05 on 2026-12-28.

Return geometry differs sharply from equities. Skew is slightly positive (+0.06) and kurtosis is 8.43. The upper Hill tail exponent (2.83 +/- 0.21) is heavier than the lower tail (3.41 +/- 0.25), reflecting sudden flight-to-safety rallies. Lag-1 raw autocorrelation is -0.044 (2.75 times the 0.016 Bartlett standard error), indicating mild next-day reversal. Lags 5 (+0.015) and 21 (-0.005) sit near zero. Absolute-return autocorrelation stays high at 0.239 (lag 1), 0.188 (lag 5), and 0.144 (lag 21), showing persistent volatility clustering.

Calendar and regime splits expose clear structure:

- **Day of week.** Mondays average -0.026% +/- 0.011%, while Wednesdays (+0.021% +/- 0.011%) and Fridays (+0.017% +/- 0.012%) average positive returns.
- **Month of year.** November (+0.023%) and January (+0.021%) lead, while September (-0.028% +/- 0.015%) and October (-0.012%) lag.
- **Market conditions (`VIXCLS`, `T10Y2Y`).** Quiet regimes (Conditions 1 and 2, 97.4% of days) average -0.002% and +0.008% a day. Condition 3 (high VIX with a steep curve, 0.9% of days, n = 34) averages +0.184% +/- 0.101% a day. Condition 4 (1.7% of days, n = 62) averages +0.006% +/- 0.078% a day.
- **Cross-asset correlations.** `GOVT` correlates -0.177 with `SPY` (beta -0.05 +/- 0.01), +0.851 with `AGG` (beta 0.84 +/- 0.07), +0.283 with `GLD` (beta 0.08 +/- 0.01), and +0.006 with `BTC-USD`. The latest dependency graph records no usable edge.

## 5. What drives it

Nominal Treasury returns split into expected future short-rate paths and time-varying term premia. [The Information in Long-Maturity Forward Rates](../literature/fama-bliss-forward-rates.md) shows that forward-spot spreads predict excess Treasury returns rather than pure future rate changes. [Bond Risk Premia](../literature/bond-risk-premia.md) extends this result with a single tent-shaped combination of forward rates. [Pricing the Term Structure with Linear Regressions](../literature/pricing-term-structure-linear-regressions.md) estimates a five-factor ACM model that beats four-factor benchmarks out of sample.

Macroeconomic regimes and crisis demand drive the other half of `GOVT`'s behaviour. [Macro Factors in Bond Risk Premia](../literature/macro-factors-bond-risk-premia.md) shows that real-activity and inflation factors explain 21% to 26% of one-year Treasury excess return variance beyond forward spreads. [Flights to Safety](../literature/flights-to-safety.md) finds that sovereign bonds beat equities by 2.7% on rare stress days (under 2% of days). [Macroeconomic Drivers of Bond and Equity Risks](../literature/campbell-sunderam-viceira-bonds.md) explains why stock-bond correlation flips positive during inflation shocks. That flip turns duration from a hedge into a loss, as happened in 2022.

## 6. What the project knows

`GOVT` is newly onboarded to the registry alongside this report, so no earlier draws or merged strategies on `main` trade or read it yet. Related Treasury ETFs in the store include `VGSH` (`docs/tickers/VGSH.md`), `IEF`, and `TLT`. Prior Treasury tests across the repository show that standalone long-duration bond strategies struggle after 2021 unless paired with trend filters, volatility management, or equity-crisis rotation.

## 7. This quarter

### The quarter's news

`GOVT` closed at $22.05 on 2026-12-28, up 2.19% in Q4 2026 (from 2026-09-30) and down 0.55% year to date (from 2025-12-31). `gdelt` sentiment is Not applicable because `gdelt` has no series for `GOVT`. Five macro sessions shaped the quarter (returns from `scripts/ticker_news.py`):

| Session | Event and timing | GOVT return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-22 | Risk-off equity drop and 5-year TIPS auction (intraday) | +0.82% | +2.00% |
| 2026-10-28 | FOMC pauses federal funds rate at 3.75% to 4.00% (14:00 ET) | -0.27% | -0.61% |
| 2026-11-04 | First full session after U.S. midterm elections (overnight) | +0.32% | -1.34% |
| 2026-11-12 | $25B 30-year Treasury refunding auction at 5.441%, 2.36 bid-to-cover (13:00 ET) | -0.54% | -0.19% |
| 2026-12-09 | FOMC raises federal funds rate 25 bps to 4.00% to 4.25% (14:00 ET) | +0.36% | +0.31% |

On 2026-11-12, `GOVT` traded 222.82M shares as markets digested the soft 30-year auction and hot November 10 CPI data. On 2026-12-09, `GOVT` rallied +0.36% despite the unanimous 25-bps rate hike, as long-end yields eased on tighter inflation control.

### Ahead

Three scheduled macro calendars govern `GOVT` in Q1 2027:

- **FOMC policy meetings** in late January and March 2027, where futures price further tightening risk following December's hawkish dot plot.
- **Quarterly Treasury refunding** in February 2027, when the U.S. Treasury announces 3-, 10-, and 30-year auction sizes.
- **Monthly index rebalancing** on the last business day of each month, when the ICE U.S. Treasury Core Bond Index rolls bonds dropping below one year of remaining maturity out of the portfolio.

## 8. Ideas

All observations above are in-sample descriptions up to `data_through: 2026-12-28` and never constitute an edge on their own.

- **Equity-Treasury crisis rotation (`SPY` vs `GOVT`).** Source: [Flights to Safety](../literature/flights-to-safety.md) and Condition 3 (+0.184%/day). Test: hold `SPY` when `VIXCLS` stays low and `SPY` trends up, rotating into `GOVT` during stress. Refuted if net Sharpe fails to beat `SPY` buy-and-hold or StepM. `data_through: 2026-12-28`.
- **Duration-curve duel (`GOVT` vs `VGSH` and `TLT`).** Source: [Pricing the Term Structure with Linear Regressions](../literature/pricing-term-structure-linear-regressions.md) and [The Information in Long-Maturity Forward Rates](../literature/fama-bliss-forward-rates.md). Test: rotate across `VGSH`, `GOVT`, and `TLT` by 6- to 12-month momentum or `T10Y2Y` slope. Refuted if net Sharpe trails `VGSH` or fails exposure-null checks. `data_through: 2026-12-28`.
- **Trend-filtered core Treasury (`GOVT` vs cash).** Source: `docs/tickers/GOVT.md` section 4 (-19.07% unrecovered 2020-2023 drawdown). Test: hold `GOVT` only above its 126- or 200-day moving average. Refuted if net Sharpe stays negative or trails `DTB3`. `data_through: 2026-12-28`.
- **Equity-Treasury barbell (`SPY`/`GOVT` and `QQQ`/`GOVT`).** Source: [Macroeconomic Drivers of Bond and Equity Risks](../literature/campbell-sunderam-viceira-bonds.md) and -0.177 `SPY` correlation. Test: pair equity trend with `GOVT` ballast or inverse-volatility weighting. Refuted if net Sharpe or drawdown fails to beat buy-and-hold benchmarks. `data_through: 2026-12-28`.
- **Short-term weekly reversal falsification.** Source: lag-1 autocorrelation (-0.044) and `docs/tickers/GOVT.md` section 4. Test: trade weekly mean reversion or short-horizon momentum on `GOVT`. Refuted if 5-bps spread and turnover wipe out gross signal. `data_through: 2026-12-28`.
