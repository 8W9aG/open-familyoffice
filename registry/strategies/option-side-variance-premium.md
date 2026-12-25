# Sell calls while options are dear, buy puts while they are cheap

Draw `draw-1225053916`: a revise draw for `cboe-cndr-variance-premium`, a quarterly strategy in the options market. This thesis is committed before any test.

## The claim

At the start of each quarter, compare the VIX with the volatility that `SPY` realised over the last 21 trading days. While the VIX is higher, options are dear: hold `CBOE-BXMD`, the S&P 500 with a one-month 30-delta call sold each month. Otherwise options are cheap: hold `CBOE-PPUT`, the S&P 500 with a one-month 95% put bought each month. This earns a higher net Sharpe ratio than the two held in equal shares, and a higher one than `CBOE-BXMD` alone, with a smaller maximum drawdown than either.

## What failed in the parent, and what this changes

`cboe-cndr-variance-premium` holds the copied iron condor while the VIX is above realised volatility, and bills otherwise. It was rejected, with a Sharpe ratio of +0.23 against the condor's +0.19. Three revisions kept the condor and changed only the gate: each month in place of each quarter, a higher threshold, and a VIX curve filter. All three were rejected. Two faults are common to the four:

- **The position earns too little.** The condor has almost no stock exposure, and its premium after the roll costs is small. In `iron-condor-when-options-dear`, the return over bills was no more than its small stock beta would earn. Yet the parent's main source, Bollerslev, Tauchen and Zhou (2009), reports that the signal predicts the return on stocks. The condor can't collect that.
- **The rule has only one side.** While options are cheap, the parent holds bills. If the signal tells dear from cheap, the cheap state is the time to buy options, not only to stop selling them.

So this revision keeps the signal, its window and its quarterly horizon, and changes only what is held in each state. Both positions carry stocks. The signal chooses the side of the option trade.

## The mechanism

- **While options are dear, sell them.** Investors who want protection or leverage pay more for index options than the options turn out to be worth. The seller of the call collects part of that. The same high premium goes with a high return on stocks over the next quarter in the source, and a 30-delta call leaves much of that return to the seller.
- **While options are cheap, buy them.** The VIX is below realised volatility when the market has just moved more than the option prices allow for. The source's regression gives a low return on stocks for the next quarter. The put bounds a month's loss near 5% plus its premium. It is then cheap against the moves that stocks have just made.
- **Who loses.** In the dear state, the buyers of calls lose. In the cheap state, the sellers of puts lose, because they were slow to raise their prices after a shock.

Against it:

- Realised volatility over 21 days keeps an old shock for a month. After a crash, the VIX often falls below it while stocks recover. Then the rule buys a put that isn't needed, though it keeps the rise in stocks.
- "Cheap" is relative. The put's price in dollars is high in those quarters, because the VIX is high too.
- The rule reads the signal once a quarter. A shock in the middle of the quarter finds it short of calls.

## The sources

- **Bollerslev, Tauchen and Zhou (2009)**, "Expected Stock Returns and Variance Risk Premia", *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. The sample ends on 2007-12-31, and the paper was published in 2009. It reports that implied less realised variance predicts S&P 500 returns, best at one quarter. The fitted return crosses zero a little above a premium of zero. I keep the parent's threshold of zero, and don't fit another. The review also warns that daily returns, which this rule uses, lose part of the signal.
- **Carr and Wu (2009)**, "Variance Risk Premiums". Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500.
- **Israelov and Nielsen (2015)**, "Covered Calls Uncovered". Its review is `docs/literature/covered-calls-uncovered.md`. It splits a covered call into a stock premium and a short-volatility premium.

None of them tests this switch. The step from the signal to the side of the option trade is this draw's own.

**Hindsight.** Before this commit I read these results of other units in the registry:

- `covered-call-otm-when-options-dear` holds `CBOE-BXMD` on the same signal, and `SPY` alone while options are cheap. It is a candidate, with a Sharpe ratio of +0.56 against `SPY`'s +0.52.
- `sell-calls-uptrend-buy-puts-downtrend` switches between the same two tickers on the 12-month trend. `CBOE-BXMD` alone had a Sharpe ratio of +0.57 and `CBOE-PPUT` alone +0.44, and the switch added nothing.
- `jobless-claims-option-side-weekly` switches between them on jobless claims, and lost to the two held in equal shares.

So I know that the first leg does well on this signal, and that two other switches onto `CBOE-PPUT` failed. I don't know how `CBOE-PPUT` did in the quarters when options were cheap.

## What the dependency graph says

`SPY`, `CBOE-BXMD` and `CBOE-PPUT` have no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` holds no edge onto the two Cboe indices. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Read without trading: `SPY`. Benchmark: the two held in equal shares.
- Rebalance: quarterly, on daily bars, always 100% in one of the two.
- Signal: FRED's `VIXCLS`, as known then, over the standard deviation of `SPY`'s last 21 daily returns. Above `annual`, options are dear: all in `CBOE-BXMD`. Otherwise, all in `CBOE-PPUT`.
- Parameters: `window: 21` and `annual: 1587.45` (100 times the square root of 252) are the parent's. `one: 1` tells the two tickers apart in the grammar: a ticker's price over its own price is 1. None is tuned, and this draw will try no other value.
- Costs: the registry's roll cost and spread of each index. Both come from quotes since 2008, so they are too low for the years before.

## The result expected, and what refutes it

Expected: the rule sells calls for 80% to 90% of the time, as the parent held its condor for 85%. So it holds puts in only 15 to 25 quarters of about 135, and the test of the switch has little power. The Sharpe ratio is between 0.5 and 0.6. Most of that is the return on stocks, so a pass of the deflated Sharpe ratio alone doesn't support the thesis.

Refuted if any of these is true, after costs and on the same days:

- The Sharpe ratio is at or below that of the two held in equal shares.
- The Sharpe ratio is at or below that of `CBOE-BXMD` alone.
- The maximum drawdown is not smaller than that of both comparisons.
- In the quarters when options were cheap, `CBOE-PPUT` returned no more than `CBOE-BXMD` on average.
