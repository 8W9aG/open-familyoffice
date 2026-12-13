# Commodity futures value and 12-1 momentum combined by rank, quarterly

Draw `draw-1207205142`: an explore draw for a quarterly strategy in the futures market. The draw suggested `MGC`, `HE`, `NG`, `PL`, and `HO` on `yahoo-finance`. This thesis is written and committed before any test.

## In brief

- **Claim:** Combining five-year commodity value and 12-1 momentum by cross-sectional rank earns a positive excess return over Treasury bills across sixteen commodity futures.
- **Rule:** Each quarter, score sixteen commodity futures on the sum of their value and 12-1 momentum percentiles and weight long-short by distance from the mean.
- **Result:** Return -2.1% a year against bills' +1.8% from 2005 to 2026, Sharpe -0.30, with a drawdown of 66%; rejected.

## The claim

Across all sixteen registered commodity futures (`CL`, `NG`, `HO`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `LE`, `HE`, `KC`, `SB`, `CT`, `CC`), combining five-year commodity value and 12-1 momentum in one rank-weighted long-short book rebalanced quarterly earns a positive excess return over three-month US Treasury bills (`DTB3`) after trading costs, and holds out of sample after the primary source's sample end (`2011-07-31`).

Prior units in the registry test standalone commodity value on eight contracts (`commodity-value`) and standalone momentum on four to seven contracts (`commodity-momentum` and its revisions). None tests Asness, Moskowitz and Pedersen's (2013) central claim in commodities: that value and momentum correlate negatively and deliver a higher Sharpe ratio when combined inside one rank-weighted book across all five commodity sectors.

## The mechanism

Asness, Moskowitz and Pedersen (2013) show that value and momentum earn separate premia in commodity futures while moving against each other.

- **Five-year commodity value** buys commodities whose current price sits far below their average price 4.5 to 5.5 years earlier and sells those trading far above it. High prices trigger new supply, drilling, planting, and demand substitution over multi-year cycles, pulling real prices back toward marginal production cost. Low prices curtail capital expenditure and herd sizes until inventories tighten. The counterparties are trend-following capital and producers or consumers who hedge pro-cyclically after large multi-year moves.
- **12-1 commodity momentum** buys commodities that rose over the past eleven months (skipping the last month) and sells those that fell. Supply disruptions, inventory build-ups, and macroeconomic demand shifts diffuse gradually across physical markets, and commercial hedgers absorb order flow at a discount while inventories remain tight or glutted. The counterparties are commercial hedgers and mean-reversion traders who fade persistent supply-demand trends too early.
- **Why combine them in one quarterly rank-weighted book.** Value and momentum correlate negatively (about −0.60 across asset classes in Asness, Moskowitz and Pedersen, 2013) and load with opposite signs on global funding-liquidity shocks. Combining their cross-sectional percentile ranks inside a single strategy nets opposing signals before trading. A commodity that is cheap on a five-year horizon yet still falling over the past year receives a near-neutral weight rather than generating two offsetting trades. Rebalancing quarterly keeps turnover low on slow annual and five-year signals, while spanning sixteen contracts across energy, metals, grains, livestock, and softs reduces single-contract shock risk compared with four- or eight-contract books.

## The sources

