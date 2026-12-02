# Weekly reversal in metal ETFs

Draw `draw-1202032647`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

## The claim

`metals-weekly-reversal`'s rule, buying the metal that fell most last week, earns a positive return on metal ETFs, which have no splice jumps. Its loss of 94% on Yahoo's continuous futures came from the data, not the rule.

## The mechanism

Short-term reversal is pay for providing liquidity. Traders who must sell fast, such as funds meeting redemptions or hedgers, push a price below its value for a few days, and the buyer who takes the other side is paid when it recovers. Kang, Rouwenhorst and Tang find this in commodity futures. The losers are the impatient sellers.

## The sources

- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020), as `metals-weekly-reversal` cites it, on liquidity provision and short-term reversal in commodity futures.
- `metals-weekly-reversal` (GC, SI, HG), the same rule on Yahoo's continuous futures: rejected, −93.8% total, Sharpe −0.34.

## The exact rule

- Tickers: GLD (gold), SLV (silver) and DBB (base metals, in place of copper futures).
- Everything else is `metals-weekly-reversal`'s, with the same parameters, not tuned here. At the start of each week, score each ticker by minus its 5-day return. Hold the one with the highest score (`top: 1`) when its 5-day return is below zero, else bills.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: a small positive return after costs, much better than the futures version's −93.8%.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The ETFs' spreads are still estimated from ranges (#1175), and one ETF is held at a time with weekly turnover, so costs may take much of the edge.
