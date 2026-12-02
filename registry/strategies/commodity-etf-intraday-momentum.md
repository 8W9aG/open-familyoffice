# Intraday momentum in gold, silver and oil ETFs

Draw `draw-1202030844`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## The claim

The return from the previous close to the end of the first hour of trading predicts the sign of the last half hour's return, in commodity ETFs as in SPY. So trade each of GLD, SLV and USO in the last bar of each day in the direction of its own early return, with `spy-intraday-momentum`'s rule unchanged. The book earns a positive return after costs.

## The mechanism

Gao, Han, Li and Zhou argue that two groups trade late in the day in the direction of the day's early news. Traders who rebalance leveraged ETFs and hedge options must buy after rises and sell after falls. Informed traders who wait for the close's liquidity finish their orders then. Commodity ETFs carry the same flows: GLD, SLV and USO have leveraged siblings, active options, and news that comes overnight from Asian and European markets. The ones who lose to the rule are the traders who supply liquidity at the close against that flow.

## The sources

- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Reviewed in `docs/literature/market-intraday-momentum.md`. Its Table 13 tests ten other ETFs, with out-of-sample R² from 0.70% (QQQ) to 6.53% (EEM). The review doesn't say whether commodity ETFs are among them.
- `spy-intraday-momentum`, the same rule on SPY: a candidate, with a net Sharpe ratio of 1.02 from 2024 to 2026.

## The exact rule

- Tickers: GLD, SLV and USO, Yahoo's hourly bars.
- Horizon: hourly.
- Everything else is `spy-intraday-momentum`'s, with the same parameters, chosen there and not tuned here. Each ticker's score is its return over the one bar that ends with the first hourly bar's close (`return(lag(price, first_bar), one)`, `first_bar: 5`). It holds that sign (`side: sign`) only in the bar from `entry_start: 14.5` to `entry_end: 15` New York time, in equal shares, and bills otherwise.
- Benchmark: the default, 1/N of the three held long.

Yahoo keeps about two years of hourly bars, so the test has little power, as for SPY.

## The result expected, and what refutes it

Expected: a positive mean return after costs, with a Sharpe ratio below SPY's 1.02, because commodity ETFs are less liquid and have wider spreads.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.
