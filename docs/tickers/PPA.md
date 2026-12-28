---
ticker: PPA
written: 2026-12-28T21:00:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  Invesco Aerospace & Defense ETF (PPA) tracks the SPADE Defense Index of roughly 67 to 70
  U.S. aerospace, defense, homeland security, and space equities. Across 21.2 years of daily
  data it compounded at 13.14% annually with 20.79% volatility, negative returns in high-VIX
  regimes, and strong volatility clustering. For U.K. investors, PPA is not an HMRC reporting
  fund, so disposal gains face offshore income gain taxation.
sources:
  - https://www.invesco.com/us/financial-products/etfs/product-detail?audienceType=Investor&ticker=PPA
  - https://www.spadeindex.com/defense/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://doi.org/10.1111/j.1468-0297.2010.02355.x
  - https://doi.org/10.1257/mac.4.1.69
  - https://doi.org/10.1080/10242694.2017.1292097
---

## 1. What it is

`PPA` is the Invesco Aerospace & Defense ETF (ISIN `US46137V1008`, CUSIP `46137V100`). Invesco launched the fund on 2005-10-26. It tracks the SPADE Defense Index, a modified market-capitalization benchmark of roughly 67 to 70 U.S.-listed aerospace, defense, homeland security, and government space companies.

The index rebalances quarterly and caps any single constituent at 10% at rebalance. Assets under management stand near $7.66 billion in late 2026, and the fund charges a 0.58% total expense ratio (0.50% management fee). Its top ten holdings represent over 60% of assets. GE Aerospace (~9.5%), `RTX` (~9.3%), `LMT` (~8.9%), Boeing (~7.0%), and `GD` (~5.5%) lead the basket. Northrop Grumman (~5.2%), Howmet Aerospace (~4.2%), L3Harris (~4.0%), Honeywell Aerospace (~3.9%), and TransDigm (~3.7%) round out the top ten.

`PPA` trades on NYSE Arca in U.S. dollars during standard U.S. equity hours (09:30 to 16:00 Eastern Time). Over the 252 trading days ending 2026-12-28, median daily volume reached 226,050 shares ($36.92 million). The registry (`registry/tickers/PPA.yaml`) records a 5 bps quoted spread, matching Invesco's reported 0.03% to 0.09% 30-day median bid-ask range.

**Offshore tax status.** Under `open_familyoffice/offshore_funds/__init__.py` and `open_familyoffice/costs/tax.py`, `PPA` is a U.S.-domiciled offshore fund that does not appear on HMRC's 2026-12-04 approved offshore reporting funds list (checked by ISIN `US46137V1008` and name). U.K. disposal gains therefore face offshore income gain taxation at marginal income rates without the annual capital gains allowance. U.S., Australian, New Zealand, and UAE tax profiles follow standard U.S. ETF rules, with dividend withholding of 0% (U.S.), 15% (U.K., Australia, New Zealand), or 30% (UAE).

## 2. Who runs it

Invesco Capital Management LLC manages `PPA` passively against the SPADE Defense Index. Three Invesco portfolio managers oversee day-to-day index replication (Invesco product disclosures, checked 2026-12-28):

- **Peter Hubbard** (Director of U.S. Portfolio Management and Global Head of Equities for ETFs and Index Investments): portfolio manager on `PPA` since June 2007.
- **Michael Jeanette** (Senior ETF Portfolio Manager): portfolio manager on `PPA` since August 2008.
- **Pratik Doshi** (ETF Portfolio Manager): portfolio manager on `PPA` since August 2020.

Because `PPA` is a passive index ETF rather than an operating company, corporate insider Form 4 filings do not apply. SPADE Indexes LLC maintains the underlying SPADE Defense Index rules.

## 3. The data

`registry/tickers/PPA.yaml` maps `PPA` to `yahoo-finance` daily bars (`PPA`). Our local copy runs from 2005-10-26 through 2026-12-28 (5,325 bars, 5,324 returns), covering the fund's entire live history from inception.

**Data quality and gaps:** `scripts/ticker_profile.py` finds 0 gaps longer than 7 calendar days. The longest gap lasts 5 calendar days from 2006-12-29 to 2007-01-03. Adjusted closes reflect cash distributions and splits cleanly, with no pre-inception back-fill.

**What our copy cannot show:** Our store lacks daily constituent weights, SPADE quarterly rebalance turnover, and intraday NBBO spreads. It also lacks fund creation-redemption flows and underlying Pentagon contract obligation schedules. `gdelt` also tracks no news series for `PPA`.

## 4. How it behaves

