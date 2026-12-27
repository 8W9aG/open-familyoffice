# Buy puts while stock options are cheap against Treasury volatility, sell calls while they are dear

Draw `draw-1227140452`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## The claim

Always hold the S&P 500 with one option trade beside it, and let the Treasury market say whether options are cheap. At the start of each month, divide the VIX by the volatility of `IEF` (7-10 year Treasuries) over the last 21 trading days. While that ratio is at or below its median of the last 252 days, stock options are cheap against the bond market's risk: hold `CBOE-PPUT`, which buys a one-month 95% put each month. Otherwise they are dear: hold `CBOE-BXMD`, which sells a one-month 30-delta call each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **Stocks and Treasuries share causes of risk.** News on growth, inflation, the central bank and funding moves both. A Treasury market that moves a lot says that this news is uncertain.
- **The two markets may not price it at the same time.** The VIX comes mostly from the recent moves of stocks. If traders of index options look first at stocks, a rise in bond volatility can reach option prices late. Then a put is sold too cheaply.
- **When the VIX is high against bond volatility,** the fear belongs to stocks alone, and buyers of protection may have paid too much. Then the seller of an option keeps the premium for variance.
- **Who is on the other side.** In the first state, it is the seller of index puts who sets the price from calm stocks. In the second, it is the investor who pays for options after a fall in stocks.

Against it:

- **Bond volatility can be about bonds.** In 2013 and in 2022 to 2023, Treasuries moved on the central bank's policy. A put bought for that reason can expire with no value.
- **The ratio falls also when stocks are calm.** A low VIX in a steady rise makes the ratio low. The put is then cheap in price, and still dear against what follows.
- **The ratio is highest after a crash in stocks,** when a sold call caps the rebound.
- **The bought put loses on average.** Over long samples `CBOE-PPUT` returned less than `CBOE-BXMD`, so the signal must be good to pay for the months in puts.
- **Neighbours failed.** The registry has rules that choose the side of this option trade by the variance premium, by credit spreads, by jobless claims and by the trend. In none did the bought put pay in the state that called for it.

## The sources

- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It reports that sellers of S&P 500 variance earned a premium on average. It does not look at bonds.
- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. Reviewed in `docs/literature/covered-calls-uncovered.md`. It splits a covered call into stocks, short volatility and a timing part that earns nothing.

Neither states this rule, and I know of no reviewed source here that does. The link from Treasury volatility to option prices is this draw's own hypothesis. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** I know that stocks fell in 2007 to 2009, 2011, 2018, early 2020 and 2022, and that bond volatility was high in 2008, in March 2020 and in 2022 to 2023. I have read the summaries of all the registry's units on Cboe indices, and the full write-ups of `option-side-credit-spread` and `buy-puts-only-in-confirmed-downtrend`. The first says that what failed was the price of the put, which is why this rule reads a price. I have computed no value of this signal and no return on this rule.

## What the dependency graph says

`CBOE-BXMD`, `CBOE-PPUT` and `IEF` have no report in `docs/tickers/`. The draw suggests no edge. The thesis uses none.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Read without trading: `IEF`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: monthly, on daily bars.
- Signal: FRED's `VIXCLS` divided by the standard deviation of `IEF`'s last 21 daily returns. The two are in different units, which doesn't matter: the ratio is compared only with its own past.
- Condition: the ratio at or below its median of the last 252 trading days. When it is true, all in `CBOE-PPUT`. Otherwise, all in `CBOE-BXMD`.
- Parameters: `month: 21`, because each option lives for about one month. `year: 252`, one year, so that a slow change in either market's level drops out. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Costs: the registry's roll cost and spread of each index.
- Sample: from the second half of 2003, one year after `IEF` starts.

## The result expected, and what refutes it

Expected: `CBOE-PPUT` in 40% to 60% of months, and about 4 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares, and no check on the excess over the benchmark to pass. The label may still be `candidate`, because both indices hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-BXMD` alone and `CBOE-PPUT` alone.
- In the months that the rule holds `CBOE-PPUT`, that index returned no more than `CBOE-BXMD` on average.
- In the months that the rule holds `CBOE-BXMD`, that index returned no more than `CBOE-PPUT` on average.
