# Buy the put at the cheap end of the VIX curve

Draw `draw-1225101945`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## The claim

Always hold the S&P 500 with a put 5% below the market. Let the VIX curve choose the life of that put. While the VIX is below Cboe's three-month volatility index, hold `CBOE-PPUT`, which buys a one-month put each month. While the VIX is at or above it, hold `CBOE-CLL`, the 95-110 collar, which buys a three-month put each quarter and sells a one-month 110% call each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

Both indices hold the same stocks and a put at 95%. They differ in which month's options they trade.

- **When the curve slopes up,** volatility for this month costs less than volatility for three months. The one-month put is then the cheap one, and `CBOE-PPUT` buys it.
- **When the curve is inverted,** volatility for this month costs more. `CBOE-CLL` owns the three-month put, whose price rises less with the front of the curve, and it is the seller of the one-month option, not its buyer.
- **Who is on the other side.** Investors who want protection at once, after a fall has started, pay the most for the nearest month. In an inverted curve, the collar sells them that month's volatility. The buyer of `CBOE-PPUT` is one of them.

Against it:

- **The options are fixed between rolls.** `CBOE-PPUT` buys once a month and `CBOE-CLL` once a quarter. So on most days the curve describes the price of a new option, not of the one that the index holds.
- **The stock exposure differs too.** The strike of the collar's put can be up to three months old. After a fall that put is in the money and the collar has little exposure. After a rise it is far out of the money. This can matter more than the curve.
- **The call at 110% is worth little.** It is far from the market in a calm month, so the collar earns much only when volatility is high.
- **Rebounds.** The curve inverts after a fall. If stocks rebound at once, the collar's old put holds it back, and its call caps the month at about 10%.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the claim that buyers of S&P 500 volatility pay a premium on average. It covers one 30-day horizon, and leaves the term structure to later work. So it doesn't support the choice between one month and three.
- Simon, D. and Campasano, J. (2014). The VIX Futures Basis. I name it from memory and have not read it for this draw. Issue #4095 asks for its review. It is related work, and not the ground for this rule.

No source that I have read states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** I know that the curve inverted in August 2011, August 2015, February 2018 and March 2020, and that stocks rebounded fast after March 2020. I have read the write-ups of `put-write-vix-curve` and `sell-calls-uptrend-buy-puts-downtrend`. The first found that the curve predicted the risk of `CBOE-PUT` and not a loss. The second found that `CBOE-PPUT` lost 11.8% from 2020-02-20 to 2020-03-23, and that puts paid in few quarters. No strategy here has held `CBOE-CLL`, and I have computed no return of it.

## What the dependency graph says

`CBOE-CLL` and `CBOE-PPUT` have no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-CLL` and `CBOE-PPUT`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Condition: FRED's `VIXCLS` below FRED's `VXVCLS`, the three-month index. When it is true, all in `CBOE-PPUT`. Otherwise, all in `CBOE-CLL`.
- Timing: FRED posts both indices late, and the harness reads each only from then. So the signal is about two sessions old at the trade.
- Parameters: `one: 1` tells the two tickers apart in the grammar: a ticker's price over its own price is 1. There is no threshold and no smoothing. This draw will try no other value.
- Costs: the registry's roll cost and spread of each index.
- Sample: from 2009-10-16, when `CBOE-CLL` starts.

**Two doubtful days.** The registry says that `CBOE-CLL` has moves of 3% to 4% on 2015-12-21 and 2019-01-11 that its rule doesn't explain. The write-up will say what the rule held on each, and give the result without those two days.

## The result expected, and what refutes it

Expected: `CBOE-PPUT` on about nine days in ten, and one switch every few weeks. The Sharpe ratio is near that of `CBOE-PPUT` alone, and I expect no check on the excess over the benchmark to pass, because the inverted days are few.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-PPUT` alone and `CBOE-CLL` alone.
- On the days when the rule holds `CBOE-CLL`, that index returned no more than `CBOE-PPUT` on average.
- On the days when the rule holds `CBOE-PPUT`, that index returned no more than `CBOE-CLL` on average.
