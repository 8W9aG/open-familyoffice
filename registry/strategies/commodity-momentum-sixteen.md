# Commodity momentum across sixteen futures, held a quarter

A revision of `commodity-momentum` (draw-1209211713), trial 6 of the family `commodity-momentum`.

## In brief

- **Claim:** Across sixteen commodity futures, those that rose most over 12 months beat those that fell most over the next quarter.
- **Rule:** At the start of each quarter, hold the top four of sixteen commodity futures by 252-day return long and the bottom four short, in equal weights.
- **Result:** −12.8% a year against bills' +1.8% a year from 2001 to 2026 (Sharpe −0.94), with a drawdown of 97%; rejected.

## What failed before

`commodity-momentum` ranked four futures (CL, GC, HG, SI), held the best one long and the worst one short, and lost 97%. Its write-up names two causes: the cross-section was four futures, two of them precious metals that move together, against the paper's 31. And Yahoo's continuous series jump at each roll (#464). The four later trials in the family dropped the short leg and the ranking: long-only, then six-month risk-adjusted, then time-series momentum, then forecast sizing. All were rejected. No trial has tested the paper's own form, a long-short sort, on a broad cross-section. Sixteen commodity futures are now registered, so that test can be done.

This revision changes only the cross-section and the number held on each side. It keeps the 252-day ranking, the quarterly holding, the equal weights and the long-short book. The roll gaps stay, because no registered dataset gives back-adjusted series or expired contracts (#464, `registry/README.md`).

## The claim

At the start of each quarter, rank sixteen commodity futures on their return over the last 252 daily bars. Hold the top four long and the bottom four short, in equal weights, for the quarter. This book earns a positive return over bills after costs.

## The mechanism

The same as in `commodity-momentum`. Commodities with high past returns tend to be in backwardation, with low inventories, where hedgers pay a premium to sell forward. Those with low past returns tend to be in contango, with high inventories (Gorton and Rouwenhorst, `docs/literature/commodity-futures-facts.md`). Prices also react slowly to news about supply and demand. The losers are hedgers who pay for insurance, and investors who buy laggards or sell winners too early.

A sort on four futures holds one long and one short, so one commodity's news decides each quarter. A sort on sixteen across energy, metals, grains, softs and livestock holds four each side, from several sectors. So the idiosyncratic risk falls, and the premium, if it is there, shows more clearly.

## The sources

- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886. It sorts 31 commodity futures into quintiles on past returns of 1 to 12 months and holds them for 1 to 12 months. It finds 13 profitable momentum strategies. Only its abstract and indexed summaries were read, as for `commodity-momentum`. They don't state the sample end, so none is given here. The backtest splits at its publication, 2007.
- Asness, Moskowitz and Pedersen (2013), `docs/literature/value-momentum-everywhere.md`: momentum earns a premium in commodity futures, as in other asset classes.
- Gorton and Rouwenhorst (2006), `docs/literature/commodity-futures-facts.md`: the link between returns, inventories and the futures premium.

## The exact rule

- Tickers: `CL`, `NG`, `HO` (energy), `GC`, `SI`, `HG`, `PL` (metals), `ZC`, `ZW`, `ZS` (grains), `KC`, `SB`, `CT`, `CC` (softs), `LE`, `HE` (livestock). Yahoo Finance's continuous front-month series.
- Horizon: quarterly. The rule acts at the start of each quarter.
- Score: `return(price, lookback)`, with `lookback: 252`.
- Sizing: long the best 4 and short the worst 4 (`side: long_short`, `top: holdings`, `holdings: 4`), equal weights, gross 1. Four of sixteen is the paper's quintile, rounded up.
- Benchmark: `cash`, the three-month bill rate. A long-short book has no long market exposure, so bills are its fair comparison. 1/N of sixteen futures held long would measure the commodities' direction, which the book doesn't hold.
- `family: commodity-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return over bills after costs, and a Sharpe ratio between 0.1 and 0.4, lower than the paper's because of costs and the roll gaps.

Refuted if the mean return after costs is at or below the bill rate, or the deflated Sharpe ratio is below the harness's level. The family now has six trials, so the deflation is stronger, and a rejection is the likely result even if the return is positive.

The roll gaps put a risk on both sides. NG, HE, LE and the grains have large seasonal gaps between contract months. A 252-day return covers one year, so it crosses each roll of the year once, and the season of a quarter doesn't change a ticker's rank much. But a future that stays in contango or in backwardation has gaps of one sign each year, and the score counts them. And the P&L of each quarter includes the gaps that no one could trade.

## The result

**The test:** `scripts/backtest.py commodity-momentum-sixteen`, the rule exactly as written above, on Yahoo's continuous front months from 2001-04-03 to 2026-12-09 (6,474 periods). Idle cash earns the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 6 trials. StepM doesn't reject a zero alpha, and the mean excess over bills is −0.000570 a period.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −97.1% | +58.9% |
| A year | −12.8% | +1.8% |
| Volatility | 15.4% | 0.1% |
| Sharpe ratio | −0.94 | — |
| Max drawdown | −97.4% | 0.0% |

Mean gross exposure was 102%, and turnover 1.4% a day. Costs took 59% of capital over the run, but the return before costs was negative too, so costs only made it worse. Against the Carhart factors, the book loads +0.17 on equity momentum (standard error 0.015), with an alpha of −14.4% a year (standard error 2.9%).

**After the source (Miffre and Rallis, published 2007):** the edge didn't hold on either side. The Sharpe ratio was −0.53 before 2008 and −0.92 after, and the mean excess over bills was negative in both spans.

**The thesis did not hold.** It expected a positive return over bills after costs and a Sharpe ratio of 0.1 to 0.4. The broader cross-section didn't help: the book lost as much as the four-future sort in `commodity-momentum`, which lost −12.8% a year in the family rerun of this draw (Sharpe −0.55). The loss was the same, with less volatility.

**Where the loss came from: the roll gaps, and the rest.** A diagnostic outside the harness (not a trial) rebuilt the rule from the same local series, without costs or drift, and found the largest overnight gap of each ticker near each estimated roll day (`futures.roll_days`, from 3 days before to 10 days after). The book's summed daily return was −1.49. Of that, −0.71 fell on those roll gaps and −0.78 on all other days. The method is rough: a real overnight move near a roll counts as a gap. But it shows two things.

- **The roll gaps work against momentum here.** In a continuous series with no adjustment, a future in contango jumps up at each roll, and one in backwardation jumps down. A holder of the rolled contract has neither jump. Momentum tends to buy backwardated futures and to short contangoed ones (the mechanism above), so the series charges it a loss on both legs that no trader would have had. Natural gas, the most shorted (38 of 101 quarters), has the largest mean gap, +1.9% a roll, monthly. Coffee (+1.0%) and sugar (+0.9%), the next most shorted, follow. The write-up of `commodity-momentum` said that a long front-month series in contango "shows a loss at each roll". The sign is the opposite: it shows a gain, which a long-only book on these series overstates.
- **Without the gaps, it lost money still.** The return on the other days was negative too, about −3% a year before costs. So the roll gaps alone don't explain the failure, and a fair test on back-adjusted series could still reject the rule.

## What it did without

- **Adjusted futures.** The returns include roll gaps that no one could trade (#464). They count against this rule, as above.
- **The paper's cross-section.** Sixteen futures against the paper's 31, and the paper's quintile is rounded to four of sixteen.
- **Tax on shorts.** The tax rules don't cover short positions, so the result is before tax.
- **The paper.** Only Miffre and Rallis's abstract and summaries were read (#1071).

## Literature issues opened

None. #1071 (Miffre and Rallis, 2007) is open still, and #1544 (Fuertes, Miffre and Fernandez-Perez, 2015) covers momentum with the term structure, the signal that the roll gaps confound here.
