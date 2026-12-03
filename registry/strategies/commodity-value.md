# Commodity value: buy the futures that are cheap against their price five years ago

Draw `draw-1202025838`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** Commodities that are cheap against their price five years ago earn more than dear ones.
- **Rule:** At the start of each quarter, hold the two cheapest of eight futures long and the two dearest short, by value measure.
- **Result:** Sharpe +0.20 against the equal-weight book's +0.05 from 2006 to 2026, with a drawdown of 39% against 61%; rejected.

## The claim

A commodity whose price is far below its level of five years ago tends to earn more over the next months than one whose price is far above it. So at the start of each quarter, rank eight commodity futures on Asness, Moskowitz and Pedersen's value measure, hold the two cheapest long and the two dearest short, and earn a positive return after costs with little exposure to commodities as a whole.

## The mechanism

Prices far above their long-run level draw new supply and cut demand, and prices far below it do the reverse, so commodity prices revert over years. Investors chase the recent trend and pay too much for what has risen. The value premium may also be pay for a risk shared across asset classes, which Asness, Moskowitz and Pedersen find value strategies have in common. The losers are the buyers of commodities after long rises, and the sellers after long falls.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Their commodity value measure is the log of the average spot price 4.5 to 5.5 years ago over today's price, on 27 commodity futures from 1972. Their Table I gives commodity value a Sharpe ratio of 0.31, gross of costs.
- `docs/literature/commodity-futures-facts.md` (Gorton and Rouwenhorst 2006) and `carry.md`, on the roll and the futures curve.

## The exact rule

- Tickers: GC, SI, HG, CL, ZC, ZW, ZS and LE, Yahoo's continuous front-month futures.
- Horizon: quarterly.
- Score: `ratio(mean(lag(price, near), window), price)`, with `near: 1134` daily bars (4.5 years) and `window: 252` (1 year). That is the mean front-month price from 5.5 to 4.5 years ago over today's. The paper takes the log, which doesn't change the ranking.
- Sizing: the best 2 long and the worst 2 short (`side: long_short`, `top: holdings`, `holdings: 2`), equal weights, gross 1.
- Benchmark: the default, 1/N of the eight held long.

## The result expected, and what refutes it

Expected: a positive mean return after costs, with a Sharpe ratio near the paper's 0.31 or below it, because eight futures are a small cross-section.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

**A known distortion.** Yahoo's front-month series splice contracts with no adjustment (#464). The value score is a ratio of price levels, so a front-month price stands in for the spot price well enough. But each held position's return includes the roll jumps, as `commodity-momentum`'s did. A long-short book offsets part of them. A result here is about the rule on these series, not on traded contracts.

## The result

The test: `scripts/backtest.py commodity-value`, on Yahoo's continuous front months from 2000-07-18 to 2026-12-01 (6,645 periods), with idle cash at the three-month bill rate. The score needs 5.5 years of prices, so the book first trades on 2006-04-04. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: rejected**, by the narrowest margin. The deflated Sharpe ratio is 0.948 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over 1/N is +0.000032 a period. So two of the checks pass that a candidate's verdict doesn't rest on.

| Metric | Strategy, net | 1/N of the eight, held long |
| --- | --- | --- |
| Total | +153.5% | +0.7% |
| A year | +3.6% | +0.0% |
| Volatility | 14.8% | 27.0% |
| Sharpe ratio | +0.31 | +0.14 |
| Max drawdown | −39.5% | −73.8% |

Mean gross exposure was 79.0%, low because of the years before the score has a value. Costs came to 192.5% of capital, 61% of the Sharpe ratio before costs, over Carver's limit of a third.

**The thesis held on return and failed on its own test.** It expected a positive return after costs, and a Sharpe ratio near the paper's 0.31 or below it. The net Sharpe ratio is 0.31, the paper's gross figure, and the return beat 1/N by 3.6% a year with half the drawdown. But it named a DSR under the level as a refutation, and 0.948 is under 0.95. On these data the rule is about as good as the paper says, and not quite good enough to clear the bar for one trial.

**The roll jumps sit in both columns.** 1/N held long earned nothing over 26 years, though gold, silver and copper, at least, rose several times over. Much of the gap is likely the contango in Yahoo's unadjusted series (#464), as in `commodity-momentum`. It wasn't measured here. The long-short book offsets part of it, which may explain part of its lead over 1/N. Most of the costs are likely roll costs too.

## What it did without

- **Adjusted futures.** The positions' returns include the roll jumps (#464).
- **A cross-section.** Eight commodities against the paper's 27.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. Its sources are reviewed already (`docs/literature/value-momentum-everywhere.md`, `commodity-futures-facts.md`, `carry.md`).
