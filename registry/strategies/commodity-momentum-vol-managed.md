# Volatility-managed risk-adjusted commodity futures momentum, held a quarter

Draw `draw-1202115311`: a revise draw for `commodity-momentum` (`strategies`, `futures`, `quarterly`), adding trial 3 to `family: commodity-momentum`. Prior trials (`commodity-momentum` and `commodity-momentum-long-broad`) stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Six-month risk-adjusted momentum with a volatility target beats raw 12-month momentum in commodity futures.
- **Rule:** At the start of each quarter, hold up to the top three of seven futures by six-month return over volatility, if it is above zero, with a 10% volatility target, else bills.
- **Result:** Sharpe +0.07 and +2.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 55%; rejected.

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

## The result

The test: `scripts/backtest.py commodity-momentum-vol-managed`, on Yahoo Finance continuous front-month daily bars for `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, and `LE` from 2000-07-18 to 2026-12-01 (6,645 periods, 26.4 years, 102 quarterly rebalances after the 126-day warm-up). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), fills pay IBKR US-futures commissions plus half the Abdi–Ranaldo range-estimated spread (charged twice on scheduled contract rolls), UK tax applies, and the benchmark is `cash` (`DTB3`). Both sibling backtests (`commodity-momentum` and `commodity-momentum-long-broad`) were refreshed so all three members of `family: commodity-momentum` count 3 trials (#1217).

**Verdict label: rejected.** Volatility management cut volatility (17.6% to **11.3%**), max drawdown (−76.6% to **−54.7%**), and cumulative trading costs (164.8% to **75.0%** of capital; 61% to **52%** of gross Sharpe), while passing **excess after costs and tax** (**+0.000015 a period** over `DTB3`), UK tax, regulated venues, and crisis windows. However, **DSR fell to 0.303** against 0.95 over 3 family trials, **StepM failed**, **trading speed** still failed (52% vs Carver's 33% limit), and net Sharpe stayed flat at **+0.23**.

| Metric | `commodity-momentum-vol-managed` (trial 3, net) | Gross (no costs/tax) | `commodity-momentum-long-broad` (trial 2, net) | Cash benchmark (`DTB3`) |
| --- | --- | --- | --- | --- |
| Total | +69.9% | +216.1% | +92.0% | +65.3% |
| A year | +2.0% | +4.6% | +2.5% | +1.9% |
| Volatility | 11.3% | 11.1% | 17.6% | 0.2% |
| Sharpe ratio | +0.23 | +0.46 | +0.23 | +12.13 |
| Max drawdown | −54.7% | −44.7% | −76.6% | −0.0% |
| Costs (% of capital / % of gross Sharpe) | 75.0% / 52% (fail) | — | 164.8% / 61% (fail) | — |
| DSR (3 family trials) | 0.303 (fail) | — | 0.290 (fail) | — |

- **Checks passed:** look-ahead oracle, **excess after costs and tax** (+0.000015/period vs `DTB3`), position (59.54% mean gross exposure, 94.52% time in market), risk-free rate (`DTB3`), **UK tax**, regulated venues (CME/CBOT/COMEX), and crisis windows (#557).
- **Checks failed:** deflated Sharpe ratio (0.303 vs 0.95 over 3 family trials), StepM, trading speed (52% of gross Sharpe), futures roll (#464), tail exponent (2.65 ± 0.15), survivorship (#231), data quality (235 bad ticks >4σ across the seven series).

### Gross selection spread and subperiod decomposition

Separating the 102 quarterly rebalances before costs shows why net Sharpe did not rise despite large drawdown and cost reductions: **six-month risk-adjusted momentum had an even more negative cross-sectional selection spread than trial 2's 12-month raw-return sort**:

| Slice (102 quarters, before costs) | Observations | Mean gross (%/q) | `t`-stat | Hit rate |
| --- | --- | --- | --- | --- |
| Selected contract-quarters (top 3 risk-adj, `> 0`) | 268 | +1.90% | +2.35 | 59.3% |
| Unselected contract-quarters | 446 | +2.74% | +4.69 | 58.1% |
| Selected − unselected spread (by quarter) | 99 | −1.31% | −1.46 | 40.4% |

- **Selection favoured calmer gold and cattle (`GC` 58, `LE` 44, `HG` 38, `ZS` 36, `SI` 35, `ZW` 29, `ZC` 28 quarters)** as intended, which lowered volatility and drawdown, yet unselected contracts outperformed selected ones by +1.31%/quarter (`t = −1.46`) before costs. Combined with 75.0% cumulative futures roll and range-spread costs, the gross +4.62%/yr (Sharpe +0.46) shrank to +2.03%/yr net (+0.1%/yr above `DTB3`).
- **Net subperiods vs cash (`DTB3`):** Strong in inflation/commodity cycles (`2000–2008` and `2020–2026`), deeply negative during the 2009–2019 post-GFC commodity bear market:
  - **2000–2008 (8.5 yrs):** +36.0% (+3.70%/yr, Sharpe +0.37, excess Sharpe +0.13, max DD −24.3%) vs cash +27.3% (+2.90%/yr).
  - **2009–2019 (11.0 yrs):** −28.4% (−2.99%/yr, Sharpe −0.26, excess Sharpe −0.32, max DD −49.2%) vs cash +6.1% (+0.54%/yr).
  - **2020–2026 (6.9 yrs):** +74.5% (+8.38%/yr, Sharpe +0.67, excess Sharpe +0.45, max DD −18.5%) vs cash +22.4% (+2.97%/yr).

### What it did without, and what follows

- **Back-adjusted futures and broader cross-section (`wanted: databento-cme-globex`):** Across all three trials in `family: commodity-momentum`, cross-sectional ranking across only seven unadjusted Yahoo Finance commodity futures has failed to beat unselected contracts before costs (−0.56%/q at 12 months; −1.31%/q at 6 months) and failed `trading speed` (52%–61% cost share) under range-estimated spreads and unadjusted crop-year rolls (#464). Recorded `databento-cme-globex` under `wanted` in `registry/strategies/commodity-momentum-vol-managed.yaml` (#1039).
- **Literature issues opened:** #1339 (Barroso & Santa-Clara 2015). Miffre & Rallis (2007) (#1071) and Shen, Szakmary & Sharma (2007) (#1148) are already tracked, and Harvey et al. (2018) and Carver (2023) are already reviewed in `docs/literature/`.
- **Conclusion for this family:** Volatility targeting halved dollar costs and cut drawdown by 22 points, confirming Barroso & Santa-Clara's risk-control mechanism, but there is no cross-sectional commodity-momentum alpha in this 7-contract unadjusted Yahoo universe. Pause further trials in `family: commodity-momentum` until Panama back-adjusted multi-sector futures with quoted spreads (#464, #898) and term-structure carry curves are available.
