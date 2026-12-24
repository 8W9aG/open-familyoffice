# Sell calls in an uptrend, buy puts in a downtrend

Draw `draw-1224065953`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## The claim

At the start of each quarter, look at the change in `SPY`'s price over the last 252 trading days. After a rise, hold `CBOE-BXMD`: the S&P 500 with a one-month 30-delta call sold against it each month. Otherwise hold `CBOE-PPUT`: the S&P 500 with a one-month 95% put bought each month. This earns a higher net Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown. It also earns a higher one than `CBOE-BXMD` bought and held, so the switch itself adds value.

## The mechanism

The rule is always in stocks. The trend chooses only which side of the options market the holder is on.

- **In an uptrend, sell insurance.** Buyers of index options pay, on average, more than the options turn out to be worth. That is the variance risk premium. The seller of a call collects it, and loses to a buyer only when stocks rise fast. A 30-delta call leaves more of that rise to the seller than an at-the-money call does.
- **In a downtrend, buy insurance.** A covered call keeps nearly all of a fall, for a small premium. If a fall over the past year tends to go on, that is the wrong side to be on. The put bounds each month's loss near 5% plus its premium.
- **Who is on the other side.** Investors who react slowly to bad news make a trend persist, and the put's seller then charges too little for it. In calm rises, investors who want protection or leverage at any price pay the call's seller.

Against it: the put is dearest just when the trend is down, because implied volatility is then high. Long falls that come in steps of less than 5% a month never reach the strike, so the put costs its premium and pays nothing. And a year's change is slow: it still points up in the first months of a crash, and still points down in the first months of a rebound.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2). Its review is `docs/literature/time-series-momentum.md`. It reports that the sign of the past 12 months' excess return predicts the next month's return in 58 futures, nine equity indices among them. Its sample ends in 2009, and it was published in 2012. It holds for a month. This rule holds for a quarter.
- Against it, Huang et al. (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, dispute the evidence for that prediction.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It finds that a covered call earns a stock premium and a short-volatility premium, and that its downside beta is above its beta.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500.

None of them tests this switch. Joining the trend to the side of the option trade is this draw's own step.

**Hindsight.** I know that stocks fell for a long time in 2000 to 2002 and in 2007 to 2009, that a trend rule left stocks in both, and that such rules did poorly around the fast fall and rebound of 2020. So no span is fully out of sample. I haven't read the returns of either Cboe index before this commit. An open draw, `covered-call-when-options-dear` (#4074), times a covered call by the gap between the VIX and realised volatility. It has no result yet, and this rule reads neither series.

## What the dependency graph says

`SPY`, `CBOE-BXMD` and `CBOE-PPUT` have no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 hold none onto them. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Read without trading: `SPY`. Benchmark: `SPY` bought and held.
- Rebalance: quarterly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Signal: `return(ticker(SPY), lookback) > $zero`. When it is true, all in `CBOE-BXMD`. Otherwise, all in `CBOE-PPUT`.
- Parameters: `lookback: 252`, the paper's 12 months. `zero: 0`. `one: 1` tells the two tickers apart in the grammar: a ticker's price over its own price is 1. None is tuned, and this draw will try no other value.
- The signal is the price change without dividends, and not the paper's return over bills. Dividends and bills partly cancel, so I expect the two signs to differ in few quarters.
- Costs: the registry's roll cost and spread of each index. Both come from quotes since 2008, so they are too low for the years before.

## The result expected, and what refutes it

Expected: the rule sells calls for 75% to 80% of the time, and switches fewer than once a year. Its volatility and its drawdown are below `SPY`'s. Its return is near or below `SPY`'s, so the check on the mean excess return over `SPY` may fail even if the thesis holds. The gain should come from 2000 to 2002 and 2008, with a loss to `CBOE-BXMD` in 2009 and 2020.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The maximum drawdown is not smaller than `SPY`'s.
- The net Sharpe ratio is at or below that of `CBOE-BXMD` bought and held on the same days.
- In the quarters after a fall, `CBOE-PPUT` returned no more than `CBOE-BXMD` on average.
