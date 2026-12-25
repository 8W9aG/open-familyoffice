---
ticker: IHE
written: 2026-12-25T14:32:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The iShares U.S. Pharmaceuticals ETF on NYSE Arca, tracking the Dow Jones U.S. Select
  Pharmaceuticals Index with roughly 45% combined weight in Eli Lilly and Johnson & Johnson.
  Our store holds 5,193 daily bars from 2006-05-05 through 2026-12-24, showing 10.97% annual
  return, 18.70% volatility, and a 38.20% max drawdown. For UK investors, IHE is a
  non-reporting offshore fund taxed at income rates rather than capital gains rates.
sources:
  - https://www.ishares.com/us/products/239519/ishares-us-pharmaceuticals-etf
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
---

## 1. What it is

`IHE` is the iShares U.S. Pharmaceuticals ETF, an equity exchange-traded fund listed on NYSE Arca (`registry/tickers/IHE.yaml`). BlackRock started the fund on 2006-05-01 (`https://www.ishares.com/us/products/239519/ishares-us-pharmaceuticals-etf`). It tracks the Dow Jones U.S. Select Pharmaceuticals Index, which holds US makers of prescription drugs, over-the-counter medicines, and vaccines.

**Structure and concentration.** The fund holds about $1.72 billion in assets, charges a 0.37% annual expense ratio, and pays quarterly distributions (`https://www.ishares.com/us/products/239519/ishares-us-pharmaceuticals-etf`). The index uses float-adjusted market-capitalization weights subject to RIC diversification caps. That structure concentrates roughly 44% to 45% of the portfolio in just two stocks: `LLY` (~22%–24%) and `JNJ` (~22%–23%). Next come `ZTS`, `MRK`, `VTRS`, `RPRX`, `PFE`, `BMY`, and `JAZZ` at roughly 3.5% to 4.6% each.

**Venue, hours and costs.** Regular NYSE Arca trading runs from 09:30 to 16:00 Eastern Time. Over the last 252 sessions through 2026-12-24, median daily volume was 119.3 thousand shares, or roughly $11.26 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay $0.005 per share with a $1.00 minimum. At the 2026-12-24 close of $104.13, $0.005 equals 0.48 basis points. The registry applies the default equity spread and 0.20% annual borrow fee.

**Tax (`open_familyoffice/costs/tax.py` and `open_familyoffice/offshore_funds/__init__.py`).**

- **UK (2026/27):** `IHE` does not appear on HMRC's approved offshore reporting funds list (`https://www.gov.uk/government/publications/approved-offshore-reporting-funds`). Under SI 2009/3001, UK holders pay income tax on realised gains as offshore income gains, with no annual CGT exemption and no capital-loss offset.
- **US (2026):** first in, first out, with the wash-sale rule and long-term capital gains rates after 12 months.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains count as taxable income.
- **UAE (2026):** no personal tax on capital gains.

## 2. Who runs it

BlackRock Fund Advisors manages `IHE` under the iShares Trust umbrella (`https://www.ishares.com/us/products/239519/ishares-us-pharmaceuticals-etf`). S&P Dow Jones Indices maintains the underlying Dow Jones U.S. Select Pharmaceuticals Index. Because `IHE` is a passive index ETF rather than an operating company, corporate officer biographies and Form 4 insider filings do not apply.

## 3. The data

The price source is `yahoo-finance`, symbol `IHE`, holding 5,193 daily bars from 2006-05-05 through 2026-12-24 (`registry/tickers/IHE.yaml`).

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily USD ETF bars, adjusted for splits and distributions | No historical constituent weights, no bid-ask quotes |

- **Gaps:** No gap exceeds 7 days. The longest spans 5 days from 2006-12-29 to 2007-01-03.
- **Splits and distributions:** Yahoo's adjusted close captures quarterly ETF distributions and historical fund splits.
- **Constituent drift:** Our store holds ETF prices only, so it cannot track how `LLY`'s weight grew from single digits to over 22% after 2021.
- **Liquidity:** At $11.26 million median daily volume, `IHE` is far thinner than broad ETFs (`SPY`, `QQQ`) or single-stock holdings (`LLY`, `JNJ`).

