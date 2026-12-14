# Volatility-managed long-only commodity momentum across fifteen futures, held a quarter

Draw `draw-1214200844`: a revise draw for `commodity-momentum-long-broad` (`strategies`, `futures`, `quarterly`), adding trial 7 to `family: commodity-momentum`. All six earlier members (`commodity-momentum`, `commodity-momentum-long-broad`, `commodity-momentum-vol-managed`, `commodity-momentum-tsmom`, `commodity-momentum-tsmom-sized`, and `commodity-momentum-sixteen`) stay published unchanged. This thesis is committed before any test.

## What failed in `commodity-momentum-long-broad`

`commodity-momentum-long-broad` (trial 2 of `family: commodity-momentum`) moved the root rule (`commodity-momentum`) to long-only momentum across seven CME/CBOT/COMEX futures (`GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`), holding up to the top three contracts with positive trailing 252-day return, weighted inversely by 63-day volatility and capped at 34% each against `cash` (`DTB3`). After ratio back-adjustment at each contract's last trading day (#2836), its net record stands at **+8.1% a year** against bills' **+1.8%** (Sharpe **+0.44**, volatility **16.8%**, max drawdown **−53.0%**). It passes `excess after costs and tax`, `StepM`, `trading speed` (costs take 23% of gross Sharpe), `tax`, `after the source` (+0.33 Sharpe after 2007), and `pool candidate` (in-market PSR 0.986), but fails `deflated Sharpe ratio` (DSR **0.116** against 0.95 over 6 family trials).

Three structural defects held `commodity-momentum-long-broad` back, and none of the other five family trials has fixed all three together:

1. **Narrow three-sector breadth.** Trials 2 through 5 all used the seven contracts registered in early December (`GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`): three metals, three grains, and one livestock contract, with no energy (`HO`, `NG`), no softs (`KC`, `SB`, `CT`, `CC`), no platinum (`PL`), and no lean hogs (`HE`). Trial 6 (`commodity-momentum-sixteen`) expanded to sixteen contracts only for the equal-weight long-short rule, which lost money (−7.0%/yr, Sharpe −0.58) just as Trial 1 did. No long-only trial in the family has tested all fifteen positive-priced, ratio-back-adjusted commodity futures across all five sectors (excluding `CL` for its negative close on 2020-04-20, as `commodity-momentum-long-broad` and `futures-risk-parity-broad-commodities` do).
2. **Raw-return ranking favours high-volatility spikes.** Ranking by raw trailing 252-day return without dividing by volatility tilts selection toward volatile blow-offs (`SI`, `ZW`, and on a 15-contract universe `NG`, `CC`, `HO`, `KC`) rather than steady trends. Within the seven-contract family after #2836, scoring by risk-adjusted return (`return / volatility`) with a 10% volatility target (`commodity-momentum-vol-managed`) lifted net Sharpe from +0.44 to **+0.55** and cut max drawdown from −53.0% to **−27.8%** (the highest Sharpe and DSR in the family, at 0.266).
3. **Concentrated slots with no portfolio volatility cap.** Holding at most three contracts capped at 34% each with no volatility target left `commodity-momentum-long-broad` at 16.8% annual volatility and a −53.0% drawdown.

## The claim

At the start of each quarter, rank all fifteen positive-priced, ratio-back-adjusted commodity futures across five sectors — energy (`HO`, `NG`), metals (`GC`, `SI`, `HG`, `PL`), grains (`ZC`, `ZW`, `ZS`), softs (`KC`, `SB`, `CT`, `CC`), and livestock (`LE`, `HE`) — by their trailing 252-day risk-adjusted return (`return(price, 252) / volatility(price, 252)`). Hold long up to the top five contracts (`top: 5`, one-third of the universe) whose trailing 252-day return is strictly positive, weighted inversely by 63-day volatility, capped at 20% per contract (`cap: 0.20`), and scaled down to a 10% annualised portfolio volatility target on the 63-day window (`target_volatility: 0.10`, scale-down only), with unallocated capital earning three-month US Treasury bills (`DTB3`). Expanding breadth from 7 contracts in 3 sectors to 15 contracts in 5 sectors while keeping the 252-day lookback (one full crop and seasonal year) and 63-day volatility window of `commodity-momentum-long-broad`, scoring on risk-adjusted return, and capping portfolio volatility at 10% will raise net Sharpe over `commodity-momentum-long-broad` (+0.44) and cut maximum drawdown sharply from −53.0%.