- **Primary source:** Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and Momentum Everywhere", *Journal of Finance* 68(3), 929–985, doi:10.1111/jofi.12021 (reviewed in `docs/literature/value-momentum-everywhere.md`). Their commodity sample covers 27 commodity futures monthly from 1972 through July 2011. **Sample end: `2011-07-31`. Published: `2013`.** Their commodity value signal is the log ratio of the average spot price 4.5 to 5.5 years ago to today's price, and their momentum signal is the past 12-month return skipping the most recent month. Each asset is weighted by its cross-sectional rank minus the mean rank, scaled to equal long and short dollar legs, and combined 50/50. In Table I they report gross commodity Sharpe ratios of 0.31 for value, 0.51 for momentum, and 0.77 for the 50/50 combination. Their backtest is not evidence here; only the harness's result is.
- **Secondary sources:**
  - Miffre, J. and Rallis, G. (2007), "Momentum strategies in commodity futures markets", *Journal of Banking & Finance* 31(6), 1863–1886 (tracked in literature issue #1071), documenting cross-sectional momentum profits across commodity futures over quarterly and multi-month holding periods.
  - Gorton, G. and Rouwenhorst, K. G. (2006), "Facts and fantasies about commodity futures", *Financial Analysts Journal* 62(2), 47–68 (reviewed in `docs/literature/commodity-futures-facts.md`), documenting long-run commodity risk premia and inventory-driven price dynamics.

## The exact rule

- **Universe (`tickers`):** all sixteen registered distinct commodity futures across five sectors — energy (`CL`, `NG`, `HO`), metals (`GC`, `SI`, `HG`, `PL`), grains (`ZC`, `ZW`, `ZS`), livestock (`LE`, `HE`), and softs (`KC`, `SB`, `CT`, `CC`). This uses four of the draw's five suggested tickers (`HE`, `NG`, `PL`, `HO`); the fifth (`MGC`, micro gold) duplicates `GC` at one-tenth contract size and is omitted so gold is not double-counted in the cross-sectional ranks.
- **Horizon:** `quarterly`, on daily Yahoo Finance continuous front-month bars.
- **Benchmark:** `cash` (three-month US Treasury bills, `DTB3`), matching the zero-net-exposure factor benchmark in Asness, Moskowitz and Pedersen (2013).
- **Parameters (taken from the source, not tuned):**
  - `value_near: 1134` (4.5 trading years, 4.5 × 252 bars).
  - `value_window: 252` (1 trading year, so `mean(lag(price, 1134), 252)` averages prices from 4.5 to 5.5 years ago).
  - `mom_window: 231` (11 trading months, 11 × 21 bars).
  - `skip: 21` (1 trading month skipped, forming 12-1 momentum).
  - `zero: 0`.
- **Signal (`score`):** At the start of each quarter, compute two signals for each contract with at least 1,386 daily bars:
  1. Five-year value: `v = ratio(mean(lag(price, 1134), 252), price)`. Because the natural logarithm is strictly increasing on positive prices, `v` produces the exact same cross-sectional rank as the paper's log ratio.
  2. 12-1 momentum: `m = return(lag(price, 21), 231)`.
  Convert each signal to its cross-sectional percentile across ready contracts and sum them: `S = percentile(m) + percentile(v)`, written in the closed grammar as `difference(percentile(m), difference(value(zero), percentile(v)))`. Once all sixteen contracts are ready, each percentile equals `rank / 16`, so `S` minus its cross-sectional mean is an exact scalar multiple of `(rank(m) - mean_rank) + (rank(v) - mean_rank)`.
- **Sizing:** `weights: score`, `side: long_short` (no `top` cutoff), gross exposure `1.0`. Every contract above the cross-sectional mean score is held long in proportion to its distance above the mean (summing to `+0.50`), and every contract below the mean is held short in proportion to its distance below the mean (summing to `−0.50`). This implements Equation (1) of Asness, Moskowitz and Pedersen (2013) at half gross leverage (50% long, 50% short), with collateral earning `DTB3`.

## What it does without

- **Back-adjusted continuous futures with stated rolls.** Yahoo Finance's front-month series splice contracts on an unstated day with no roll adjustment (#464). The five-year value ratio compares price levels and tolerates front-month splices reasonably well, whereas the 12-1 price return mixes spot return with roll jumps, and held-position returns include each roll gap. A dollar-neutral long-short book offsets some common contango drag, but contract-specific roll jumps remain in both the momentum signal and realized P&L.
- **Sixteen commodities instead of twenty-seven.** The registry covers sixteen physical commodities starting around 2000–2001 (with 5.5-year warm-up beginning active multi-contract trading in 2005–2006), omitting the paper's 1972–2004 history and eleven additional contracts such as aluminum, nickel, zinc, lead, gasoil, gasoline, and feeder cattle.
- **Quoted CME/ICE spreads.** Futures trading costs rely on range-based spread estimates rather than top-of-book quotes, and crude oil (`CL`) includes its real negative settlement price (−37.63) on 2020-04-20.
- **Short-side tax rules.** The harness does not apply UK tax to short positions, so the result is net of costs before tax.

## Expected result and what refutes it

- **Expected:** A positive net excess return over three-month Treasury bills (`DTB3`) after costs, a net Sharpe ratio in the +0.30 to +0.60 range (below the paper's gross 0.77 because of trading costs, unadjusted Yahoo roll jumps, and sixteen versus twenty-seven contracts), lower volatility and drawdown than standalone `commodity-value` (16.7% volatility, −39.5% drawdown), and a positive excess return after the source's sample end (`2011-07-31`).
- **Refuted if any of the following hold:**
  - Net annualized return is at or below three-month Treasury bills (`DTB3`) over the full sample (negative net Sharpe ratio or negative mean excess over cash).
  - The deflated Sharpe ratio fails the harness's 0.95 threshold.
  - Mean excess return over bills turns zero or negative after the source's sample end (`2011-07-31`).
  - Transaction costs absorb more than half of the gross Sharpe ratio, leaving no tradable edge after spreads.

## The test

`uv run python scripts/backtest.py commodity-futures-value-momentum`, one trial, on Yahoo Finance daily continuous front-month bars across all sixteen commodity futures from `2005-10-04` to `2026-12-07` (5,334 trading days, 21.2 years), rebalanced at the start of each quarter with idle collateral earning FRED's three-month Treasury bill rate (`DTB3`). The committed record is `backtests/commodity-futures-value-momentum.json`. Rerunning on separate Modal hardware via `scripts/verify_backtests.py` matched the committed record identically (#2003).

## The result

**Verdict label: rejected.** Net of costs and before tax, the strategy returned **+47.1% total (+1.8% a year, exact +1.84%)** with **11.6% annual volatility**, a **Sharpe ratio of +0.06**, a **Sortino ratio of +0.09**, and a **−40.1% maximum drawdown**, essentially tying three-month Treasury bills (**+45.9% total, +1.8% a year, exact +1.80%**) while taking 11.6% volatility.

| Metric | Strategy, net (before tax) | Three-month bills (`DTB3`) |
| --- | --- | --- |
| Total return | +47.1% | +45.9% |
| Annualised return | +1.8% (+1.84%) | +1.8% (+1.80%) |
| Volatility | 11.6% | 0.2% |
| Sharpe ratio | +0.06 | — |
| Sortino ratio | +0.09 | — |
| Max drawdown | −40.1% | 0.0% |

- **Gating checks:** The strategy passed the look-ahead oracle, `position` (mean gross exposure 99.8%, time in market 100%), and `excess after costs and tax` (mean excess `+0.000028` per period over bills, and `+0.000032` over exposure-matched buy-and-hold). It failed the **deflated Sharpe ratio** (`0.611` against the `0.95` threshold over 1 trial) and **StepM** (does not reject zero alpha at 10% family-wise error).
- **Cost drag:** Total transaction costs reached **130.6% of starting capital** over 21.2 years, absorbing **70% of the gross Sharpe ratio** (far above Carver's one-third limit and the thesis's 50% refutation threshold) despite low daily turnover (`1.26%` per day). Futures contract rolls across sixteen commodities, priced with OHLC range-based spread estimates, plus the 0.20% default short borrow fee consumed most of the gross premium.
- **Factor neutrality:** Equity market beta was essentially zero (`−0.007` overall, `+0.006` in down markets, `−0.022` in up markets), with `Carhart` R² of `0.0028` and `FF5 + momentum` R² of `0.0056`. The one statistically notable loading was positive equity momentum (`+0.038 ± 0.012` in Carhart), matching Asness, Moskowitz and Pedersen's cross-asset momentum co-movement.
- **Did the thesis hold?** No — two of the four pre-test refutation triggers fired (DSR `0.611 < 0.95`, and costs consuming `70% > 50%` of gross Sharpe). Combining value and momentum across sixteen contracts did cut annual volatility from `commodity-value`'s 16.7% down to 11.6%, as predicted, and kept crude oil's `2020-04-20` negative close contained (`−1.43%` that day, `−2.12%` the next). Yet maximum drawdown (`−40.1%`) remained as deep as standalone `commodity-value` (`−39.5%`), and net full-sample return barely cleared cash.
- **After the source (`2011-07-31`):** Strikingly, the `after the source` check **passed**. The full-sample weakness came almost entirely from the pre-2011 span (`2005-10-04` to `2011-07-31`, 1,472 periods), where the strategy lost `−10.8%` (`−1.9%/yr`, Sharpe `−0.10`, mean excess `−0.013%/period`) during the sharp post-crisis commodity rebound of 2009 (`−19.8%`) and 2010 (`−14.3%`). After `2011-07-31` (3,862 periods, 15.3 years out of sample), the strategy gained **+64.9% (+3.3% a year)** against bills' **+29.5% (+1.7% a year)**, with a post-sample Sharpe ratio of **+0.34** and mean excess of **+0.009% per period**. Out-of-sample gains concentrated in 2013–2014 (`+11.8%`, `+9.2%`) and 2022–2026 (`+74.0%` cumulative, `+11.9%/yr` vs bills' `+4.1%/yr`, including `+20.5%` in 2025 and `+12.5%` in 2026), separated by a slow 2015–2021 drawdown (`−23.6%` cumulative over seven years). Single-day extremes occurred around the January 2022 natural gas expiry squeeze (`+9.12%` on `2022-01-27`, `−6.21%` on `2022-01-28`) and late-January 2026 volatility (`−5.88%` on `2026-01-29`).

## What it had to do without

- **Back-adjusted continuous futures (#464):** Every contract used Yahoo Finance's unadjusted front-month splice, contaminating both 12-1 momentum scores and realized holding returns with contract roll gaps.
- **Quoted CME and ICE spreads (#1659):** Range-based spread estimates across sixteen rolling futures drove costs to 70% of gross Sharpe; quoted top-of-book spreads are needed to tell whether the gross signal survives real futures execution costs.
- **Full cross-section and pre-2005 history:** Sixteen contracts from late 2005 leave out eleven industrial-metal, energy, and livestock contracts and three decades of pre-2005 commodity cycles covered in Asness, Moskowitz and Pedersen (2013).
- **Short-side tax rules:** UK tax is not applied to short positions, so all net figures are before tax.

## Datasets that would make it better

Recorded under `wanted:` in `registry/strategies/commodity-futures-value-momentum.yaml`:

- **`norgate-futures`** (Norgate Data, paid, high impact): back-adjusted continuous commodity futures with stated roll schedules across 27+ contracts from 1972 onward.
- **`databento-cme-globex`** (Databento, paid, medium impact): quoted top-of-book CME/NYMEX/CBOT/COMEX bid-ask spreads to replace range-based spread estimates on rolls and quarterly rebalances.

## Literature issues opened

None. All cited sources are already covered: Asness, Moskowitz and Pedersen (2013) in `docs/literature/value-momentum-everywhere.md`, Gorton and Rouwenhorst (2006) in `docs/literature/commodity-futures-facts.md`, and Miffre and Rallis (2007) in open issue #1071.
