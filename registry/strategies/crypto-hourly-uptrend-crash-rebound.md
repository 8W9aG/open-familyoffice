# Crypto: buy the day after an hourly crash in an uptrend

Draw `draw-1213145357`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-hourly-shock-rebound`, so it is a new trial in that family, its third. This thesis was written before any test.

## The claim

After an hour in which a coin falls by 5% or more, and also by more than 4 standard deviations of its last 720 hourly returns, the coin recovers more than the cost of a round trip over the next day, but only when the crash comes in an uptrend: when the coin's close at the crash hour is still above its mean close over the last 90 days (2,160 hours). So hold BTC-USD and ETH-USD long, in equal shares, for the 24 hours after such a crash in that coin, and hold bills otherwise. This rule earns more a unit of risk, after costs, than holding the two coins.

## What failed in the units that this revises

- `crypto-hourly-shock-rebound` held a coin for 24 hours after any hour with a z-score below −4. It was rejected, with a Sharpe ratio of −0.68 and a drawdown of 100%. Its write-up found a rebound before costs, but the book turned over about 950 times, and the costs took about 1% each time.
- `crypto-hourly-deep-crash-rebound` added a floor: the hour's return must also be below −5%. It was rejected, with a Sharpe ratio of −0.10 against 1/N's +0.82. The floor cut the turnover to about 272 times the book and the net loss from −99.98% to −58.4%. But its return before fees, about 1.9% over a 24-hour hold, was about equal to the 1.8% that a round trip pays in fees at Coinbase's Intro tier. Its write-up says that the result depends mostly on the fee, not on the signal.

So the family's problem is that the mean rebound after a crash is about the size of the fees. A lower fee tier would fix it only for a trader with more volume. This revision keeps the predecessor's crash rule unchanged and does not change the fee. It tries to raise the rebound per trade: it keeps only the crashes that should be mostly forced selling, and drops the crashes that should be mostly news. If the split is right, the trades kept have a larger mean rebound than 1.8%, and the trades dropped are the ones that kept falling.

## The mechanism

Leveraged long positions build up in an uptrend. Traders who borrow to buy a coin that has risen add to their positions as it rises, and the funding rates on perpetual swaps rise with them. A sharp fall in an uptrend then fires their liquidations and stop-loss orders one after another. These sellers don't choose the price, and the information behind the fall is often small: the fall is large because the leverage was large. When the liquidations stop, the holders who stay, who still see the trend, buy the fall back. The traders who lose to the rule are the forced sellers.

A crash in a downtrend is more often news that the market is still learning, such as the failure of a lender or an exchange (Terra in May 2022, FTX in November 2022). After such news, the holders who stay also sell, and the fall goes on for days. Those crashes should dilute the predecessor's mean rebound, and this rule leaves them out.

The trend line is the mean close over 90 days. A crash of 5% in one hour seldom takes a coin from well above that mean to below it, so the test reads which side of the mean the market was on, not the crash itself.

## The sources

- Miralles-Quirós, J. L. and Miralles-Quirós, M. M. (2022), Intraday Bitcoin price shocks: when bad news is good news. *Journal of Applied Economics* 25(1), 1294–1313. As the predecessor's thesis records, its abstract finds "clear evidence of overreaction after negative shocks", largest "between 6 and 24 hours after the event". Its full text wasn't read (#1790), so its filter sizes and sample dates are not known here. It gives no sample end. RePEc gives its publication as December 2022, and the spec uses the year, 2022, as the predecessors do.
- Lo and MacKinlay (1990), `docs/literature/contrarian-profits-overreaction.md`, for the idea that a reversal after a fall is the price's overreaction to it. They study weekly US stocks, not coins, and this rule doesn't rest on their numbers.
- The trend filter is this unit's own. No source read in this run tests a reversal after a crypto crash split by the trend, and this run doesn't search the web. The 90-day mean was chosen before the test as a common trend line, and no other length was tried.

## What the dependency graph says

No ticker report covers BTC-USD or ETH-USD (`docs/tickers/`), and the graph's members (`registry/graphs/all.json`) are daily series that don't include Coinbase's hourly bars. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, with hourly bars from Coinbase Exchange.
- Horizon: hourly. The rule acts on each hourly bar.
- Crash hour, unchanged from `crypto-hourly-deep-crash-rebound`: `ratio(return(price, 1), volatility(price, 720)) < −4 and return(price, 1) < −0.05`.
- Uptrend at the crash hour: `price > mean(price, 2160)`, the crash hour's close above the mean of the last 2,160 hourly closes (90 days).
- Hold: a coin is held long while any of its last 24 hours was a crash hour in an uptrend: `mean(crash and uptrend, 24) > 0`.
- Sizing: `side: long`, equal shares among the coins held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.
- Parameters: `one: 1`, `window: 720`, `entry_low: −4`, `drop: −0.05`, `trend: 2160`, `hold: 24`, `none: 0`. Only `trend` is new, and it wasn't tuned.

## The result expected, and what refutes it

Expected: fewer trades than the predecessor's 125, perhaps half of them. In the hours that it holds a coin, a mean return after costs well above the predecessor's +0.017% an hour and above the bill rate. A Sharpe ratio after costs above the predecessor's −0.10. The book is in a coin in only a few percent of hours, so it can still earn less in total than the coins.

Refuted if its mean return after costs in the hours that it holds a coin is at or below the predecessor's +0.017% an hour, which says that the trend doesn't split the crashes, or if its deflated Sharpe ratio, over the family's three trials, is below the harness's level.

The main risk is the count of trades. With about 60 crashes in eleven years, a few trades decide the result, and the span after the source's date, 2022, may hold fewer than ten.
