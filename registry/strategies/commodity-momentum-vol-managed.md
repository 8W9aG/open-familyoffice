# Volatility-managed risk-adjusted commodity futures momentum, held a quarter

Draw `draw-1202115311`: a revise draw for `commodity-momentum` (`strategies`, `futures`, `quarterly`), adding trial 3 to `family: commodity-momentum`. Prior trials (`commodity-momentum` and `commodity-momentum-long-broad`) stay published unchanged. This thesis is committed before any test.

## What failed in `commodity-momentum` and `commodity-momentum-long-broad`

The original `commodity-momentum` (trial 1, `rejected`, −96.6% net, −12.1%/yr, DSR 0.000) forced long-short positions on four contracts including crude oil (`CL`, negative 2020-04-20 close). Its long-only seven-contract revision, `commodity-momentum-long-broad` (trial 2, `rejected`, +92.0% net / +2.5%/yr vs +65.3% / +1.9%/yr cash, Sharpe +0.23, DSR 0.459), passed `excess after costs and tax`, `tax`, and `regulated venues`, yet failed for three clear reasons:

1. **Raw 12-month return ranking chased parabolic high-volatility blow-offs.** Ranking raw 252-day returns without dividing by volatility produced a **negative cross-sectional selection spread (−0.56%/quarter)** before costs, selecting high-volatility spikes (`SI`, `ZW`, `ZC`) near cyclical tops and missing steadier trends (`GC`, `LE`).
2. **Severe momentum crashes (−76.6% max drawdown, 17.6% volatility).** Staying fully deployed in up to three commodity futures regardless of market turbulence exposed the book to classic commodity-momentum crash episodes (2008, 2011–2015, 2022).
3. **High futures cost drag (164.8% of capital, 61% of gross Sharpe).** Rebalancing unscaled positions through high-volatility spikes—precisely when Yahoo Finance's range-estimated futures spreads widen sharply—consumed over half of gross Sharpe.

## The claim

Across the same seven regulated CME/CBOT/COMEX commodity futures as trial 2 (`GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`), at the start of each quarter rank contracts by their **six-month risk-adjusted momentum** (`return(price, 126) / volatility(price, 126)`), retaining only contracts with strictly positive six-month return (`> 0`). Hold up to the top three (`holdings: 3`), weighted inversely by trailing 126-day volatility, capped at 34% per contract, and **scaled down to a 10% annualised portfolio volatility target** (`target_volatility: 0.10`, unlevered gross ≤ 1.0) so scaled-out capital earns three-month Treasury bills (`DTB3`, `benchmark: cash`).

The claim is that switching from raw 12-month returns to six-month volatility-normalized momentum (Miffre & Rallis 2007) and adding 10% portfolio volatility management (Barroso & Santa-Clara 2015; Harvey et al. 2018) cuts maximum drawdown sharply from −76.6%, lowers volatility and cost drag, improves the gross selection spread, and lifts net Sharpe and DSR over `commodity-momentum-long-broad`.

## The mechanism

Barroso and Santa-Clara (2015) show that momentum volatility is highly persistent and predictable, and that scaling momentum exposure inversely to realised volatility virtually eliminates momentum crashes while substantially raising the Sharpe ratio; Harvey et al. (2018, `docs/literature/impact-of-volatility-targeting.md`) confirm that volatility targeting reduces tail risk and drawdowns in risky-asset portfolios. Miffre and Rallis (2007, #1071) document that commodity futures momentum is strongest at intermediate (3–6 month) lookbacks before annual harvest/crop-year mean reversion sets in, while normalizing returns by realised volatility (`return / volatility`) prevents volatile contracts (`SI`, `ZW`) from dominating cross-sectional sorts purely because of noise.

Scaling exposure down to a 10% annualised volatility target automatically reduces position sizes—and therefore futures roll and range-spread charges—during turbulent spikes while parking the sidelined capital in three-month Treasury bills (`DTB3`). Yahoo Finance's continuous front-month agricultural and metals series remain unadjusted across contract rolls (#464), which continues to add noise to both signals and returns.

## The sources

- Barroso, P. and Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial Economics* 116(1), 111–120. <https://doi.org/10.1016/j.jfineco.2014.11.010>. Only its citation and summary findings (predictable momentum volatility and crash mitigation via volatility scaling) were read here; a literature issue will be opened for a full review.
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting (`docs/literature/impact-of-volatility-targeting.md`, already reviewed).
- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886 (already queued in #1071).
- Shen, Q., Szakmary, A. C. and Sharma, S. C. (2007). An examination of momentum strategies in commodity futures markets (already queued in #1148).
- Carver, R. (2023). *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`, already reviewed), on risk targeting and the trading speed limit.
- Parameters (`lookback: 126`, `vol_window: 126`, `holdings: 3`, `cap: 0.34`, `target_vol: 0.10`, `zero: 0.0`) are standard, un-tuned choices fixed before testing.

## The exact rule

- Family: `commodity-momentum` (trial 3).
- Tickers: `GC` (gold), `SI` (silver), `HG` (copper), `ZC` (corn), `ZW` (wheat), `ZS` (soybeans), `LE` (live cattle), all regulated CME Group continuous front-month futures from Yahoo Finance.
- Horizon: `quarterly` (rebalanced at the start of each quarter).
- Benchmark: `cash` (three-month US Treasury bills, FRED `DTB3`).
- Parameters: `lookback: 126`, `vol_window: 126`, `holdings: 3`, `cap: 0.34`, `target_vol: 0.10`, `zero: 0.0`.
- Signal (`score`): `ratio(return(price, lookback), volatility(price, lookback))` (six-month risk-adjusted momentum).
- Condition (`when`): `return(price, lookback) > $zero` (positive six-month absolute-momentum gate).
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `top: holdings`, `cap: cap`, `target_volatility: target_vol` (unlevered: scales down to 10% annualised 126-day portfolio volatility, never above 1.0× gross; unallocated cash earns `DTB3`).

## The result expected, and what refutes it

Expected: compared with `commodity-momentum-long-broad` (Sharpe +0.23, max DD −76.6%, costs 164.8% of capital / 61% of gross Sharpe, DSR 0.459), volatility targeting at 10% and six-month risk-adjusted ranking should cut maximum drawdown by roughly half (toward −30% to −40%), cut cumulative dollar trading costs substantially via lower average exposure during high-volatility spikes, improve the gross selection spread over trial 2's −0.56%/quarter, and lift net Sharpe and DSR across the family's 3 trials. Because Yahoo's unadjusted futures rolls (#464) and wide range-estimated spreads persist across all seven contracts, clearing DSR ≥ 0.95 over 3 trials and Carver's one-third speed limit remains genuinely uncertain.

Refuted as a tradable strategy if mean excess return over `cash` (`DTB3`) after costs and UK tax is at or below zero, if `DSR` across the 3 family trials fails 0.95, or if costs still exceed Carver's one-third limit of gross Sharpe. Refuted as an improvement over trial 2 (`commodity-momentum-long-broad`) if neither net Sharpe ratio (+0.23) nor max drawdown (−76.6%) improves, or if the gross selection spread remains negative.
