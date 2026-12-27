# Weekly reversal in metal ETFs

Draw `draw-1202032647`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** The metal that fell most last week recovers, and the loss on futures came from the data.
- **Rule:** Each week, hold the metal ETF that fell most over the last week, as in metals-weekly-reversal.
- **Result:** Sharpe -0.61 against buy and hold's +0.34 from 2004 to 2026, with a drawdown of 97% against 57%; rejected.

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

## The result

The test: `scripts/backtest.py metals-etf-weekly-reversal`, on Yahoo's daily prices from 2004-11-19 to 2026-12-01 (5,542 periods), with idle cash at the three-month bill rate and UK tax. GLD trades from 2004, SLV from 2006 and DBB from 2007, so the early weeks choose among fewer tickers.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.005 against the level 0.95.

| Metric | Strategy, net | `metals-weekly-reversal` on futures, net | Buy and hold (in effect GLD, #1184) |
| --- | --- | --- | --- |
| Total | −96.3% | −93.8% | +644.9% |
| A year | −13.9% | −10.0% | +9.5% |
| Volatility | 23.0% | 23.4% | 18.3% |
| Sharpe ratio | −0.53 | −0.34 | +0.59 |
| Max drawdown | −96.7% | −96.5% | −45.6% |

Mean gross exposure was 65.9%, and costs came to 91.4% of capital.

**The thesis did not hold.** It claimed the futures version lost because of the data. On ETFs with no splice jumps, the same rule lost about as much, and the harness reports that its return before costs isn't positive. So buying the metal that fell most last week lost money in this sample whatever the series. The futures' roll jumps weren't the cause.

The costs are still overstated, since the ETFs' spreads are estimated from ranges (#1175). But the rule lost before costs, so the verdict doesn't depend on them.

## What it did without

- **Copper.** DBB, a base metals fund, stands in for copper futures.
- **A quoted spread.** The ETFs' spreads are estimated (#1175).
- **The first idea.** The gold/silver ratio's reversion can't be said in the grammar, which can't read another ticker's price (#1188).

## Literature issues opened

None. Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`. Issue #1188, not literature: an operator to read another ticker's price.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -13.66% | -13.35% |
| Sharpe ratio, net | -0.624 | -0.608 |
| Maximum drawdown | -96.6% | -96.6% |
| Costs, of capital | 91.7% | 91.4% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
