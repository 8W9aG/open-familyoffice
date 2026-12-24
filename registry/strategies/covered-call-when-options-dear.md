# Covered calls on the S&P 500 only while options are dear

Draw `draw-1224065054`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## The claim

At the start of each quarter, hold `CBOE-BXM` (the S&P 500 with a one-month at-the-money call sold against it each month) while the VIX is above the volatility that `SPY` realised over the last 21 trading days. Hold `SPY` with no call sold otherwise. From 1993, this earns a higher net Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown. It also earns a higher one than `CBOE-BXM` bought and held.

## The mechanism

The holder of a covered call owns stocks and sells insurance on them. The buyer of the call pays a premium that is, on average, more than the call is worth, because the volatility that options price in is above the volatility that follows. That is the variance risk premium. Those who buy options for protection or for leverage lose to the seller.

The premium isn't the same at all times:

- **When the VIX is above realised volatility,** the seller is paid more than the recent moves cost. The rule sells the call.
- **When the VIX is below realised volatility,** the market has just moved more than the call's price allows for. The seller is paid too little. The call also caps the gain if stocks rebound, while the holder keeps nearly all of a further fall. The rule keeps the stocks and sells no call.

The rule is always in stocks. So a gain over `CBOE-BXM` comes from the choice of when to sell the call, and not from leaving the stock market. This is the difference from `vwehx-variance-premium`, which reads the same signal but moves from high-yield bonds to bills.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. The sample ends in December 2007, and the paper was published online on 12 February 2009. It reports that the premium predicts stock returns best over one quarter.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Its review is `docs/literature/covered-calls-uncovered.md`. It splits the covered call into stocks, short volatility and equity timing. Short volatility earned a Sharpe ratio of 0.98 from 1996 to 2014, before costs. Equity timing added risk with almost no return.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500.

None of them tests this switch. The first source also counts against part of the claim: it finds that a low premium comes before low stock returns, and the rule holds more stock exposure then. The thesis is that the call is underpriced at those times, not that stocks do well.

**Hindsight.** I read the write-up of `vwehx-variance-premium` before I wrote this. It lists the quarters in which the VIX was below realised volatility. It says that high yield rebounded in the second quarters of 2009 and 2020 and the first quarter of 2019, and fell in the last quarter of 2008 and in 2022. I know that stocks did the same. So no span is fully out of sample, and the 2009, 2019 and 2020 rebounds favour this rule in a way that I could foresee.

## What the dependency graph says

`SPY` and `CBOE-BXM` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 hold no edge onto either one. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXM` and `SPY`. Benchmark: `SPY` bought and held.
- Read without trading: FRED's `VIXCLS`, as known then.
- Rebalance: quarterly, on daily bars.
- Condition: `ratio(series(fred.VIXCLS), volatility(ticker(SPY), window)) > $annual`. When it is true, all in `CBOE-BXM`. When it is false, all in `SPY`.
- Parameters: `window: 21` bars, about the month that the VIX covers. `annual: 1587.45` is 100 × √252, which puts a daily standard deviation in the VIX's units. `one: 1` tells the two tickers apart in the grammar. None is tuned, and this draw will try no other value.
- The switch is at zero premium, as in `vwehx-variance-premium`. The review of the first source gives a fitted line that crosses zero elsewhere, but that value was fitted on 1990 to 2007.

## The result expected, and what refutes it

Expected: the rule sells the call for 80% to 90% of the time, and leaves about 17 times. Its volatility is well below that of `SPY`. Its return is below that of `SPY`, because a covered call gives up part of each strong rise. So the check on the mean excess return over `SPY` will probably fail, even if the thesis holds.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The maximum drawdown is not smaller than `SPY`'s.
- The net Sharpe ratio is at or below that of `CBOE-BXM` bought and held on the same days.
- In the quarters with no call sold, `SPY` returned no more than `CBOE-BXM` on average.
