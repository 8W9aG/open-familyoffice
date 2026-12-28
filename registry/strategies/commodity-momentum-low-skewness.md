# Commodity momentum across fifteen futures that did not rise in jumps, held a quarter

Draw `draw-1228202943`: a revise draw for `commodity-momentum-long-fifteen` (`strategies`, `futures`, `quarterly`). It adds trial 9 to `family: commodity-momentum`. The eight earlier members stay published. This thesis is committed before any test.

## In brief

- **Claim:** Commodity futures that rose steadily over a year keep rising more often than those that rose in a few jumps.
- **Rule:** Each quarter, hold up to five of fifteen futures with the best rank on risk-adjusted 252-day return less skewness, if they rose, at 10% volatility, else bills.
- **Result:** Return +6.9% a year against bills' +2.1% from 1999 to 2026, Sharpe +0.47, with a drawdown of 49%; rejected.

## What failed in `commodity-momentum-long-fifteen`

That unit ranks fifteen commodity futures on their 252-day return over their volatility. It holds up to the best five whose return is above zero. Its record is +5.6% a year against bills' +2.1%, a Sharpe ratio of +0.36 and a drawdown of 56%. The drawdown ran from April 2011 to March 2020.

Its write-up gives the main cause. The sort chose futures after rebounds that then reversed, so its holdings earned less than an equal exposure held passively. Costs took 31% of the gross Sharpe ratio.

A return over volatility can't tell a steady rise from one jump. One jump in natural gas, coffee or hogs, after a frost or a disease scare, can lift the 252-day return above zero and keep it there for a year. This revision changes that one thing, the score.

## The claim

A commodity that rose steadily keeps rising over the next quarter more often than one that rose in a few jumps. So a rank that adds low skewness to risk-adjusted momentum beats the momentum rank alone, on the same fifteen futures with the same sizing.

## The mechanism

- **Momentum.** Low inventories raise the premium that producers pay for price insurance, and they clear slowly. A past return marks that state (Gorton, Hayashi and Rouwenhorst, 2013).
- **Skewness.** Fernandez-Perez, Frijns, Fuertes and Miffre (2018) find that commodity futures with positively skewed daily returns earn less afterwards. Buyers overpay for a chance of a large gain, as in a lottery.
- **Together.** A future with a high past return and positive skewness owes its rise to jumps. The buyers who come after the jump lose to those who sell to them. A future with a high past return and low skewness rose in many small steps.
- **The combination.** Fernandez-Perez, Fuertes and Miffre (2019) find that an equal weight on each signal had the best risk-adjusted performance of the methods that they compared, with a relatively low turnover. So the two ranks have equal weight here, and no weight is fitted.

## The sources

- **Main source:** Fernandez-Perez, A., Fuertes, A.-M. and Miffre, J. (2019), "A comprehensive appraisal of style-integration methods", *Journal of Banking & Finance* 105, 134–150. Only the abstract was read, because the open copy refused the fetch. It gives no sample end, so none is stated here. Published 2019.
- Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. and Miffre, J. (2018), "The skewness of commodity futures returns", *Journal of Banking & Finance* 86, 143–158. The sample ends in November 2014, as `commodity-etf-skewness` quotes it. Issue #2030 tracks its review.
- Miffre, J. and Rallis, G. (2007), the family's source for commodity momentum. Issue #1071 tracks its review.
- Gorton, G., Hayashi, F. and Rouwenhorst, K. G. (2013): `docs/literature/commodity-futures-fundamentals.md`.

## What was known before the test

This thesis was written with these results in view, so the test is not blind to them:

- The skewness signal alone, long and short, earned about the bill rate on sixteen futures (`commodity-futures-skewness-quarterly`, Sharpe +0.06). Its excess was slightly below zero before December 2014 and above zero after it.
- Eight trials of this family are all rejected. The best has a Sharpe ratio of +0.53.
- The cause that this revision addresses was found in the parent's own backtest, on the same years.

No result of the combined score was computed before this commit.

## What the dependency graph says

Seven of the fifteen futures have a report: `HO`, `NG`, `PL`, `ZC`, `SB`, `CC` and `HE`. The latest build has no usable edge into any of them. The build as of 2020-01-01 suggested a few edges at lags of days, and some monthly ones. This rule uses none of them. It reads only each future's own past prices, so it neither agrees nor disagrees with them.

## The exact rule

