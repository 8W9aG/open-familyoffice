# Commodity momentum across four futures, held a quarter

Draw `draw-1201221005`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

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