## The mechanism

Gorton and Rouwenhorst (2006) show that commodity futures earn a long-run risk premium paid by commercial producers hedging forward output, especially when inventories are tight and curves are backwardated. Miffre and Rallis (2007), Moskowitz, Ooi and Pedersen (2012), and Asness, Moskowitz and Pedersen (2013) document that commodities with strong trailing 12-month returns tend to sit in tight-inventory, backwardated regimes where supply shocks (harvests, weather, mine outages, energy disruptions) resolve slowly across quarters. Holding only contracts with positive trailing 252-day returns avoids prolonged oversupply/contango drawdowns and earns bills during broad commodity bear markets; keeping a full 252-day lookback spans one complete seasonal cycle across energy, grains, softs, and livestock.

Dividing 252-day return by 252-day volatility prevents high-volatility contracts (`NG`, `CC`, `SI`, `HO`) from hijacking the top five on raw price swings alone. Broadening from 7 to 15 contracts across five low-correlation sectors increases the effective number of independent bets (Carver, 2023), while scaling down to a 10% volatility target using 63-day realised volatility cuts exposure during volatility clusters, where commodity return variance persists strongly without commensurate return gains (Moreira and Muir, 2017; Barroso and Santa-Clara, 2015). The counterparties paying the premium are commercial hedgers seeking price insurance and trend-insensitive passive or contrarian traders who sell winners early or hold into prolonged contango.

## The sources

- **Miffre, J. and Rallis, G. (2007).** "Momentum strategies in commodity futures markets." *Journal of Banking & Finance* 31(6), 1863–1886. Main source for cross-sectional commodity futures momentum; only abstracts and summaries have been read in this project (tracked in #1071), which do not state the exact sample end date. Published **2007** (`published: 2007`, no `sample_end` guessed).
- **Gorton, G. and Rouwenhorst, K. G. (2006).** "Facts and fantasies about commodity futures." *Financial Analysts Journal* 62(2), 47–68 (`docs/literature/commodity-futures-facts.md`). Sample: July 1959 to **2004**; published **2006**.
- **Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012).** "Time series momentum." *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). Sample: 1965 to **2009** (main tests 1985–2009); published **2012**.
- **Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013).** "Value and momentum everywhere." *Journal of Finance* 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`). Sample ends **2011-07-31**; published **2013**.
- **Moreira, A. and Muir, T. (2017).** "Volatility-managed portfolios." *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). Sample ends **2015**; published **2017** (and Barroso and Santa-Clara, 2015, tracked in #1339).
- **Carver, R. (2023).** *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`). Published **2023**.

## What the dependency graph says

Three of the fifteen contracts currently have ticker reports in `docs/tickers/` — `ZC` (`docs/tickers/ZC.md`, section 4), `HO` (`docs/tickers/HO.md`, section 4), and `SB` (`docs/tickers/SB.md`, section 4) — and all three report that the latest dependency-graph build has **no usable edge** targeting them. The remaining twelve contracts (`NG`, `GC`, `SI`, `HG`, `PL`, `ZW`, `ZS`, `KC`, `CT`, `CC`, `LE`, `HE`) do not yet have ticker reports.