- **Tickers:** `HO`, `NG`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `KC`, `SB`, `CT`, `CC`, `LE` and `HE`. `CL` stays out, as in the parent, because of its negative close on 20 April 2020.
- **Horizon:** quarterly. **Benchmark:** three-month Treasury bills (`cash`).
- **Score:** the percentile, across the fifteen, of the 252-day return over the 252-day volatility, less the percentile of the 252-day skewness of daily returns.
- **Condition:** the 252-day return is above zero.
- **Sizing:** long the best five, weighted by the inverse of 63-day volatility, at most 20% each, scaled down to a 10% annual volatility. The rest earns bills.
- **Parameters:** `lookback: 252`, `vol_window: 63`, `holdings: 5`, `cap: 0.20`, `target_vol: 0.10`, `zero: 0`. Each one is the parent's. The skewness window is the paper's 12 months, which is also `lookback`.

## The result expected, and what refutes it

**Expected:** a Sharpe ratio above the parent's +0.36 and a drawdown smaller than its 56%. A deflated Sharpe ratio of 0.95 over nine trials is unlikely, so the likely verdict is rejected.

**Refuted if** any of these is true:

- The mean excess over bills, after costs and tax, is zero or less.
- The Sharpe ratio isn't above the parent's.
- The excess over an exposure-matched buy and hold is still below zero. Then the score still doesn't choose better futures than passive exposure does.

## The result

**The test:** `scripts/backtest.py commodity-momentum-low-skewness`, on Yahoo's daily continuous front months, back-adjusted by ratio at each roll, from 5 January 1999 to 23 December 2026 (7,048 periods). The returns are after costs. The eight earlier members were rerun as of their own record times, so that each record counts nine trials.

**Verdict: rejected.** The deflated Sharpe ratio is 0.19 over nine trials, against the level of 0.95. The check of the excess after costs and tax also fails: its one-sided p-value is 0.32, against a level of 0.10.

| Metric | This unit | `commodity-momentum-long-fifteen` | Bills |
| --- | ---: | ---: | ---: |
| Return a year | +6.9% | +5.6% | +2.1% |
| Volatility | 11.0% | 11.1% | 0.2% |
| Sharpe ratio | +0.47 | +0.36 | |
| Maximum drawdown | 49% | 56% | 0% |
| Costs, as a share of the gross Sharpe ratio | 28% | 32% | |
| Excess over exposure-matched buy and hold, a period | +0.0018% | −0.0014% | |
| Carhart alpha a year (standard error) | +4.2% (2.1%) | +2.8% (2.1%) | |

**Did the thesis hold? It wasn't refuted, but it isn't proven.** None of the three conditions that would refute it is true. The mean excess over bills is above zero, the Sharpe ratio is above the parent's, and the excess over an exposure-matched buy and hold turned from negative to positive.

The gain over the parent is within the noise. The two daily return series have a correlation of 0.92. On their common days, the Sharpe ratio of the excess over bills is 0.11 higher here. A block bootstrap (63-day blocks, 4,000 draws) puts the 95% interval of that gap from −0.04 to +0.27.

**The gain isn't in every period.** Each figure is the total return:

| Years | This unit | `commodity-momentum-long-fifteen` | Bills |
| --- | ---: | ---: | ---: |
| 1999–2001 | +18.0% | +18.0% | +15.1% |
| 2002–2007 | +128.4% | +88.4% | +17.8% |
| 2008–2019 | −6.1% | −23.1% | +7.6% |
| 2020–2026 | +153.6% | +170.0% | +22.7% |

The new score lost less in the long fall of commodity prices, which is what it was made for. It still lost to bills over those twelve years. Its drawdown ran from April 2014 to March 2020, so it started three years later than the parent's and ended at the same low. The score chooses which futures to hold, and it doesn't lower the exposure when most of them stop trending.

**After the source.** The check passes. After 2019, the mean excess over bills was +0.044% a period, against +0.013% before. This is weak evidence, because the parent did better than this unit in the same years. So the strong years after 2019 come from momentum in commodities, not from the skewness rank.

**In the family.** `commodity-momentum-horizon-blend` still has the highest Sharpe ratio, +0.53, on seven futures from 2001.

## What it did without

- **The full text of the main source.** Only the abstract of Fernandez-Perez, Fuertes and Miffre (2019) was read. How its equal-weight method scores each signal may differ from the percentiles used here.
- **The premium's own signals.** Hedging pressure and the slope of the futures curve would measure the premium more directly. The CFTC's reports in this project cover only seven of the fifteen futures, and Yahoo has no second contract.
- **Quoted spreads.** The harness estimates each spread from the daily range. The spec's `wanted` names a source for quotes and one for contract-level prices.

## Literature issues opened

- Issue #4778 reviews Fernandez-Perez, Fuertes and Miffre (2019).
- Open issues already cover the other sources: #2030 for Fernandez-Perez, Frijns, Fuertes and Miffre (2018), and #1071 for Miffre and Rallis (2007).
