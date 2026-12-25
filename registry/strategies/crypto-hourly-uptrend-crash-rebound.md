# Crypto: buy the day after an hourly crash in an uptrend

Draw `draw-1213145357`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-hourly-shock-rebound`, so it is a new trial in that family, its third. This thesis was written before any test.

## In brief

- **Claim:** After an hourly crash of 5% or more in an uptrend, bitcoin and ether recover more than a round trip's fees over the next day.
- **Rule:** Hold BTC-USD and ETH-USD long for the 24 hours after an hourly fall of 5% and −4 standard deviations while above the 90-day mean, else bills.
- **Result:** Sharpe +0.03 against 1/N's +0.80 from 2015 to 2026, with a drawdown of 57% against 90%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-hourly-uptrend-crash-rebound`, on Coinbase Exchange's hourly bars from 2015-04-02 to 2026-12-13 (102,567 hours), with idle cash at FRED's three-month bill rate. The record starts two months after the predecessors' because the 90-day mean needs 2,160 bars. The rule holds only long positions, so the verdict's excess is after UK tax. The returns are before it.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.016 against the level 0.95, over the family's 3 trials. The mean excess over the competitor is −0.000075 an hour.

| Metric | Strategy, net | BTC-USD bought and held |
| --- | --- | --- |
| Total | +12.8% | +19,643% |
| A year | +1.0% | +57.1% |
| Volatility | 27.1% | 77.9% |
| Sharpe ratio | +0.09 | +0.97 |
| Max drawdown | −55.6% | −90.7% |

1/N of the two coins earned +40.6% a year, with a Sharpe ratio of +0.83 and a drawdown of 90.2%.

**The trend split the crashes, but only a little.** The rule made 74 trades, against the predecessor's 125, and held each for 27 hours on average. It was in a coin in 2.0% of hours (2,069 hours). Its mean net return in those hours was +0.042% an hour, against the predecessor's +0.017% over 3,832 hours. So the 1,763 hours that the trend filter dropped had a mean net return of about −0.012% an hour. The crashes in a downtrend were worse, as the thesis said. But the gain is small. The fees, about 0.064% of each hour held, still take most of the return before fees, about +0.11% an hour.

**The hours kept are good hours for the coins, not good hours for the crashed coin.** In the same 2,069 hours, 1/N of the two coins returned +0.091% an hour, more than the rule's net +0.042%. The in-market excess over the benchmark was −0.049% an hour. Before fees, the rule's return was about that of 1/N in those hours. So the filter mostly picks hours in a bull market, which are good for both coins. It doesn't show that the coin that crashed rebounds by more than the market. The exposure null agrees: random books with the same exposure beat the rule 35% of the time (p = 0.35), and the in-market PSR was 0.83 against 0.95.

**A few trades decide the result.** 35 of the 74 trades gained, and the median trade lost 0.5% of the book in log return. The book's total log return was +0.45. Without its best 3 trades, it was −0.18. The worst two trades each lost about 19% of the book.

**After the source.** The record splits at the paper's publication year, 2022. Before it, over 67,944 hours, the Sharpe ratio was +0.12 against the benchmark's +1.18. After it, over 34,623 hours, it was +1.27 against +0.52, but the mean excess over the benchmark was still negative, −0.000024 an hour. Only 5 of the 74 trades were after the split, so the span after the source is too thin to show that the edge held.

**The thesis did not hold.** Its mean return after costs in the hours that it held a coin, +0.042% an hour, was above the predecessor's +0.017%, so the first test of refutation passed: the trend does split the crashes in the direction that the thesis said. But its deflated Sharpe ratio, 0.016, is far below the level of 0.95, which refutes it. The shared pool refused it too.

**The family.** This is the family's third trial. Both earlier members' records were run again so that they count 3 trials. Their verdicts stay rejected, with deflated Sharpe ratios of 0.000 for `crypto-hourly-shock-rebound` and 0.002 for `crypto-hourly-deep-crash-rebound`.

## What it did without

- **A measure of leverage.** The 90-day trend is a proxy for crowded long positions. Hourly funding rates, open interest and liquidations of the perpetual swaps would measure the leverage before a crash and the forced selling in it. No such dataset is registered, so it is under `wanted`.
- **A lower fee tier.** As for the predecessor, the harness charges the Intro tier of Coinbase Advanced, 0.9% for a taker fill. The fees are still about two thirds of the return before fees.
- **The paper's full text** (#1790). The floor of 5%, the 24-hour hold and the 90-day trend are this family's own.
- **A long sample of crashes.** 74 trades in eleven years, and 5 after the source, are too few to judge a rule whose result rests on its best three trades.
- **Survivors.** BTC and ETH are the two coins that survived and grew most.

## Literature

- Miralles-Quirós and Miralles-Quirós (2022): #1790, already open.
- Lo and MacKinlay (1990): already reviewed in `docs/literature/contrarian-profits-overreaction.md`.
- This unit cites no new source, so it opens no literature issue.
