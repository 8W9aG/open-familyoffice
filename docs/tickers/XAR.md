---
ticker: XAR
written: 2026-12-30T09:00:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  SPDR S&P Aerospace & Defense ETF (XAR) tracks the modified equal-weighted S&P Aerospace
  & Defense Select Industry Index across roughly 45 to 50 U.S. defense and aerospace stocks.
  Over 15.2 years of daily data it compounded at 17.09% annually with 22.80% volatility,
  strong volatility clustering, and losses concentrated in high-VIX regimes. For U.K.
  investors, XAR is not an HMRC reporting fund, so disposal gains face offshore income gain
  taxation.
sources:
  - https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-aerospace-defense-etf-xar
  - https://www.spglobal.com/spdji/en/indices/equity/sp-aerospace-defense-select-industry-index/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://doi.org/10.2469/faj.v48.n3.26
  - https://doi.org/10.2469/faj.v67.n4.1
  - https://doi.org/10.1016/j.rfe.2007.02.001
---

## 1. What it is

`XAR` is the SPDR S&P Aerospace & Defense ETF (ISIN `US78464A6313`, CUSIP `78464A631`). State Street Global Advisors launched the fund on 2011-09-28. It tracks the S&P Aerospace & Defense Select Industry Index across roughly 45 to 50 U.S.-listed aerospace and defense companies from the S&P Total Market Index.

Unlike market-cap-weighted peers such as `PPA`, `XAR` uses a modified equal-weighted index with quarterly rebalancing. That design caps mega-cap prime dominance. The top ten holdings represent roughly 32% to 34% of assets, with single names clustering near 3% to 3.5% at rebalance. Prominent holdings include `LMT`, TransDigm, HEICO, Huntington Ingalls, L3Harris, Northrop Grumman, and mid-cap aerospace suppliers. The fund charges a 0.35% gross expense ratio.

`XAR` trades on NYSE Arca in U.S. dollars during standard U.S. equity hours (09:30 to 16:00 Eastern Time). Over the 252 trading days ending 2026-12-29, median daily volume reached 236,050 shares ($61.05 million). The registry (`registry/tickers/XAR.yaml`) records an 11 bps quoted spread, matching State Street's reported 0.11% 30-day median bid-ask spread.

**Offshore tax status.** Under `open_familyoffice/offshore_funds/__init__.py` and `open_familyoffice/costs/tax.py`, `XAR` is a U.S.-domiciled offshore fund that does not appear on HMRC's 2026-12-04 approved offshore reporting funds list (checked by ISIN `US78464A6313`). U.K. disposal gains therefore face offshore income gain taxation at marginal income rates without the annual capital gains allowance. U.S., Australian, New Zealand, and UAE tax profiles follow standard U.S. ETF rules, with dividend withholding of 0% (U.S.), 15% (U.K., Australia, New Zealand), or 30% (UAE).

## 2. Who runs it

SSGA Funds Management, Inc. manages `XAR` passively against the S&P Aerospace & Defense Select Industry Index. State Street's Global Equity Beta Solutions team oversees daily index replication and quarterly rebalance execution (SPDR Series Trust prospectus filings, checked 2026-12-30). Named portfolio managers in the statutory filings include **Karl Schneider** and **Michael Feehily**, alongside **Keith Richardson**.

Because `XAR` is a passive index ETF rather than an operating company, corporate insider Form 4 filings do not apply. S&P Dow Jones Indices LLC maintains the underlying index methodology and quarterly reconstitution calendar.

## 3. The data

`registry/tickers/XAR.yaml` maps `XAR` to `yahoo-finance` daily bars (`XAR`). Our local copy runs from 2011-09-29 through 2026-12-29 (3,834 bars, 3,833 returns), covering the fund's complete trading history from its first session after launch.

**Data quality and gaps:** `scripts/ticker_profile.py` finds 0 gaps longer than 7 calendar days. The longest gap lasts 5 calendar days from 2012-10-26 to 2012-10-31 during the Hurricane Sandy market closure. Adjusted closes reflect cash distributions and splits cleanly, with no pre-inception back-fill.

**What our copy cannot show:** Our store lacks daily constituent weights, quarterly equal-weight rebalance turnover, and intraday NBBO spreads. It also lacks ETF creation-redemption flows and Pentagon contract award schedules. `gdelt` tracks no news series for `XAR`.

## 4. How it behaves