From 2005-10-26 through 2026-12-28 (5,325 bars), `scripts/ticker_profile.py` reports an annualized return of 13.14%, annualized volatility of 20.79%, and a Sharpe over `DTB3` of 0.61 ± 0.22. On 2026-12-28, `PPA` closed at $167.57, sitting 9.34% below its 2026-03-02 adjusted all-time high of $184.84 (raw close $185.59). Total return reached +7.42% in 2026 year-to-date and +8.38% in Q4 2026.

The largest historical drawdown reached 57.37% from 2007-10-09 to 2009-03-09 during the Global Financial Crisis, recovering in 1,465 calendar days. During the COVID-19 aviation shock, `PPA` fell 43.92% from 2020-02-12 to 2020-03-23 as commercial aerospace holdings plunged. In the 2022 rate-tightening cycle, `PPA` held up better than broad equities, with an 18.37% drawdown from 2022-03-25 to 2022-09-30.

Daily returns exhibit moderate negative skew (-0.34) and heavy tails (kurtosis 11.28 vs normal 3). Hill tail exponents sit symmetrically at 2.75 ± 0.17 (lower) and 2.79 ± 0.17 (upper). Raw return autocorrelation is slightly negative at lag 1 (-0.028), lag 5 (-0.014), and lag 21 (-0.033) against a Bartlett IID standard error of 0.014. Absolute-return autocorrelation is strong at lag 1 (0.269), lag 5 (0.273), and lag 21 (0.173), showing persistent volatility clustering.

Calendar means show soft Mondays (+0.036% ± 0.044%) and firm Fridays (+0.088% ± 0.036%). Across months, November (+0.133% ± 0.068%) and April (+0.104% ± 0.066%) led, while June (-0.016% ± 0.061%) and September (-0.012% ± 0.056%) lagged. Across `VIXCLS` and `T10Y2Y` regimes, calm-VIX sessions drove all cumulative gains. Condition 1 (42.2% of days) averaged +0.104% ± 0.020%/d (std 0.965%). Condition 2 (48.0%) averaged +0.065% ± 0.025%/d (std 1.272%). Both high-VIX regimes lost money with more than double the volatility. Condition 3 (1.7%) averaged -0.579% ± 0.235%/d (std 2.263%), and Condition 4 (8.1%) averaged -0.093% ± 0.114%/d (std 2.365%).

Over the full overlap (n = 5,323), `PPA` correlates at 0.843 with `SPY` (Newey-West beta 0.91 ± 0.02) and -0.045 with `AGG` (beta -0.18 ± 0.13). Correlations with `GLD` (0.075, beta 0.08 ± 0.03) and `BTC-USD` (0.195, n = 2,876, beta 0.07 ± 0.01) stay low. The latest dependency-graph build records no usable edge for `PPA`.

## 5. What drives it

`PPA` combines multi-year sovereign defense procurement with commercial aerospace and industrial electronics cycles.

- **Defense-equity fiscal anticipation.** [Using Stock Returns to Identify Government Spending Shocks](../literature/defense-stock-fiscal-shocks.md) (Fisher and Peters, 2010) studies U.S. military contractors. Their accumulated excess returns capitalize unanticipated defense spending shocks ahead of national accounts. [Identifying Government Spending Shocks](../literature/identifying-government-spending-shocks.md) (Ramey, 2011) also shows that markets price military buildups before outlays arrive.
- **Fiscal financing and bond-equity interaction.** [How Does the US Government Finance Fiscal Shocks?](../literature/fiscal-shocks-debt-financing.md) (Berndt, Lustig, and Yeltekin, 2012) pairs defense stock returns with Treasury data. Primary surpluses finance ~70% to 73% of fiscal shocks, while long-term bond valuations absorb ~9%.
- **Geopolitical volatility rather than return predictability.** [Does Geopolitical Risks Predict Stock Returns and Volatility of Leading Defense Companies?](../literature/geopolitical-risk-defense-volatility.md) (Apergis, Bonato, Gupta, and Kyei, 2018) tests 24 defense contractors. Geopolitical risk fails to predict returns, but it predicts realized volatility in half of them. [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md) (Caldara and Iacoviello, 2022) links geopolitical spikes to broad equity drawdowns.
- **Political cycles, procurement contracts, and social norms.** [Government Spending, Political Cycles, and the Cross Section of Stock Returns](../literature/government-spending-political-cycles.md) (Belo, Gala, and Li, 2013) links government-exposed industries to political cycles. [Economic Incentives and the Defense Procurement Process](../literature/defense-procurement-incentives.md) (Rogerson, 1994) explains fixed-price and cost-plus contract incentives. [Political Influence and the Renegotiation of Government Contracts](../literature/government-contract-renegotiation.md) (Brogaard, Denes, and Duchin, 2021) documents contract renegotiation rates. [The Price of Sin](../literature/price-of-sin.md) (Hong and Kacperczyk, 2009) notes norm-based institutional exclusion effects.

## 6. What the project knows

