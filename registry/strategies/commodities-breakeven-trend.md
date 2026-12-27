# Commodity ETFs while expected inflation rises

Draw `draw-1202103537`: an explore draw for a monthly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** Commodities rise with inflation news, and the bond market prices that news before CPI shows it.
- **Rule:** At the start of each month, hold DBA, DBB, DBE, GLD and SLV in equal shares while the 10-year breakeven rate has risen over 63 days, else bills.
- **Result:** Sharpe +0.19 against the benchmark's +0.31 from 2004 to 2026, with a drawdown of 43% against 55%; rejected.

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

## The result

The test: `scripts/backtest.py commodities-breakeven-trend`, on Yahoo's daily prices from 2004-11-19 to 2026-12-01 (5,542 periods), with the breakeven rate from FRED's vintages, idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected**, narrowly. The deflated Sharpe ratio is 0.947 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000278 a period.

| Metric | Strategy, net | `commodities-in-inflation` (CPI), net | 1/N of the five, from each listing |
| --- | --- | --- | --- |
| A year | +3.6% | +2.8% | +5.3% |
| Volatility | 12.4% | 12.4% | |
| Sharpe ratio | +0.35 | +0.29 | +0.38 |
| Max drawdown | −42.7% | −47.4% | −58.7% |

The book held commodities 53.6% of the time. Costs came to 28.2% of capital.

**The thesis did not hold.** It named a net Sharpe ratio at or below 1/N's as a refutation, and 0.35 is below 0.38. It also missed the DSR level by 0.003.

**The faster signal did what it was meant to.** The CPI rule's whole drawdown came in the second half of 2008. This rule's worst drawdown ran from 2011-04-29 to 2016-01-15 instead, so it stepped aside in late 2008, when expected inflation fell. Its Sharpe ratio rose from 0.29 to 0.35, and its drawdown shrank. In the long slide of 2011 to 2016 it lost more; a likely reason, not measured here, is that the three-month change in expected inflation turned up often enough to keep it buying into the fall. And holding commodities about half the time gave up more return than the timing saved.

## What it did without

- **A separate inflation signal.** The breakeven rate moves with oil, so the rule is partly a trend rule on commodities.
- **Futures.** The ETFs carry their own fees and roll costs.

## Literature issues opened

None. Its source is reviewed already.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.44% | +3.51% |
| Sharpe ratio, net | +0.188 | +0.193 |
| Maximum drawdown | -43.0% | -43.0% |
| Costs, of capital | 32.9% | 29.8% |
| Deflated Sharpe ratio | 0.703 | 0.706 |

The verdict does not change.