From 2011-09-29 through 2026-12-29 (3,834 bars), `scripts/ticker_profile.py` reports an annualized return of 17.09%, annualized volatility of 22.80%, and a Sharpe over `DTB3` of 0.73 ± 0.26. On 2026-12-29, `XAR` closed at $237.35, sitting 19.92% below its 2026-08-14 adjusted all-time high of $296.39 (raw close $296.73). Total return reached -1.43% in 2026 year-to-date and +2.70% in Q4 2026.

The largest historical drawdown reached 46.36% from 2020-02-12 to 2020-03-23 during the COVID-19 aviation shock, recovering in 297 calendar days. During the 2022 rate-tightening cycle, `XAR` fell 27.55% from 2022-03-24 to 2022-09-30, reflecting deeper rate sensitivity among mid-cap aerospace suppliers than in cap-weighted `PPA`.

Daily returns exhibit mild negative skew (-0.27) and fat tails (kurtosis 10.92 vs normal 3). Hill tail exponents sit symmetrically at 2.87 ± 0.21 (lower) and 2.87 ± 0.21 (upper). Raw return autocorrelation stays near zero at lag 1 (-0.011), lag 5 (+0.007), and lag 21 (-0.017) against a Bartlett IID standard error of 0.016. Absolute-return autocorrelation is strong at lag 1 (0.264), lag 5 (0.242), and lag 21 (0.151), showing persistent volatility clustering.

Calendar means peak on Mondays (+0.103% ± 0.056%) and Fridays (+0.103% ± 0.049%), while mid-week sessions average +0.050% to +0.060%. Across months, November (+0.212% ± 0.089%) and February (+0.162% ± 0.081%) led, while March (-0.069% ± 0.119%) and September (-0.063% ± 0.064%) lagged. Across `VIXCLS` and `T10Y2Y` regimes, calm-VIX sessions generated every basis point of cumulative return. Condition 1 (46.6% of days) averaged +0.104% ± 0.026%/d (std 1.094%). Condition 2 (49.6%) averaged +0.089% ± 0.033%/d (std 1.461%). Both high-VIX regimes lost money with triple the volatility. Condition 3 (0.9%, n = 34) averaged -1.372% ± 0.543%/d (std 3.168%), and Condition 4 (2.9%, n = 111) averaged -0.252% ± 0.328%/d (std 3.458%).

Over the full overlap (n = 3,833), `XAR` correlates at 0.746 with `SPY` (Newey-West beta 1.01 ± 0.02), noticeably lower than cap-weighted `PPA` (0.843). Correlations with `AGG` (0.071, beta 0.34 ± 0.17), `GLD` (0.114, beta 0.15 ± 0.03), and `BTC-USD` (0.214, n = 2,878, beta 0.09 ± 0.01) stay low. The latest dependency-graph build records no usable edge for `XAR`.

## 5. What drives it

`XAR` combines sovereign defense budgets and commercial aerospace supply chains with mechanical quarterly equal-weight rebalancing.

- **Rebalancing and diversification return.** [Diversification Returns and Asset Contributions](../literature/diversification-returns-asset-contributions.md) (Booth and Fama, 1992) formalizes diversification return. Fixed-weight rebalancing lifts compound returns above standalone constituent geometric averages. [Diversification Return, Portfolio Rebalancing, and the Commodity Return Puzzle](../literature/diversification-return-portfolio-rebalancing.md) (Willenbrock, 2011) proves that active weight resets, not variance reduction alone, drive this return. [Equal or Value Weighting?](../literature/equal-or-value-weighting.md) (Plyakha, Uppal, and Vilkov, 2021) splits equal-weight outperformance into size-value tilts and contrarian rebalancing alpha.
- **Defense catalysts and firm dispersion.** [Capelle-Blancard and Couderc (2008)](../literature/defense-industry-market-value.md) link defense stock jumps to contract bids, M&A, earnings, and conflict shocks. [Apergis et al. (2018)](../literature/geopolitical-risk-defense-volatility.md) show that geopolitical risk predicts defense volatility rather than returns.
- **Fiscal anticipation and procurement structure.** [Fisher and Peters (2010)](../literature/defense-stock-fiscal-shocks.md) link defense stock returns to fiscal shocks. [Berndt, Lustig, and Yeltekin (2012)](../literature/fiscal-shocks-debt-financing.md) tie those shocks to Treasury financing. [Rogerson (1994)](../literature/defense-procurement-incentives.md) explains procurement contract incentives.

## 6. What the project knows

`XAR` is a newly onboarded ticker in this repository, so no prior strategy or portfolio traded it before this deep dive. Related defense research covers cap-weighted peer [PPA.md](PPA.md) and major constituents [LMT.md](LMT.md), [RTX.md](RTX.md), and [TXT.md](TXT.md).

