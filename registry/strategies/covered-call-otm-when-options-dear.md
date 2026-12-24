# Out-of-the-money covered calls on the S&P 500 only while options are dear

Draw `draw-1224113924`: a revise draw for `covered-call-when-options-dear`, a quarterly strategy in the options market. This thesis is committed before any test.

## The claim

At the start of each quarter, hold `CBOE-BXMD` (the S&P 500 with a one-month 30-delta call sold against it each month) while the VIX is above the volatility that `SPY` realised over the last 21 trading days. Hold `SPY` with no call sold otherwise. From 1993, this earns a higher net Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown. It also earns a higher one than `CBOE-BXMD` bought and held, so the choice of quarters adds value.

## What failed in the parent, and what changes

The parent, `covered-call-when-options-dear`, sells a call at the money. Its Sharpe ratio was +0.46 against `SPY`'s +0.53 from 2002. Its write-up gives the reason: in the 83 quarters when options were dear, `SPY` still beat the covered call by 0.7 points a quarter. The premium did not pay for the rise that was given up.

- **One change:** the call sold is a 30-delta call, which starts above the market, in place of a call at the money. The holder keeps the first part of each month's rise. The signal, its window, its threshold and the quarterly horizon stay the same.
- **A longer sample follows from it.** `CBOE-BXM`'s daily file starts in 2002, and `CBOE-BXMD`'s starts in 1986. So the test can start in 1993, when `SPY` does.

## The mechanism

The buyer of the call pays, on average, more than the call is worth, because the volatility that options price in is above the volatility that follows. Those who buy options for leverage or protection lose to the seller. When the VIX is below realised volatility, the call is priced for less movement than the market has just had, so the rule sells none.

A covered call also changes its stock exposure as the market moves: it holds less after a rise and more after a fall. Israelov and Nielsen call this equity timing, and find that it adds risk with almost no return. It took 26% of the risk of the covered call at the money, and 12% of the risk of one with a call 2% out of the money. So a call further from the money should lose less to this part. It also collects less premium, which is the cost of the change.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. The sample ends in December 2007, and the paper was published online on 12 February 2009. It is the source of the signal, as in the parent.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Its review is `docs/literature/covered-calls-uncovered.md`. It is the source of the change. Before costs, from 1996 to 2014, it gives a Sharpe ratio of 0.41 for the index with a call 2% out of the money, 0.37 for the one at the money, and 0.32 for the S&P 500.

Neither tests this switch.

**Hindsight.** This rule is a second trial in the parent's family, and I know a lot about its sample:

- The write-up of `sell-calls-uptrend-buy-puts-downtrend` gives `CBOE-BXMD` bought and held a Sharpe ratio of +0.57 against `SPY`'s +0.54 from 1994 to 2026. So I expect the first claim to pass, and passing it is weak evidence. That gain was all before 2010.
- The parent's write-up says that `SPY` beat the covered call at the money in 13 of the 16 quarters with no call sold. The second quarter of 2020 made much of that. The signal is the same here, so the same quarters return.
- The new evidence is the span from 1993 to 2002, and whether the switch adds to `CBOE-BXMD`. I have computed neither.

## What the dependency graph says

`SPY` and `CBOE-BXMD` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 hold no edge onto either one. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `SPY`. Benchmark: `SPY` bought and held.
- Read without trading: FRED's `VIXCLS`, as known then.
- Rebalance: quarterly, on daily bars.
- Condition: `ratio(series(fred.VIXCLS), volatility(series(yahoo-finance.SPY, Close), window)) > $annual`. When it is true, all in `CBOE-BXMD`. When it is false, all in `SPY`.
- Parameters, all as in the parent: `window: 21` bars, `annual: 1587.45` (100 × √252, which puts a daily standard deviation in the VIX's units), and `one: 1`, which tells the two tickers apart. None is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: the rule sells the call for 80% to 90% of the time. Its volatility is below that of `SPY`, and so is its return. So the check on the mean excess return over `SPY` will probably fail, even if the thesis holds. The Sharpe ratio is near +0.58.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The maximum drawdown is not smaller than `SPY`'s.
- The net Sharpe ratio is at or below that of `CBOE-BXMD` bought and held on the same days.
- In the quarters with no call sold, `SPY` returned no more than `CBOE-BXMD` on average.
