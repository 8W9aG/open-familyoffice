# Commodity ETFs while expected inflation rises

Draw `draw-1202103537`: an explore draw for a monthly strategy in the commodities market. This thesis was written before any test.

## The claim

Commodities rise with inflation news, and the bond market prices that news at once, where CPI shows it months later. So at the start of each month, hold five commodity ETFs in equal shares while the 10-year breakeven inflation rate has risen over the last three months, and bills while it has fallen. The book earns a higher Sharpe ratio than holding the five throughout.

## The mechanism

The breakeven rate is the gap between nominal and inflation-linked Treasury yields, the market's own forecast of inflation. It moves daily with oil, metals and growth news, and it rises in the early part of a commodity upswing. `commodities-in-inflation` timed the same five ETFs on CPI's 12-month change and held them through the 2008 collapse, because CPI was still high when the market had turned. A three-month change in the breakeven rate should turn with the market, not months after it. The ones who lose to the rule are the holders of commodities after expected inflation has started to fall.

## The sources

- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: commodity futures track inflation over long horizons, with a monthly correlation of only 0.01 with realised CPI.
- `commodities-in-inflation` (draw-1202102132, #1304), the same ETFs timed on CPI: rejected, with a Sharpe ratio of 0.29 against 1/N's 0.38, and its drawdown all in the second half of 2008.
- FRED's `T10YIE`, the 10-year breakeven inflation rate, daily from 2003, read as known at each date.

## The exact rule

- Tickers: DBA, DBB, DBE, GLD and SLV. The DB funds start in 2007.
- Horizon: monthly.
- Signal: hold while `difference(series(fred.T10YIE), lag(series(fred.T10YIE), window)) > $zero`, the breakeven rate's change over its last `window: 63` daily values (about three months), with `zero: 0`.
- Sizing: equal shares of the five, long only, else bills.
- Benchmark: the default, 1/N of the five, from each listing.

## The result expected, and what refutes it

Expected: out of commodities for most of late 2008, a drawdown much smaller than 1/N's, and a net Sharpe ratio above 1/N's.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio is below the harness's level. The breakeven rate itself moves with oil prices, so the rule may partly be a trend rule on commodities in disguise.
