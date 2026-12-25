# Commodity ETF value and 12-1 momentum combined by rank, monthly

Draw `draw-1214200932`: an explore draw for a monthly strategy in the commodities market. The draw suggested `DBE`, `DBA`, `USO`, `DBB`, and `SLV` on `yahoo-finance`. This thesis is written and committed before any test.

## The claim

Across all six regulated US commodity ETFs in the registry (`DBA`, `DBB`, `DBE`, `USO`, `SLV`, and `GLD`), combining Asness, Moskowitz and Pedersen's (2013) five-year commodity value signal and 12-1 momentum signal inside one rank-weighted long-short book rebalanced monthly earns a positive excess return over three-month US Treasury bills (`DTB3`) after trading costs and short-borrow financing. Because the Invesco DB funds launched in January 2007 and the value signal requires 5.5 years of history, the entire backtest (starting in 2012) runs strictly out of sample after the primary source's July 2011 sample end.

Earlier registry strategies test Asness, Moskowitz and Pedersen (2013) only on Yahoo's continuous front-month futures at a quarterly horizon (`commodity-value` and `commodity-futures-value-momentum`), where spliced contracts carry unadjusted roll jumps (`#464`) and the horizon is slower than the paper's monthly rebalance. In regulated commodity ETFs, prior monthly strategies test standalone long-only momentum (`commodities-etf-momentum`) and skewness (`commodity-etf-skewness`), but none tests value combined with 12-1 momentum across the commodity ETF universe.

## The mechanism

Asness, Moskowitz and Pedersen (2013) document that value and momentum earn separate premia in commodities while moving against each other:

- **Five-year commodity value** buys commodities whose current level sits furthest below their average level 4.5 to 5.5 years earlier and shorts those furthest above it. Sustained high prices induce supply expansion, capital expenditure, and demand substitution over multi-year production cycles; sustained low prices curtail investment and draw down inventories, pulling real commodity prices back toward marginal cost. The counterparties are trend chasers and pro-cyclical hedgers who extrapolate multi-year price swings.
- **12-1 commodity momentum** buys commodities with the highest trailing eleven-month return (skipping the most recent month) and shorts those with the lowest. Supply shocks, inventory deficits, and macro demand shifts propagate gradually across physical markets, and commercial hedgers transfer price risk at a discount while physical imbalances persist. The counterparties are commercial hedgers paying for price insurance and mean-reversion traders who fade persistent trends too early.
- **Why combine them monthly in regulated ETFs.** Across asset classes in Asness, Moskowitz and Pedersen (2013), value and momentum correlate negatively (around −0.60) and load with opposite signs on global funding-liquidity shocks. Combining their cross-sectional percentile ranks inside a single monthly book nets opposing trades before execution: a commodity that is cheap on a five-year horizon yet still falling over the past year gets a muted weight rather than triggering offsetting turnover. Using regulated NYSE Arca ETFs replaces Yahoo's unadjusted front-month futures splices with real traded funds whose prices already reflect actual roll execution and fund expenses (physical bullion for `GLD` and `SLV`, Optimum-Yield futures rolls for `DBA`, `DBB`, and `DBE`, and front-month WTI rolls for `USO`). Scoring on total-return levels (`price` with dividends reinvested) puts the distributing Invesco DB funds on the same footing as the non-distributing bullion trusts and `USO`, preventing collateral-interest distributions from distorting five-year value ratios or 12-1 returns.

## The sources

- **Primary source:** Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and Momentum Everywhere", *Journal of Finance* 68(3), 929–985, doi:10.1111/jofi.12021 (reviewed in `docs/literature/value-momentum-everywhere.md`). Their commodity sample covers 27 commodity futures monthly from 1972 through July 2011. **Sample end: `2011-07-31`. Published: `2013`.** Their commodity value measure is the log ratio of the average spot price 4.5 to 5.5 years ago to today's price, and their momentum measure is the past 12-month return skipping the most recent month. Each month, assets are weighted proportionally to their cross-sectional rank minus the mean rank, scaled to equal long and short sides, and combined 50/50. In Table I they report gross commodity Sharpe ratios of 0.31 for value, 0.51 for momentum, and 0.77 for the 50/50 combination. The paper's own backtest is not evidence here; only the harness's result is.
- **Secondary source:** Gorton, G. and Rouwenhorst, K. G. (2006), "Facts and fantasies about commodity futures", *Financial Analysts Journal* 62(2), 47–68, doi:10.2469/faj.v62.n2.4083 (reviewed in `docs/literature/commodity-futures-facts.md`), covering collateralised commodity returns, roll yield, and why ETFs differ from raw spot indices.

