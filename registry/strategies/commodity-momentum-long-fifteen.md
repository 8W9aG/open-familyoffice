# Volatility-managed long-only commodity momentum across fifteen futures, held a quarter

Draw `draw-1214200844`: a revise draw for `commodity-momentum-long-broad` (`strategies`, `futures`, `quarterly`), adding trial 7 to `family: commodity-momentum`. All six earlier members (`commodity-momentum`, `commodity-momentum-long-broad`, `commodity-momentum-vol-managed`, `commodity-momentum-tsmom`, `commodity-momentum-tsmom-sized`, and `commodity-momentum-sixteen`) stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Risk-adjusted momentum across fifteen commodity futures with a volatility target beats the seven-contract version.
- **Rule:** Each quarter, hold up to the top five of fifteen futures by 252-day return over volatility, if return is positive, scaled to 10% volatility, else bills.
- **Result:** Return +5.4% a year against bills' +2.1% from 1999 to 2026, Sharpe +0.35, with a drawdown of 57%; rejected.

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

## The result

**The test:** `scripts/backtest.py commodity-momentum-long-fifteen --family`, on Yahoo Finance daily continuous front-month bars ratio-back-adjusted at each contract's stated last trading day (#2836) for `HO`, `NG`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `KC`, `SB`, `CT`, `CC`, `LE`, and `HE` from **1999-01-05 to 2026-12-13** (7,043 daily periods, ~28 years), with `family: commodity-momentum` (trial 7). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR US-futures commissions plus half the daily range-estimated spread (charged twice on rolls). The returns are before UK tax. All six earlier family members were rerun so every record counts 7 trials (#1256); no earlier verdict changed (all seven remain `rejected`).