`PPA` is a newly onboarded ticker in this repository, so no prior strategy or portfolio traded it before this deep dive. Related research in the repo covers major `PPA` constituents [LMT.md](LMT.md) and [RTX.md](RTX.md), plus defense-contractor rotation strategies `lmt-rtx-missiles-vs-engines-duel` and `lmt-defense-stack-rotation` (both `candidate`).

## 7. This quarter

### The quarter's news

`gdelt` tracks no news series for `PPA`, so news-volume and emotion metrics are not applicable. Price action in Q4 2026 (+8.38% total return) centered on Q3 prime earnings, the 2026 U.S. midterm elections, and the December FOMC rate hike (`scripts/ticker_news.py PPA`).

- **2026-10-26 (+2.65%, +1.94% less `SPY`):** Defense primes rallied following strong Q3 2026 earnings reports and record backlogs across major holdings including `LMT` and `RTX` (company releases, October 2026).
- **2026-11-04 (-3.01%, -4.66% less `SPY`):** Markets absorbed the November 3 U.S. midterm election results before the open. Democrats won control of Congress, prompting investors to price tighter scrutiny of future NDAA budgets.
- **2026-11-05 (-4.04%, +0.36% less `SPY`):** Broad equity weakness extended the post-election pullback, though `PPA` slightly outperformed `SPY`.
- **2026-11-09 (+4.00%, +1.63% less `SPY`):** Defense equities rebounded sharply as investors bought the dip on NATO re-armament backlogs and strong mid-cap aerospace earnings.
- **2026-12-09 (+1.59%, +1.54% less `SPY`):** Following the FOMC's unanimous 25-bps hike to 4.00%–4.25% (Federal Reserve statement, 2026-12-09), `PPA` outperformed `SPY` cleanly.

### Ahead

In Q1 2027, the new U.S. Congress convenes in January 2027, putting FY2027–FY2028 defense authorization and appropriations priorities in focus. The SPADE Defense Index conducts its regular quarterly rebalance and 10% constituent cap reset at quarter-end. Major holdings (`GE`, `RTX`, `LMT`, `BA`, `GD`, `NOC`) report FY2026 full-year earnings and 2027 backlog guidance between late January and early February 2027.

## 8. Ideas

- **Volatility-managed `PPA` trend.** Test 200-day trend with 15% inverse-volatility scaling against buy-and-hold, motivated by strong volatility clustering (abs lag-1 autocorr 0.269) and [Apergis et al. (2018)](../literature/geopolitical-risk-defense-volatility.md). Refutation: net Sharpe below buy-and-hold or StepM failure. (`data_through: 2026-12-28`)
- **Calm-VIX `PPA` regime filter.** Test holding `PPA` when `VIXCLS` sits below 25 and above its 200-day trend, motivated by negative returns in Conditions 3 and 4. Refutation: lower net Sharpe or DSR failure. (`data_through: 2026-12-28`)
- **Defense vs broad equity (`PPA` / `SPY`) dual-momentum duel.** Test monthly relative momentum between `PPA` and `SPY`, motivated by [Fisher and Peters (2010)](../literature/defense-stock-fiscal-shocks.md). Refutation: Sharpe below 1/N benchmark or StepM failure. (`data_through: 2026-12-28`)
- **Defense and gold (`PPA` / `GLD`) barbell.** Test volatility-targeted pairing of `PPA` with `GLD` (0.075 correlation) to hedge geopolitical and equity shocks ([Caldara and Iacoviello, 2022](../literature/measuring-geopolitical-risk.md)). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-28`)
- **Defense and Treasury (`PPA` / `TLT` and `PPA` / `VGSH`) barbells.** Test pairing `PPA` with long-duration (`TLT`) and short-duration (`VGSH`) Treasuries, motivated by [Berndt, Lustig, and Yeltekin (2012)](../literature/fiscal-shocks-debt-financing.md). Refutation: net Sharpe below 1/N or higher drawdown than buy-and-hold. (`data_through: 2026-12-28`)
- **Defense ETF vs prime contractor (`PPA` / `LMT` and `PPA` / `RTX`) duels.** Test whether rotating between diversified `PPA` and concentrated primes (`LMT`, `RTX`) improves risk-adjusted returns over the single-name or equal-weight mix ([Rogerson, 1994](../literature/defense-procurement-incentives.md)). Refutation: StepM failure or Sharpe below 1/N. (`data_through: 2026-12-28`)
- **Defense vs Nasdaq (`PPA` / `QQQ`) and short-term weekly momentum falsification.** Test `PPA` vs `QQQ` cyclical rotation and falsify weekly momentum given negative lag-1/-5/-21 autocorrelation. Refutation: negative excess Sharpe or DSR failure. (`data_through: 2026-12-28`)
