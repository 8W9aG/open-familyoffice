# Commodity momentum across four futures, held a quarter

Draw `draw-1201221005`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** Commodities that rose over 12 months keep rising, and those that fell keep falling.
- **Rule:** At the start of each quarter, hold the best of CL, GC, HG and SI by 252-day return long and the worst short, in equal halves.
- **Result:** Sharpe -0.53 against the equal-weight book's +0.02 from 2000 to 2026, with a drawdown of 97% against 98%; rejected.

## The claim

At the start of each quarter, rank crude oil (CL), gold (GC), copper (HG) and silver (SI) futures on their return over the last 252 daily bars (about 12 months). Hold the best one long and the worst one short, in equal halves, for the quarter. This long-short book earns a positive return after costs, with little exposure to the commodities' common direction.

## The mechanism

Commodity futures with high past returns tend to be the ones in backwardation, where inventories are low and hedgers pay a premium to sell forward. Those with low past returns tend to be in contango, with high inventories. Momentum in commodities therefore partly captures the roll yield and the hedging premium, as well as slow reaction to news about supply and demand. The losers are the hedgers who pay for insurance, and the investors who buy laggards or sell winners too early.

## The sources

- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886. It tests 56 momentum and contrarian strategies on 31 commodity futures, and finds 13 profitable momentum strategies with holding periods from 1 to 12 months. Only its abstract and indexed summaries were read. The cell for a 12-month ranking and a 3-month holding was not checked.
- Gorton, G. and Rouwenhorst, K. G. (2006), reviewed in `docs/literature/commodity-futures-facts.md`, for the premium and the link between returns and inventories.
- `docs/literature/time-series-momentum.md`, `value-momentum-everywhere.md` and `carry.md` for momentum and carry across asset classes.

## The exact rule

- Tickers: `CL`, `GC`, `HG` and `SI`, Yahoo Finance's continuous front-month series.
- Horizon: quarterly. The rule acts at the start of each quarter.
- Score: `return(price, lookback)`, with `lookback: 252`.
- Sizing: long the best 1 and short the worst 1 (`side: long_short`, `top: holdings`, `holdings: 1`), equal weights, gross 1.
- Benchmark: the default, 1/N of the four futures held long.

## The result expected, and what refutes it

Expected: a positive mean return after costs, a Sharpe ratio between 0.2 and 0.5, and a low correlation with the 1/N benchmark.

Refuted if the deflated Sharpe ratio is below the harness's level, or the mean return after costs is at or below zero. Four commodities are a small cross-section, and two of them are precious metals that move together, so a weak result is likely and would also count against the rule here.

Yahoo's continuous series jump at each roll on a day it doesn't state (#464). A 12-month return across rolls includes those gaps, which are partly the roll yield the mechanism names, and partly noise.

## The result

**The first attempt: not tested.** The harness stopped with an error on the four tickers, and again on GC, HG and SI alone, before it printed any metric. Volume-capped exits waited a quarter, the volume cap compared futures in points against volume in contracts, short weights drifted without bound, and one period lost more than all the capital (#1069). The first reading, which blamed crude oil's close of −37.63 on 2020-04-20, was wrong.

**The test, after #1069 and #1105 fixed the harness:** `scripts/backtest.py commodity-momentum`, the rule exactly as written above, on Yahoo's continuous front months from 2000-08-24 to 2026-12-01 (6,602 periods), with idle cash at the three-month bill rate. The run didn't reach ruin. Tax isn't applied, because the tax rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.008 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha, and the mean excess over 1/N is −0.000673 a period.

| Metric | Strategy, net | 1/N of the four, held long |
| --- | --- | --- |
| Total | −97.0% | −82.6% |
| A year | −12.5% | −6.4% |
| Volatility | 22.8% | 42.9% |
| Sharpe ratio | −0.47 | +0.06 |
| Max drawdown | −97.3% | −97.9% |

Mean gross exposure was 98.5%, and turnover 1.5% a day. Its return before costs wasn't positive, so costs (66.7% of capital over the run) only made it worse.

**The thesis did not hold.** It expected a positive return after costs and a Sharpe ratio of 0.2 to 0.5. It lost almost everything.

**The data distort both columns.** Yahoo's continuous futures put one contract after another with no adjustment (#464), so each roll is a price jump that no one could trade. In contango, as crude oil was for much of the sample, a long front-month series shows a loss at each roll that a holder of the rolled contract wouldn't have had in that form. That is why 1/N held long lost 82.6% while the four commodities' spot prices rose. A momentum rule that ranks on 252-day returns reads those jumps as signal. So this test says more about Yahoo's continuous series than about commodity momentum. A fair test needs back-adjusted series, built point in time from the contracts (#464, #898).

## What it did without

- **Adjusted futures.** The returns include unadjusted roll gaps (#464).
- **A cross-section.** Four commodities, two of them precious metals, against the paper's 31.
- **Tax on shorts.** The tax rules don't cover short positions, so the result is before tax.
- **The paper.** Only Miffre & Rallis's abstract and summaries were read (#1071).

## Literature issues opened

- #1071: Miffre & Rallis (2007), *Journal of Banking & Finance*. Gorton and Rouwenhorst already have a review.