In the 2020-01-01 Granger graph snapshot (`registry/graphs/suggested-edges.json`, `all-2020-01-01`), 24 usable edges target eleven of the fifteen contracts (`CC`, `CT`, `GC`, `HE`, `HG`, `HO`, `KC`, `NG`, `PL`, `SI`, `ZC`), almost all at 1-to-5-day daily lags (such as `GLD -> GC` lag 5 positive, `SLV -> SI` lag 5 positive, `FCX -> HG/SI` lag 1 positive, `EZA/EEM/EWZ -> KC` lag 1 positive, `EPU/ENZL/EZA -> PL` lag 1 positive, `DBE/MO -> HO` lag 4/1 positive, and `MGC -> CC/CT/HE/ZC` lag 3–4 negative, `MGC -> NG` lag 2 positive), alongside two monthly macro edges (`fred/CP0000EZ19M086NEST -> GC` lag 2 negative; `fred/TRFVOLUSM227NFWA -> HE` lag 5 negative). **This rule uses none of those dependency-graph edges**: it is a quarterly rule driven solely by each commodity's own 252-day return and volatility, and neither agrees with nor contradicts those short-lag cross-market edges.

## The exact rule

- **Tickers (15):** `HO`, `NG` (energy); `GC`, `SI`, `HG`, `PL` (metals); `ZC`, `ZW`, `ZS` (grains); `KC`, `SB`, `CT`, `CC` (softs); `LE`, `HE` (livestock). All are Yahoo Finance continuous front-month series ratio-back-adjusted at each contract's stated last trading day (#2836). `CL` is excluded because of its negative close on 2020-04-20.
- **Horizon:** `quarterly` (rebalanced at the start of each quarter).
- **Family:** `commodity-momentum` (trial 7).
- **Benchmark:** `cash` (three-month US Treasury bills, FRED `DTB3`).
- **Parameters:** `lookback: 252`, `vol_window: 63`, `holdings: 5`, `cap: 0.20`, `target_vol: 0.10`, `zero: 0.0`.
- **Score (`score`):** `ratio(return(price, lookback), volatility(price, lookback))`.
- **Gate (`when`):** `gt(return(price, lookback), value(zero))`.
- **Sizing (`sizing`):** `weights: inverse_volatility`, `side: long`, `window: vol_window`, `top: holdings`, `cap: cap`, `target_volatility: target_vol` (unlevered, scale-down only; unfilled slots and scaled-out capital earn `DTB3`).
- **Source:** `cite: Miffre and Rallis (2007)`, `published: 2007`.

## The result expected, and what refutes it

**Expected:** Compared with `commodity-momentum-long-broad` (+8.1%/yr, Sharpe +0.44, volatility 16.8%, max drawdown −53.0%, DSR 0.116), broadening to 15 contracts across 5 sectors with risk-adjusted ranking (`top: 5`, `cap: 0.20`) and a 10% portfolio volatility target should cut maximum drawdown roughly in half (toward −20% to −30%), reduce annual volatility to near 10%, lift net Sharpe ratio above +0.44 (and ideally above the family best of +0.55 in `commodity-momentum-vol-managed`), keep `StepM`, `excess after costs and tax`, `trading speed`, and `after the source` (post-2007) passing, and raise DSR meaningfully above 0.116. Even with 15 contracts, clearing DSR ≥ 0.95 over 7 family trials requires a net Sharpe around +0.70+ over 25 years, so rejection on DSR remains a realistic outcome despite genuine improvement.

**Refuted if:**
- Net mean excess return over `cash` (`DTB3`) after IBKR futures costs, range-estimated spreads, and UK tax is at or below zero;
- The strategy fails to improve either net Sharpe ratio (over +0.44) or maximum drawdown (better than −53.0%) relative to `commodity-momentum-long-broad`;
- The edge vanishes after the source's publication date (post-2007 mean excess ≤ 0); or
- As a candidate for promotion, it fails the harness's 0.95 deflated Sharpe ratio gate across the 7 trials of `family: commodity-momentum`.
