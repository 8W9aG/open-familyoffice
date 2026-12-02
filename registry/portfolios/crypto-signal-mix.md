# Three crypto signals in equal shares

Draw `draw-1202083231`: an explore draw for a portfolio in the crypto market. This thesis was written before any test.

## The claim

Three crypto strategies that time the same coins with different signals, a 180-day trend, money-supply liquidity and a 20-day moving average, are imperfectly correlated. So a portfolio of the three in equal shares earns a higher net Sharpe ratio than the best of them alone, `bitcoin-momentum-180d` at 1.02.

## The mechanism

Each signal is out of the market at different times. The 180-day trend exits only in long bear markets. The liquidity rule exits when money supply growth slows, which can come before or after a price fall. The 20-day average exits on any month-long dip. When one is wrong, another is often right, so the combined book's swings partly cancel, while each keeps its own positive return. The draw's other suggestions were left out: `commodity-etf-intraday-momentum` is rejected, and `gold-vix-safe-haven` isn't a crypto strategy.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: equal weights are hard to beat out of sample, because weights estimated from data carry error. Kritzman, Page and Turkington's reply (`docs/literature/fallacy-of-1-over-n.md`) argues for optimised weights with long windows. (This line first cited the reply as DeMiguel's review. It was corrected before the test.)
- The three members' own runs: `bitcoin-momentum-180d` (net Sharpe 1.02), `crypto-m2-liquidity` (0.86) and `crypto-trend-ma` (0.60), all candidates.

## The exact rule

- Strategies: `bitcoin-momentum-180d`, `crypto-m2-liquidity` and `crypto-trend-ma`, one from each of three families, so no two are revisions of each other.
- Weighting: `equal`, a third each, with trades netted across the three before costs (`portfolios.combined`).

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 1.02, and a drawdown smaller than the members' (−69.6% to −87.9%).

Refuted if the portfolio's net Sharpe ratio is at or below its best member's 1.02, or the deflated Sharpe ratio is below the harness's level. All three hold BTC for much of the time, and two hold ETH too, so their correlation may be high and the gain small.