## What the dependency graph says

- **`GLD` (`docs/tickers/GLD.md`, section 4):** the latest build of the dependency graph has no usable edge into `GLD`.
- **`DBA`, `DBB`, `DBE`, `USO`, and `SLV`:** none of these five tickers has a research report in `docs/tickers/` yet.
- **Pre-2020 build (`registry/graphs/suggested-edges.json`, `all-2020-01-01`):** eight Granger edges point into these six ETFs: `fred/IR3TIB01DKM156N -> DBB` (lag 3, sign −1, monthly), `yahoo-finance/EZA -> DBB` (lag 1, sign +1, daily), `fred/CP0000EZ19M086NEST -> DBE` (lag 5, sign −1, monthly), `fred/CP0000EZ19M086NEST -> GLD` (lag 1, sign −1, monthly), `fred/CP0000EZ19M086NEST -> USO` (lag 5, sign −1, monthly), and `yahoo-finance/NQ=F`, `EEM`, and `QQQ -> SLV` (lag 1, sign +1, daily), with none into `DBA`.
- **Use in this thesis:** none. The rule relies exclusively on cross-sectional own-price value and 12-1 momentum across the six commodity ETFs, using no macro or cross-asset graph edge.

## The exact rule

- **Universe (`tickers`):** `[DBA, DBB, DBE, USO, SLV, GLD]` — all five suggested tickers from `draw-1214200932` plus `GLD`, covering all six tradable commodity ETFs registered in `market: commodities` (agriculture, base metals, diversified energy, WTI crude oil, silver, and gold).
- **Horizon:** `monthly`, on daily Yahoo Finance bars.
- **Benchmark:** `cash` (three-month US Treasury bills, `DTB3`), matching the dollar-neutral factor benchmark recommended in `docs/literature/value-momentum-everywhere.md`.
- **Price level:** `price` with `dividends: reinvested` (point-in-time total-return level, never Yahoo's retroactive `Adj Close`), so funds that distribute collateral interest (`DBA`, `DBB`, `DBE`) are compared fairly against non-distributing trusts (`GLD`, `SLV`, `USO`).
- **Parameters (taken from the source, not tuned):**
  - `value_near: 1134` (4.5 trading years = 4.5 × 252 daily bars).
  - `value_window: 252` (1 trading year, so `mean(lag(price, 1134), 252)` averages the total-return level from 5.5 to 4.5 years ago).
  - `mom_window: 231` (11 trading months = 11 × 21 daily bars).
  - `skip: 21` (1 trading month skipped before the rebalance date).
  - `zero: 0` (identity constant to express the sum `a + b` as `a - (0 - b)` in the rule grammar).
- **Score:** for each ticker, the sum of its cross-sectional percentile rank on 12-1 momentum and its cross-sectional percentile rank on five-year value:
  - `momentum = return(lag(price(dividends=reinvested), skip), mom_window)`
  - `value = ratio(mean(lag(price(dividends=reinvested), value_near), value_window), price(dividends=reinvested))` (taking a log is strictly monotonic and leaves percentile ranks unchanged)
  - `score = difference(percentile(momentum), difference(value(zero), percentile(value)))`
- **Sizing:** `weights: score`, `side: long_short` (no `top`). Each ticker is weighted proportionally to `score - mean(score)`, scaled to 50% gross long and 50% gross short (gross exposure 1.0, half the paper's 2.0 gross leverage to respect the unlevered cap). Cash collateral earns three-month Treasury bills and the short half pays borrow financing and trading spreads.

## The result expected, and what refutes it

**Expected:** A positive mean excess return over three-month US Treasury bills after spreads, commissions, and short-borrow financing, with lower volatility and smaller drawdown than a long-only commodity basket. Because the universe has only six ETFs (versus 27 commodity futures in the paper), includes energy overlap between `DBE` and `USO`, pays ETF expense ratios and short-borrow costs, and runs entirely after the paper's 2011 sample end, the honest prior for the net Sharpe ratio is materially below the paper's gross 0.77 — likely modest, around +0.15 to +0.40, if the factor survives in ETF form.

**Refuted if:** The strategy's net return fails to beat three-month US Treasury bills over the backtest (mean excess return at or below zero, or negative excess Sharpe ratio), or if its deflated Sharpe ratio and harness checks fail to reach candidate status.
