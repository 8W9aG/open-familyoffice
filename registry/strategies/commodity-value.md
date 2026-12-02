# Commodity value: buy the futures that are cheap against their price five years ago

Draw `draw-1202025838`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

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