**Verdict label: rejected.** Net return beat bills (+5.8% a year vs +2.1%), and volatility dropped right onto the 10% target (11.1% vs `commodity-momentum-long-broad`'s 16.8%). However, **deflated Sharpe ratio failed** (DSR **0.067** against 0.95 over 7 trials), **StepM failed** (does not reject zero alpha at a 10% family-wise error rate), net Sharpe fell **below** `commodity-momentum-long-broad` (+0.37 vs +0.44), and maximum drawdown deepened to **−56.5%** (from 2011-04-29 to 2020-03-18) against −53.0%.

| Metric | `commodity-momentum-long-fifteen` (trial 7, net) | `commodity-momentum-long-broad` (trial 2, net) | `commodity-momentum-vol-managed` (trial 3, net) | Cash (`DTB3`, 1999–2026) |
| --- | ---: | ---: | ---: | ---: |
| Sample | 1999–2026 (7,043 d) | 2001–2026 (6,351 d) | 2001–2026 (6,477 d) | 1999–2026 (7,043 d) |
| Total | +377.4% | +610.7% | +549.3% | +78.9% |
| A year | +5.8% | +8.1% | +7.5% | +2.1% |
| Volatility | 11.1% | 16.8% | 11.1% | 0.2% |
| Sharpe ratio | +0.37 | +0.44 | +0.55 | — |
| Sortino ratio | +0.52 | +0.61 | +0.76 | — |
| Max drawdown | −56.5% | −53.0% | −27.8% | 0.0% |
| DSR (7 family trials) | 0.067 (fail) | 0.121 (fail) | 0.277 (fail) | — |

- **Checks passed:** `look-ahead oracle`, `excess after costs and tax` (Sharpe over bills beats the benchmark by +0.017667 a period; mean excess +0.000125 a period), `position` (mean gross exposure 62.80%, time in market 97.33%), `pool candidate` (6,855 in-market periods, null p = 0.001, in-market return +0.017%, in-market PSR 0.976 vs 0.95), `risk-free rate` (`DTB3`), `tax` (UK tax), `survivorship` (not applicable), `regulated venues`, `crisis windows`, `trading speed` (costs took 31% of gross Sharpe, within Carver's 33% ceiling; cumulative costs 176.6% of capital, daily turnover 0.75%), and `after the source`.
- **Checks failed:** `deflated Sharpe ratio` (0.067 vs 0.95 over 7 trials), `StepM` (does not reject zero alpha at 10% FWER), and `tail exponent` warning (lower tail exponent 2.74 ± 0.15).
- **After the source (Miffre and Rallis, published 2007):** the edge over bills remained positive after 2007-12-31, though sharply weaker than before publication — pre-2008 (2,272 periods): Sharpe **+1.01**, mean excess **+0.026%** a period; post-2007 (4,771 periods): Sharpe **+0.38** against bills' +5.65, mean excess **+0.012%** a period (`after the source` passed).
- **Factor regressions:** Carhart alpha was +2.9% a year (standard error 2.1%, insignificant), with small positive loadings on market (+0.10 ± 0.012), value (+0.08 ± 0.015), and equity momentum (+0.08 ± 0.010), R² 3.9%.
- **Subperiods (compounded net vs bills):**
  - 1999–2001: +18.4% vs +15.0%
  - 2002–2007: +95.1% vs +17.8%
  - 2008–2019: −25.7% vs +7.6% (including the −56.5% drawdown from 2011-04-29 to 2020-03-18)
  - 2020–2026: +174.0% vs +22.6%

**Did the thesis hold? No — refuted.** Although broadening to 15 contracts across five sectors and targeting 10% volatility cut realised volatility from 16.8% to 11.1% and remained positive over bills after 2007, it **failed to improve either net Sharpe (+0.37 vs +0.44) or max drawdown (−56.5% vs −53.0%)** over `commodity-momentum-long-broad`, lost `StepM` significance, and scored a lower DSR (0.067 vs 0.121 across 7 trials). Two diagnostic numbers explain why:

1. **Negative selection spread over passive exposure.** `excess over exposure-matched buy and hold` was **−0.000069 a period** (versus +0.000043 in `commodity-momentum-long-broad`). Across the 2011–2020 secular commodity bear market, adding energy (`HO`, `NG`), softs (`KC`, `SB`, `CT`, `CC`), platinum (`PL`), and lean hogs (`HE`) gave the top-5 sort more volatile contracts experiencing transient 12-month rebounds that mean-reverted over the next quarter, producing a nine-year −56.5% grind even at 11% annual volatility.
2. **Higher cost drag on the broader cross-section.** Costs rose from 23% of gross Sharpe in `commodity-momentum-long-broad` to **31%** here (near Carver's 33% ceiling), as rotating five slots across fifteen contracts — including range-spread-penalised softs, natural gas, and lean hogs — consumed a larger share of gross returns.

## What it did without

- **Single-contract continuous series and term-structure curves (`wanted: norgate-futures`).** Although #2836 ratio-back-adjusts Yahoo's continuous series at each contract's stated last trading day, Yahoo occasionally switches contracts early (`docs/tickers/ZC.md`, section 3), and front-month series provide no second-month price to pair momentum with roll-yield carry.
- **Quoted futures spreads (`wanted: databento-cme-globex`).** The harness estimates bid-ask spreads from daily high-low ranges, which overstates execution costs on liquid futures and falls hardest on volatile energy, softs, and livestock contracts at each rebalance and roll (#1659).
- **The full Miffre and Rallis (2007) paper.** Only abstracts and summaries were available in this project (#1071), and fifteen contracts remain half of the paper's 31-contract cross-section.

## Literature issues opened

None. Every cited source is already reviewed in `docs/literature/` (`commodity-futures-facts.md`, `time-series-momentum.md`, `value-momentum-everywhere.md`, `volatility-managed-portfolios.md`, `advanced-futures-trading-strategies.md`) or tracked in an existing open literature issue (#1071 Miffre and Rallis 2007; #1148 Shen, Szakmary and Sharma 2007; #1339 Barroso and Santa-Clara 2015).