## 7. This quarter

### The quarter's news

`gdelt` tracks no news series for `XAR`, so news-volume and emotion metrics are not applicable. Price action in Q4 2026 (+2.70% total return) followed Q3 aerospace earnings, the November U.S. midterm elections, and the December FOMC rate hike (`scripts/ticker_news.py XAR`).

- **2026-10-26 (+2.60%, +1.89% less `SPY`):** Defense primes and aerospace suppliers rallied after Q3 2026 earnings reports highlighted expanding multi-year backlogs.
- **2026-11-04 (-3.65%, -5.30% less `SPY`):** Markets priced the November 3 U.S. midterm election results before the open as investors weighed future NDAA budget scrutiny.
- **2026-11-05 (-5.01%, -0.60% less `SPY`):** Mid-cap defense and aerospace suppliers extended the post-election selloff alongside broad equity weakness.
- **2026-11-09 (+5.53%, +3.16% less `SPY`):** `XAR` rebounded sharply on NATO rearmament demand and dip-buying across mid-cap aerospace components.
- **2026-12-09 (+2.85%, +2.80% less `SPY`):** Following the FOMC's unanimous 25-bps rate hike to 4.00%–4.25% (Federal Reserve statement, 2026-12-09), `XAR` outperformed `SPY` cleanly.

### Ahead

In Q1 2027, the new U.S. Congress convenes in January 2027 to debate FY2027–FY2028 defense appropriations. The S&P Aerospace & Defense Select Industry Index executes its quarterly modified equal-weight rebalance after the close on the third Friday of March 2027. Major holdings report FY2026 earnings and 2027 backlog guidance between late January and February 2027.

## 8. Ideas

- **All-weather `XAR` / `GLD` / `VGIT` risk-parity triad.** Test inverse-volatility trend-filtered allocation across `XAR`, `GLD` (0.114 corr), and `VGIT` for ultra-low equity beta and high Sharpe, motivated by [Booth and Fama (1992)](../literature/diversification-returns-asset-contributions.md) and [Berndt et al. (2012)](../literature/fiscal-shocks-debt-financing.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-29`)
- **Uncorrelated `XAR` / `GLD` / `BTC-USD` hard-asset triad.** Test inverse-volatility trend allocation combining equal-weighted defense (`XAR`), gold (`GLD`), and bitcoin (`BTC-USD`, 0.214 corr), motivated by [Willenbrock (2011)](../literature/diversification-return-portfolio-rebalancing.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-29`)
- **Geopolitical `XAR` / `GLD` calm-VIX barbell.** Test volatility-managed pairing of `XAR` and `GLD` with a high-VIX defense filter, motivated by Condition 3/4 losses (-1.372%/d and -0.252%/d) and [Apergis et al. (2018)](../literature/geopolitical-risk-defense-volatility.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-29`)
- **Defense-bond `XAR` / `VGIT` and `XAR` / `VGSH` risk-parity sleeves.** Test pairing `XAR` with intermediate (`VGIT`) or short (`VGSH`) Treasuries for low-beta compounding, motivated by [Berndt et al. (2012)](../literature/fiscal-shocks-debt-financing.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-29`)
- **Defensive-sector `XAR` / `VHT` / `GLD` triad.** Test combining aerospace-defense (`XAR`), healthcare (`VHT`), and gold (`GLD`) under inverse-volatility trend weighting to harvest cross-sector diversification return ([Booth and Fama, 1992](../literature/diversification-returns-asset-contributions.md)). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-29`)
- **Equal-weight vs cap-weight defense (`XAR` / `PPA`) momentum rotation.** Test monthly dual-momentum rotation between modified equal-weight `XAR` and cap-weight `PPA`, motivated by [Plyakha et al. (2021)](../literature/equal-or-value-weighting.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-29`)
- **Single-name `XAR` calm-VIX vol-target and trend strategies.** Test holding `XAR` with `VIXCLS < 25` and 15% inverse-volatility targeting, motivated by strong volatility clustering (abs lag-1 autocorr 0.264) and Condition 3/4 drawdowns. Refutation: net Sharpe below buy-and-hold or DSR failure. (`data_through: 2026-12-29`)
- **Market-neutral `XAR` vs `SPY` spread and short-term reversal falsification.** Test an idiosyncratic `XAR`-vs-`SPY` spread and a 5-day RSI reversal rule to falsify short-horizon timing given near-zero lag-1 raw autocorrelation (-0.011). Refutation: DSR failure or negative excess Sharpe. (`data_through: 2026-12-29`)