**What our copy cannot show, and better sources:**

- **Daily historical holdings and weights** (iShares daily basket files, free, high): needed to separate `LLY`+`JNJ` duopoly returns from the remaining 30+ holdings.
- **Historical bid-ask spreads and NAV premium/discount** (paid, medium): thin daily volume makes spread and creation/redemption costs more material than in mega-cap ETFs.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py IHE` through 2026-12-24. They describe history and test no hypothesis.

- **Return and risk:** `IHE` compounded at 10.97% per year with 18.70% annualized volatility. Its Sharpe ratio over three-month Treasury bills (`DTB3`) was 0.56 ± 0.22.
- **Largest loss:** The ETF fell 38.20% from 2007-05-22 to 2009-03-05 and recovered in 284 trading days.
- **Shape:** Daily returns show mild negative skew (−0.19) and 8.26 kurtosis. Hill tail exponents are 2.81 ± 0.17 for losses and 3.03 ± 0.19 for gains.
- **Autocorrelation:** Raw daily returns show negative lag-1 autocorrelation (−0.046 against Bartlett SE 0.014) and flat lags 5 and 21 (−0.007 and −0.017). Absolute returns cluster strongly at lags 1, 5, and 21 (0.232, 0.251, and 0.135).
- **Calendar:** Tuesday (+0.086% ± 0.035%) leads weekdays, while Thursday (+0.006%) and Monday (+0.010%) trail. November (+0.155% ± 0.061%) leads all months, while September (−0.019% ± 0.053%) trails. Extremes across 17 calendar bins can occur by chance.
- **Market conditions:** `open_familyoffice/evaluation/conditions.py` classifies regimes from VIX and the 10-year minus 2-year Treasury spread. Daily means were +0.095% in condition 1 (std 1.01%) and +0.042% in condition 2 (std 1.14%). Both turbulent regimes were negative: −0.331% in condition 3 (std 1.75%) and −0.076% in condition 4 (std 1.86%).
- **Benchmarks:** Correlation with `SPY` is 0.736 with a defensive Newey-West beta of 0.71 ± 0.01. Correlations are 0.018 with `AGG`, 0.044 with `GLD`, and 0.142 with `BTC-USD`.
- **Dependency graph:** The latest build contains no edge for `IHE` because it joins the registry in this PR.

**The largest moves.** The table records major historical shocks alongside recent 2025–2026 moves.

| Date | IHE | Context at the time |
| --- | ---: | --- |
| 2020-03-16 | −8.95% | Covid-19 global liquidity crash |
| 2008-10-09 | −7.64% | Global financial crisis sell-off |
| 2008-10-15 | −7.20% | Financial crisis liquidation wave |
| 2015-09-28 | −6.15% | US drug-pricing political sell-off |
| 2008-10-13 | +10.38% | Financial crisis relief rally |
| 2016-11-09 | +6.89% | Post-election healthcare policy rally |
| 2020-03-17 | +6.50% | Covid-19 policy rebound |
| 2025-04-04 | −5.27% | US tariff announcement sell-off |
| 2025-04-17 | +4.58% | Pharmaceutical sector rebound |
| 2026-06-26 | +3.32% | Mid-2026 pharma breakout |

Through 2026-12-24, `IHE` rose +26.32% year to date (+5.64% in 2026Q4), closing at $104.13. Its 2026 closing high was $111.08 on 2026-11-11, and its low was $83.79 on 2026-03-27.

## 5. What drives it

1. **Duopoly concentration (`LLY` and `JNJ`).** Together `LLY` and `JNJ` represent roughly 45% of `IHE`, so GLP-1 incretin growth (`LLY.md`) and diversified healthcare stability (`JNJ.md`) dominate fund returns.
2. **Patent cliffs and generic erosion.** Mature holdings (`PFE`, `BMY`, `MRK`, `VTRS`) face recurring loss-of-exclusivity cliffs that drag against blockbuster winners.
3. **Drug-pricing and FDA policy.** Medicare pricing negotiations, tariff threats on pharmaceutical imports, and FDA approval decisions drive sector-wide jumps (such as September 2015 and November 2016).
4. **Defensive low beta.** With a 0.71 `SPY` beta and 18.70% volatility, `IHE` cushions equity recessions far better than biotech (`IBB`, `XBI`) or broad indexes.
5. **UK offshore-fund tax drag.** For UK taxpayers, non-reporting status converts all realised gains into offshore income gains, penalising high-turnover trading rules severely.

**Literature.** Reviews in `docs/literature/` relevant to `IHE`:

- [Innovation in the Pharmaceutical Industry: New Estimates of R&D Costs](../literature/pharma-rd-costs-dimasi.md): DiMasi, Grabowski, and Hansen (2016) on R&D scale barriers.
- [Brand Loyalty, Entry, and Price Competition in Pharmaceuticals after the 1984 Drug Act](../literature/pharma-generic-entry-competition.md): Grabowski and Vernon (1992) on post-patent generic erosion.
- [Market Size in Innovation: Theory and Evidence from the Pharmaceutical Industry](../literature/market-size-pharma-innovation.md): Acemoglu and Linn (2004) on demographic demand driving drug approvals.
- [Loss of Market Exclusivity and Investment](../literature/loss-of-market-exclusivity-investment.md): Higgins et al. (2020) on patent cliffs.
- [Clinical Trial Stock Reactions](../literature/clinical-trial-stock-reactions.md): Singh et al. (2022) on trial-outcome returns.
- [Biopharmaceutical Investment Returns](../literature/biopharmaceutical-investment-returns.md): Thakor et al. (2017) on pharma versus biotech risk-return.
- [Financial Health Economics](../literature/financial-health-economics.md): Koijen, Philipson, and Uhlig (2016) on healthcare policy-risk premia.
- [Industry Momentum](../literature/industry-momentum.md): Moskowitz and Grinblatt (1999) on sector-level momentum.

## 6. What the project knows

`IHE` joins the registry in this PR, so no earlier strategies or draws traded it. Ten dedicated `ihe-*` strategies ran through 2026-12-24, yielding six candidates and four rejections.

| Strategy | Start | Net return a year | Net Sharpe | Benchmark Sharpe | Max drawdown | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `ihe-gld-pharma-gold-barbell` | 2005 | +9.27% | +0.564 | +0.756 | −45.93% | candidate |
| `ihe-spy-defensive-market-switch` | 1993 | +8.30% | +0.523 | +0.551 | −36.13% | candidate |
| `ihe-schd-pharma-dividend-barbell` | 2007 | +7.40% | +0.507 | +0.650 | −27.00% | candidate |
| `ihe-qqq-pharma-tech-barbell` | 2000 | +6.23% | +0.388 | +0.309 | −26.29% | candidate |
| `ihe-xbi-pharma-vs-small-biotech-switch` | 2006 | +6.28% | +0.383 | +0.526 | −41.00% | candidate |
| `ihe-lly-etf-vs-leader-switch` | 1973 | +9.01% | +0.369 | +0.383 | −42.04% | candidate |
| `ihe-tlt-defensive-duration-switch` | 2003 | +3.64% | +0.198 | +0.449 | −45.69% | **rejected** |
| `ihe-vix-vol-managed-trend` | 2007 | +2.89% | +0.164 | +0.569 | −46.56% | **rejected** |
| `ihe-ibb-pharma-vs-biotech-switch` | 2002 | +2.49% | +0.122 | +0.398 | −54.31% | **rejected** |
| `ihe-post-drop-reversion` | 2007 | +1.63% | +0.029 | +0.569 | −13.53% | **rejected** |

- **Sole out-of-sample winner:** `ihe-lly-etf-vs-leader-switch` beat its benchmark out of sample (+1.011 vs +0.962 after 2013) by rotating into single-stock `LLY`.
- **Lowest candidate drawdown:** `ihe-qqq-pharma-tech-barbell` capped max drawdown at −26.29% (versus −82.96% for 1/N) and beat 1/N full-sample Sharpe (+0.388 vs +0.309).
- **Offshore-fund tax penalty:** Every high-turnover rule on `IHE` (`ihe-vix-vol-managed-trend`, `ihe-ibb-pharma-vs-biotech-switch`, `ihe-post-drop-reversion`) ended **rejected** under UK offshore income tax.

## 7. This quarter

### The quarter's news

Because `IHE` is a passive sector ETF, major Q4 2026 moves tracked its two dominant constituents (`LLY` and `JNJ`) and broad healthcare earnings. Session returns come from `scripts/ticker_news.py IHE`.

- **2026-10-14 (before open) — Q3 2026 mega-cap healthcare earnings kickoff (`JNJ.md`):** On **2026-10-14**, `IHE` rallied +2.19% (+3.27% versus `SPY`).
- **2026-10-29 (before open) — Q3 2026 large-cap pharma earnings wave (`LLY.md`):** On **2026-10-29**, `IHE` surged +2.84% (+3.22% versus `SPY`).
- **2026-12-11 (during session) — FDA approval of Eli Lilly's Foundayo (`LLY.md`):** On **2026-12-11**, `IHE` edged +0.04% (−0.22% versus `SPY`).
- **2026-12-18 (quarterly index rebalance / distribution window):** On **2026-12-18**, `IHE` rose +0.16% (−1.32% versus `SPY`).

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-14 | Mega-cap healthcare Q3 earnings kickoff | +2.19% | +3.27% |
| 2026-10-29 | Large-cap pharma Q3 earnings wave | +2.84% | +3.22% |
| 2026-12-11 | Eli Lilly Foundayo FDA approval | +0.04% | −0.22% |
| 2026-12-18 | Quarterly rebalance and distribution window | +0.16% | −1.32% |

**News volume and emotions (`gdelt`).** `gdelt` has no series for `IHE` because it is a sector ETF joining the registry in this PR. Sentiment analysis is not applicable.

### Ahead

Known events from 2026-12-25 through 2027Q1 (2027-03-31):

- **Late January and early February 2027 — Q4 2026 earnings from `JNJ`, `LLY`, `MRK`, and `PFE`:** Results from `LLY` and `JNJ` alone move nearly half the fund's NAV.
- **March 2027 — Quarterly Dow Jones U.S. Select Pharmaceuticals Index rebalance and Q1 ETF distribution:** Regular quarterly capping resets `LLY` and `JNJ` weights under RIC rules.
- **Policy risk:** US Medicare drug-price negotiations and pharmaceutical tariff proposals remain the main sector-wide catalysts.

## 8. Ideas

None of these ideas is evidence of an edge. Each follows history through `2026-12-24`, so any test counts as a trial and splits at `data_through`.

- **Pair `IHE` with HMRC reporting funds (`GLD`, `QQQ`) or single stocks (`LLY`) to test after-tax efficiency.** Because `IHE` is a non-reporting UK offshore fund, rotating into `GLD` or `LLY` when `IHE` lags may improve net after-tax Sharpe. Source: section 1 UK tax rules and `docs/tickers/IHE.md`. Refuted if net Sharpe after UK tax fails to beat 1/N. `data_through: 2026-12-24`.
- **Gate `IHE` on `VIXCLS < 25` to avoid its negative turbulent-regime returns.** Both condition 3 (−0.331%/day) and condition 4 (−0.076%/day) posted negative daily means for `IHE`. Source: section 4 market conditions and `docs/literature/volatility-managed-portfolios.md`. Refuted if weekly VIX gating fails to beat buy-and-hold Sharpe after costs and UK tax. `data_through: 2026-12-24`.
- **Test weekly post-drop reversion on `IHE` against its −0.046 lag-1 autocorrelation.** Defensive healthcare sell-offs may mean-revert faster than high-beta tech crashes. Source: section 4 autocorrelation and `docs/literature/weekly-reversal-lehmann.md`. Refuted if buying 3% weekly dips inside a 200-day uptrend fails to beat Treasury bills after costs. `data_through: 2026-12-24`.
