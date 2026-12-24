# Sell the S&P 500 iron condor only while options are dear

Draw `draw-1224075501`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## The claim

At the start of each month, hold `CBOE-CNDR` (bills, with a one-month 20-delta put and call sold on the S&P 500, and a 5-delta put and call bought) while the VIX is above the volatility that `SPY` realised over the last 21 trading days. Hold bills otherwise. After costs, this earns more than bills. It also earns a higher Sharpe ratio than `CBOE-CNDR` bought and held, with a smaller maximum drawdown.

## The mechanism

Buyers of index options pay, on average, more than the options turn out to be worth. That is the variance risk premium. Those who buy for protection or for leverage lose to the seller.

- **Why the condor.** The seller of an iron condor collects the premium on both sides of the market, so the position has little stock exposure on the day that it opens. The two bought options bound the loss of each month. A covered call is mostly stocks, and that hides the premium.
- **Why the switch.** When the VIX is below realised volatility, the market has just moved more than the options price in. The seller is paid too little for the turbulence at hand, so the rule holds bills.

Against it: the condor sells the 20-delta options and buys the 5-delta ones. The far put is the dearest part of the smile, so the bought options give back part of the premium. Four options trade at each roll, and the registry charges 4.9 basis points for them, about 0.6% a year. A large move in either direction costs the seller, and a strong rise is such a move.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It is the main source. It finds that selling the S&P 500's variance over 30 days earned a large premium, from January 1996 to February 2003. It was published online on 10 April 2008. It trades no real swap, and its sample holds no large crash.
- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It measures the premium as this rule does, from the VIX and the variance of the last month. It uses it to predict stock returns, not the option seller's returns.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It finds a Sharpe ratio of 0.98 before costs for the hedged short call, from 1996 to 2014.

None of them tests an iron condor or this switch.

**Hindsight.** I read the write-ups of `covered-call-when-options-dear` and `vwehx-variance-premium` before I wrote this. Both use the same signal, for a quarter. The first found that the switch helped a covered call a little, and that it did not make it better than stocks. It names the hedged short option as the part that it could not test, and this draw follows from that. I know that realised volatility was above the VIX in the autumn of 2008 and in March 2020. I haven't read the returns of `CBOE-CNDR`. Cboe launched the index in 2015, so its values before then are a back-test that Cboe chose to publish.

## What the dependency graph says

`CBOE-CNDR` and `SPY` have no report in `docs/tickers/`. The current graph and the suggested edges of the build as of 2020-01-01 hold no edge onto `CBOE-CNDR`. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-CNDR`. Benchmark: bills (`cash`), because the condor's collateral is bills.
- Read without trading: `SPY`'s closes from Yahoo Finance, and FRED's `VIXCLS`, as known then.
- Rebalance: monthly, on daily bars.
- Condition: `ratio(series(fred.VIXCLS), volatility(series(yahoo-finance.SPY, Close), window)) > $annual`. When it is true, all in `CBOE-CNDR`. When it is false, all in bills.
- Parameters: `window: 21` bars, about the month that the VIX covers. `annual: 1587.45` is 100 × √252, which puts a daily standard deviation in the VIX's units. Neither is tuned, and this draw will try no other value.
- The rule trades at the start of the month, and the index rolls on the third Friday. So the rule can enter a condor that is two weeks old, with stock exposure of its own.

## The result expected, and what refutes it

Expected: the rule holds the condor for 80% to 90% of the months. Its volatility is under 10% a year, and its beta to `SPY` is small. The Sharpe ratio is between 0.2 and 0.5.

Refuted if any of these is true:

- The mean return over bills after costs is at or below zero.
- The net Sharpe ratio is at or below that of `CBOE-CNDR` bought and held on the same days.
- The maximum drawdown is not smaller than that of `CBOE-CNDR` bought and held.
- In the months in bills, `CBOE-CNDR` returned more than bills on average.
